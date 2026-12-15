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

## C. Draw cost and memory

`$env:A36='1'` selects cache/a36. Use `node roxy3d/tools/glfloor-tour.mjs edge qa-profile gl` then `node --max-old-space-size=4096 roxy3d/tools/glfloor-recovery.mjs`. The first broad trace overflowed. The narrower capture with the larger buffer succeeded. Sampling the three *post-return* windows, after packing lights and switching to indexed drawing, before caching reactions, gave 3,628 callbacks in 9.006 s. ThreadTime was 2.044, 2.830 and 2.316 ms per callback. The CPU profile attributes 1,526 µs/callback to (program), 151 to idle, 148 to reactions, 131 to quad, 85 to draw, 34 to bindTexture and 30 to actor. These are sample estimates. (program) includes browser work and cannot be assigned to any one JS function. The trace and sampling overhead make the profile unsuitable for the gate.

- Reuse the two shared corners of every quad. Pack the steady winter lights together at 2× and retain their geometry. Skip their HTML frame work and loading the hidden static and loop images. Advance the GL LED writer at its 75 ms scroll step. Cache reaction lettering at or above the current device scale, rebuilding if it grows. The first soak found that ice and snowman exclamations tried to add a DOM class to a GL record. Both now pass an explicit style to both painters.
- `node roxy3d/tools/lobby-depth.mjs --bounds` and again with `--xmas` measure the union of nontransparent pixels across frames of the same sheet. Keep a transparent texel where available. Fifteen sheets per season save 74.04 MiB in rain and 75.93 MiB in winter. Trimming empty fixture rows reduces the winter allocation from 64 to 32.47 MiB. No changes to the art files, zoom, render scale, video or mip quality.
- The emote atlas formerly grew with cumulative arrivals. Warm a fresh atlas from the current cast at 3,000 rows of 4,096. Wait for pending uploads before retiring the old texture, reset pose references across generations and raise the next threshold for large casts. The overlap can cost another 85.3 MiB in GL plus a 64 MiB canvas backing. The HTML fallback still applies if the current cast alone overflows.

### Memory per process in MiB

`edge qa-memory gl` and `edge qa-memory dom` in **separate fresh browsers**, same test services. Use the GPU PID from CDP, sum the Windows dedicated GPU memory counters for that PID (nvidia-smi did not give usable per-process values here). Use the PID of a page timing mark for the renderer working set and private bytes. Samples six seconds into each view. [HTML](NOTES-36-evidence/qa-memory-dom.csv) and [GL](NOTES-36-evidence/qa-memory-gl.csv) with 44–52 walkers.

| View | GPU dedicated HTML / GL | GL delta | Renderer working set HTML / GL | Private HTML / GL |
|---|---:|---:|---:|---:|
| Wide | 2979.33 / 2315.61 | −663.72 | 918.52 / 708.32 | 480.68 / 386.96 |
| Close | 3231.58 / 2521.15 | −710.43 | 922.98 / 692.48 | 484.61 / 377.56 |
| Return | 3315.12 / 2516.37 | −798.75 | 928.57 / 724.73 | 494.11 / 410.00 |

An earlier HTML→GL sequence **in one Edge process**, before skipping hidden image loads and caching lettering, read 3075 / 4398, 2978 / 4580 and 3223 / 4526 MiB respectively. This includes browser allocations carried across page loads. Changes in code, load order and cast prevent attributing the difference to any one cause. Budget for transient memory on a switch. These are isolated browser measurements, without the owner's OBS recording or movie decode.

### Thirty-minute Christmas run

[Samples](NOTES-36-evidence/qa-soak-gl.csv) from `edge qa-soak gl`. A preliminary attempt enabled the local director while the shared server still had automatic follows off. The corrected run set both, checked server state and checked local switches every minute. Automatic events and real chat were on, filters off, poll shut. Fifteen seconds of trace per minute, 450.158 s observed, with 30 memory and layer snapshots. Peaks and event names track the intervening time too. During 27 intervals the camera exceeded 1.1×. Marquee Photo, Infinity Foyer, Black Hole and Mirrorball appeared. 13–39 walkers.

- 166,432 callbacks, 160,614 distinct presented frames, **13 presented with missing content**. 290–470 callbacks/s, 289–414 presented/s. Weighted CPU time 2.66 ms main and 2.94 ms GPU process per callback. Main ranged from 2.114 to 3.379, missing the 2.5 ms goal. 20–32 layers sampled. No runtime or console errors, spontaneous context losses or fallbacks.
- Four atlas swaps, 716–2,864 rows sampled, ending at 1,790. GPU dedicated 2,333–2,528 MiB, renderer working set 666–852 MiB. The first and last five samples averaged 2,350→2,447 MiB dedicated, 723→794 MiB working set and 471→582 MiB private. The working set was around 670 until minute 24, then stepped up near the third repack. The fourth repack saw a decrease. No evidence of runaway atlas fill, but **no-growth remains unproven**. Recheck retained memory over more cycles before promotion.
- Repeated the part A freeze and forced loss in both seasons after trimming. The same-season HTML page recovered without errors. Christmas mean channel difference 0.72 wide and 1.35 close, 0.34% and 1.22% over 32 in any channel. Rain 0.64 and 1.90, 0.44% and 1.75%. Native comparisons in cache/a36/full-{winter,rain}-{wide,close}.png. Small pose and lettering differences remain. Winter scenery reported 928,657,164 texture bytes.

## D. Christmas gate

Tested the corrected poll stacking over d4dc08bf on 15 Dec 2026 in standby-rewrite. QA only. Same local room and packaged real DGG relay on 18782 and 18781, `?everyone=1`, Christmas default, 2560×1440, RTX 3050 Laptop, original 3840×2160 loop and eight-option poll. Director, automatic events and filters off for the poll tours. Each visit uses three in/hold/out/recovery cycles and a separate memory replay. Real casts change over time. Capped OBS readings are from the Chromium source. Presented counts are distinct full-presentation reports in the trace, not encoded output frames. A missing flag on a presented sequence counts once. Raw misses also include incomplete or dropped reports. A clear trace cannot prove every pixel was right.

[156 windows](NOTES-36-evidence/qa-windows.csv) and [48 tile samples](NOTES-36-evidence/qa-tiles.csv). Rates combine the windows per view for each visit and use the median visit in Edge. P95 is the median window p95, worst is the longest callback gap. Times in ms, main and GPU process are CPU time per callback. Tile pools in MiB. All pairs are **HTML / GL**. Layer counts are snapshots at window ends.

**Picture correction.** On the first independent 3.97× captures the fixed winter garland crossed the poll cards. The old 1400 foreground sat above the lowered poll (1391/1392). The depth maps and hold bands overlapped in 9,608 native pixels, all but four of them at depths behind the corresponding cloth band. Move the static image to 1390, retain the four-channel cloth mask on the moving canvas at 1401. The rainy foreground had no overlap with the hold bands. Remaining approximation at four edge texels. Checked the [corrected close poll](NOTES-36-evidence/gl-poll.png), repeated forced loss and the Christmas freeze, and reran the entire gate. [Wide](NOTES-36-evidence/final-wide.png) and [2.6× close](NOTES-36-evidence/final-close.png) show HTML above GL, half size for review. Mean native channel differences 0.74 and 1.68 of 255, 0.38% and 1.76% over 32 in any channel. The initial part A comparisons predate this change. The part C soak had the poll closed.

**Result.** GL in portable OBS had zero raw misses and zero incomplete presentations in 11,563 presented sequences, including 4,379 during moves. Uncapped GL presented 4.88–6.49× HTML, including 155.23/s on wide recovery. The 30 and 60 visits averaged near their targets, but a zoom-in callback gap reached 78.3 and 98.9 ms respectively. The uncapped recovery had a 69 ms gap. Edge had 61 of 32,376 GL presentations incomplete, 25 of those during travel. 55 came from the last visit. The first gate before the stacking fix had only two of 30,953 in Edge and none in OBS. The casts, shots and raster load vary. The two series do not isolate the cause. No sampled GL count exceeded 36 layers in the final series. The 2.5 ms main-thread requirement failed in every aggregate gate view despite lower cost than HTML. Uncapped OBS used 3.99–6.38 ms main and 4.65–8.57 ms GPU process per callback. Keep opt-in.

### Edge, uncapped

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-final-1-dom | 54–56 | 748–797 | 469.73 | 104.69 | 0 | 4503 |
| qa-final-2-gl | 53–56 | 28–35 | 108.08 | 67.95 | 10 | 20232 |
| qa-final-3-gl | 51–55 | 25–36 | 104.39 | 64.89 | 2 | 23913 |
| qa-final-4-dom | 49–54 | 739–818 | 458.69 | 62.09 | 14 | 4681 |
| qa-final-5-dom | 55–56 | 741–787 | 416.92 | 51.36 | 17 | 4995 |
| qa-final-6-gl | 54–56 | 30–35 | 124.92 | 79.91 | 110 | 21338 |

DOM had 13 of 4564 presented with missing content, including 4 of 1755 during travel. Layers 739–818, median close 458.69 MiB.

GL had 61 of 32376 presented with missing content, including 25 of 12192 during travel. Layers 25–36, median close 108.08 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 42.48 / 269.86 | 6.35× | 42.48 / 268.69 | 6.32× | 28.40 / 5.90 | 95.60 / 54.30 | 23.41 / 3.65 | 17.32 / 3.47 | 0 / 1 |
| in | 37.61 / 278.61 | 7.41× | 37.61 / 274.22 | 7.29× | 36.60 / 6.20 | 47.60 / 16.80 | 26.65 / 3.53 | 13.31 / 2.78 | 1 / 16 |
| hold | 40.22 / 332.38 | 8.26× | 40.22 / 329.93 | 8.20× | 29.30 / 4.80 | 63.10 / 61.60 | 24.81 / 2.95 | 6.64 / 2.07 | 0 / 35 |
| out | 39.14 / 274.57 | 7.02× | 39.14 / 272.84 | 6.97× | 30.50 / 6.30 | 62.60 / 49.10 | 25.71 / 3.59 | 12.66 / 2.79 | 3 / 9 |
| wide again | 33.93 / 213.23 | 6.28× | 33.60 / 212.78 | 6.33× | 39.50 / 7.30 | 64.00 / 15.10 | 29.53 / 4.61 | 21.28 / 3.89 | 9 / 0 |

### Portable OBS, 30

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-30-1-dom | 53–56 | 752–807 | 510.73 | 111.40 | 85 | 2126 |
| qa-obs-30-2-gl | 55–56 | 22–34 | 124.98 | 83.08 | 0 | 2337 |

DOM had 40 of 945 presented with missing content, including 28 of 375 during travel. Layers 752–807, median close 510.73 MiB.

GL had 0 of 1168 presented with missing content, including 0 of 450 during travel. Layers 22–34, median close 124.98 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 24.78 / 29.95 | 1.21× | 24.95 / 29.95 | 1.20× | 66.50 / 36.50 | 69.90 / 38.60 | 26.72 / 3.67 | 18.90 / 6.09 | 0 / 0 |
| in | 24.59 / 29.93 | 1.22× | 24.72 / 29.93 | 1.21× | 67.30 / 37.70 | 71.10 / 78.30 | 30.46 / 4.49 | 14.27 / 5.35 | 23 / 0 |
| hold | 28.28 / 29.93 | 1.06× | 28.06 / 29.93 | 1.07× | 59.00 / 36.50 | 77.00 / 38.10 | 28.59 / 3.79 | 7.39 / 4.44 | 2 / 0 |
| out | 24.84 / 29.94 | 1.20× | 24.84 / 29.94 | 1.20× | 64.90 / 36.90 | 77.80 / 40.30 | 29.76 / 5.05 | 14.22 / 5.62 | 5 / 0 |
| wide again | 18.51 / 30.05 | 1.62× | 18.07 / 29.71 | 1.64× | 75.50 / 37.90 | 96.50 / 39.00 | 34.22 / 5.38 | 28.48 / 6.79 | 10 / 0 |

### Portable OBS, 60

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-60-1-dom | 53–55 | 745–781 | 497.43 | 74.93 | 216 | 3530 |
| qa-obs-60-2-gl | 50–53 | 23–32 | 127.06 | 85.47 | 0 | 4680 |

DOM had 79 of 1162 presented with missing content, including 43 of 456 during travel. Layers 745–781, median close 497.43 MiB.

GL had 0 of 2338 presented with missing content, including 0 of 898 during travel. Layers 23–32, median close 127.06 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 28.11 / 59.96 | 2.13× | 27.95 / 59.96 | 2.15× | 49.30 / 19.30 | 53.80 / 24.00 | 25.68 / 2.78 | 27.58 / 4.76 | 0 / 0 |
| in | 29.81 / 59.45 | 1.99× | 29.81 / 59.59 | 2.00× | 51.30 / 19.80 | 72.40 / 98.90 | 28.91 / 3.60 | 18.99 / 4.34 | 33 / 0 |
| hold | 33.86 / 59.94 | 1.77× | 33.86 / 59.94 | 1.77× | 34.80 / 19.00 | 53.30 / 22.30 | 29.06 / 2.87 | 8.82 / 3.49 | 11 / 0 |
| out | 30.28 / 59.88 | 1.98× | 30.28 / 59.88 | 1.98× | 47.60 / 19.70 | 58.90 / 27.20 | 29.21 / 3.23 | 18.58 / 4.06 | 10 / 0 |
| wide again | 25.07 / 60.09 | 2.40× | 25.18 / 59.76 | 2.37× | 57.80 / 20.00 | 73.40 / 24.50 | 31.77 / 4.23 | 34.06 / 5.07 | 25 / 0 |

### Portable OBS, uncapped

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-unlimited-1-dom | 53–56 | 746–780 | 445.83 | 61.92 | 26 | 4826 |
| qa-obs-unlimited-2-gl | 55–55 | 27–34 | 103.55 | 64.80 | 0 | 16201 |

DOM had 9 of 1425 presented with missing content, including 0 of 544 during travel. Layers 746–780, median close 445.83 MiB.

GL had 0 of 8057 presented with missing content, including 0 of 3031 during travel. Layers 27–34, median close 103.55 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 40.57 / 236.74 | 5.84× | 40.57 / 233.08 | 5.75× | 34.50 / 6.90 | 64.40 / 13.60 | 21.76 / 4.18 | 43.09 / 6.56 | 0 / 0 |
| in | 35.04 / 202.25 | 5.77× | 35.04 / 201.18 | 5.74× | 41.20 / 7.60 | 55.60 / 13.40 | 27.55 / 4.89 | 37.99 / 6.09 | 0 / 0 |
| hold | 37.99 / 247.62 | 6.52× | 37.99 / 246.62 | 6.49× | 31.50 / 6.20 | 53.80 / 14.10 | 26.31 / 3.99 | 23.47 / 4.65 | 2 / 0 |
| out | 36.82 / 202.24 | 5.49× | 36.82 / 201.97 | 5.48× | 34.40 / 7.90 | 51.70 / 13.30 | 26.59 / 4.89 | 34.83 / 6.07 | 0 / 0 |
| wide again | 31.82 / 155.23 | 4.88× | 31.82 / 155.23 | 4.88× | 48.90 / 9.90 | 60.80 / 69.00 | 28.31 / 6.38 | 57.31 / 8.57 | 7 / 0 |

### Busy room, uncapped portable OBS

With the poll up, director and auto events enabled, request Mirrorball through the same page command as Run event. The first attempt only caught the cue on GL. The monitor now waits for the event before enabling the shared room's automatic follows and starting each 55 s trace. Cast, shot and timing are independent. Peak zoom was 1.74× HTML and 3.00× GL. [HTML](NOTES-36-evidence/qa-busy-dom.csv) and [GL](NOTES-36-evidence/qa-busy-gl.csv) reached the same event with no console errors or context losses.

| Mode | Walkers at end | Callbacks/s | Presented/s | Main | GPU process | Layers at end | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| HTML | 49 | 36.84 | 36.82 | 24.33 | 47.31 | 739 | 0 / 2026 |
| GL | 48 | 219.64 | 217.93 | 4.48 | 6.84 | 26 | 0 / 11987 |

5.96× callbacks and 5.92× presented. Browser-source headroom only. No test with a live stream or the owner's movie decode.

### Repeat

Use the job 35 setup, the job 36 timing claim and `$env:A36='1'`. Clear A36_RAIN, A36_RECORD and A36_EVENT. Run `node roxy3d/tools/glfloor-tour.mjs edge qa-final dom gl gl dom dom gl`. For each rate 30, 60, unlimited, use the matching `glfloor-obs.ps1` profile, run `node roxy3d/tools/glfloor-tour.mjs <rate> qa-obs-<rate> dom gl` and close that isolated instance with `glfloor-obs.ps1 close`. Open a fresh unlimited profile for `unlimited qa-busy dom gl` and close it the same way. Run `node roxy3d/tools/glfloor-evidence.mjs qa` and set `$env:A35_PRESENTED='1'` for `glfloor-table.mjs` with the visit labels in each table. Public evidence is numeric and selected pictures. Raw traces and recordings stay in cache/a36.
