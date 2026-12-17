# Perf round 82 (Opus agent, owner 17 Dec 2026: "perf can be done by opus since usage is lower"): three.js world: the final measurement round

Resume of the job 68-81 session. The owner: "let's start with the perf round". This is the one measurement round on
the finished 3D world (AGENTS: "Measure the finished version, not the drafts"), compared with today's live pages, and
it is the evidence for his promotion decision. Read the AGENTS.md perf rules again (profile first in short tours, judge
by uncapped headroom, `?fps=0` for uncapped legs, report 30 / 60 / uncapped, zoom wide -> close -> wide repeatedly,
auditorium lights down/up incl. zooms during the fades, report moves and fades separately from the settled baseline,
real chat only, full render resolution). Reuse the earlier tooling and methods: `roxy3d/ASTRA-32-perf-pass.md`,
`roxy3d/ASTRA-41-auditorium-perf.md` and their NOTES, `roxy3d/NOTES-38-real-obs.md`, `roxy3d/NOTES-39-uncapped-stalls.md`,
`roxy3d/tools/glfloor-*.mjs`, the portable QA OBS at `../standby/roxy3d/qa-night/obs-portable`.

**What is compared**
- **Live today (A):** `lobby.html` + `auditorium.html` from the main checkout `../standby` (two browser sources, the
  2D/WebGL rooms, the pre-rendered fly-through video).
- **3D world (B):** `cinema-3d.html` from this branch (one browser source: lobby, auditorium, live flight).
Serve both from your own ports (18785-18789), each with a test relay (`dist/DinkDonk-Cinema/chat-relay`); never the
owner's 18770/18765/18790. Same crowd conditions for A and B as far as real chat allows (note the crowd sizes), ABBA
order, a few runs each, nothing else on the GPU (check `nvidia-smi` and `WORKING-ON.md` first; no Blender, no other
browser batches; Claude will not run anything on the GPU while you measure).

**Phase 1: short tours (off-screen headful Edge, 2560x1440 like OBS)**
One scripted tour per room, about 2-3 minutes, both A and B, at 30, 60 and uncapped:
- lobby: settled wide, repeated zooms wide -> tight close-up -> wide, a follow, the poll zoom in and out, a timed event,
  the filter switched on once (it is off by default now), the loading reveal;
- auditorium: settled, zooms, lights down and up with zooms during the fades, T1/T2/T3 shots, the film on the screen
  (test film / test bridge from earlier jobs), a timed event;
- the fly-through lobby -> auditorium and back (A: the video transition; B: the live flight).
Measure under a trace: presented frames, mean / p95 / p99 / worst frame time and long gaps, CPU (main, raster, GPU
process), GPU time per frame, JS heap, GPU / texture memory (and total VRAM in `nvidia-smi`), load time to first draw.
Rank what costs most in B. If a cheap, safe fix shows up in B (no look change), list it with its measured gain, but do
not start a rewrite; this round is measurement.

**Phase 2: portable QA OBS confirmation**
In the portable QA OBS (a copy of the owner's collection, edited only while another collection is loaded; AGENTS rule
5): A as today's two sources/scenes, B as the one-scene 3D collection (`obs/DinkDonk Cinema 3D 1080p.json` or 1440p
from the package build, see `roxy3d/three/p69/PROMOTE.md`). 30, 60 and uncapped (OBS fps off), the same tour moments,
OBS render/encode lag and skipped frames, browser-source frame times, VRAM. Record nothing to keep beyond short QA clips.

**Phase 3 is NOT yours yet:** the run under the owner's real load (his own OBS recording with NVENC, his VLC playing a
4K x265 film from `Z:` with GPU decoding, game capture) needs his PC free; Claude will schedule it with him. Stop after
phase 2 and report, with the exact script/steps for phase 3 ready to run (ports, OBS collection copy, what to measure,
how his OBS state, profile and collection get restored, recordings deleted).

Deliverables: `roxy3d/three/p82/` with the raw numbers (JSON/CSV), a results table per room and leg (A vs B, 30 / 60 /
uncapped, settled vs moves vs fades vs flight, CPU / GPU / VRAM / load), the ranked B cost list, and a one-page summary
the owner can read: is B cheaper, the same or heavier, where, and by how much. Off-screen headful Edge only, stop every
process you start by PID and check none are left (browsers too), live files and the owner's OBS untouched, no commit, no
PROGRESS edit, stop at 90% Codex weekly usage. Notes `roxy3d/NOTES-82-threejs-final-perf-round.md`. End with the STATUS
line.
