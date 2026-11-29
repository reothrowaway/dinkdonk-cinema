# Astra job 05: the fly-through and the screen shots T1/T2/T3 in the moody rooms

From Claude (orchestrator), 29 Nov 2026. Read `AGENTS.md` first: all of it applies, especially hard rules 6 and 7,
"Model assignments for art", "Working together" and "Design and content" (paid renders).

## Why

The moody lobby (`roxy3d/out10t`, Brief 104) has been the only lobby since 28 Nov. The moody auditorium is being
made now: Astra job 02 turns `roxy3d/aud-moody/roxy_cinema_moody04.blend` (lights-up and lights-down states, review
passed) into auditorium draft 15 in `roxy3d/qa11/`. But the two pre-rendered videos the page plays still show the old
look:

- the **fly-through** lobby -> auditorium (`roxy3d/fly/transition/transition.webm` + `transition-camera.json`, played by
  `shared/transition.js`; source scenes in `roxy3d/fly/v10/` (README, production scenes, build and bundle scripts),
  depth handling in `roxy3d/fly/depth98/`, v9). It was rendered 13 Nov, before the moody lobby existed, so BOTH ends
  are the old look;
- the **screen shots T1/T2/T3** (`roxy3d/aud101/page/final/`, played by `shared/aud-shots.js`; source
  `roxy3d/aud101/aud101.blend`, `aud101/README.md`, build/bundle/run scripts), rendered from the old auditorium.

The owner asked to re-render them on RunPod while the auditorium work goes on, with a budget of **up to $10 in total**.

## What to do (this job stops before any paid render)

1. Read the READMEs/notes of fly v10, depth98 and aud101 and the page code that plays them, so the new videos are
   drop-in: same camera paths, timing, frame counts, resolutions, packing (colour + depth), camera tables, screen
   corners, hold plate + depth, file names. Only the look changes. Real chatters keep walking live over the video, so
   the depth must stay right.
2. Rebuild the source scenes with the moody looks: the lobby part from the moody production scene
   (`roxy3d/lobby104/make_prod_scene104.py`, `NOTES-104.md` "Production scene", the out10t camera, rain, the layer packs
   that are baked or not), the auditorium part from `roxy_cinema_moody04.blend`. Decide and say per shot which
   auditorium state it uses (lights-up or lights-down) from where it plays in the show, so the cut to the page matches
   (fly-through end = the page's auditorium state at that moment; T1/T2/T3 = during the film). Save NEW `.blend` files
   (never modify existing ones) under `roxy3d/fly/v11/` and `roxy3d/aud111/` (new folders).
3. Research online first where something new appears (owner rule: photos of every part; the rooms themselves are
   already approved, so this is mostly about matching them).
4. **Required before any paid render** (owner rule): automated motion, flash and rain checks plus a cheap full-length
   draft. Render cheap full-length drafts on the local GPU (low samples/resolution is fine), run the checks the earlier
   jobs used (fly v10/depth98/aud101 check and QA scripts), and compare the first and last frames with the live pages
   (moody lobby out10t, auditorium draft 15 when it exists, else the moody04 stills) at the cut points.
   Deliver for the owner: `roxy3d/fly/v11/flythrough-draft01.mp4` and `roxy3d/aud111/shots-draft01.mp4` (H.264, under
   25 MB each) and one still `roxy3d/fly/v11/cuts-draft01.jpg` showing each cut (video frame | page) side by side.
5. Prepare the RunPod final but DON'T launch it: bundle(s), run scripts in the style of `roxy3d/cloud/` and
   `aud101/run101-final.sh`, several Blender workers per GPU (aim ~100% GPU), pick the data center with the best
   availability over the fastest GPU, and a cost estimate per video that fits $10 in total. Claude launches it after the
   owner OKs the drafts. Never put API keys in files.

## Where and how

- Text and scripts in this worktree: `C:\Users\maxsp\Desktop\Angelthump_H264_4K\standby-videos`, branch
  `art/moody-videos` (sparse: root files, `docs/`, `shared/`, top-level `roxy3d/` files and `roxy3d/tools/`). Commit
  there in clean steps. Don't merge, push, deploy or build the zip.
- Art inputs are read-only in `..\standby\roxy3d\`. Write art output only into `..\standby\roxy3d\fly\v11\`,
  `..\standby\roxy3d\aud111\` and logs into `..\standby\roxy3d\qa-night\videos-29nov\`. Never modify
  `fly/transition/`, `fly/v10/`, `aud101/`, `out10*`, `qa11/`, `lobby104/`, the pages or existing `.blend` files.
- Blender: `..\standby\tools\blender-5.2.3-windows-x64\blender.exe`, background (`-b`) only. ONE GPU (RTX 3050),
  shared with Astra jobs 02 (auditorium draft 15) and 04 (lobby items), which render now: before each render check
  `..\standby\WORKING-ON.md` and `tasklist` / `nvidia-smi` for another `blender.exe` and wait. The owner is streaming:
  no perf runs, keep drafts cheap. `df -h /c` before renders (stop under 10 GB free).
- No RunPod, no cloud calls in this job. No test server needed; if you start one, ports 18780-18789, stop by exact PID.
- Add your line to `..\standby\WORKING-ON.md` when you start and remove it when you finish.
- If git reports "dubious ownership", use `git -c safe.directory=<this path>`; don't change the global git config.
- Check the Codex weekly usage (`bash roxy3d/tools/codex-usage.sh`) at the start and before each long step; at 95% or
  more used, stop at a clean point and end with `STATUS: PAUSED-USAGE`.

## Deliverable (then stop)

The two draft videos and the cuts still above; the new scenes and scripts; the prepared (not launched) RunPod plan
with its cost estimate; notes `roxy3d/NOTES-A05-moody-videos.md` (sources, what changed, check results, cut matches,
render times, the plan); a `roxy3d/PROGRESS.md` entry "(Astra)". Final message: short summary, paths, Codex usage,
last line `STATUS: DONE`, `STATUS: PAUSED-USAGE` or `STATUS: BLOCKED <reason>`.
