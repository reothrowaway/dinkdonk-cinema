# Astra job 13: make the WebGL lobby at least as fast as the HTML lobby (one round)

Brief by Claude (Opus 5.5), 2 Dec 2026. Branch `experimental/webgl-lobby` (your `b31688c6`), worktree
`../standby-webgl-lobby`. Read `AGENTS.md`, `roxy3d/WEBGL-ROOMS-PLAN.md` and your `roxy3d/NOTES-A12-lobby-one-canvas.md`.

## Why

Your job 12 got the lobby to 3 presenters, but uncapped headless at 2560x1440 the GL lobby runs **91 fps settled wide
and 60-79 fps during zooms (worst 162 ms)** against **296 / 268-355 fps** for the HTML lobby. For comparison, the
auditorium in GL runs 218-296 uncapped against 96-183 for its HTML version, and in the portable OBS at 60 fps it drops 1
frame against 6. The owner chose **one more round** for the lobby: if it can't at least match the HTML lobby, the lobby
stays HTML and only the auditorium uses WebGL. So this job decides that question with numbers.

## What to do

1. **Profile first, then fix what costs.** Settled wide and one zoom cycle, real crowd: a CPU profile of the page (script:
   list building, uploads, framebuffer checks, DOM reads) and a GPU-side trace (draws, fill, passes, uploads per frame).
   Write the top costs with their ms before changing anything.
2. Fix the biggest costs, measuring after each change. Ideas to test (not a checklist; use what the profile shows):
   - **Draw only when something changed.** A WebGL canvas keeps showing its last frame if you don't draw; most lobby
     layers are static between video/weather frames (24 fps) and walker moves.
   - **Static geometry built once** (vertex buffers for the 151 placements, wall tops, merged art) and only the changing
     sprites rebuilt per frame; no per-frame DOM or computed-style reads.
   - **Cache static layers**: composite runs of static pieces between actors into a few render targets, rebuilt when the
     camera or a piece changes, instead of redrawing ~200 pieces every frame.
   - Weather and video passes only on their own new frames; no framebuffer-status checks in the frame path.
   - Fewer full-screen passes / less overdraw at 2560x1440.
   Keep full render resolution (rule 3), the 2x art, and job 12's picture (re-run your frozen A/B: no worse than job 12).
3. Stop early if the profile shows the goal is out of reach (e.g. the GPU fill alone exceeds the HTML lobby's frame
   time); say why with numbers. That is a valid result.

## Finish line

Same crowd, same headless setup as job 12, uncapped, 2560x1440: GL settled wide and each zoom segment **at or above the
HTML lobby's fps, and its worst frame no worse than the HTML lobby's**, with job 12's pixel parity. Report the table
(DOM vs GL per segment), the profile before/after, and GPU memory. Claude then times both in the portable OBS at 60 and 30.

## Rules for this job

- Your files: `shared/gl-lobby.js`, `lobby-qa.html`, tools and notes under `roxy3d/` (notes:
  `roxy3d/NOTES-A13-lobby-speed.md`). Don't edit `shared/gl-room.js`, `shared/gl-emotes.js` (Claude's), `lobby.html`,
  `auditorium*.html`, `PROGRESS.md` or other shared files.
- Ports 18781 (server from your worktree) and 18784 (relay); headless Edge; real chat only (`?everyone=1`, never
  `?demo=1`); stop everything by exact PID. Never touch 18770, 18765, 18790, Claude's 18771-18779 or the owner's OBS.
  Add a line to `../standby/WORKING-ON.md` while you run GPU batches, remove it after; time only with no other GPU job.
- Commit on `experimental/webgl-lobby` after each measured step. Pause at a clean point at 95% Codex weekly usage.
- End your reply with one line: `STATUS: done | partial | blocked - <one sentence>`.
