"""Emit the CEF moment and layer tables from complete, marked real-load traces."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

parser = ArgumentParser()
parser.add_argument("directory", type=Path)
directory = parser.parse_args().directory
layers = []
tiles = []
for mode in ("real30", "realunlimited"):
    for arm in ("32", "33"):
        stem = f"trace-{arm}-{mode}"
        folder = directory / (directory / (stem + ".selected.txt")).read_text().strip()
        summary = json.loads((folder / "summary.json").read_text())
        print(f"\n### OBS {arm}, {'30 fps' if mode=='real30' else 'uncapped'}, recording\n")
        print("| Room and moment | rAF | Script | Style | Layout | Paint | GC | Other main | Compositor | Raster | GPU process CPU | Submitted / presented / dropped |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for marker, row in summary.items():
            frames = row["frames"]
            cpu = next(p["cpuMs"] for p in row["processCpuMs"] if p["type"].lower()=="gpu")
            fields = [row["mainWallUs"].get(k, 0) for k in ("script", "style", "layout", "paint", "GC", "other")]
            fields.extend([sum(t["wallUs"] for t in row["rendererCompositor"].values()), row["rasterWorkerUs"], 1000*cpu])
            counts = row["sourceFrames"]
            assert counts["submitted"] and counts["reportSequences"]
            numbers = " | ".join(f"{n / (1000*frames):.2f}" for n in fields)
            print(f"| {marker.removeprefix('a22-')} | {frames} | {numbers} | {counts['submitted']} / {counts['presented']} / {counts['dropped']} |")
            if marker in ("a22-lobby-settled", "a22-lobby-zoom"):
                dump = row["sourceTileDump"]
                tile = dump.get("cc/tile_memory", {}).get("size")
                limit = dump.get("cc/tile_manager_0", {}).get("hard_memory_limit")
                mib = lambda n: f"{n/2**20:.1f}" if n is not None else "—"
                tiles.append(f"| {mode} | {arm} | {marker[10:]} | {mib(tile)} | {mib(limit)} | {dump.get('allocatedTiles', '—')} / {dump.get('tiles', '—')} | {row['rasterTaskCount']} / {row['repeatRasterTasksSameTile']} | {counts['missingContentSequences']} |")
        for shot in ("wide", "close"):
            data = json.loads((folder / f"layers-{shot}.json").read_text())["rows"]
            content = [r for r in data if r.get("draws")]
            reasons = Counter(x for r in data for x in r.get("compositingReasonIds", []))
            top = ", ".join(f"{reason} ({n})" for reason, n in reasons.most_common(4))
            mib = sum(r["w"]*r["h"]*4 for r in content)/2**20
            answered = sum("compositingReasons" in r for r in data)
            layers.append(f"| {mode} | {arm} | {shot} | {len(data)} / {len(content)} | {mib:.1f} | {answered} | {top} |")
print("\n### Lobby composited layers\n")
print("RGBA footprint multiplies drawing-layer width by height and four bytes. The memory dump in the following table measures Chromium’s tile allocations. A layer can have several reasons. The page can retire a layer before CDP returns its reasons.\n")
print("| Recording load | OBS | Framing | Layers / drawing | RGBA footprint (MiB) | Reason responses | Most frequent reasons |\n|---|---:|---|---:|---:|---:|---|")
print("\n".join(layers))
print("\n### Lobby tiles\n")
print("The memory dump followed each marked interval. A repeated raster task used a tile ID already rasterized in that window. Missing content counts unique frame sequences reporting missing content or checkerboarding.\n")
print("| Recording load | OBS | Moment | Tile pool (MiB) | Hard limit (MiB) | Tiles with GPU allocation / listed | Raster tasks / repeats | Missing-content frames |\n|---|---:|---|---:|---:|---:|---:|---:|")
print("\n".join(tiles))
