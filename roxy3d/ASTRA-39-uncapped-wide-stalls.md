# Astra job 39: fix the GL lobby's uncapped wide-shot stalls (15 Dec 2026)

Owner, 15 Dec 2026, after job 38: "Yes, start fix job". Same Codex session as jobs 33-38, same branch
(`experimental/lobby-rewrite`, worktree `standby-rewrite`). Read `AGENTS.md`, `roxy3d/NOTES-37-lobby-rewrite.md`,
`roxy3d/NOTES-38-real-obs.md` and this brief.

## The problem (job 38, installed OBS, owner load)

At 30 and 60 fps the GL candidate is clearly better than `lobby.html` (0 missing, worst gap 42 vs 137 ms, renderer CPU
3.7 vs 13.6 ms per frame). Uncapped it fails:

| Window (uncapped) | HTML presented/s | GL presented/s | GL worst gap | GL renderer CPU / frame | GL GPU process / frame |
|---|---:|---:|---:|---:|---:|
| Settled wide | 164.5 | 6.5 | 215-363 ms | 197-207 ms | 365-377 ms |
| Recovery after zoom out | 131.7 | 27.2 | 212 ms | 66 ms | 88 ms |
| Director | 150.2 | 60.5 | 444 ms | 25 ms | 40 ms |
| Return cut | 89.2 | 4.4 | 528-622 ms | 279 ms | 562 ms |
| Fresh GL source, first 6 s | 201.6 | 15.2 | 215 ms | 86 ms | 160 ms |

- Zoomed in, GL is fast (334-587/s). The collapse is tied to wide or near-wide framing and to the first seconds after
  load, a URL switch or the return cut.
- **CPU per frame rises by 50x while frames fall.** The renderer and GPU process are busy (above one core) and still
  present almost nothing. Something spins or stalls when wide: not a lack of work, too much of it, or a blocking sync.
- Decoded recordings show 100-150 ms visible freezes on GL wide shots; HTML had none.
- Flights: GL 45 render / 45 encoder skips over six fresh visits, HTML 9 / 9.
- This is the job 37 "first wide shot 0.52x" item, now confirmed and recurring, not only after load.

## Goal

Make the GL candidate at least as good as HTML in every uncapped window **and** keep its 30/60 wins.

Pass criteria (installed OBS under owner load, uncapped, ABBA, crowds matched as in job 38):
1. In every window (settled, in, close, out, recovery, director, flight, return, startup first 6 s) GL presented/s is
   at least 0.9x HTML, and GL's worst gap is not longer than HTML's worst gap in that window plus 10 ms.
2. Decoded recordings: no GL static run longer than HTML's longest in the same window type (use the job 38 luma
   method).
3. Flight skips (render and encoder, log counts) GL ≤ HTML across the scored visits.
4. 30 fps sanity: GL keeps 0 missing, renderer CPU ≤ 5 ms per frame, worst gap ≤ 45 ms.
5. Look unchanged: wide and close stills of the fixed build next to job 38's GL stills, plus one look/filter and one
   event check (Black Hole, fight cloud) so the job 37 depth fixes stay intact.

## How

1. **Reproduce cheap first.** Try to reproduce the wide-shot collapse with the short tour (job 38 driver, uncapped)
   in the portable QA OBS (`roxy3d/qa-night/obs-portable`) or headless Edge with VLC load. If it reproduces there, do
   the diagnosis there. Use the installed OBS only for the final confirmation (and for diagnosis only if nothing else
   reproduces it).
2. **Find the cause, don't paper over it.** Trace with gpu, cc, viz, renderer sampling and `disabled-by-default-*`
   categories you need. Things to rule in or out (research online and on GitHub too):
   - per-frame texture uploads (`texImage2D`/`texSubImage2D` sizes per frame; the 4K light loop video; the plate;
     atlases re-staged when the whole room is visible);
   - canvas or drawing buffer resized or reallocated when the camera scale changes (scale 1 vs 3.96);
   - blocking calls on the frame path (`getError`, `readPixels`, `finish`, `getParameter`, sync/fence waits, shader
     recompiles or program relinks on wide framing);
   - the GL frame loop and the DOM layers (plate image, video) fighting when uncapped: no back-pressure, too many
     queued frames, `desynchronized`/`preserveDrawingBuffer` settings, the transparent canvas over the video forcing
     full-screen compositing each frame;
   - culling: a wide shot puts every actor, prop, light and the poll screen on screen; look for an O(n²) path, a
     per-frame allocation storm (GC), or a cache that misses only when wide;
   - the discardable-memory purge from job 37 after a URL switch or the return cut, and the warm-up path the bridge
     uses before the return cut.
3. Fix in the GL files you own on this branch (`shared/gl-lobby*.js`, `shared/gl-lobby-emotes.js`,
   `shared/gl-lobby-scenery.js`, `lobby-qa.html`, `lobby-gl-candidate.html`, tools). **Don't edit** `lobby.html`,
   `auditorium*.html`, `control*.html`, `standby-server.js`, `obs-bridge.js`, `web/`, or existing shared files
   (`shared/core.js`, `cinema.js`, `transition*.js`, `live.js`, `concepts/cinema-mods/*.js`). If the fix needs one of
   them, stop and report what and why.
4. Keep full render resolution (2560x1440 source, 2x art, canvas = stage scale × DPR). No lower-resolution tricks.
5. Final confirmation under owner load, as in job 38: installed OBS recording (never streaming) with a copy of his
   collection and profile, VLC 4K x265 from Z: with GPU decoding through game capture, real chat, Edge. Uncapped ABBA
   4+4 (fresh launches as in job 38), 30 fps ABBA 2+2, one fresh start per arm and one HTML-to-GL URL switch. A is
   `lobby.html`, B is the fixed `lobby-gl-candidate.html`. Recordings to `Z:/dd-a39-rec`. Copy edits only while OBS is
   closed; restore and verify `user.ini`, `vlcrc`, collection and profile by SHA-256; delete copies, recordings and
   the Z: folder at the end.

## Rules

- Real chat only (`?everyone=1`), never demo. Ports 18780-18789; never touch 18770, 18765, 18790. Stop your own
  processes by exact PID, no tree kills.
- WORKING-ON line (`standby-rewrite/WORKING-ON.md` and `standby/WORKING-ON.md`) for the whole job; remove it at the end.
- No Blender on the GPU during timing; check `nvidia-smi` before each timed block.
- Keep C: above 10 GB (watchdog as in job 38). Delete only your own scratch files; list what you delete in the notes.
- No computer use beyond launching and closing OBS/VLC by command as in job 38. No private files from the parent folder.
- Nothing goes to main, live, hosted or the zip. Commit only your own files on `experimental/lobby-rewrite`, push.
- Codex weekly usage: stop at a clean point at **90%** (owner rule, 10 Dec 2026), commit what you have and report.

## Deliverable

- The fix, committed and pushed on `experimental/lobby-rewrite`.
- `roxy3d/NOTES-39-uncapped-stalls.md`: the cause (with trace evidence), the fix, before/after tables per window at
  uncapped and 30, the decoded-recording check, the stills, what you deleted, cleanup verification, and a verdict:
  ready for a live trial or not, and what remains.
- A `roxy3d/PROGRESS.md` entry (append only).

End with: `STATUS — DONE`, `STATUS — PARTIAL (reason)` or `STATUS — BLOCKED (reason)`.
