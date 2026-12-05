# Astra job 25: Christmas makeover, stage 1 = labelled blockouts of both rooms

From Claude (orchestrator), 5 Dec 2026. Read `AGENTS.md` first: all of it applies, especially "Model assignments
for art", hard rule 6 (blockout first, one image per room, no extras), "Design and content" and "Working together".
Then read `roxy3d/XMAS-RESEARCH.md` (Claude's scope research and the technical facts) on this branch.

## Why

Owner, 5 Dec 2026: a **Christmas makeover** of DinkDonk Cinema, both rooms. His decisions today:

1. **Lobby weather: a full snowy street.** Snowfall instead of rain and snow on the ground, made as a new Blender
   render of the street (base, light loop, foreground weather). The rain is baked into `out10t/light_loop.webm` and
   `rain_fg.webm`, so this is a re-render, later on RunPod (the owner names the budget when it is time; not now).
2. **All four item groups:**
   - **Decorations, both rooms** (Blender): lobby tree, garland and bulbs on the street marquee and the canopy,
     wreaths on the doors, Christmas lights in the shop windows across the street; auditorium garland and wreaths on
     the walls, string lights on the stage edge, a small tree; readable with the house lights up and down.
   - **Santa hats on staff** in both rooms: cashiers, snack clerks, usher, the jannies' mop penguins.
   - **Chatter life**: PEPE vs YEE snowball fight, chatters stopping at the tree, a Santa-emote chatter leaving a
     gift under it, cocoa cups instead of sodas, a short sing-along in the auditorium pre-show.
   - **Text and winks** (page work, Claude): snack specials, holiday marquee one-liners, pre-show slides, Yule log on
     the back-bar TV, Dear Leader in a Santa hat, a CHRISTMAS sticker on the J6 poster.
3. **Always on, removed in January** with a normal ship. No panel switch. So the Christmas art lives in its own
   packs beside today's (`out10t` and its layer packs stay untouched), and January is a pack swap.

Today's job is **stage 1 only: the labelled blockouts**, so the owner can approve the layout before any styled
draft (AGENTS.md hard rule 6). ImageGen concepts and styled Blender drafts come after his OK, in a later brief.

## Research first (for placement and size)

Start with a Google Images search of the owner's exact words, "Christmas makeover" with cinema lobby and cinema
auditorium, then the parts: a Christmas tree in a late-90s cinema lobby (heights, where real lobbies put it), garland
with bulbs on a cinema marquee and canopy, how snow settles on a marquee top, awnings, ledges, sills, roofs, a bus
shelter and parked cars, a snowy city street at night with neon (slush lanes, tyre tracks, plowed edges, wet dark
asphalt where cars run), wreaths on cinema doors, shop windows with Christmas lights, cinema staff in Santa hats,
an auditorium dressed for Christmas (garland on side walls, lights along the stage). Link every source in the notes.

## Deliverable (then stop)

Two blockout images in the style of `../standby/roxy3d/qa10/blockout104.png` (grey Workbench render of the real
scene geometry, plain boxes and lines in flat colours for the new things, labels and a legend on the image, readable
on a phone):

1. `roxy3d/xmas/blockout-xmas-lobby01.png`, 1280x720, the fixed lobby camera, from the moody production scene.
   Show:
   - **Snow zones**, colour-coded: where snow lies (roofs, billboard tops, the marquee top and frame, the canopy
     over the glass front, the bus shelter roof, ledges and window sills, sidewalks, the curb and plowed edges),
     where the lanes stay dark and slushy, the dry interior. Mark where falling snow is drawn (outside the building,
     like today's rain mask) and where it is kept out (under the canopy and shelter, inside).
   - **Christmas tree: two placements, A and B**, each as a cone box with its footprint, height in metres and size in
     stage px at 1x. Neither may block the walker routes, talk spots, the queue line, the ticket windows, the dancers'
     way to the jukebox, the claw machine, the bench, the screen doors and their door animations (see
     `docs/lobby.md` "Route through the lobby" and the spots in `lobby.html`, read-only). Mark the gift spot under each.
   - **Garland and bulb runs** as coloured lines (marquee frame, canopy edge, snack bar counter front, ticket windows,
     screen door frames) and **wreaths** as circles (the five screen doors, the entrance doors).
   - **Shop windows** across the street that get Christmas lights (video rental, café, corner shop, greengrocer).
   - **Life spots**: the PEPE vs YEE snowball-fight area (outside, on snow, big enough to read at stream size), the
     Santa-emote chatter's route (entrance to the tree and back), where chatters stop to look at the tree.
   - **Page items, labels only** (Claude draws or swaps these later; no art now): staff hat positions (cashiers,
     clerks, usher), the back-bar TV (Yule log), the snack menu boards, the marquee board text, the Dear Leader
     poster, the J6 poster.
2. `roxy3d/xmas/blockout-xmas-aud01.png`, 1920x1080, the fixed auditorium camera, from the moody auditorium scene
   (draft 15, `NOTES-A02-moody-auditorium.md`, production 15). Show: garland runs on the side walls, wreaths, string
   lights along the stage edge or screen frame, **a small tree in two placements, A and B** (for example beside the
   stage, or in the entrance corridor), each clear of the seats, aisles, walking paths, the jannies' front-floor
   spots and the screen polygon (the keyed film must stay uncovered). Labels only for: usher and janny hat positions,
   cocoa cups (seated chatters), the sing-along, the pre-show slides on the screen.

Also:

- The editable blockout scenes `roxy3d/xmas/blockout_xmas_lobby01.blend` and `roxy3d/xmas/blockout_xmas_aud01.blend`
  (new files; open every existing `.blend` read-only) and the builder scripts at the top of `roxy3d/` (for example
  `roxy3d/build_blockout_xmas01.py`), like `../standby/roxy3d/lobby104/build_blockout104.py`.
- Notes `roxy3d/NOTES-A25-xmas-blockout.md`:
  - sources (every part);
  - a placement table: every new thing with its position (lobby tile u, v; auditorium layout units), size, stage px
    at 1x, depth or z, and why there;
  - for each tree variant, what it blocks or covers and which you recommend;
  - **a rain-to-snow inventory**: every rain-only element of the lobby today and what it becomes in snow (baked rain
    in the light loop, `rain_fg`, the page's extra rain `#rain2` and its weather states, umbrellas, tyre spray, puddle
    splash, shelter drips, roof rain, wet-floor sign after soaked arrivals, vehicle sprites, the street's wet
    reflections, `street_states`), split into "new Blender render", "page change (Claude)" and "keep as is";
  - **a production plan with an estimate**: what the later renders would be (lobby snowy pack, Christmas layer
    packs for both rooms in both auditorium light states, hat and item sprites), rough GPU-hours on a cloud RTX
    4090/5090 and a rough RunPod cost range, and which renders can run locally;
  - open questions for the owner (one line each, with options and your recommendation first).
- A `roxy3d/PROGRESS.md` entry, dated, "(Astra)".
- Final message: short summary, the paths above, Codex usage at the end, last line `STATUS: DONE`,
  `STATUS: WAITING-GPU` (see below), `STATUS: PAUSED-USAGE` or `STATUS: BLOCKED <reason>`.

No ImageGen, no styled draft, no production render, no pack, no page change, no RunPod.

## Where and how

- **GPU and CPU are being timed by another job right now** (Astra job 24, `TIMING` line in
  `../standby/WORKING-ON.md`). **Phase A** (research, reading the scenes' notes and JSON, writing the builder
  scripts and the notes) can run at once. **Phase B** (any Blender process, even only building the scene) waits
  until `../standby/WORKING-ON.md` has no `TIMING` or `headless` line and `tasklist` shows no other `blender.exe`.
  Don't poll in a loop: if the line is still there when Phase A is done, commit, write your notes so far and end with
  `STATUS: WAITING-GPU`; Claude resumes this session when the GPU is free.
- Work in this worktree: `C:\Users\maxsp\Desktop\Angelthump_H264_4K\standby-xmas`, branch `experimental/christmas`.
  Top-level `roxy3d/` files are tracked; `roxy3d/xmas/` is ignored by git on purpose (images and `.blend` stay
  local). Commit your text and scripts in clean steps (only your files; `PROGRESS.md` only your entry). Don't push,
  merge, deploy or build the zip; Claude pushes.
- Art inputs are read-only in `..\standby\roxy3d\` (moody lobby production scene: `lobby104/make_prod_scene104.py`
  and `NOTES-104.md` "Production scene"; blockout precedent `lobby104/build_blockout104.py`,
  `lobby104/blockout104_geom.json`, `annotate104.ps1`; moody auditorium: `aud-moody/` and
  `NOTES-A02-moody-auditorium.md`). Never modify `out10*`, `qa11/`, `lobby104/`, `bundle104/`, `aud-moody/`, the
  pages, existing drafts or existing `.blend` files. Don't touch `lobby-qa.html` (job 24) or anything about the
  r2cdn emote fix (another session).
- Blender: `..\standby\tools\blender-5.2.3-windows-x64\blender.exe`, background mode (`-b`) only, Workbench for the
  blockouts. No RunPod, no cloud, no test server (if you need one, ports 18780-18789, stop it by exact PID).
- Disk: about 11 GB free on C:. Keep output small, delete temporary files, check before each Blender run; under
  3 GB free, stop at a clean point with `STATUS: BLOCKED disk`.
- Add your line to `..\standby\WORKING-ON.md` when you start (mark it `render` while Blender runs) and remove it when
  you finish.
- If git reports "dubious ownership", use `git -c safe.directory=<this path>`; don't change the global git config.
- Check the Codex weekly usage (`bash roxy3d/tools/codex-usage.sh`) at the start and before each long step; at 95% or
  more used, stop at a clean point and end with `STATUS: PAUSED-USAGE`.

STATUS line, then stop.
