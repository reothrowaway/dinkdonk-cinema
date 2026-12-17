# Astra job 50: three.js world: lobby look passes, then the live fly-through between the rooms (16 Dec 2026)

Same page session as jobs 44 and 47-49. Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast.
Read decision 10 and decision 4 in the report, `NOTES-46`, your `NOTES-49`, and this brief. **No speed tests**
(owner rule); look checks with real chat; numbered progress pictures to `roxy3d/three/progress/50-<n>-<what>.png`.
Drive C: was nearly full today: keep big temporary data on `Y:\Angelthump-archive\standby-3d-scratch`.

## Part A: lobby look passes (up to five rounds)

The lobby reads as the right room but is brighter and flatter than the approved Cycles render (mean RGB error 32.9 vs
the auditorium's 5-7; job 46/49 notes: snow, reflections, holiday glow, street lighting). Bring the wide view to the
approved mood without changing the room:

1. Each round: render the wide view from the 3D page, compare with the approved plate (`roxy3d/out10x9/lit_bg@2x.png`
   and the lit plates), per-region error table and one side-by-side image `roxy3d/three/p50/look-<round>.png`; say what
   you changed and why. Tools: exposure and tone mapping (AgX vs the plates' view transform), per-material gain,
   emissive strength and bloom for neon and fairy lights (`shared/three-post.js`), snow albedo/roughness, the
   night sky, fog/haze for depth, glass. Fix causes in the bake or export where the error is there (wrong light state,
   missing light-linking, a material exported flat).
2. **Re-bakes are allowed on RunPod** if a cause needs it (owner's job budget EUR 10, spent so far $1.14; this job may
   spend up to **$3.00**; canary first; delete pods and volumes, confirm $0/h, note the spend).
3. Stop when the wide view reads as the same lobby at stream size (target: mean error near the auditorium's, no region
   wildly off) or after five rounds; report what still differs. Claude gets an independent review between rounds if you
   ask in your notes; otherwise at the end.
4. Close-ups must stay sharp (decision 9's point): check a director close-up, the poll zoom and over the counter.

## Part B: the live fly-through (decision 4)

5. Replay the approved Christmas route live from job 46's `roxy3d/three/route/camera.bin` (A1-A1100, the cut in
   darkness, B1-B500) on the page's own camera, both rooms resident, visibility toggled at the cut, exposure animation
   as the production drives it. Traffic from the bus/car tables, snow, the pre-show screen in the auditorium, and the
   live chatters walking in the lobby and seated in the hall (the auditorium page logic isn't ported yet: show the
   auditorium's seated crowd from `/ctl/room-state` if that's simple, else an empty hall, and say which).
6. Trigger it the way the live lobby does (the panel's fly command / `fly`), and add a reverse play back to the lobby.
   Today's video fly-through and the OBS cut stay as they are in the live pages; this is only in `cinema-3d.html`.
7. Look check: capture the same eight frames as job 46 (A1, ~A550, A1000, A1100, B1, ~B250, B470, B500) from the live
   page and put each next to the shipped Christmas video frame, plus a short frame strip of the cut. Record a 20-30 s
   clip of the flight from a headless capture (frames to video with ffmpeg if available) so the owner can see the move.

## Deliver

`roxy3d/NOTES-50-threejs-look-route.md`, progress pictures, the look rounds, the flight comparisons and the clip. Live
files untouched; nothing shipped; no commit, no PROGRESS edit; ports 18780-18789; stop processes and pods by ID; stop at
90% Codex weekly usage.

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
