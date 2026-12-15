# Astra job 35: lobby rewrite phase 3, take the remaining HTML off the hot path (15 Dec 2026)

Same Codex session as jobs 33 and 34. Branch `experimental/lobby-rewrite`, worktree `../standby-rewrite`.
Read first: [the plan](LOBBY-REWRITE-PLAN.md) (phases 3-4, "Review taken"), [NOTES-34](NOTES-34-lobby-rewrite.md).

## Where job 34 left it (Claude checked the commits, the code and the close/wide evidence)

- The floor alone (job 33 page) now clears the gate: 10.9-14.6x in uncapped OBS, 125 MiB at the close hold, zero
  missing content. The renderer design works.
- The real QA lobby with `?glroom=1` does not yet: uncapped OBS 1.43-1.92x, and **more** missing-content frames than
  HTML (171 vs 14 of the presented frames uncapped, 117 vs 24 at 60), all during travel.
- The difference between the two is what is still HTML: **165-215 composited layers** in GL mode (floor: 24), the page
  still spends **~7 ms main thread per callback** (floor: 0.8), and the GPU process 7-9 ms (floor: ~2).

So phase 3 is about those three numbers. The goal for this job: **layers under 40, main thread under 2.5 ms per
callback, zero missing-content frames during travel, at least 2x uncapped OBS headroom in every view**, with the
picture unchanged.

## Part A: measure what is left (short, first)

One short Edge profile of `lobby-qa.html?everyone=1&xmas=0&glroom=1` with the usual tour (wide, 3x in/hold/out), CPU
sampling on, plus a layer-tree dump at wide and at the close hold. Rank:
1. the composited layers by which HTML system they belong to (marquee bulbs and text, rain sheets, prop lights, doors,
   vehicles, jukebox, TV, claw, signs, poll hardware, speech, events, filters...), with their count, tile memory and
   which ones carry the missing-content / checkerboard flags during travel;
2. main-thread time by function (simulation, hidden-body DOM writes, style recalcs, the poll driver, timers, the GL
   frame itself);
3. GPU-process time (what is it drawing beyond the GL canvas).
Put the table at the top of `NOTES-35-lobby-rewrite.md`. Pick the order of Part B from it, largest cost first.
Also try to catch the ~95 ms return stall with task-level tracing if it recurs during this profile (not a separate
hunt).

## Part B: move systems, largest first

For each system, in the order Part A gives:
- **Hidden walker bodies first if they cost real main-thread time:** while GL is active, skip the per-frame DOM style
  writes for hidden bodies and their attachments (state objects still update; the renderer reads state, never the
  DOM). Switching back to `?glroom=0` must still work.
- **Moving scenery into the GL draw list** at its own depth, blend and fade (plan phase 3 list: prop loops, vehicles
  with lamps/indicators/spray/doors, cat, pigeons, steam, searchlights, splashes, screen/WC/stall/glass door leaves,
  claw, jukebox tubes, TV glow, marquee bulbs and the marquee text bands as a canvas texture, LED signs, menus, posters
  and their stickers, gnome, Dear Leader, rain sheets, the poll hardware and roll). Static parts that never change can
  join the baked foreground instead (rebuild `foreground@2x.png` and the depth maps with the job 33 tool; byte-exact
  rules for packs still apply: new files only, no hand re-saves of existing art).
- What stays HTML above the canvas: speech bubbles and names if cheaper there, the cinema filter looks (they filter the
  whole stage), the poll text picture (job 34 fix), and rare short events (phase 4).
- One frozen-frame check per system (HTML above GL, native crops, the job 34 method). Fix depth errors from the job 34
  phase 3 table as you move each system (the J6 stickers, the cat through the glass, door leaves over entering bodies).
- After each group of systems: the short Edge tour, one run per arm, layers / main / GPU / missing / callbacks /
  presented. Keep a running table in the notes so the gain per system is visible.

## Part C: the gate again (end of the job, or at the 75% stop)

Full gate as in job 34: Edge 3+3 visits, portable OBS 30, 60 and uncapped, HTML control in the same session, real chat
(`?everyone=1`, never `?demo=1`), same tour, presented frames and callbacks, missing content counted on presented
frames, tile pool at close. Frozen wide and close comparison of the full room.

## Rules (unchanged)

- Only `lobby-qa.html`, new files (`shared/gl-lobby2.js` and other new shared files), `concepts/`, `roxy3d/` tools,
  notes, evidence and new art folders. Do not edit `lobby.html`, `auditorium*.html`, existing `shared/*.js`,
  `control*.html`, the server or existing art packs. If an existing shared file must change, write a copy and say why
  in the notes; Claude decides.
- `?glroom=1` stays opt-in; no glroom switch keeps the HTML QA lobby exactly as it is. Fallback to glroom=0 on failure
  or context loss stays.
- Full render resolution (canvas at stage scale x devicePixelRatio, 2x art). No lowering of resolution to win frames.
- Ports 18780-18789 only; never 18770/18765/18790. Your own portable OBS collection; never the owner's OBS or VLC.
  Stop your own processes by exact PID, no tree kills. Add your line to `WORKING-ON.md` in `../standby/` and remove it
  at the end. Check `nvidia-smi` for `blender.exe` before timing.
- Public repo: no secrets, no private files from the parent folder. Traces and profiles stay private (cache/).
- Commit on the branch in logical steps (Part A, each system group, Part C) and push. PROGRESS entry on the branch.
- **Stop at a clean point at 75% Codex weekly usage** (check `bash roxy3d/tools/codex-usage.sh` between systems).
  Commit what is finished, list what is left in the notes.

End with a STATUS line (done / partial / blocked) and the gate table.
