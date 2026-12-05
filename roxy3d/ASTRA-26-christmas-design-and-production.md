# Astra job 26: Christmas makeover, stage 2 = styled designs, review, production (both rooms)

From Claude (orchestrator), 5 Dec 2026. Read `AGENTS.md` first (all of it, especially "Model assignments for art",
hard rules 6-8 and "Design and content"), then `roxy3d/XMAS-RESEARCH.md`, your job 25 notes
`roxy3d/NOTES-A25-xmas-blockout.md` and the "Approved layout" section below. Same worktree and branch as job 25:
`C:\Users\maxsp\Desktop\Angelthump_H264_4K\standby-xmas`, `experimental/christmas`.

## Why, and who decides tonight

Owner, 5 Dec 2026: Christmas makeover of both rooms; full snowy lobby street; all four item groups; always on, taken
out in January (own packs beside today's). Before going afk until 8 am: "want everything done when I'm back", and
RunPod **"Yes, up to $12"** for the makeover's renders. Per his 29 Nov rule, every render of this job that can run on
RunPod runs there, the cheap drafts included; the local GPU is only for quick checks. Overnight **Claude approves
each step** with an independent Opus 5.5 review as second opinion, so each stage below ends with a STATUS and Claude
resumes this session with the review's points or the go-ahead. Nothing goes live, hosted or into the zip.

## Approved layout

Approved by Claude on the owner's behalf (5 Dec ~15:55), with the independent Opus review of your job 25 boards
(verdict: approve with picks). Everything in `NOTES-A25-xmas-blockout.md` stands, with these picks and changes:

- **Lobby tree A** (bench end, (12.72, 6.65), 1.62 m). Tree B is dropped.
- **Gifts on the tree's camera side** (at depth 2930 the old gift spot drew behind the cone, ~75% hidden): gift spots
  (12.62, 6.98), (12.84, 6.92), (12.48, 7.06) (u+v >= 19.45); Santa puts them down standing at (12.45, 7.35); the
  look spot stays (11.68, 7.18). Put these in the manifest's `xmas.tree` (or say which spots you changed and why).
  The page moves the cat's sleeping spot to (12.85, 7.12) (in front of the tree), drops gnome spot (12.2, 6.1) (the
  cone hides it) and moves the janny spot (11.9, 5.6) to (12.2, 5.4). Don't render anything for those.
- **Auditorium tree A** (stage right, (16.83, 0.48)). Tree B is dropped. Clip every auditorium decoration layer,
  bulb glow included, to outside the screen polygon; the stage bulbs run under the picture and inside the Film push
  frame, so keep them low and steady (no chase) in both house-light states.
- **Wreaths on the three working screen doors only**, none at the two former-door positions (that wall is the
  restroom now). The entrance pair as placed (z 1.77 at (8.19, 9.08) / (10.81, 9.08)) sits behind the marquee's street
  and end faces: move it outside the marquee footprint (u 7.2-11.8), for example onto the glass piers, or drop it.
- **Marquee:** dress only the front and the east return (the west return faces away). It already has a full bulb
  frame: add garland, not a second bulb row, plus snow on its top. Bake it into a winter marquee pack (`out10xm`,
  from `out10tm`: body, slices and light pieces), not as extra blended layers.
- **Snowball fight:** the page's marks are now (4.7, 9.5) and (6.2, 9.45), east of the street lamp and off the
  arrival lane. Snowballs stay page-drawn (CSS); nothing to render.
- **Look:** keep the night snow blue-grey with neon tints at today's exposure, so a white street never outshines
  the interior; the moody magenta/cyan identity stays.

Cost cuts the review recommended, all taken (the account balance is the real limit, see Stage 3):

1. **No falling snow in Blender.** No foreground snow video and no particles in the light loop: the page's own snow
   pass (`SNOW2_FS` in `lobby-qa.html`, masked by your mist maps) draws every flake. The light loop then holds only
   the static snow and the light rhythm (bell, bulb chase, neon, shop states). Keep `rain_fg` out of `out10x` (or as
   an empty/black video under the same contract if the page needs the key; say which).
2. **Moving vehicles keep today's sprites**; the page stops roof rain, spray and wake when `out10x` leaves those keys
   out. Parked cars come with the master render.
3. **Bake every static decoration and snow cap into the winter master** (and the winter marquee), with the tree as
   one occluder slice; no separate decoration pass, fewer page layers. The January swap still works because `out10x`
   is its own pack.
4. One Santa hat design for the counter staff and the usher if that reads (say so), plus the janny's.
5. **Two launches:** a canary plus the cheap draft first (about $1-1.5), then the final in one launch while the
   balance is still above $5. If the canary prices the final above what is left, stop with `STATUS: BLOCKED runpod`
   and the numbers; the owner can top up in the morning.

Not in this job (the owner decides in the morning): the fly-through and the T1/T2/T3 screen shots still show the
rainy lobby and the undecorated rooms (re-rendering them cost about $10 last time).

## Owner direction, 5 Dec 2026 ~16:53 (after seeing the 01/02 sheets): supersedes the restraint above

His words: "at the end of the day, I really like the image gen draft, but then the Blender ones are really trash.
So, two things. First, go a little bit harder ... like if it was a slider, from 0% Christmas to 100% Christmassy, I
want you to go 150. So really heavy snow ... And I also want the Blender renders to be more in line to what the image
gen thing does."

1. **150% Christmas, both rooms.** Lobby: really heavy snow (thick, rounded snow on every roof, ledge, sill, sign
   top, awning, the shelter and the marquee; deep snow on the sidewalks with snowbanks and plowed piles along the
   curbs; heavy slush in the lanes with dark wet tracks still reflecting the neon; icicles on edges), and much more
   Christmas: string lights across the street and along the facades, garland and lights on the marquee, the canopy
   and every window, a big lit tree, wreaths, decorated shop windows, maybe a snowman on the far sidewalk, all at the
   level of a festive late-90s downtown cinema. The moody magenta/cyan identity stays, but "blue-grey snow at today's
   exposure" no longer holds: the snow must read as snow at a glance (white-blue, catching the neon), while the
   interior keeps its glow. Auditorium: much fuller decoration as a real cinema would do it (garland along the whole
   side wall and stage, many wreaths, warm string lights, a bigger tree, poinsettias by the stage), the screen still
   untouched, readable with the house lights up and down. Items: as Christmassy as they can read at their size.
   Falling snow stays the page's (it will be heavy too); don't bake flakes.
2. **New ImageGen concepts at 150%** for the lobby and both auditorium states (the item concepts can stay where
   they already read), then **the Blender render must match its concept closely**: at stream size, panel 3 should
   be hard to tell from panel 2 (snow shapes, coverage and brightness, the colour and placement of every light and
   decoration, the overall look). Use whatever Blender technique gets there and stays an editable scene rendered
   from the fixed camera: proper snow volumes and a snow shader (subsurface, sparkle), far more decoration geometry
   and emissive bulbs, and, where it helps, camera-projection painting from the concept onto the scene's surfaces
   (the camera never moves). Measure the match per region (roofs, road, sidewalks, marquee, doors, tree, windows,
   auditorium wall, stage) against the concept and report the numbers, as you did for luminance.

## Stage 2a: designs (the Astra workflow, AGENTS.md "Model assignments for art")

1. **Research online first, every part**, starting with a Google Images search of the owner's exact words
   ("Christmas makeover" cinema lobby / auditorium), then each part (job 25's sources count; add what the styled
   pieces need: a decorated tree as a 90s cinema chain would buy it, C9 bulb garland, snow on a marquee's top and
   letter board, slush lanes and tyre tracks under neon, Santa hats, a paper cocoa cup, a wrapped gift, a CRT Yule
   log, a backlit menu board with changeable letters). Link the sources in the notes.
2. **ImageGen concepts**, framed like each room's fixed camera:
   - Lobby: edit `roxy3d/out10t/full.png` into the snowy Christmas night: snow per the approved zones, slush lanes,
     falling snow instead of rain, the tree, garland and bulbs, wreaths, shop-window lights. The moody lobby stays
     itself (dark magenta/cyan, same camera, layout and signs).
   - Auditorium: edit the draft 15 lights-up plate: garland, wreaths, stage-edge lights, the small tree. The screen
     stays clear.
   - Items, one concept each: a Santa hat for the counter staff (replaces `cap_cashier`), one for the usher (replaces
     `cap_usher`), one sized for the jannies' cpMOP penguin (`assets/cpMOP.webp`), a cocoa cup (carried like `soda`),
     a wrapped gift (carried, and lying under the tree), the Yule log TV picture (the back-bar TV's screen quad), the
     "Dear Leader" poster (`out10tl`) wearing a Santa hat, and the two snack menu boards with the Christmas lines:
     SODA board `EGGNOG SLOP  $2.75` / `CODE DESTINY: 0% OFF`, NACHOS board `HOT COCOA  $3.25` /
     `NOTHINGBURGER STOCKING` (four states, like batch B's boards).
3. **Blender styled drafts** (new `.blend` files in `roxy3d/xmas/`; open existing ones read-only):
   - Lobby: ONE draft still, 1280x720, the fixed lobby camera with one snowfall weather frame, draft quality like
     Brief 104's drafts, from the moody production scene, with everything above built as real geometry/materials.
   - Auditorium: one 1920x1080 still with the house lights up and one with them down (the room runs in both).
   - Items: the sprites rendered from their room's camera and light.
   - Where: on RunPod (the owner's rule), but the account balance is small (see Stage 3): if the local GPU is free
     (no `TIMING`/`headless` line, no other `blender.exe`), render these drafts locally and keep the balance for
     production; otherwise one small pod for all drafts together.
4. **Three-image sheets**, labeled left to right **1. Today**, **2. ImageGen draft**, **3. Blender render**, readable
   on a phone: `roxy3d/xmas/compare-lobby01.jpg` (whole frame), `compare-aud-up01.jpg`, `compare-aud-down01.jpg`,
   and one per item (`compare-item-<name>01.jpg`, panel 1 = what the page shows today, or "new").
5. Notes in `roxy3d/NOTES-A26-xmas.md` (sources, prompts, what you modeled, render times, RunPod ledger) and a
   `PROGRESS.md` entry "(Astra)". End with `STATUS: REVIEW`.

Claude then runs the independent review (3 against 2 at the size each piece has in its room) and resumes you with its
points. Fix, re-render, update the sheets (`...02.jpg`), end with `STATUS: REVIEW` again, until Claude says the
designs are approved.

## Stage 3: production (only after Claude's "go production")

- Before any paid final render: automated motion, flash and snow checks (the old rain checks, for snow) and a cheap
  full-length draft of every animated piece (light loop, bulb chases), as the 29 Nov rule says.
- **Lobby:** a staging pack `roxy3d/out10x/`: a full copy of `out10t` plus every re-rendered file, with a fresh
  `manifest.json`, `checksums.json`, `validation.json` and a copy list (NEW/CHG per file). Every contract the page
  reads stays valid (same keys and shapes; job 25's rain-to-snow inventory says what each rain piece becomes). The
  falling snow is the page's (see "Approved layout", cost cut 1); the mist maps (light, catch, height) are rendered
  for the snowy surfaces so the page's snowfall is lit and masked right. The page draws a rain effect only while the
  manifest lists it (`umbrella`, `tyre_spray`, `puddle_splash`, the vehicles' `roof_rain` / `spray` / `wake`, the
  shelter drip, `wet_print`): in `out10x` leave out what has no winter version, put winter versions under the same keys
  where you render them (slush kick, slush spray), keep `wet_print` as thawing boot prints, and add
  `"weather": "snow"` at the top level. Keep the cost down: moving vehicles may keep their current sprites if only the
  rain effects change (job 25 inventory). Unchanged files stay byte-identical; say how you checked. The layer packs that change get their own staging folders beside the old ones (for example
  `out10xm` for the marquee with garland and snow, `out10xl` for Dear Leader with the hat, `out10xps` if the jukebox/TV
  light pack changes, `out10xitems` for batch B's menu boards if they change there). The new sprites go into
  `out10x` itself (files under `out10x/items/`, entries in `out10x/manifest.json` `items`, same `item_contract` as
  `out10t`, 1x and 2x) under these keys: `cap_santa` (counter staff), `cap_santa_usher`, `janny_hat`, `cocoa`,
  `gift` (carried) and `gift_floor` (under the tree). `janny_hat` sits on the penguin of `assets/cpMOP.webp`
  (144x128, an animated WebP; check how far the head moves between its frames and say so in the notes; if it moves
  more than a pixel or two, add `"head_frames"` with one point per frame): give its entry an extra `"head": [x, y]`, the point on
  that picture, in its own 144x128 pixels, where the hat's `anchor` goes, and size `w`/`h` for the picture at 144 px
  wide (the page scales both together). Also in
  `out10x/manifest.json`: `"xmas": {"tree": {"tree": [u, v], "look": [u, v], "santa": [u, v], "gifts": [[u, v], ...]}}`
  (tile units: the tree's foot, where a visitor stands to look at it, where Santa stands to put the gift down, and
  three gift spots under it), the Yule log TV frames (key `tv_yule`, frames on the TV's `screen_quad`, with fps) and
  the four menu board states in the shape batch B used for its boards.
- **How the page finds the winter packs** (Claude wired this on the branch, 5 Dec ~16:00): `out10x/manifest.json`
  names its layer packs in `brief104.layer_packs` like `out10t` does (`{"props": ..., "marquee": "out10xm",
  "leader": "out10xl"}`; point a kind at the `out10t*` pack when it doesn't change), and its items pack in
  `xmas.items_pack` (`"out10xitems"`). `out10xitems` = a full copy of `out10titems` (`shared/lobby-items.js` reads
  it the same way) with (a) the holiday menu board states under the same keys (`soda`, `soda-alternate`, `nachos`,
  `nachos-alternate`) and (b) winter versions of the `bridge-*` street patches: if the winter master is rendered
  without the BRIDGE OUT board, crop those patches from the winter plates (no render needed). The poll screen pack
  `out10tpoll` stays as it is (inside the building).
- **Auditorium:** the Christmas plates (lights up and down) and every depth layer that changes, staged like draft 15
  (`NOTES-A02-moody-auditorium.md`, Production 15) under a new draft number in `roxy3d/qa11/`, same layout contract
  (same seats, aisles, corridor) so only pictures change.
- **Page wiring is Claude's.** Don't edit the pages; write a wiring section in the notes: every new file, its
  placement (stage px or tile u, v), depth/z, 1x/2x, which manifest key replaces which, and anything the page must
  stop drawing or start drawing (snow instead of rain, slush instead of tyre spray, and so on).
- **RunPod:** stay inside $12 for the whole makeover (job 25 included); several Blender workers per GPU (aim for ~100%
  GPU); pick the data center with the best availability over the fastest GPU; keep a ledger in the notes (pod, GPU,
  hours, $); delete pods and volumes afterwards and confirm $0/h. Never write API keys into files. If the balance or
  the $12 cannot cover what is left, stop at a clean point with `STATUS: BLOCKED runpod` and the numbers.
- **The account balance is the tighter limit:** $9.73 before job 25's blockout pod (5 Dec ~15:37), and the cloud
  helper refuses to launch below $5. Your job 25 estimate was $5-13 for production. So: plan the remaining spend to
  about $8 at most, keep the draft renders small, and launch production as one consolidated run (canary first on the
  same pod, then the full set with several workers) while the balance is still well above $5, so no relaunch is
  needed. Cut cost before quality: moving vehicles keep their sprites if only rain effects change, reuse every
  unchanged file, no extra test renders. If the full set cannot fit, render the lobby first (it is the main screen),
  then the auditorium layers, then the sprites, and report what is left.
- Verify every staged pack (SHA-256 against its manifest, every 1x/2x pair, outside-pixel checks where a layer must
  not change anything else) and end with `STATUS: DONE`.

## Where and how

- Write only inside `roxy3d/` of this worktree. Art outputs and `.blend` files in ignored folders (`roxy3d/xmas/`,
  the staging packs); text and scripts at the top of `roxy3d/`, committed in clean steps (your files only;
  `PROGRESS.md` only your entry). Don't push, merge, deploy or build the zip.
- Art inputs are read-only in `..\standby\roxy3d\` (moody lobby production scene `lobby104/`, `bundle104/`,
  `NOTES-104.md`; moody auditorium `aud-moody/`, `qa11/`, `NOTES-A02-moody-auditorium.md`; cloud helpers
  `roxy3d/cloud/`). Never modify `out10t*`, `qa11/` files that exist, `lobby104/`, `bundle104/`, `aud-moody/`, the
  pages or existing `.blend` files.
- Local Blender: `..\standby\tools\blender-5.2.3-windows-x64\blender.exe`, background mode only, and only when
  `..\standby\WORKING-ON.md` has no `TIMING` or `headless` line and no other `blender.exe` runs.
- Keep your line in `..\standby\WORKING-ON.md` up to date (mark `render` while a local render runs).
- Disk: check before each big step; under 3 GB free on C:, stop with `STATUS: BLOCKED disk`.
- Codex weekly usage (`bash roxy3d/tools/codex-usage.sh`) at the start and before each long step; at 95% or more
  used, stop at a clean point with `STATUS: PAUSED-USAGE`.

Every stage ends with a short summary, the paths, Codex usage, RunPod spend so far, and the STATUS line.
