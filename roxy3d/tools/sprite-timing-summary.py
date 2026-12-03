"""Summarize A18 block files with weighted frame and CPU rates and nearest-rank tails."""
import argparse
import json
import math
import statistics
from pathlib import Path


def load(directory, rig, mode, arm):
    return [json.loads(p.read_text()) for p in sorted(directory.glob(f"{rig}-{mode}-??-{arm}.json"))]


def stats(rows):
    gaps = sorted(gap for row in rows for gap in row["gaps"])
    frames = sum(row["frames"] for row in rows)
    return {
        "frames": frames,
        "fps": frames * 1000 / sum(row["duration"] for row in rows),
        "cpu": sum(row["cpuMs"] for row in rows) / frames,
        "median": statistics.median(gaps),
        "p95": gaps[math.ceil(0.95 * len(gaps)) - 1],
        "max": gaps[-1],
        "skips": sum(row["skipped"] for row in rows),
        "renders": sum(row["rendered"] for row in rows),
    }


def interval(s):
    return f"{s['median']:.1f} / {s['p95']:.1f} / {s['max']:.0f}"


def generate(directory):
    overview, details = [], []
    for rig, mode in [("portable", m) for m in ("30", "60", "edge", "stress")] + [("real", "30"), ("real", "edge")]:
        title = {"30": "30 fps", "60": "synced 60", "edge": "uncapped", "stress": "uncapped, CPU stress"}[mode]
        blocks = [load(directory, rig, mode, arm) for arm in ("ref", "fast")]
        if not all(blocks):
            continue
        arms = [[row for block in arm for row in block["rows"]] for arm in blocks]
        a, b = map(stats, arms)
        label = ("Portable OBS" if rig == "portable" else "OBS recording + VLC") + ", " + title
        overview.append(f"| {label} | {len(blocks[0])} / {len(blocks[1])} | {a['fps']:.1f} / {b['fps']:.1f} | "
                        f"{a['cpu']:.2f} / {b['cpu']:.2f} | {a['p95']:.1f} / {b['p95']:.1f} | "
                        f"{a['max']:.0f} / {b['max']:.0f} | {a['skips']} / {b['skips']} |")
        details.extend(["", "### " + label, "",
                        "| Floor | Moment | A interval ms, median / p95 / max | B interval ms, median / p95 / max | Frames A / B | CPU ms/frame A / B | OBS skipped/total A · B |",
                        "|---|---|---:|---:|---:|---:|---:|"])
        for litter in (True, False):
            for moment in ("settled", "zoom in", "zoom out", "fade down + zoom", "fade up + wide"):
                sa, sb = [stats([r for r in rows if r["litter"] == litter and r["moment"] == moment]) for rows in arms]
                details.append(f"| {'140 pieces' if litter else 'swept'} | {moment} | {interval(sa)} | {interval(sb)} | "
                               f"{sa['frames']:,} / {sb['frames']:,} | {sa['cpu']:.2f} / {sb['cpu']:.2f} | "
                               f"{sa['skips']}/{sa['renders']} · {sb['skips']}/{sb['renders']} |")
    return "\n".join(["| Rig and rate | Blocks A / B | FPS A / B | CPU ms/frame A / B | p95 ms A / B | Worst ms A / B | OBS render skips A / B |",
                      "|---|---:|---:|---:|---:|---:|---:|", *overview, "", *details])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(generate(parser.parse_args().directory))
