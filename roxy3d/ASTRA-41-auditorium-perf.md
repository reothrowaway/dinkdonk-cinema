# Astra job 41: auditorium performance pass (15 Dec 2026)

Owner, 15 Dec 2026: "do the auditorium pass". Branch `experimental/auditorium-perf`, worktree `standby-audperf` (from
main 18511c8a: GL lobby live, loading card, frame rate cap). New Codex session: read `AGENTS.md` (note the new rules:
pages cap at 30 by default, **uncapped legs use `?fps=0`**; never ask to start the owner's services), the newest entries
of `roxy3d/PROGRESS.md`, `roxy3d/NOTES-38-real-obs.md`, `roxy3d/NOTES-39-uncapped-stalls.md` (how the lobby's stalls
were found and fixed) and this brief.

## Why

The lobby got the WebGL rewrite (jobs 33-39) and is now cheap: uncapped headless 294-690 fps today. The auditorium is now
the heavier room: 84-130 fps uncapped in the same quick checks (rough, other GPU load at the time). Its WebGL room is
live since 2 Dec 2026 (`?glroom=0` fallback), prop/sprite caches since 3-4 Dec, and earlier perf passes found the light
fades GPU-bound. Under the owner's real load (job 38) the 6 GB card peaked at 5.5-5.8 GB with both rooms open.
Owner rules that apply: take every measured gain ("if you can find any gains use them"), profile first in short tours,
any method is open (a deeper rewrite included) if the gain is measured, keep the look, keep full resolution.

## Do

1. **Profile first, one short tour** (~2-3 min, real chat, `?everyone=1&fps=0`, 2560x1440 like OBS): settled wide,
   repeated zooms wide -> tight close-up -> wide, lights going down and coming up, zooms during the fades, the T1/T2/T3
   screen shots, the film on the keyed screen (use the test film / test bridge from earlier jobs on your ports), a
   timed event, a cinema-filter change, the loading card reveal. Trace CPU (main thread, raster, GPU process), GPU,
   compositor layers and memory (JS heap, GPU memory). Rank the costs per window. Note the crowd size.
2. **Find causes, not symptoms.** Look at what the lobby work taught: unbounded GPU queues, draw-call splits per
   texture change, per-frame uploads, compositor layer counts, DOM layers that could move into the WebGL room,
   blending of large transparent layers, filter cost, image decode bursts. Research online/GitHub where useful.
3. **Candidates**, each judged by the same tour, a few runs each (ABBA), uncapped first, plus 30 and 60: presented
   frames, worst gaps, CPU and GPU per frame, memory. Keep only measured gains that keep the look (compare wide, close
   and mid-fade stills, original vs candidate). Lower VRAM is a gain too; note memory costs.
4. **Confirm the winner** in the portable QA OBS (`../standby/roxy3d/qa-night/obs-portable`, his collection copy) at 30,
   60 and uncapped (OBS fps off and `?fps=0`), with zooms and fades, timing during moves/fades reported apart from the
   settled baseline. If the gain is large, also one short real-load check like job 38 (his installed OBS recording,
   never streaming, VLC 4K x265 from Z: with GPU decoding, copies of his collection/profile, everything restored and
   deleted after) - only if the portable result justifies it.
5. Work in `auditorium-qa.html` first; once checked, bring the same change to `auditorium.html` on this branch. New
   shared code goes in new files; edits to existing shared files (`shared/gl-room.js`, `cinema.js`, `core.js`,
   `transition*.js`, `aud-shots.js`, `page-look.js`, `fps-cap.js`, `room-loading.js`) are allowed on this branch only when
   the profile shows they are the cost, with `node --check` and the lobby re-checked after (it loads several of them).
   Don't touch `control*.html`, `standby-server.js`, `obs-bridge.js`, `web/`, `package/` unless reported first.

## Rules

- Real chat only. Ports 18780-18789. Never touch 18770/18765/18790 (the owner's; if they're off, that's his choice).
- Before any timing: `nvidia-smi` must show no Blender and no other heavy GPU job; timing taken under other GPU load
  doesn't count. WORKING-ON lines (`standby-audperf/WORKING-ON.md`, `standby/WORKING-ON.md`) for the whole job.
- Art folders git ignores (`roxy3d/qa11` parts): link them into the worktree as before; remove the links (as links,
  `rmdir`, never recursive deletes through them) at the end.
- Keep C: above 10 GB. Stop your processes by exact PID. No computer use beyond launching/closing OBS/VLC by command.
- Codex weekly usage: stop at a clean point at 90 %.
- Nothing to main, live, hosted or the zip; Claude reviews and ships.

## Deliverable

- Commits on `experimental/auditorium-perf`, pushed.
- `roxy3d/NOTES-41-auditorium-perf.md`: the ranked profile, causes with trace evidence, what was tried (kept and
  rejected, with numbers), before/after tables per window at uncapped, 60 and 30, memory, the before/after stills, the
  portable OBS confirmation, what remains. A `roxy3d/PROGRESS.md` entry (append only).

End with `STATUS — DONE`, `STATUS — PARTIAL (reason)` or `STATUS — BLOCKED (reason)`.
