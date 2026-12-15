# Astra job 36: lobby rewrite phase 4, the Christmas room, events, looks and memory (15 Dec 2026)

Same Codex session as jobs 33-35. Branch `experimental/lobby-rewrite`, worktree `../standby-rewrite`.
Read first: [the plan](LOBBY-REWRITE-PLAN.md) phases 4-5, [NOTES-35](NOTES-35-lobby-rewrite.md).

## Where job 35 left it (Claude checked the commits, the files changed and the wide/close evidence)

The rainy QA lobby with `?glroom=1` passes the gate in the portable OBS: 2.72-4.81x uncapped presented frames, zero
missing content in 24,030 presented frames, 26-39 layers, close pool 114-124 MiB, and the full-room wide comparison
matches closely. Open from job 35: main thread 2.4-5.0 ms per callback (worst in wide recovery), occasional 40-41
layer peaks, small lettering/edge/timing differences, ~950 MiB of GL textures before driver overhead, and no coverage
yet of the Christmas pack, the director, events, looks or long sessions.

The owner will only ever see the room he streams, and **in December that is the Christmas lobby** (`xmas` default on,
the snowy pack and its actors). Today `?glroom=1` forces the rainy pack. Phase 4 starts there.

## Part A: the Christmas room on the GPU (first)

- Bake the depth maps and foreground for the Christmas pack (`out10x9` and whatever `lobby-qa.html` loads while XMAS is
  on) with the job 33 tool into a new folder (e.g. `roxy3d/out10x9depth/`). New files only, byte-exact rules for the
  existing packs.
- Draw its moving actors in the sorted list at their own depth and blend: toy train cars, roof Santa and reindeer,
  snowman, icicles, snow sheets, and any Christmas variants of signs, menus or props.
- `?glroom=1` then works with Christmas on as well as with `?xmas=0`; each season picks its own depth set. Fallback to
  glroom=0 keeps the season.
- Frozen wide and close comparison (HTML above GL) for the Christmas room, plus the short Edge tour pair.

## Part B: phase 4 (plan list)

- **Events:** Mirrorball, Black Hole, Infinity Foyer, Glyph Cascade, Marquee Photo, the fight cloud, Quickdraw, PEPE vs
  YEE, turtle, re-education, and any other lobby event in the control panel's list. For each: port its world actors
  to the GL list, or draw it above the canvas in HTML while it runs (rare, short), whichever looks the same and costs
  less. Bodies that an event hides, costumes or moves must follow in GL (no visible GL body under an HTML costume).
  Trigger each once with the QA panel's Run event (`control-qa.html`, your own QA server) with real chat, and save one
  frozen frame per event, HTML above GL, at the event's main moment.
- **Camera director and appearance presets:** run with the director on; the GL canvas follows every move.
- **Cinema looks:** all 13 looks plus off still filter the whole stage including the canvas; one frame per look at
  wide (GL only is fine, a contact sheet).
- **Fly-through hand-over:** when the transition flies in, the canvas hides and stops drawing (like
  `DD_AUD.camHidden` in the auditorium), and it comes back cleanly. Check by decoding frames from a short portable OBS
  recording of the QA lobby (your own collection; never the owner's OBS). Give Claude the clip path.

## Part C: cost and memory

- **Main thread under 2.5 ms per callback in every view**, wide recovery included: profile the recovery window and cut
  what is left (hidden DOM, timers, class churn from life and bus timers, LED canvases).
- Remove the 40-41 layer peaks if they come from something movable.
- **Memory:** measure dedicated GPU memory per process (nvidia-smi, the GPU process of Edge or OBS) and the renderer's
  RAM, HTML vs GL, at wide and close. The owner's GPU is an RTX 3050 Laptop shared with OBS NVENC and a 4K movie
  decode, so report what GL adds in real VRAM. Where a texture can shrink without losing pixels on screen (trimmed
  atlases, packing the empty space, dropping unused mips, sharing duplicates with the browser's own images), do it.
  Do not lower the 2x art or the canvas resolution.
- **Soak:** one 30-minute GL run with real chat in Edge (glroom=1, Christmas on, director and auto events on), sampling
  every minute: callbacks, presented, main, GPU process, layers, VRAM, renderer RAM, atlas fill, context losses,
  console errors. No growth trend is the target.

## Part D: the gate on the room he streams

Full gate as in job 35 (Edge 3+3, portable OBS 30, 60 and uncapped, same-session HTML control, real chat
`?everyone=1`, never `?demo=1`), **with Christmas on** (the default), director and events off during the timed tour as
before. Then one shorter uncapped OBS pair with the director and auto events on, to show the gain holds while the room
is busy.

## Rules (unchanged from job 35)

Only `lobby-qa.html`, new shared files (`shared/gl-lobby2.js`, `shared/gl-lobby-scenery.js` and other new files),
`control-qa.html` only if an event cannot be triggered otherwise (say why), `concepts/`, `roxy3d/` tools, notes,
evidence and new art folders. No edits to `lobby.html`, `auditorium*.html`, existing shared files, `control.html`, the
server or existing art packs; if one must change, write a copy and say why, Claude decides. `?glroom=1` stays opt-in.
Full resolution. Ports 18780-18789, your own portable OBS collection, never 18770/18765/18790 or the owner's OBS/VLC.
Exact-PID stops. Your line in `../standby/WORKING-ON.md`. `nvidia-smi` check for `blender.exe` before timing. Public
repo: no secrets; traces stay in cache/. Commit and push per part; PROGRESS entry on the branch.
**Stop at a clean point at 75% Codex weekly usage**, checking between parts and between events.

End with a STATUS line (done / partial / blocked) and the gate table.
