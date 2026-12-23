# Performance, next round: the lobby first (owner, 23 Dec 2026)

Owner: "queue up another perf optimization run, you know the drill, no changes in quality if possible". Branch `perf/lobby-round3`, worktree `standby-perf-lobby`, cut from main 8c759b14.
Read first: `AGENTS.md`, `docs/workflows/performance.md`, `roxy3d/NOTES-123-perf-after-life.md` (last round: what was built, what failed, how it was measured).

**Where it stands** (2560x1440, uncapped, GPU ms per frame): lobby wide 9.1-9.4 in Snow, 10.0-10.4 in Blizzard; auditorium wide 1.9 with the camera at rest, about 5 while it moves. Last round's split of
the lobby (9.7 ms): solid parts of the room 5.3, glow 1.3, see-through parts 1.2. Comic book and Banknote add about 2 ms each. Eight street vehicles at once: 0.2-0.3 ms (measured separately, with finished frames).

**Goal:** the lobby. The same picture for less.
1. Profile the solid room part (5.3 ms) further: which meshes, vertex or pixel bound, overdraw, material cost, shadow or light work. The numbers decide what to try.
2. Then what repeats elsewhere: glow (both rooms), see-through parts, Blizzard, the expensive filters, the auditorium while the camera moves, the flight.
3. Page CPU only if a profile shows one clear spot (lobby 8.4 ms of 33 at 30 fps in the last round).

**Don't repeat** (NOTES-123): a kept picture of the lobby laid under the moving parts through `blitFramebuffer`, glow in tiles around lamps, filter outlines in tiles, ending the camera's soft stop earlier.
Older dead ends are in the notes that `performance.md` names.

**Quality:** no visible change. No lower resolution, fewer samples, fewer flakes, people or effects. Prove it: pixel comparison of the same frozen frame, old against new, in Snow, Snowstorm and Blizzard, wide and
at 4x, lights up and down, one filter on. Anything that can't be pixel-equal is not built without asking the owner, with a picture.

**Rules:** uncapped (`?fps=0`) for GPU time, short separate tests, versions by turns, real chat only (`?everyone=1&relay=127.0.0.1:<port>`), the timed tab in front. GPU only while you hold `standby/cache/gpu.lock` as
a folder (mkdir, touch it, remove it, at least 15 seconds free between runs); a lock older than 3 minutes is stale. Ports 18771-18774. Never touch or start 18770, 18765, 18790 or the owner's OBS. Own line in
`standby/WORKING-ON.md`. Stop only your own processes, by PID. Never stage the root `PROGRESS.md` of `standby` (someone else's edit).

**Done when:** a cost list for the lobby, the gains that repeat on the branch with before and after numbers and the pixel proof, what failed written down, an independent code review, and a short summary to the owner in
plain words with one question: ship it? Nothing goes live, is merged or pushed before the owner's own yes.
