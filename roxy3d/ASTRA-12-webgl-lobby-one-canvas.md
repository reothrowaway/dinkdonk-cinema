# Astra job 12 (phase 2b): the lobby in one WebGL canvas

Brief by Claude (Opus 5.5), 1 Dec 2026. Branch `experimental/webgl-lobby`, worktree `../standby-webgl-lobby` (now also
has `experimental/webgl-rooms` up to `6dbc5b0a` merged in: read the new "Decisions" section of
`roxy3d/WEBGL-ROOMS-PLAN.md`). Read `AGENTS.md`, your `roxy3d/NOTES-A10-lobby-inventory.md` and
`roxy3d/NOTES-A11-webgl-lobby.md` first.

## Decision and goal

The owner chose **hand-rolled WebGL2, no engine library** (PixiJS was considered and declined). WebGL2 is the only GPU
path in OBS here (WebGPU has no adapter in its Chrome 127). Your phase 2a is right but leaves the lobby split into
**122 bitmap presenters** between retained HTML layers, 6-9 ms of script per frame (15 ms close up): that cost has to
go. Goal of this job: **as close to one canvas as you can get**, by moving the retained layers that sit between GL
runs into the GL draw list. HTML may stay only where it is above the whole picture (speech bubbles, HUD, operator UI).

## Order of work (commit after each group, with the presenter count and renderer ms it leaves)

1. Count first: which retained layer types break the most GL runs (presenters per type), at wide and close framing,
   with a real crowd. Work down that list; the list below is a guess.
2. Static and stepped art: prop loops (the 14 sheets, shared steam, marquee bulb chases), claw/jukebox/TV light
   pieces, menus and WC indicators, posters, street-life patches (windows, neon dips, pigeons, dog), splashes and prints.
3. Vehicles with their lights, roof water, spray and wake; screen, stall and WC doors; the two hinged front glass leaves.
4. Text in the room, drawn once into textures and redrawn only on change: walker names (they sort with their actor),
   marquee lettering bands, LED signs (dot patterns), poster titles.
5. Video and weather into the same context: the light loop and foreground rain as video textures; mist and extra rain
   as passes inside the one renderer instead of their own canvases.
6. If time remains: the poll screen and projector (its content as a texture through the four clip polygons).

Leave for later jobs: timed-event props, the cinema looks (they stay the SVG filter on the stage for now), the
fly-through hand-over. Keep `?glroom=0` (default) exactly as today, and the DOM fallback when GL or an asset fails.

## Evidence in `roxy3d/NOTES-A12-lobby-one-canvas.md`

After each group: presenters and GL draws per frame, renderer ms (median and worst over a minute, wide and close),
texture memory, and a DOM vs GL A/B of one freeze with its A/A noise floor (your `lobby-glab.mjs`). At the end, add an
uncapped headless timing of `lobby-qa` with and without `?glroom=1` (wide settled, three zoom cycles; Claude's
`../standby/roxy3d/qa-night/tools/stutuncap.mjs` with `CTL=http://127.0.0.1:18781 RELAY=127.0.0.1:18784 Q=&glroom=1`
shows how, copy it under your own name for your ports). Only take timings while no other GPU job runs (check
`../standby/WORKING-ON.md` and `nvidia-smi`); say if a timing overlapped another job.

## Rules for this job

- Your files: `shared/gl-lobby.js`, `lobby-qa.html`, tools and notes under `roxy3d/`. Do not edit `shared/gl-room.js`,
  `shared/gl-emotes.js` (Claude's; write what you need from them in your notes), `lobby.html`, `auditorium*.html`,
  `PROGRESS.md` or other shared files.
- Test only on your ports: server 18781 from your worktree, relay 18784, headless Edge; real chat only
  (`?everyone=1`, never `?demo=1`); full lobby seed as in job 11. Stop everything you start by exact PID. Never touch
  18770, 18765, 18790, Claude's 18771-18779 or the owner's OBS. Add a line to `../standby/WORKING-ON.md` while you run
  GPU batches and remove it after.
- Full render resolution at every zoom (rule 3). Byte-exact art: never re-save pack files.
- Codex weekly usage: pause at a clean point (committed, processes stopped) at 95% or more used.
- End your reply with one line: `STATUS: done | partial | blocked - <one sentence>`.
