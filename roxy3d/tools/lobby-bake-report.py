"""Aggregate completed A19 ABBA blocks and compare controlled full-resolution screenshots."""
from pathlib import Path
import math
import json
import statistics as stats

import numpy as np
from PIL import Image

OUT = Path("roxy3d/qa-night/a19")
MOMENTS = ["return cut", "settled wide", "zoom in", "follow", "zoom out"]


def condensed(rows):
    elapsed = sum(r["ms"] for r in rows)
    n = sum(r["n"] for r in rows)
    gaps = sorted(g for r in rows for g in r["gaps"])
    return [1000*n/elapsed, stats.median(gaps), gaps[math.ceil(.95*len(gaps))-1], max(gaps),
            sum(r["main"] for r in rows)/n, sum(r["comp"] for r in rows)*1000/elapsed,
            sum(r["gpu"] for r in rows)*1000/elapsed, stats.median(r["ram"] for r in rows)/2**20,
            sum(r["skip"] for r in rows), sum(r["total"] for r in rows)]


def timing():
    lines = []
    summaries = {}
    for mode in ["30","60","edge","stress","owner30","owneredge"]:
        blocks = [json.loads(p.read_bytes()) for p in sorted(OUT.glob(mode+"-??-[AB].json"))]
        if len(blocks) != (4 if mode.startswith("owner") else 16):
            continue
        assert "".join("AB"[b["arm"]] for b in blocks) == "ABBA"*(len(blocks)//4)
        lines.extend(["", "### "+mode, "", "| Window | FPS | Interval median / p95 / max (ms) | Main ms/frame | Compositor ms/s | GPU process ms/s | Working set MiB | OBS skipped / total |",
                      "|---|---:|---|---:|---:|---:|---:|---|"])
        details = {}
        for moment in ["all"]+MOMENTS:
            arms = [condensed([r for b in blocks if b["arm"]==arm for r in b["rows"] if moment=="all" or r["moment"]==moment]) for arm in [0,1]]
            details[moment] = arms
            a,b = arms
            pair = lambda i,d=1: f"{a[i]:.{d}f} / {b[i]:.{d}f}"
            interval = " · ".join("/".join(f"{r[i]:.1f}" for i in [1,2,3]) for r in arms)
            lines.append(f"| {moment} | {pair(0)} | {interval} | {pair(4,2)} | {pair(5,0)} | {pair(6,0)} | {pair(7,0)} | {a[8]}/{a[9]} · {b[8]}/{b[9]} |")
        quartets = []
        for i in range(0,len(blocks),4):
            chunk=blocks[i:i+4]
            a,b=[condensed([r for v in chunk if v["arm"]==arm for r in v["rows"]])[0] for arm in [0,1]]
            quartets.append(100*(b/a-1))
        lines.append("")
        lines.append("FPS change by ABBA quartet: "+", ".join(f"{v:+.1f}%" for v in quartets)+".")
        summaries[mode]={"moments":details,"quartets":quartets,
            "walkers":[min(r["walkers"] for b in blocks for r in b["rows"]),max(r["walkers"] for b in blocks for r in b["rows"])],
            "seated":sorted({b["seated"] for b in blocks}),"messages":sum(b["messages"] for b in blocks)}
    (OUT/"timings.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (OUT/"summary.json").write_text(json.dumps(summaries,indent=2))


def pictures():
    result = {}
    for label in ["wide","follow","wide-loop","jukebox"]:
        if not (OUT/f"{label}-A2.png").exists():
            continue
        info=json.loads((OUT/f"picture-{label}.json").read_bytes())
        frames={key:np.asarray(Image.open(OUT/f"{label}-{key}.png").convert("RGB")) for key in ["A0","A1","B0","B1","A2"]}
        a,b = frames["A1"],frames["B0"]
        stable_a=np.all(a==frames["A0"],axis=2)&np.all(a==frames["A2"],axis=2)
        stable_b=np.all(b==frames["B1"],axis=2)
        delta=np.abs(a.astype(np.int16)-b.astype(np.int16)).max(axis=2)
        mask=(delta!=0)&stable_a&stable_b
        rects=np.zeros(mask.shape,dtype=bool)
        by_slice={}
        for pair in info["regions"]:
            r=pair["slice"]
            # Allow the footprint of bilinear filtering on a scaled 2x source at either edge.
            x0=max(0,math.floor(r["left"])-4);x1=min(mask.shape[1],math.ceil(r["right"])+4)
            y0=max(0,math.floor(r["top"])-4);y1=min(mask.shape[0],math.ceil(r["bottom"])+4)
            if x1<=x0 or y1<=y0: continue
            rects[y0:y1,x0:x1]=True
            by_slice[pair["file"]]=int(mask[y0:y1,x0:x1].sum())
        y,x=np.where(mask)
        result[label]={"size":[a.shape[1],a.shape[0]],"camera":info["state"]["k"],"all_changed":int((delta!=0).sum()),
            "unstable":int((~(stable_a&stable_b)).sum()),"stable_changed":int(mask.sum()),"outside_slice_rects":int((mask&~rects).sum()),
            "bounds":([int(x.min()),int(y.min()),int(x.max()),int(y.max())] if x.size else None),
            "max":int(delta[mask].max()) if mask.any() else 0,"gt8":int((mask&(delta>8)).sum()),
            "top_slices":sorted(by_slice.items(),key=lambda item:-item[1])[:10]}
        Image.fromarray(np.where(mask,delta,0).astype(np.uint8)).save(OUT/f"{label}-stable-delta.png")
        proof=OUT/f"{label}-only-A2.png"
        if proof.exists():
            get=lambda key:np.asarray(Image.open(OUT/f"{label}-only-{key}.png").convert("RGB"),dtype=np.int16)
            source,baked,repeat=map(get,["A","B","A2"])
            diff=np.abs(source-baked).max(axis=2)
            Image.fromarray(diff.astype(np.uint8)).save(OUT/f"{label}-pairs-delta.png")
            yy,xx=np.where(diff>0)
            result[label]["isolated"]={"control":int(np.any(source!=repeat,axis=2).sum()),
                "changed":int(yy.size),"outside_slices":int(((diff>0)&~rects).sum()),"max":int(diff.max()),
                "over8":int((diff>8).sum()),"bounds":[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())] if yy.size else None}
    if result:(OUT/"pixel-differences.json").write_text(json.dumps(result,indent=2))

if __name__=="__main__":
    timing()
    pictures()
