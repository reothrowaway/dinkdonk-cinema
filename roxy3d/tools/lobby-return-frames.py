"""Measure repeated program frames on either side of the lobby cut in 60 Hz QA recordings."""
import argparse
import json
import pathlib
import subprocess

import numpy as np


FPS = 60
SIZE = 240 * 135


def decode(executable, video, start, duration):
    command = [
        executable, "-nostdin", "-v", "error", "-ss", f"{start:.3f}",
        "-i", str(video), "-t", f"{duration:.3f}", "-an", "-sn",
        "-vf", "scale=240:135", "-fps_mode", "passthrough",
        "-pix_fmt", "gray", "-f", "rawvideo", "-threads", "1", "pipe:1",
    ]
    raw = subprocess.check_output(command)
    return np.frombuffer(raw, np.uint8).reshape((-1, SIZE)).astype(np.int16)


def holds(frames):
    """Include the first frame in the wall time of each uninterrupted run."""
    changes = np.abs(np.diff(frames, axis=0)).mean(axis=1)
    result = {}
    for key, threshold in (("exact", 0), ("near", 0.20)):
        run = longest = 0
        for delta in changes:
            similar = delta == 0 if key == "exact" else delta < threshold
            run = run + 1 if similar else 0
            longest = max(longest, run)
        result[key] = round((longest + 1) * 1000 / FPS)
    return result


def measure(executable, video, visit):
    lead = visit["lead"]["recMs"] / 1000
    cut = visit["recMs"] / 1000
    before = decode(executable, video, lead, min(5, cut - lead))
    after = decode(executable, video, cut - 0.5, 3.5)
    if len(before) < 4.5 * FPS or len(after) < 3 * FPS:
        raise ValueError(f"Incomplete recording around visit {visit['cycle']}")
    # Match the A15 scene-change detector, using a reference 10 frames before the request.
    switch = next((i for i in range(23, 100) if np.abs(after[i] - after[20]).mean() >= 10), None)
    if switch is None or switch + 121 > len(after):
        raise ValueError(f"Could not verify two seconds after the switch in visit {visit['cycle']}")
    return {
        "cycle": visit["cycle"], "route": visit["route"],
        "switchMs": round((switch / FPS - 0.5) * 1000),
        "lead": holds(before), "lobby": holds(after[switch:switch + 121]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=pathlib.Path)
    parser.add_argument("ffmpeg", help="Path to the established QA FFmpeg executable")
    parser.add_argument("labels", nargs="*", help="Defaults to all journaled 30 fps source runs")
    args = parser.parse_args()
    paths = {}
    for line in (args.directory / "recordings.jsonl").read_text().splitlines():
        event = json.loads(line)
        if event.get("path"):
            paths.setdefault(event["label"], set()).add(pathlib.Path(event["path"]))
    labels = args.labels or [label for label in paths if "-30-" in label]
    for label in labels:
        if len(paths[label]) != 1:
            raise ValueError(f"Expected exactly one OBS output for {label}")
        data = json.loads((args.directory / (label + ".json")).read_bytes())
        video, = paths[label]
        rows = [measure(args.ffmpeg, video, visit) for visit in data["visits"] if visit["room"] == "lobby"]
        (args.directory / (label + ".holds.json")).write_text(json.dumps(rows, indent=2))
        print(label, len(rows), "returns decoded", flush=True)


if __name__ == "__main__":
    main()
