# Lobby rewrite phase 4 | 15 Dec 2026

## A. December room

The QA opt-in now follows the normal season. `?everyone=1&glroom=1` uses out10x9 with its own item, leader, marquee, prop and poll packs. Add `&xmas=0` for rain. The HTML default is unchanged. No live or existing pack edits.

Run `node roxy3d/tools/lobby-depth.mjs --check --xmas`. [Placement checks](out10x9depth/pieces.json) include 432 placements, 320 fixed. Both 3840×2160 depth images passed readback. 2,765,811 covered pixels, 583,116 with multiple depths, 82,029 soft over another depth and 78,677 with three or more (the lower depth approximation from job 33). The festoon at 69000 is a sprite outside the 16-bit depth range. The poll moves the trim and its light behind the cloth. GL uses the single mapped face and depth mask from phase 3 instead of the nested winter fabric canvases. The browser still draws the snow weather and short glints, puffs and text. The same simulation feeds train headings, roof figures and shadows, snowman states, falling ice, parcels, hats and TV frames to the sorted list. The snowman rebuild easing and shadows are approximate.

[Wide](NOTES-36-evidence/wide.png) and [2.6× close](NOTES-36-evidence/close.png) have HTML above GL, 2560×1440 per half. Same paused poses, speech and names hidden, original body and item writers retained, shared one-pane poll layout. Not an independent check of the four-pane text. Mean RGB difference per channel 0.95 and 2.50 of 255, 0.64% and 2.62% over 32 in any channel. Small lighting, timing and edge differences remain. Forced context loss returned to Christmas HTML without exceptions. 42 real chatters at freeze, 47 ready, 0 waiting. Scenery alone reported 958 MiB allocated before the other textures and buffers.

Use the job 35 setup with the job 36 timing claim and `$env:A36='1'` instead of A35. Run `node roxy3d/tools/glfloor-tour.mjs edge qa-freeze gl`, then `edge qa-winter dom gl` and `node roxy3d/tools/glfloor-evidence.mjs qa winter`. Timed controls have names, speech and the normal four-pane poll. Both use a live relay on 18781 and QA server on 18782. All raw traces stay local.

HTML / GL. Times in ms, pool in MiB. GPU process is CPU time in that process, not VRAM or hardware time.

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-winter-1-dom | 46–48 | 727–774 | 409.92 | 83.55 | 0 | 5125 |
| qa-winter-2-gl | 43–43 | 22–35 | 113.19 | 74.66 | 4 | 24727 |

DOM had 0 of 1681 presented with missing content, including 0 of 646 during travel. Layers 727–774, median close 409.92 MiB.

GL had 2 of 12188 presented with missing content, including 0 of 4269 during travel. Layers 22–35, median close 113.19 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 46.99 / 380.71 | 8.10× | 46.99 / 373.55 | 7.95× | 26.50 / 4.20 | 32.30 / 10.00 | 21.15 / 2.58 | 15.04 / 3.20 | 0 / 1 |
| in | 41.92 / 318.45 | 7.60× | 41.92 / 314.18 | 7.49× | 34.30 / 5.00 | 42.90 / 11.90 | 23.88 / 3.09 | 10.92 / 2.81 | 0 / 0 |
| hold | 45.15 / 392.23 | 8.69× | 44.93 / 387.68 | 8.63× | 27.70 / 3.60 | 35.20 / 26.70 | 22.14 / 2.51 | 5.61 / 2.14 | 0 / 1 |
| out | 43.09 / 257.52 | 5.98× | 42.96 / 254.06 | 5.91× | 29.90 / 6.00 | 36.40 / 18.80 | 23.43 / 3.81 | 10.53 / 2.90 | 0 / 0 |
| wide again | 38.24 / 245.14 | 6.41× | 37.91 / 242.26 | 6.39× | 38.10 / 6.40 | 43.40 / 15.40 | 26.26 / 4.01 | 17.70 / 3.76 | 0 / 0 |

## B. Directed shows, camera and flight

The QA page uses the existing pose data for the portal and dancers. Doorway guests in the stall gag keep the doorway clip. Roles with attached cards, camera, reaching hand, costumes, KO animations or the Reeducate effect use their original HTML body while cast, excluded from the GL pass. The crossing stays in the sorted list, including its 140 ms squash. Its first overlay test put the turtle on top of the passing car. The Christmas tree made Quickdraw's east mark [10.95,5.05] unreachable from both paired entrances. The lobby QA page shifts both winter marks west by the same amount, to [6.15,5.65] and [8.55,5.35]. Both pass guestRoute from either entrance. The manual panel cue then played with two guests. The rainy marks are unchanged.

Run `$env:A36_EVENT='1'`, then `node roxy3d/tools/glfloor-tour.mjs edge qa-mirrorball gl` with the slug from each link below. For cloud set A36_RAIN=1 and select the rainy fight. The runner opens control-qa.html on 18782, requests the named event through Run event and waits for the real cast. Reeducate uses the separate button on a Yee wearer. The freeze keeps the original DOM writers active, then shows the paused HTML and GL worlds using the same poses. Each comparison is HTML above GL, reduced for review from 2560×1440 per half. Full native inputs stay in cache/a36. These are moment checks, not approval of entire performances. Some foreground overlaps differ where a short event overlay sits above the whole GL world. The cloud can cover a bystander and the Reeducate glow and body can appear over the claw. GL and HTML text, snow and animation phases can differ.

[mirrorball](NOTES-36-evidence/mirrorball.png) · [black-hole](NOTES-36-evidence/black-hole.png) · [infinity-foyer](NOTES-36-evidence/infinity-foyer.png) · [glyph-cascade](NOTES-36-evidence/glyph-cascade.png) · [marquee-photo](NOTES-36-evidence/marquee-photo.png) · [yee-vs-pepe](NOTES-36-evidence/yee-vs-pepe.png) · [cloud](NOTES-36-evidence/cloud.png) · [quickdraw](NOTES-36-evidence/quickdraw.png) · [restroom-gag](NOTES-36-evidence/restroom-gag.png) · [aristortle](NOTES-36-evidence/aristortle.png) · [reeducate](NOTES-36-evidence/reeducate.png)

Unset A36_EVENT and A36_RAIN. `edge qa-looks gl` checks the stage filter and captures [the wide contact sheet](NOTES-36-evidence/looks.png) left to right, then down. Off, After-hours mall, Pearl diffusion, Chrome & cyan, Pink halation, Miami dusk, Anamorphic neon, Star-filter glass, Curved CRT, VHS rental, Milk-glass pastels, Ultraviolet arcade, 35 mm midnight, Neon rain. The [director follow](NOTES-36-evidence/director.png) is a real guest with the director enabled. The page uses a single viewport canvas with its inverse camera transform refreshed on each draw.

**Flight handoff.** The QA lobby watches the existing flight canvas, hides its GL surfaces, skips world draws while it is displayed, then repaints before revealing the room. No transition script edits. The isolated A36 portable collection uses a local recording flag and a Lua timer, no bridge, socket or cut. Set A36_RECORD=1 before preparing the 60 profile and running `60 qa-flight gl`. The untracked Christmas flight pack was copied byte-for-byte from the standby checkout, with both hashes checked. The first test timeout of 50 s was too short for the 1600-frame, 30 fps video and final hold. The repeat passed with an 85 s timeout. Draw count held at 1089 across a 1.6 s in-flight check with the canvas hidden, then reached 1239 within 2.4 s after the return. No context loss or runtime exception. Local clip for Claude in standby-rewrite, `cache/a36/obs/recordings/2026-12-15 03-04-20.mkv` (2560×1440, 60 fps, 63.70 s). Decoded at five-second intervals and [twice a second through the last six seconds](NOTES-36-evidence/return.png). The lobby came back populated. This tests the page handoff, not an actual live cut.
