# Astra job 27: the fly-through and the screen shots T1/T2/T3 in the Christmas rooms

From Claude (orchestrator), 6 Dec 2026. Read `AGENTS.md` first: all of it applies, especially hard rules 6 and 7,
"Model assignments for art", "Working together" and "Design and content" (paid renders, RunPod). Then `roxy3d/PROGRESS.md`
(the Christmas entries of 5-6 Dec) and this brief. Write only inside `roxy3d/` of this worktree (`standby-xmas`, branch
`experimental/christmas`), plus your one line in `../standby/WORKING-ON.md`.

## Why

Both Christmas rooms went live on 6 Dec 2026 (owner: "Ship it"): the lobby is revision 09c (`roxy3d/out10x9` + its layer
packs; your job 26 production) and the auditorium is draft 16 (`roxy3d/qa11/cinema_layout_16.json`, `cinema_draft_16*.png`;
your job 26 auditorium). The two pre-rendered videos the pages play still show the moody (rainy, undecorated) rooms:

- the **fly-through** lobby -> auditorium (`roxy3d/fly/transition/transition.webm` + `transition-camera.json`, played by
  `shared/transition.js`), and
- the **screen shots T1/T2/T3** (`roxy3d/aud101/page/final/`: T1-T3 webm, camera tables, screen corners, the T2 hold
  plate and its depth; played by `shared/aud-shots.js`).

Owner, 6 Dec 2026: "Christmas transitions". Make Christmas versions of both.

## The template: your job 05 (29 Nov 2026)

Job 05 did exactly this for the moody rooms, as drop-in replacements: same camera paths, timing, frame counts,
resolutions, packing (colour + depth), camera tables, screen corners, hold plate + depth and file names; only the look
changed. Its scenes, scripts and notes are in the **main checkout** (read them there, do not write there; these folders
are local and not in git): `../standby/roxy3d/fly/v11/` (README, pipeline, production scenes, bundle, `cloud-fly-final`),
`../standby/roxy3d/aud111/` (aud111.blend, README, bundle, `cloud-shots-final`), `../standby/roxy3d/NOTES-A05-moody-videos.md`,
`../standby/roxy3d/fly/depth98/`, `../standby/roxy3d/aud101/README.md`, and the shipped files in
`../standby/roxy3d/fly/transition/` and `../standby/roxy3d/aud101/page/final/`. Reuse its pipeline; change only the look.

## What changes (the Christmas look)

Use your job 26 production scenes for the looks: the lobby from `roxy3d/xmas/prod09/production.blend` (revision 09c as
shipped: amber interior, cold blue street, the full tree west with its railway, alley lamp at 50%, snowy roofs, icicles,
nutcrackers, decorations) and the auditorium draft 16 scene (find it from your job 26 notes, `NOTES-A26-*.md`; lights-up
and lights-down states). Never modify existing `.blend` files; save NEW ones under `roxy3d/fly/v12-xmas/` and
`roxy3d/aud112-xmas/` (new folders in this worktree).

- **Snow instead of rain.** Hide any static rain/snow geometry that would hang in the air and use animated falling snow
  in world space wherever the camera sees it (the street, the air during the dive, beyond the glass): plausible speed,
  some drift, density in the spirit of the page's heavy snowfall, and the same motion-blur shutter job 05 chose, so
  flakes read as soft streaks at speed and none stays still relative to the world. No rain anywhere.
- **The lobby's living things exist in 3D here** (on the live page they are sprites): the toy train runs on its ring at
  the page's speed (0.35 tiles/s on the 1.05 m radius, engine, two coaches, caboose, windows and headlamp lit), the two
  reindeer and Santa stand on the roof by the sleigh and sack (idle is fine), the snowman stands in the near lane at
  tile (5.4, 11.0), and the four icicles hang. **Check the fly-through's car and bus paths against the snowman**: if a
  vehicle in the near lane passes u = 5.4, it swerves round it toward the centre line (up to about 0.7 tiles, smooth, as
  the page's traffic does) or the path changes; nothing drives through the snowman.
- **Auditorium:** draft 16 decorations, in the state job 05 chose per shot (the fly-through's end = the auditorium state
  the page shows at that moment; T1/T2/T3 play during the film with the lights down = draft 16's lights-down state).
- **Depth must stay right.** Real chatters keep walking live over both videos, so the depth packing has to describe the
  new geometry (tree, train, garlands, poinsettias, nutcrackers occlude as they should). The camera tables and screen
  corners should stay byte-identical to the shipped ones; if anything must change, say why and what the page needs.
- Research online first where something new appears (owner rule: photos of every part). The rooms themselves are
  approved; this is mostly about matching them in motion.

## Stage 1 (this run): drafts, checks, then STOP for review

1. Rebuild the scenes as above (no paid render yet).
2. **Cut comparisons** at all the cuts job 05 checked (it had 7): first and last frames against the live pages, i.e. the
   Christmas lobby (`roxy3d/xmas/prod09/lobby-final.png` and the out10x9 base) and auditorium draft 16
   (`roxy3d/qa11/cinema_draft_16.png`, `cinema_draft_16_dim.png`). One sheet: `roxy3d/fly/v12-xmas/cuts-xmas-draft01.jpg`.
3. **Required before any paid final render** (owner rule): the automated motion, flash and snow checks (job 05's and
   earlier jobs' check scripts, with snow in place of rain) plus a cheap full-length draft of each video. Per the 29 Nov
   rule, drafts may run on RunPod once a budget is named (it is, below); use the local GPU only where that is faster
   or for quick checks, and check `../standby/WORKING-ON.md` and `nvidia-smi` first (another session may render).
4. Deliver for the owner: `roxy3d/fly/v12-xmas/flythrough-xmas-draft01.mp4` and `roxy3d/aud112-xmas/shots-xmas-draft01.mp4`
   (H.264, each under 30 MB so the owner can watch on the phone), the cut sheet, and `roxy3d/NOTES-A27-xmas-transitions.md`
   (what changed, check results, spend, open points, the final-render plan with a cost estimate).
5. End with `STATUS: REVIEW`. Claude gets an independent review and shows the owner; the finals wait for the owner's go.

## Stage 2 (after the go, in the same session): finals

Finals on RunPod (several Blender workers per GPU, aim for ~100% GPU; the data centre with the best availability over the
fastest GPU), then stage the packed outputs, with the same file names as the shipped sets, in new folders:
`roxy3d/fly/transition-xmas/` (transition.webm, transition-camera.json, ...) and `roxy3d/aud101/page/xmas/` (T1-T3, cameras,
corners, hold plate and depth). SHA-256 list for every staged file, decode and frame-count checks, camera-table identity
check, pods and volumes deleted, $0/h confirmed. End with `STATUS: DONE-VIDEOS`. Claude wires the switch (the pages pick
the Christmas set while Christmas is on), records the transition in the portable QA OBS, gets a second review and ships.

## Budget and limits

- RunPod: this job at most **$7 in total** (drafts and finals together). The owner allowed up to $12 for all Christmas
  renders; $3.91 is spent. The account balance was $5.82 after job 26: never let it fall below $0.50, and if the finals
  need more than the balance allows, stop before launching them and say how much is needed (the owner tops up).
  Delete pods and volumes after every run; never put API keys in files.
- Codex weekly usage: pause at a clean point at 95% used.
- Keep C: above 15 GB free (it is at about 32 GB; clean up your own caches and bundles as you go).

STATUS line at the end of your final message.
