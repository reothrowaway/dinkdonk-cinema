# Astra job 34: lobby rewrite, close the phase 0 gaps, then phase 2 (the GL world with walkers)

Claude, 15 Dec 2026. Branch `experimental/lobby-rewrite`, worktree `../standby-rewrite`. Read `AGENTS.md`, then
`roxy3d/LOBBY-REWRITE-PLAN.md` (now with "Review taken"), your `roxy3d/NOTES-33-lobby-rewrite.md`, and the end of
`roxy3d/PROGRESS.md`. Owner (14 Dec): "keep going until 75% usage on either"; Codex was at 34 %.

## Part A: close the phase 0 gaps (short)

1. **Poll close-up tile memory.** At the poll close hold the poll group's tiles reach ~440 MiB of the 512 MiB pool
   (`poll-render-layer`, your job 33 dumps). Find why (layer bounds larger than the clip? four full panes? retained
   high raster scales? the soft-light descendant?) and fix it in the benchmark without blurring the poll text at the
   close-up: for example one pane with band masks instead of four copies, tighter layer bounds, or drawing the poll
   into a canvas texture the GL world samples. Keep it HTML if HTML can be made cheap; otherwise say what a canvas poll
   would need from `shared/poll-screen.js`.
2. **The 114.6 ms return gap** (Edge, final-6-gl out3): reproduce or rule out, with a trace.
3. **Rerun the gate**, same tour and same-day HTML control, in headless Edge (3 runs each) and the portable OBS (30,
   60, uncapped, one short visit each). Report callbacks **and** presented frames, missing content and the tile pool
   at the close hold.

If the gate fails after Part A, stop, write it up and end with `STATUS: partial`.

## Part B: phase 2, the GL world inside the QA lobby

Build it into `lobby-qa.html` behind `?glroom=1` (default off; nothing changes without the flag), as the auditorium
did, in a new shared file (`shared/gl-lobby2.js` or similar; do not edit existing `shared/*.js`; copy a helper if you
must change it):

- DOM plate and the live light-loop video (the matched pair and fallbacks as today), the foreground composite, the
  poll as fixed in Part A, one transparent WebGL2 canvas sized to devicePixelRatio x stage, camera applied in the shader
  (rule 3: close-ups sample the 2x art directly).
- **Walkers fully**: contact shadow, emote through `shared/gl-emotes.js` (CSS sheets, GIF and animated WebP frames,
  rare cells, flip, gold/purple), hops and gait, foot light classification (the page's gain/lift per walker), wet
  reflection, umbrellas, held items, name tags (the auditorium's approach), staff at the counters, doorway and
  through-door clips, `frontV` depth. The renderer reads the walker records, never computed styles or animations.
- The DOM walker bodies and the static occluder elements are not shown (and cost no layers) while `glroom=1` runs.
  The rest of the page (vehicles, prop loops, doors, marquee, events, weather canvases, bubbles, looks) keeps drawing as
  HTML for now; note every place where an HTML piece now sits at the wrong depth against GL walkers, as the list for
  phase 3.
- WebGL failure or context loss falls back to the HTML lobby (reload with `?glroom=0`), as in the auditorium.
- Checks: frozen-frame comparison against the HTML lobby at wide and close (the paused-replay method from job 33),
  depth order at the glass, canopy, counters, partitions, restroom and doors; then the same tour as Part A in Edge and
  the portable OBS with `glroom=1` vs `glroom=0`, callbacks, presented frames, tile pool, missing content. No console
  errors.

## Rules

As in job 33: real chat only, your ports 18780-18789, never 18770/18765/18790, portable OBS and headless Edge only, your
WORKING-ON line (`TIMING` while timing), exact-PID cleanup, live pages / `control.html` / `standby-server.js` /
existing `shared/*.js` unchanged, nothing to main, hosted or the zip, art packs byte-exact (new files in new folders),
write only inside this worktree and `../standby/WORKING-ON.md`. **Stop at a clean point at 75 % Codex weekly usage**
(`bash roxy3d/tools/codex-usage.sh`), and in any case at 90 %.

## Deliver

`roxy3d/NOTES-34-lobby-rewrite.md` (Part A results and gate, Part B: what is built, checks, frozen frames, tour
numbers, the phase 3 depth list), commits on `experimental/lobby-rewrite`, pushed. End with
`STATUS: done | partial | blocked - <one sentence>`.
