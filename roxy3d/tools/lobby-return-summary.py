"""Summarize measured real-load returns. Pass the capture folder and the accepted leg labels."""
import argparse
import collections
import json
import math
import pathlib
import statistics


def distribution(values):
    ordered = sorted(values)
    if not ordered:
        return "—"
    p95 = ordered[math.ceil(0.95 * len(ordered)) - 1]
    return " / ".join(f"{n:.0f}" for n in (statistics.median(ordered), p95, ordered[-1]))


def outside_cut(visit, edge):
    time_key, cpu_key, frame_key = ("et", "es", "edgeTimes") if edge else ("t", "os", "times")
    milliseconds = frames = cpu = 0
    for left, right in zip(visit["marks"], visit["marks"][1:]):
        lo, hi = left[time_key], right[time_key]
        milliseconds += hi - lo
        frames += sum(lo <= t < hi for t in visit[frame_key])
        before = {p["id"]: p["t"] for p in left[cpu_key] if p["type"] != "browser"}
        cpu += 1000 * sum(p["t"] - before[p["id"]] for p in right[cpu_key] if p["id"] in before)
    return milliseconds, frames, cpu


def longest_gap(ticks):
    return max(b - a for a, b in zip(ticks, ticks[1:]))


def summarize(visits, edge):
    cut, lead, lead_hold, lobby_hold, lobby_near = [], [], [], [], []
    elapsed = frames = cpu = 0
    for v, hold in visits:
        start = v["edgeAt"] if edge else v["at"]
        ticks = [start] + v["edgeTimes" if edge else "times"]
        cut.append(max(b - a for a, b in zip(ticks, ticks[1:]) if a < start + 2000))
        lead.append(longest_gap(v["lead"]["ticks"]))
        ms, n, used = outside_cut(v, edge)
        elapsed += ms
        frames += n
        cpu += used
        if hold:
            lead_hold.append(hold["lead"]["exact"])
            lobby_hold.append(hold["lobby"]["exact"])
            lobby_near.append(hold["lobby"]["near"])
    rates = f"{1000 * frames / elapsed:.1f} / {cpu / frames:.2f}"
    return [len(visits), distribution(cut), rates, distribution(lead),
            distribution(lead_hold), distribution(lobby_hold), distribution(lobby_near)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=pathlib.Path)
    parser.add_argument("labels", nargs="+", help="Recording labels to include")
    args = parser.parse_args()
    groups = collections.defaultdict(list)
    for label in args.labels:
        load = "stress" if "stress" in label else "normal"
        art = "retained" if "slices" in label else "original"
        data = json.loads((args.directory / (label + ".json")).read_bytes())
        hold_path = args.directory / (label + ".holds.json")
        holds = {row["cycle"]: row for row in json.loads(hold_path.read_bytes())} if hold_path.exists() else {}
        for visit in data["visits"]:
            if visit["room"] == "lobby":
                key = data["mode"], load, art, visit["route"]
                groups[key].append((visit, holds.get(visit["cycle"])))
    print("| Hz | Load | Art | Cut | n | Lobby gap | fps / CPU | Outgoing gap | Outgoing exact | Lobby exact | Lobby near |")
    print("|---|---|---|---|---:|---|---|---|---|---|---|")
    for key, visits in sorted(groups.items()):
        print("| " + " | ".join(map(str, [*key, *summarize(visits, key[0] == "edge")])) + " |")


if __name__ == "__main__":
    main()
