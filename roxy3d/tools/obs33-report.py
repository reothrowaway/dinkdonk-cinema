"""Format the validated job 22 samples for the notes and archive numeric evidence."""
import argparse
import gzip
import json
from pathlib import Path
from statistics import median

parser = argparse.ArgumentParser()
parser.add_argument("directory", type=Path)
parser.add_argument("archive", type=Path)
args = parser.parse_args()
directory = args.directory
read = lambda file: json.loads(file.read_text(encoding="utf-8-sig"))
archive = {"legs": {}, "traces": {}, "pictures": {}}
process_rows = []
time_rows = []
fly_rows = []
order = ("32", "33", "33", "32")
legs = {"30": "Quiet, 30 fps", "60": "Quiet, synced 60 fps", "unlimited": "Quiet, uncapped",
        "stress": "Uncapped with CPU stress", "real30": "Recording and 4K playback, 30 fps",
        "realunlimited": "Recording and 4K playback, uncapped"}
for mode, title in legs.items():
    summary = read(directory / f"summary-{mode}.json")
    first, last = (5, 20) if mode == "30" else (1, 4 if mode.startswith("real") else 16)
    counters = read(directory / f"processes-{mode}.json")
    visits = {}
    for i in range(first, last + 1):
        label = f"{mode}-{i:02}-{order[(i-1)%4]}"
        data = read(directory / f"{label}.json")
        # Preserve numeric timing evidence without paths, chat names or recording material.
        rows = [{k: v for k, v in row.items() if k != "pose"} for row in data["rows"]]
        for row, original in zip(rows, data["rows"]):
            row["walkers"] = original["pose"]["walkers"]
        visits[label] = {"messages": data["messages"], "errors": len(data["errors"]), "rows": rows}
        visits[label]["incompleteMoveAttempts"]=len(data.get("incompleteMoves",[]))
        if mode=="stress":
            visits[label]["stress"]=read(directory / f"{label}.load.json")
        if mode.startswith("real"):
            visits[label]["film"] = read(directory / f"{label}.film.json")
    archive["legs"][mode] = {"summary": summary, "processCounters": counters, "visits": visits}
    print(f"\n### {title}\n")
    print("| Room and moment | Frames 32 / 33 | FPS 32 / 33 | OBS 32 median / p95 / max (ms) | OBS 33 median / p95 / max (ms) | Render skips 32 / 33 | Output skips 32 / 33 |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for moment, a in summary["32"].items():
        b = summary["33"][moment]
        gaps = lambda r: " / ".join(f"{r[n]:.1f}" for n in ("median", "p95", "worst"))
        print(f"| {moment} | {a['frames']:,} / {b['frames']:,} | {a['fps']:.1f} / {b['fps']:.1f} | {gaps(a)} | {gaps(b)} | {a['render']} / {b['render']} | {a['encode']} / {b['encode']} |")
    for arm in ("32", "33"):
        rows = [r for label, visit in visits.items() if label.endswith(arm) for r in visit["rows"]]
        values = [r["obsAverageFrameRenderMs"] for r in rows if r.get("obsAverageFrameRenderMs") is not None]
        all_windows = summary[arm]["All measured windows"]
        fly = [r for r in rows if r["moment"]=="fly-through"]
        complete = sum(r.get("fly",{}).get("complete",True) for r in fly)
        seconds = [r["ms"]/1000 for r in fly]
        fly_rows.append(f"| {title} | {arm} | {complete} / {len(fly)} | {min(seconds):.1f} / {median(seconds):.1f} / {max(seconds):.1f} |")
        if values:
            time_rows.append(f"| {title} | {arm} | {median(values):.2f} | {max(values):.2f} | {all_windows['render']} / {all_windows['total']:,} |")
        for role, p in all_windows["processes"].items():
            fields = ["cpu", "3d", "copy", "videodecode", "videoencode", "MiB", "residentMiB"]
            values = [f"{p[f]:.1f}" if f in p else "—" for f in fields]
            process_rows.append("| " + " | ".join([title, arm, role, *values]) + " |")
print("\n### OBS render time\n")
print("Median and maximum of the OBS panel’s rolling average, read at each moment’s end. The skip fraction uses exact counter deltas.\n")
print("| Leg | OBS | Median (ms) | Maximum (ms) | Render skips / frames |\n|---|---:|---:|---:|---:|")
print("\n".join(time_rows))
print("\n### Fly-through wall time\n")
print("Time from the live control command to the native OBS cut, including preparation and playback. The early harness returned only when the native cut completed. Later visits also sampled the video clock.\n")
print("| Leg | OBS | Native cuts / visits | Minimum / median / maximum (s) |\n|---|---:|---:|---:|")
print("\n".join(fly_rows))
print("\n### Process resources\n")
print("Time-weighted means across measured windows. CPU is percent of one logical core. Windows GPU engine percentages remain separate. Dedicated committed memory and resident local memory are MiB. Renderer values sum the browser renderer PIDs. The evidence archive retains each PID, moment and visit. A dash means the counter was unavailable.\n")
print("| Leg | OBS | Process | CPU % | 3D % | Copy % | Decode % | Encode % | Dedicated MiB | Resident MiB |\n|---|---:|---|---:|---:|---:|---:|---:|---:|---:|")
print("\n".join(process_rows))
for arm in ("32", "33"):
    picture = read(directory / f"pictures-{arm}/observations.json")
    motion = directory / f"pictures-{arm}/motion.json"
    if motion.exists():
        picture["meta"].update(read(motion))
    archive["pictures"][arm] = {"errors": len(picture["errors"]), "observations": picture["meta"]}
    for mode in ("real30", "realunlimited"):
        selected = (directory / f"trace-{arm}-{mode}.selected.txt").read_text().strip()
        folder = directory / selected
        summary = read(folder / "summary.json")
        archive["traces"][selected] = {
            "windows": {k: {f: v for f, v in row.items() if f not in ("memoryAllocators", "frameEventSamples")} for k, row in summary.items()},
            "layers": {p.stem: read(p) for p in folder.glob("layers-*.json")}
        }
with args.archive.open("wb") as file, gzip.GzipFile(fileobj=file, mode="wb", mtime=0) as compressed:
    budget={}
    for path in sorted(directory.glob("budget-??-*-??.json")):
        data=read(path)
        budget[path.stem]={"limit":read(directory/(path.stem+".limit.json")),"rows":[{k:v for k,v in row.items() if k!="pose"} for row in data["rows"]]}
    archive["budget"]=budget
    compressed.write(json.dumps(archive, separators=(",", ":"), ensure_ascii=True).encode("ascii"))
