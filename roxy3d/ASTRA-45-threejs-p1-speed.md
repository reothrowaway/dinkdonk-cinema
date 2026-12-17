> **Deferred (owner, 16 Dec 2026):** no speed tests while building; this runs once, on the finished world, after P6.

# Astra job 45: three.js lobby speed gate under the owner's real load (P1 gate) (16 Dec 2026)

Same session as job 44 (resume). Branch `experimental/threejs-world`, worktree `standby-3d`. Read first:
`roxy3d/NOTES-44-threejs-p1.md`, Claude's review notes in PROGRESS, `roxy3d/ASTRA-38-real-obs-test.md` (how the
real-load test is set up, every safety step there applies here unchanged) and `roxy3d/NOTES-38-real-obs.md`,
`roxy3d/NOTES-39-uncapped-stalls.md` (the GL lobby's numbers and open failures).

## The gate (report P1 row; all must pass)

Arm A = live `lobby.html?everyone=1` (the GL lobby, Christmas). Arm B = `cinema-3d.html?everyone=1`. Same auditorium,
same chat, crowds matched within 15%, ABBA order, the owner's installed OBS **recording, never streaming**, his NVENC
settings, his VLC playing a 4K x265 film from Z: with GPU decoding under game capture, a browser open. Exactly the job
38 setup: collection and profile copies (no `service.json`), recordings on Z:, `user.ini`/`vlcrc` restored by hash,
copies and recordings deleted, his ports 18770/18765/18790 untouched.

1. **Uncapped** (`?fps=0` and the copy's browser-source fps limit off): presented frames/s and frame-time p50/p99 in
   every window (settled wide, poll zoom in/hold/out/recovery x3, director minute, fly-through, return cut): B no
   worse than A.
2. **Job 39's open failures**, B must not have them: the ~350 ms director gap, a flight with 12/12 skips, worst-gap
   outliers, slow ready time (A 11.4 s vs HTML 7.2 s in job 39: report both arms' time to first full picture).
3. **At 30 and 60**: zero OBS render-skipped / encoder-lagged frames attributable to the page; zero missing-content
   presentations.
4. **CPU**: renderer CPU per frame at 30 no higher than A's 4.43 ms (job 39) measured in the same session.
5. **VRAM**: board peak with recording + 4K decode no higher than A's peak in the same session (job 38 saw 5.51 GB).
6. **Picture**: decoded frames from one recording per arm at wide and close look the same.

## If B loses

Profile it (CEF trace, GPU timer queries via `EXT_disjoint_timer_query_webgl2`, three's `renderer.info`), fix the top
cost in `cinema-3d.html`/`shared/three-*.js` only, and rerun the losing windows. **At most three optimization rounds**;
if B still loses after the third, stop and report the numbers and the reasons (the owner decides). Never lower the
render resolution or the art (rule 3) to win.

## Deliver

`roxy3d/NOTES-45-threejs-p1-speed.md`: the tables per window and fps leg, startup, VRAM, skips, the film used, the
optimization rounds, and a clear verdict on each gate item. Numbers and a few frames only; recordings and traces
stay out of git. Don't commit (Claude commits). Stop at a clean point at 90% Codex weekly usage.

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
