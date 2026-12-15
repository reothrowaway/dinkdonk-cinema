# Astra job 37: lobby rewrite phase 5, hitches, full QA and promotion readiness (15 Dec 2026)

Same Codex session as jobs 33-36. Branch `experimental/lobby-rewrite`, worktree `../standby-rewrite`.
Read first: [the plan](LOBBY-REWRITE-PLAN.md) phase 5, [NOTES-36](NOTES-36-lobby-rewrite.md).

## Where job 36 left it (Claude checked the commits, the files changed and the wide/close/looks evidence)

The Christmas QA lobby with `?glroom=1` runs 4.9-6.5x the HTML lobby uncapped in the portable OBS, holds 30 and 60,
had zero missing content in 11,563 OBS presentations, 22-36 layers, and uses 660-800 MiB **less** dedicated GPU memory
than HTML. The wide and close comparisons match closely. Main moved only by PROGRESS entries since the branch base.

Open from job 36, in the owner's order of pain (his complaint is stutter and fps collapse around the poll zoom):

1. **Hitches during zoom-in.** GL callback gaps of 78.3 ms (OBS 30, zoom in), 98.9 ms (OBS 60, zoom in), 69 ms
   (uncapped wide recovery), 54-62 ms in Edge wide/hold. Averages hide them; the owner sees them.
2. Edge: 61 of 32,376 GL presentations incomplete, 55 in the last visit (qa-final-6-gl, 110 raw misses).
3. Memory: the soak's working set stepped up near the third atlas repack; no-growth unproven.
4. Main thread 2.0-6.4 ms per callback against the 2.5 ms target.

## Part A: hitches first

- Find every callback gap over 34 ms during zoom in, hold, zoom out and wide recovery in the portable OBS at 60 and
  uncapped, Christmas on, poll tour as in job 36. Trace with stacks (task attribution, GPU tasks, texture uploads,
  shader/program links, lettering cache rebuilds on scale growth, atlas repacks, image decodes, GC). Name the cause of
  each, then remove it: pre-warm caches at the largest zoom the director uses, upload ahead of the move, spread work
  over frames, compile programs at start, keep repacks off camera moves.
- **Target:** in the OBS 60 and uncapped legs, no GL callback gap over 34 ms during any move, three cycles each; at
  30, none over 50 ms. Report the worst gap per view before and after.
- Then the Edge incomplete presentations of the last visit (a repeat of 3 GL visits in a row is enough to see whether
  it is order, load or a leak), and keep cutting main-thread time where it is cheap. Don't block on 2.5 ms; report.
- **Memory:** a 60-minute Christmas soak (real chat, director and auto events on), retained GPU dedicated and renderer
  private memory sampled every minute across at least six atlas repacks. Target: a plateau (last 15 minutes no higher
  than minutes 15-30 plus 5%). If it grows, find what holds it and fix it.

## Part B: full QA in the QA room (find, fix in the QA copy, report)

Real chat `?everyone=1`, your own QA server and relay on 18780-18789, `control-qa.html`, Christmas on, then a shorter
pass with `?xmas=0`.

- **Panel:** every lobby control with `glroom=1`: scene switch, cinema filters dropdown (manual pick of each look,
  off, the 30 s filter director, independent room settings), appearance presets, camera director on/off, auto events
  switch, the released-performances dropdown and Run event, Reeducate, chat bubble modes, poll open/close and voting,
  xmas toggle, the movie poster uploads, the marquee text. Anything that works in HTML and not in GL is a bug.
- **Events:** every lobby event in the panel list and in `concepts/cinema-mods/events.html`, run once each in GL.
  Record each full event in your portable OBS collection at stream size (1920x1080, 30 fps), decode frames to check it,
  and list the clip paths for Claude (clips stay local, not committed). Note where it differs from HTML (overlay
  stacking, costumes, cast bodies, text).
- **Transitions:** the lobby to auditorium fly-through and the return, recorded in your portable collection, decoded;
  the canvas must hide under the flight and come back populated with no flash of an empty or stale room.
- **Fallbacks:** no WebGL2, a forced context loss, an atlas overflow, and a very busy room (as many real chatters as
  the relay gives): each lands in the HTML lobby or keeps going, with no console errors.
- **Hosted edition and zip readiness (no deploy, no release):** list every new file the GL lobby loads (shared files,
  `out10tdepth/`, `out10x9depth/`, bounds JSON) and add them to `package/art.js` / the web build on this branch. Build
  the zip into a scratch folder with `node package/build.js` (see the WebGL rooms note: `--base-package
  ../dist/pkg-trim/DinkDonk-Cinema` if needed) and smoke-test it on one of your ports with `glroom=1`: lobby loads in GL,
  a fresh room's auditorium reaches its seats. For the hosted edition, check the web build's file list only; do not run
  `deploy.sh`.

## Part C: promotion candidate (Claude and the owner decide; do not promote)

- Diff `lobby.html` against `lobby-qa.html` on this branch and list every difference that is **not** the GL path (old
  QA experiments must not ride along). Then write `lobby-gl-candidate.html`: today's `lobby.html` plus only the GL path,
  with GL **on by default** and `?glroom=0` giving today's HTML lobby. Same for any events-file change it needs.
- Run the job 36 gate once on the candidate (Edge pair, OBS 30, 60, uncapped, Christmas on) so Claude has numbers for
  the exact file that would go live.
- Write the promotion steps in the notes: files to copy, package and web changes, what to check after (the owner's
  shipping rule: local live, GitHub, hosted with SHA-256 compare, zip with smoke test).

## Rules (unchanged)

Only `lobby-qa.html`, the new `lobby-gl-candidate.html`, new shared files (`shared/gl-lobby2.js`,
`shared/gl-lobby-scenery.js`, other new files), `concepts/cinema-mods/` QA files where an event needs it (say why),
`control-qa.html` only if a control cannot be tested otherwise (say why), `package/` and `web/` build lists on this
branch, `roxy3d/` tools, notes, evidence and new art folders. No edits to `lobby.html`, `auditorium*.html`, existing
shared files, `control.html`, `standby-server.js`, `web/server.js` or existing art packs. `?glroom=1` stays opt-in in
`lobby-qa.html`. Full resolution (rule 3). Real chat only, never `?demo=1`. Ports 18780-18789, your own portable OBS
collection, never 18770/18765/18790 or the owner's OBS/VLC. Exact-PID stops. Your line in `../standby/WORKING-ON.md`.
`nvidia-smi` check for `blender.exe` before timing. Public repo: no secrets; traces and clips stay in cache/. Commit and
push per part; PROGRESS entry on the branch. **Stop at a clean point at 75% Codex weekly usage**, checking between
parts.

End with a STATUS line (done / partial / blocked), the before/after worst-gap table, the soak plateau numbers, the QA
findings list and the candidate's gate table.
