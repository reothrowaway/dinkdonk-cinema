"""Summarize private CPU research JSON without exposing chat or machine identifiers."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "qa-night/a16"


def load(label):
    return json.loads((OUT / (label + ".json")).read_text(encoding="utf-8-sig"))


def table(head, rows):
    print("| " + " | ".join(head.split("|")) + " |")
    print("|" + "---|" * len(head.split("|")))
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def phases(w):
    return {"cut": "cut", "settled": "settled", "fadeDownZoom": "fade down + zoom",
            "fadeUpWide": "fade up + wide"}.get(w["phase"], "zoom cycles")


def sample_parts(profile):
    nodes = {n["id"]: n for n in profile["nodes"]}
    parents = {child: n["id"] for n in nodes.values() for child in n.get("children", [])}
    totals = Counter()
    for i, leaf in enumerate(profile["samples"]):
        k, node = "other", leaf
        while node:
            f = nodes[node]["callFrame"]
            name, url = f["functionName"], f["url"]
            if name in ("(idle)", "(program)", "(garbage collector)"):
                k = {"(idle)": "idle", "(program)": "native", "(garbage collector)": "gc"}[name]
            elif re.search("checkEmote|setEmote|emoteFrames|sampleEmote|ingestMessage|handleFrame|roomEvent|onMessage|onmessage", name, re.I):
                k = "chat"
            elif re.search("bubble|showNames|nameRank|tether", name, re.I):
                k = "labels"
            elif "page-look.js" in url or name == "sceneLook":
                k = "look"
            elif "cinema-mods/" in url or "preshow" in url or "events.js" in url:
                k = "events"
            elif re.search("stepCamera|autoPhase|followNext|stepDirector", name):
                k = "camera"
            elif name == "draw" and url.endswith("gl-room.js"):
                k = "submit"
            elif name == "glDraw" or url.endswith(("gl-room.js", "gl-emotes.js")):
                k = "gl"
            elif name in ("drawFigure", "stepPlan", "step", "blockedAhead", "stepPace", "place", "alignEmoteFeet"):
                k = "walk"
            else:
                node = parents.get(node)
                continue
            break
        # A sample describes execution until the next sample. The final sample is
        # weighted by the remaining profile time, excluding the profiler's start gap.
        duration = profile["timeDeltas"][i+1] if i+1 < len(profile["samples"]) else max(0, profile["endTime"] - profile["startTime"] - sum(profile["timeDeltas"]))
        totals[k] += duration / (profile["endTime"] - profile["startTime"]) * 1000
    return totals


def renderer_times(w, pid):
    """Exclusive thread CPU in measured style/layout and paint/prepaint slices."""
    groups = {"UpdateLayoutTree": "style", "Layout": "style", "PrePaint": "paint", "Paint": "paint", "Layerize": "paint"}
    ev = sorted((e for e in w["events"] if e["pid"] == pid and e["name"] in groups),
                key=lambda e: (e["tid"], e["ts"], -e["dur"]))
    times, stacks = Counter(), {}
    for e in ev:
        stack = stacks.setdefault(e["tid"], [])
        while stack and stack[-1]["ts"] + stack[-1]["dur"] <= e["ts"]:
            stack.pop()
        t = e.get("tdur")
        if t is None:
            continue
        if stack:
            times[groups[stack[-1]["name"]]] -= t
        times[groups[e["name"]]] += t
        stack.append(e)
    return {k: v / 1000 / w["wall"] for k, v in times.items()}


def windows_by_phase(j):
    groups = {}
    for w in j["windows"]:
        groups.setdefault((w["r"], phases(w)), []).append(w)
    return groups


def cpu_windows(w, names):
    proc_names = {e["pid"]: e["args"]["name"] for e in w["events"] if e["name"] == "process_name"}
    threads = {str(e["pid"]) + "/" + str(e["tid"]): e["args"]["name"] for e in w["events"] if e["name"] == "thread_name"}
    rooms = {e["args"]["data"]["message"].removeprefix("A16-"): e["pid"] for e in w["events"] if e["name"] == "TimeStamp" and e["args"]["data"].get("message", "").startswith("A16-")}
    pid = rooms[w["r"]]
    result = Counter()
    for before in w["startCpu"]:
        p = before["id"]
        after = next((a for a in w["endCpu"] if a["id"] == p), None)
        if not after or before["cpu"] is None or after["cpu"] is None:
            continue
        cpu = (after["cpu"] - before["cpu"]) / w["wall"]
        group = "obs" if before["name"] == "obs64" else "gpu" if proc_names.get(p) == "GPU Process" else "shown" if p == pid else "hidden" if p in rooms.values() else "services"
        result[group] += cpu
        if group != "obs":
            result["cef"] += cpu
        for tid, end in after["threads"].items():
            start = before["threads"].get(tid)
            if start is None or end is None:
                continue
            key = str(p)+"/"+tid
            name = threads.get(key) or names.get(key, "")
            dt = (end - start)/w["wall"]
            if p == pid and name in ("CrRendererMain", "Compositor"):
                result[name] += dt
            if group == "gpu" and name in ("CrGpuMain", "VizCompositorThread"):
                result[name] += dt
            if group == "obs" and name in ("libobs: graphics thread", "OBSGraphicsThread"):
                result["graphics"] += dt
    result.update(renderer_times(w, pid))
    result["raster"] = sum((e.get("tdur") or 0) for e in w["events"] if e["pid"] == pid and e["name"] == "RasterTask") / 1000 / w["wall"]
    return result


def profile(label):
    j = load(label)
    namefile = OUT / "thread-names.json"
    names = json.loads(namefile.read_text(encoding="utf-8-sig")) if namefile.exists() else {}
    cpu_rows, js_rows = [], []
    for (r, phase), group in windows_by_phase(j).items():
        cpu, js, hidden_js = Counter(), Counter(), Counter()
        for w in group:
            cpu.update(cpu_windows(w, names))
            js.update(sample_parts(w["profiles"][r]))
            hidden_js.update(sample_parts(w["profiles"]["lobby" if r == "auditorium" else "auditorium"]))
        def avg(keys, counter):
            return [round(counter[k]/len(group), 1) for k in keys.split()]
        cpu_rows.append([r, phase, *avg("obs graphics cef gpu CrGpuMain VizCompositorThread shown hidden CrRendererMain Compositor raster",cpu)])
        js_rows.append([r, phase, *avg("gl submit walk labels camera look events chat gc",js), *avg("style paint",cpu), round((hidden_js["gl"]+hidden_js["submit"])/len(group),1)])
    print("### "+label+"\n")
    table("Shown|Window|OBS|OBS graphics|All helpers|GPU process|GPU main|Viz compositor|Shown renderer|Hidden renderer|Shown main|Shown compositor|Raster tasks", cpu_rows)
    table("Shown|Window|GL list|GL submit|Walkers|Bubbles/names|Camera/director|Look|Events|Chat/emotes|GC|Style/layout|Paint/prepaint|Hidden GL", js_rows)
    for r in ("auditorium","lobby"):
        ws=[w for w in j["windows"] if w["r"]==r]
        print(r, "messages/minute",round(sum(w["msgCount"] for w in ws)*60/sum(w["wall"] for w in ws),1))
    print()


def benchmark():
    rows = []
    for mode in ("edge","60","30"):
        for loadname in ("normal","stress"):
            for variant in ("base","matrix","hidden"):
                label = f"ab-{mode}-{loadname}-{variant}"
                if not (OUT / (label+".json")).exists():
                    continue
                j=load(label)
                if not j.get("completed"):
                    continue
                for r in ("auditorium","lobby"):
                    cells=[]
                    for phase in ("settled","zoom cycles","fade down + zoom","fade up + wide","cut"):
                        ws=windows_by_phase(j).get((r,phase))
                        if not ws:
                            cells.append("—")
                            continue
                        frames=sum(w["frames"]["n"] for w in ws)
                        length=sum(w["frames"]["n"]/w["frames"]["fps"] for w in ws)
                        worst=max(max(w["frames"]["first"] or 0,w["frames"]["worst"] or 0) if phase=="cut" else w["frames"]["worst"] or 0 for w in ws)
                        cells.append(f"{frames/length:.0f} / {worst:.0f}")
                    rows.append([mode,loadname,variant,r,*cells])
    table("Rate|Load|Prototype|Room|Settled|Zoom cycles|Fade down + zoom|Fade up + wide|Cut",rows)


def costs():
    rows = []
    for mode in ("edge", "60", "30"):
        for loadname in ("normal", "stress"):
            for variant in ("base", "matrix", "hidden"):
                label = f"ab-{mode}-{loadname}-{variant}"
                if not (OUT / (label + ".json")).exists():
                    continue
                j = load(label)
                if not j.get("completed"):
                    continue
                pair = []
                for r in ("auditorium", "lobby"):
                    ws = [w for w in j["windows"] if w["r"] == r and w["phase"] != "cut"]
                    milliseconds = seconds = frames = peak = 0
                    for w in ws:
                        if mode == "edge":
                            old = {a["id"]: a["cpuTime"] for a in w["edgeBefore"]}
                            milliseconds += 1000 * sum(a["cpuTime"] - old[a["id"]] for a in w["edgeAfter"] if a["id"] in old)
                        else:
                            old = {a["id"]: a["cpu"] for a in w["startCpu"] if a["name"] != "obs64"}
                            milliseconds += sum(a["cpu"] - old[a["id"]] for a in w["endCpu"] if a["id"] in old)
                            peak = max(peak, sum(a["rss"] for a in w["endCpu"] if a["name"] != "obs64"))
                        seconds += w["wall"]
                        frames += w["frames"]["n"]
                    cell = f"{milliseconds/seconds:.0f} / {milliseconds/frames:.2f}"
                    if peak:
                        cell += f" / {peak/1048576:.0f}"
                    pair.append(cell)
                rows.append([mode, loadname, variant, *pair])
    table("Rate|Load|Prototype|Auditorium|Lobby", rows)


if __name__ == "__main__":
    for label in sys.argv[1:]:
        if label == "bench": benchmark()
        elif label == "costs": costs()
        else: profile(label)
