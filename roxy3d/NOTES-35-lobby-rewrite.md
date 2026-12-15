# Lobby rewrite phase 3 | 15 Dec 2026

## A. Starting profile on 0a3603d5

| System by wide count | Wide layers | Close layers | Wide / close MiB with identifiable tile labels |
|---|---:|---:|---|
| Prop and rain sheets, frame clips | 66 | 84 | no dedicated allocator label |
| Poll hardware and image children | 20 | 20 | 4.81 / 4.81 block images, attribution approximate |
| Street marquee lettering | 19 | 19 | 0.84 / 1.97 |
| Prop lights, TV, fixtures, highlights | 15 | 15 | 2.41 / 1.75 |
| Items pack, menus, searchlights, birds | 14 | 13 | grouped into unnamed DIVs with other work, 31.80 / 30.63 total |
| Root, camera, anonymous and other surfaces | 11 | 10 | no separate total |
| Weather, sky, life layers | 9 | 9 | 7.65 / 9.16 |
| Poster and LED signs | 6 | 6 | 0.63 / 7.70 poster |
| Poll picture | 5 | 1 | 0.47 / 43.03, plus 1.41 / 31.38 for synthesized clips shared with other systems |
| Plate loop, foreground and GL | 4 | 4 | 39.14 / 39.14 foreground |
| Speech and floaters | 3 | 3 | 33.67 / 38.13 |
| Door sheets, NPCs and door glow | 2 | 3 | no label / 3.80 |
| Traffic | 0 | 7 | 4.48 / 4.22 including retained tiles |
| **Total** | **174** | **194** | **127.38 / 221.83** |

LayerTree snapshots are at the start of wide and hold1 of the memory replay. The dumps come later in each window and include retained tiles. Labels are not exclusive. No separate event or look layers were identified with automatic events and the look director off. PipelineReporter exposed **52 missing reports, all needs-raster**. Approaches 2, 4, 6, third hold 2, third return 38. The flag is frame-wide. It has no layer ID. Neither a retained allocation nor a layer count proves a specific layer caused a miss.

| Cost in the profiled 13,074 callbacks | Total ms | ms per callback |
|---|---:|---:|
| Main thread animation callbacks inclusive | 10063 | 0.770 |
| Layerize | 6134 | 0.469 |
| Paint | 5459 | 0.418 |
| Style and layout tree update | 4190 | 0.320 |
| PrePaint | 1053 | 0.081 |
| GL draw, actor, drawBody, quad, bufferData, clear, sampled self sum | 1210 | 0.093 |
| drawFigure including hidden body updates | 679 | 0.052 |
| frame self | 279 | 0.021 |
| stepPlan and blockedAhead | 155 | 0.012 |
| showNames and nameRank | 131 | 0.010 |
| LED drawImage | 128 | 0.010 |
| layoutStatic for speech | 89 | 0.007 |
| Items sheet cell | 58 | 0.004 |
| TimerFire inclusive | 54 | 0.004 |
| GPU main, raster worker | 5054 | 0.387 |
| GPU main, raster decoder, nested | 2352 | 0.180 |
| GPU main, WebGL | 1373 | 0.105 |
| Viz compositor thread tasks | 11019 | 0.843 |

One completed Edge profile with the job 34 tour and real chat. The first attempt filled the trace buffer and was discarded. CPU samples every 500 µs, GPU and task time from trace durations (thread time where available, elapsed otherwise). Nested measures overlap. The JS sampler assigned much of the time to native program work. The poll driver was outside the top 25 self samples. Hidden style writes are a subset of drawFigure. Compositing and raster work beyond WebGL dominate. No 95 ms return recurrence. Return callback maxima were 8, 11 and 8.5 ms, main frame gaps 7.88, 10.58 and 8.56 ms. The GPU had a 51 ms end-raster flush. Profile rates differed substantially from job 34. Use contemporaneous unprofiled pairs for decisions.

**Order.** Remove hidden body writes and move the largest sheet group first, sharing its sprite machinery with NPCs and door leaves. Follow with hardware, marquee, other artwork and traffic. Retain the matched plate and light video, poll text, speech, final weather, look and event overlays. Compare native crops and measure each group.

Reproduce with the [job 34 setup](NOTES-34-lobby-rewrite.md#reproduction), the job 35 TIMING claim and `$env:A35='1'`. Run `node roxy3d/tools/glfloor-tour.mjs edge qa-profile gl` then `node roxy3d/tools/glfloor-profile.mjs`. Raw traces, dumps and profiles stay in cache/a35.

## B. First group, sheets and bodies

The renderer takes frame indices, poses, door clips and brightness from the simulation. It keeps existing HTML for fallback and skips hidden body, attachment and sheet style updates while GL is active. The front entrance leaves use textures repainted only on angle change. The cat, wet prints, small splashes, prop loops including rain, steam, claw and door shots sort with the crowd. 53 sheet textures added 348.7 MiB before buffers in the measured GL visit. This is separate from the tile pool and job 34's fixed textures.

[Street](NOTES-35-evidence/sheets-street.png), [roof](NOTES-35-evidence/sheets-roof.png), [counter](NOTES-35-evidence/sheets-counter.png), [screen door](NOTES-35-evidence/depth-screen.png), [stall](NOTES-35-evidence/depth-stall.png). Native crops, HTML above GL. The QA freeze alone keeps the hidden DOM updating. The two doorway captures caught real entries with the leaf in front and the entrant confined to the opening. The screen entrant has a small difference along the lower edge. Hard polygon clipping, sprite filtering and glass edges still differ. The wet ring phase and the apparent color through the left glass differ in the street crop. No claim of identical pixels.

### Running Edge pairs

HTML / GL. First wide, three approaches, three holds, three returns and three wide recoveries. Main and GPU are ms per callback. Missing here counts distinct fully presented sequences. The raw report count includes other states.

| Group | View | Callbacks/s | Presented/s | Main | GPU |
|---|---|---:|---:|---:|---:|
| Sheets | Wide | 76.72 / 180.28 | 76.05 / 179.12 | 12.89 / 5.46 | 8.18 / 4.28 |
| Sheets | In | 64.82 / 180.99 | 63.63 / 179.13 | 15.30 / 5.45 | 8.73 / 3.34 |
| Sheets | Hold | 71.12 / 231.96 | 71.12 / 228.96 | 13.96 / 4.24 | 4.60 / 2.52 |
| Sheets | Out | 67.98 / 202.85 | 66.65 / 202.31 | 14.69 / 4.86 | 8.33 / 2.94 |
| Sheets | Wide again | 61.67 / 155.46 | 61.23 / 154.24 | 16.14 / 6.34 | 10.94 / 4.37 |

Sheets had 315–365 / 74–104 layers, 342.02 / 183.20 MiB at close, 45 of 2641 / 5 of 7404 presented with missing content, 109 / 11 raw. GL's worst callback (84.9 ms) was back at wide. Worst return was 12.3 ms. [Timing](NOTES-35-evidence/qa-sheets-windows.csv) and [memory](NOTES-35-evidence/qa-sheets-tiles.csv).

### Second group, signs, street and poll

The draw list now includes vehicle slices (also the open set), roof loops, lamps, signals, spray, road wake and police lights, the wet-floor sign, pigeons and gnome, searchlights, haze, window TV, menus, painted news face, changing prop lights, entrance neon, WC indicator, LED faces, movie posters, J6 release stickers and the marquee. The marquee shares one high-density canvas across the original 19 depth intervals. Failed poster fetches leave the original HTML visible. The Dear Leader body was already in the fixed pack. The rain sheets moved in the first group. The original loop, final rain video, rain shaders, small window and street overlays, speech, events and filters remain separate.

The original poll driver still owns the timeline. A change observer forwards visibility and sheet pose outside the draw loop. Motion bands and additive projector pieces enter the GL sort. The lowered cloth is a single 504×576 backing for the HTML poll picture. A packed RGBA texture holds the four native coverage masks to clip GL sprites including at the frame. The picture, timer and cards remain live HTML.

| View | Callbacks/s | Presented/s | Main | GPU |
|---|---:|---:|---:|---:|
| Wide | 77.47 / 400.31 | 77.64 / 396.15 | 12.79 / 2.46 | 7.92 / 2.66 |
| In | 66.50 / 361.22 | 65.57 / 352.30 | 14.98 / 2.72 | 7.98 / 2.27 |
| Hold | 69.48 / 458.36 | 69.15 / 452.47 | 14.33 / 2.15 | 4.74 / 1.78 |
| Out | 66.84 / 382.69 | 66.58 / 375.64 | 14.97 / 2.58 | 7.66 / 2.36 |
| Wide again | 59.08 / 268.87 | 58.97 / 262.43 | 16.89 / 3.67 | 11.49 / 3.56 |

305–365 / 30–36 layers, 323.34 / 127.36 MiB at close, 24 of 2628 / 2 of 14284 presented with missing content, 55 / 6 raw. Both GL misses on approach. [Timing](NOTES-35-evidence/qa-art-windows.csv) and [memory](NOTES-35-evidence/qa-art-tiles.csv). This intermediate visit preceded the gnome head, alternate pavement, LED state and marquee fit corrections. Scenery storage was 697.7 MiB, excluding browser image caches, backing canvases and driver overhead.

Frozen real-chat checks, HTML on top. [Bus, lights and rain](NOTES-35-evidence/art-bus.png), [roof and beams](NOTES-35-evidence/art-sky.png), [J6 stickers and poll](NOTES-35-evidence/art-poster.png), [LEDs and movie frames](NOTES-35-evidence/art-signs.png), [board and glass](NOTES-35-evidence/art-marquee.png), [cloth in motion](NOTES-35-evidence/roll-cloth.png), [TV and alternate menu check](NOTES-35-evidence/roll-counter.png). Early freeze tests could cross a wall-clock menu boundary. The roll capture locks Date.now too. The screen retracts at the same angle and height, with some difference at the band joins. Mipmaps softened the LED dots and lettering at wide, so only poster images keep them. The gnome was behind guests at both sampled positions. The cat was occluded near the entrance. A separate clear view is still needed.

### Speech and camera follow-up

Give moving speech its own transform surfaces and stop invalidating the inherited canopy opacity on every fade step. The GL draw still gets each fade step. This run also includes the texture filtering corrections above.

| View | Callbacks/s | Presented/s | Main | GPU |
|---|---:|---:|---:|---:|
| Wide | 85.37 / 562.18 | 85.54 / 502.87 | 11.57 / 1.75 | 15.12 / 2.45 |
| In | 74.34 / 451.70 | 73.02 / 440.78 | 13.33 / 2.17 | 15.35 / 1.92 |
| Hold | 82.15 / 499.01 | 81.71 / 484.24 | 12.03 / 1.97 | 11.21 / 1.78 |
| Out | 80.82 / 424.21 | 79.63 / 418.08 | 12.26 / 2.32 | 13.84 / 2.01 |
| Wide again | 71.41 / 343.99 | 71.41 / 338.11 | 13.87 / 2.86 | 18.02 / 2.42 |

321–368 / 31–43 layers, 303.74 / 128.25 MiB close, 42 of 3054 / 4 of 16875 presented incomplete, 91 / 8 raw. [Timing](NOTES-35-evidence/qa-speech-windows.csv) and [memory](NOTES-35-evidence/qa-speech-tiles.csv). The GL visit had fewer walkers (41–43 vs 54–55) and the control's GPU time rose. Keep the change for the smaller repaint area and test again in the complete series. The layer dump showed residual neon dips, glint, doorway light, three HTML posters and a large scroll strip.

### Street overlays and poster upload

The class changes from the life and bus timers drive window, dog, glint and neon transitions outside the GL frame. The warm door spill uses its own fading quad. A fresh CORS request avoids reusing an opaque poster response. All three movie faces were resident on this GL visit. Corrected the gnome's head height to use the atlas's top-only padding. Scenery storage was 738,450,148 bytes (704.2 MiB), including the hold mask and estimated poster mip levels. Together with the fixed textures from job 34 that's roughly 948 MiB before render targets, duplicate browser images, decoders, staging canvases and driver overhead. This is a material memory trade for reducing tile churn. The 2× sheets remain at their original resolution.

[Window checks](NOTES-35-evidence/facade-shop.png), [roof](NOTES-35-evidence/facade-sky.png), [gnome](NOTES-35-evidence/life-corner.png), [front glass](NOTES-35-evidence/life-glass.png), [cat behind the right glass](NOTES-35-evidence/facade-cat.png) and [clear sleeping cat from the earlier bus visit](NOTES-35-evidence/sleep.png). The life-only freeze chooses existing gnome and cat spots while keeping the real crowd. A dog silhouette on the TV sill is less visible in GL in the shop pair. The fades use approximate easing and the glint has an independent phase. The crew at the counter, card animations, emote frames and glass silhouettes do not match pixel for pixel. Nobody was added to force a shot. The normal session and both freezes had real chat and recovered to HTML on forced context loss in the freezes.

[Timing](NOTES-35-evidence/qa-street-windows.csv) and [memory](NOTES-35-evidence/qa-street-tiles.csv). HTML / GL as above. Layer counts are snapshots at the ends of the windows. The p95 and worst columns measure callback gaps in ms.

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-street-1-dom | 51–55 | 319–361 | 309.62 | 64.94 | 61 | 6092 |
| qa-street-2-gl | 47–50 | 28–36 | 114.39 | 72.05 | 6 | 31219 |

DOM had 25 of 2696 presented with missing content, including 11 of 1014 during travel. Layers 319–361, median close 309.62 MiB.

GL had 3 of 15351 presented with missing content, including 2 of 6060 during travel. Layers 28–36, median close 114.39 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 77.85 / 371.57 | 4.77× | 77.68 / 367.40 | 4.73× | 15.90 / 4.10 | 37.00 / 9.10 | 12.69 / 2.65 | 7.63 / 2.44 | 0 / 0 |
| in | 67.97 / 396.26 | 5.83× | 66.78 / 388.00 | 5.81× | 23.50 / 3.80 | 31.90 / 14.80 | 14.62 / 2.48 | 7.71 / 2.07 | 4 / 2 |
| hold | 73.15 / 485.52 | 6.64× | 73.04 / 476.08 | 6.52× | 16.80 / 2.80 | 25.50 / 12.20 | 13.51 / 2.02 | 4.34 / 1.70 | 2 / 1 |
| out | 68.14 / 426.67 | 6.26× | 67.22 / 419.21 | 6.24× | 19.40 / 3.70 | 33.50 / 50.90 | 14.61 / 2.31 | 8.01 / 1.99 | 7 / 0 |
| wide again | 61.05 / 314.04 | 5.14× | 61.05 / 310.60 | 5.09× | 25.40 / 4.80 | 32.30 / 9.50 | 16.32 / 3.14 | 10.67 / 2.62 | 12 / 0 |

## C. First full-room gate on bf4179fb

[Full wide comparison](NOTES-35-evidence/room-wide.png) and [full 2.6× close comparison](NOTES-35-evidence/room-close.png), each a native 2560×1440 HTML frame above GL. Same paused room and camera. Name chips and speech are hidden only for frozen pictures. The close here follows a real walker, separate from the 3.97× poll hold in the tour. The TV label, neon, poll, signs, ticket counter and rain remain legible. Differences include the hard edges of some masked sprites, a few pixels of marquee type placement, the dog and some emote poses. No claim of identical motion or every depth crossing. The companion HTML view in a freeze uses the one-pane poll layout so the camera and crowd can stay fixed. All measured HTML controls have the original four panes.

[Per-window counts](NOTES-35-evidence/first-qa-windows.csv) and [tile pools](NOTES-35-evidence/first-qa-tiles.csv). Six Edge visits in HTML, GL, GL, HTML, HTML, GL order. One pair per cap in isolated portable OBS. Each visit uses a six-second wide and three cycles of 2.5 seconds in, three seconds close, 2.5 seconds out and three seconds recovering. Each has a separate replay for light memory dumps, including one close hold. Real chat varies across visits. A saved eight-option draft drives the poll. The normal film card animation continues. Automatic events, the camera director and looks are off.

Read each pair as HTML / GL. Rates use counts divided by actual marked time within a visit, then the median across visits. Ratios divide those medians. Main is renderer thread CPU and GPU process is CPU time in the browser's GPU process, both in ms per callback. GPU process time can span several threads. These are separate from physical GPU time and from OBS output FPS. P95 is the median window p95 callback gap and worst is the maximum gap in ms. Layers are end-of-window counts. Memory is the close tile pool in MiB. Presented counts deduplicate fully presented reports by source, tree and sequence within each window. Raw misses also include partial and dropped reports. The travel subtotal includes approaches and returns only.

### Edge

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-final-1-dom | 52–56 | 306–365 | 302.88 | 49.91 | 39 | 6124 |
| qa-final-2-gl | 50–53 | 27–38 | 111.11 | 70.23 | 2 | 32346 |
| qa-final-3-gl | 53–55 | 28–37 | 105.36 | 63.64 | 4 | 34380 |
| qa-final-4-dom | 53–55 | 306–352 | 260.23 | 63.90 | 18 | 6259 |
| qa-final-5-dom | 51–55 | 300–363 | 255.76 | 61.59 | 30 | 6265 |
| qa-final-6-gl | 53–55 | 28–38 | 102.70 | 60.81 | 4 | 34987 |

DOM had 38 of 8344 presented with missing content, including 9 of 3169 during travel. Layers 300–365, median close 260.23 MiB.

GL had 5 of 49807 presented with missing content, including 4 of 19260 during travel. Layers 27–38, median close 105.36 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 81.33 / 458.89 | 5.64× | 80.83 / 448.72 | 5.55× | 16.30 / 3.60 | 36.60 / 15.00 | 12.13 / 2.15 | 7.23 / 2.22 | 0 / 0 |
| in | 69.23 / 432.81 | 6.25× | 68.87 / 416.45 | 6.05× | 22.60 / 3.80 | 80.90 / 64.70 | 14.31 / 2.26 | 6.89 / 1.93 | 7 / 3 |
| hold | 74.98 / 532.22 | 7.10× | 74.65 / 519.12 | 6.95× | 17.40 / 2.80 | 28.90 / 14.50 | 13.20 / 1.84 | 4.17 / 1.65 | 6 / 0 |
| out | 70.60 / 446.81 | 6.33× | 70.07 / 436.96 | 6.24× | 19.50 / 3.50 | 31.80 / 33.20 | 14.09 / 2.20 | 7.09 / 1.95 | 2 / 1 |
| wide again | 63.65 / 329.07 | 5.17× | 63.65 / 325.86 | 5.12× | 24.00 / 4.80 | 38.20 / 38.70 | 15.56 / 2.98 | 10.19 / 2.39 | 23 / 1 |

### Portable OBS 30

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-30-1-dom | 47–55 | 319–352 | 409.33 | 59.35 | 6 | 2330 |
| qa-obs-30-2-gl | 55–55 | 30–40 | 104.50 | 62.03 | 2 | 2337 |

DOM had 3 of 1157 presented with missing content, including 3 of 449 during travel. Layers 319–352, median close 409.33 MiB.

GL had 1 of 1168 presented with missing content, including 1 of 450 during travel. Layers 30–40, median close 104.50 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 30.05 / 29.99 | 1.00× | 30.05 / 29.99 | 1.00× | 37.00 / 37.20 | 41.40 / 41.00 | 12.52 / 3.63 | 12.74 / 6.09 | 0 / 0 |
| in | 29.71 / 29.87 | 1.01× | 29.71 / 29.87 | 1.01× | 37.70 / 36.80 | 65.00 / 37.90 | 16.09 / 3.52 | 10.34 / 5.89 | 2 / 1 |
| hold | 30.06 / 30.05 | 1.00× | 30.06 / 30.16 | 1.00× | 36.40 / 36.10 | 45.30 / 38.30 | 14.24 / 3.22 | 6.39 / 4.99 | 0 / 0 |
| out | 29.75 / 29.89 | 1.00× | 29.89 / 29.89 | 1.00× | 37.40 / 36.30 | 41.10 / 38.40 | 15.32 / 3.53 | 10.29 / 5.42 | 1 / 0 |
| wide again | 28.77 / 29.93 | 1.04× | 28.22 / 29.49 | 1.04× | 47.20 / 36.20 | 71.80 / 79.00 | 19.46 / 4.24 | 15.78 / 6.25 | 0 / 0 |

### Portable OBS 60

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-60-1-dom | 47–54 | 303–368 | 424.23 | 92.23 | 4 | 4228 |
| qa-obs-60-2-gl | 54–55 | 28–39 | 107.03 | 63.66 | 430 | 4683 |

DOM had 2 of 1876 presented with missing content, including 1 of 722 during travel. Layers 303–368, median close 424.23 MiB.

GL had 215 of 2341 presented with missing content, including 97 of 901 during travel. Layers 28–39, median close 107.03 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 50.52 / 59.96 | 1.19× | 50.52 / 59.96 | 1.19× | 34.80 / 20.00 | 39.80 / 23.50 | 12.67 / 2.86 | 13.52 / 4.16 | 0 / 0 |
| in | 45.58 / 60.10 | 1.32× | 45.84 / 60.10 | 1.31× | 36.20 / 20.00 | 52.40 / 23.40 | 15.77 / 3.16 | 10.61 / 3.88 | 1 / 97 |
| hold | 58.92 / 59.96 | 1.02× | 59.03 / 60.07 | 1.02× | 20.00 / 19.60 | 34.40 / 22.70 | 14.16 / 2.81 | 4.79 / 3.57 | 0 / 118 |
| out | 49.47 / 59.90 | 1.21× | 49.47 / 59.77 | 1.21× | 33.80 / 19.70 | 39.70 / 40.50 | 15.33 / 3.44 | 9.66 / 3.89 | 0 / 0 |
| wide again | 35.29 / 59.94 | 1.70× | 34.96 / 59.83 | 1.71× | 38.80 / 19.90 | 52.80 / 25.90 | 17.61 / 4.11 | 19.57 / 4.53 | 1 / 0 |

### Portable OBS unlimited

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-unlimited-1-dom | 52–56 | 307–357 | 356.45 | 60.64 | 298 | 6976 |
| qa-obs-unlimited-2-gl | 54–56 | 27–34 | 108.73 | 66.31 | 3520 | 25733 |

DOM had 121 of 2834 presented with missing content, including 83 of 1057 during travel. Layers 307–357, median close 356.45 MiB.

GL had 1756 of 12807 presented with missing content, including 593 of 4950 during travel. Layers 27–34, median close 108.73 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 86.44 / 291.19 | 3.37× | 86.44 / 290.86 | 3.36× | 15.30 / 5.70 | 30.50 / 11.70 | 11.37 / 3.37 | 15.40 / 4.83 | 0 / 0 |
| in | 69.74 / 326.06 | 4.68× | 69.47 / 324.07 | 4.66× | 24.10 / 5.20 | 42.00 / 12.90 | 14.13 / 3.01 | 18.10 / 4.09 | 83 / 593 |
| hold | 74.78 / 432.68 | 5.79× | 74.56 / 430.02 | 5.77× | 17.90 / 3.60 | 30.30 / 45.20 | 13.25 / 2.27 | 12.16 / 3.20 | 38 / 1163 |
| out | 70.07 / 336.56 | 4.80× | 70.07 / 334.97 | 4.78× | 18.00 / 4.70 | 33.80 / 11.70 | 14.11 / 2.92 | 17.57 / 3.92 | 0 / 0 |
| wide again | 64.84 / 248.73 | 3.84× | 64.18 / 247.95 | 3.86× | 25.10 / 6.20 | 34.80 / 13.40 | 14.66 / 3.96 | 27.00 / 5.14 | 0 / 0 |

**First result.** The 2× headroom condition passes in all five views. [Native poll header at the close hold](NOTES-35-evidence/hold-poll.png), separate memory replays. The oversampled single picture is sharp and free of the four-pane seam here. The other targets still fail. The 30 visit reached 40 layers. The wide recovery still costs over 2.5 ms. OBS showed large sustained missing-content bursts in approaches and holds despite much lower close tile usage. At 60, the second approach and hold had 90 consecutive incomplete presented frames. The third hold had another 90, lasting 1.5 s. The uncapped first hold had 622 from 1.58 s to the end. CEF only exposed the frame-wide flag. One possible source is the 1.5 s floating text animation in the camera world. Test that before concluding the poll is responsible.

The 30 visit's first cleanup attempt refused the new window title because the helper still expected A34. The corrected helper verified the A35 title and exact portable PID and closed it before the next rate. The timing windows and memory replay were already complete. No owner OBS was used.

### Follow-up on the sustained OBS misses

Some 60 fps bursts spanned 90 consecutive frames, the lifetime of a 1.5 s floating label. The short ticket toss also generated a camera-world animation and the blanket item rule could hide its sprite. Replaced both in GL mode with one screen-sized transparent surface above the rain and below speech. Its transform cancels the camera, with glyphs rasterized at the current stage × DPR × zoom and the original 2× tickets. Flights follow the original control points, easing and lifetimes. Culling keeps offscreen effects out of the paint path. This adds 14.1 MiB per full-size color buffer at 2560×1440, with actual buffering up to the browser. The canvas approximates the CSS text shadow.

[Popcorn reaction](NOTES-35-evidence/fx-counter.png) from the same paused room, original above candidate. I raised the canvas baseline two logical pixels after this check. The first 60 fps diagnostic (GL only, before that baseline adjustment) had 0 raw missing reports in all 13 windows, down from 430 in the first full gate. The change is evidence for an offscreen animation issue, without a layer ID in the CEF reports to prove causality. For the paired Edge measurement after this group, the first two visits of the fresh full gate form the pair.

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-final-1-dom | 55–55 | 307–371 | 318.43 | 46.02 | 54 | 6229 |
| qa-final-2-gl | 44–46 | 29–40 | 107.06 | 66.13 | 2 | 35220 |

DOM had 23 of 2781 presented with missing content, including 10 of 1058 during travel. Layers 307–371, median close 318.43 MiB.

GL had 1 of 16909 presented with missing content, including 0 of 6410 during travel. Layers 29–40, median close 107.06 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 79.67 / 579.47 | 7.27× | 79.01 / 517.84 | 6.55× | 16.80 / 2.70 | 25.40 / 8.50 | 12.42 / 1.70 | 8.63 / 2.42 | 0 / 1 |
| in | 70.64 / 452.61 | 6.41× | 70.11 / 439.42 | 6.27× | 22.00 / 3.50 | 27.40 / 13.80 | 14.03 / 2.17 | 7.05 / 2.02 | 4 / 0 |
| hold | 73.92 / 498.91 | 6.75× | 73.48 / 487.58 | 6.64× | 16.70 / 2.60 | 28.00 / 12.20 | 13.40 / 1.97 | 4.01 / 1.79 | 0 / 0 |
| out | 70.41 / 426.63 | 6.06× | 69.75 / 414.38 | 5.94× | 19.20 / 3.40 | 26.30 / 46.00 | 14.12 / 2.31 | 6.99 / 2.13 | 6 / 0 |
| wide again | 64.33 / 336.70 | 5.23× | 64.33 / 332.93 | 5.18× | 24.60 / 4.40 | 33.80 / 10.60 | 15.47 / 2.91 | 10.35 / 2.53 | 13 / 0 |

## Final gate on d311b6b9

**Partial.** All four configurations passed the zero-missing travel condition. Portable OBS passed 2× uncapped headroom in every view. The strict layer ceiling and main-thread condition failed. Keep the experiment opt-in.

| Test | GL result | Verdict |
|---|---|---|
| Under 40 layers | Edge 28–41, OBS 26–39 | Missed twice in 78 GL window samples, Edge visit 2 hold3 at 40 and visit 6 wide3 at 41 |
| Under 2.5 ms main per callback | Edge median by view 1.71–2.91 ms, uncapped OBS 2.39–4.97 | Missed, especially wide recovery. 49 of 78 GL windows at or above 2.5 ms across the four configurations |
| Zero missing during travel | 0 of 24,030 presented across all GL approaches and returns | Pass. One incomplete GL presentation at the initial Edge wide, none in 15,779 OBS presentations |
| At least 2× uncapped OBS | 2.72–4.93× callbacks, 2.72–4.81× full presentation | Pass in each view |
| Unchanged picture | Same framing and native assets, small differences documented above | No exact parity sign-off |

[Final wide](NOTES-35-evidence/last-wide.png), [final 2.6× close](NOTES-35-evidence/last-close.png), [poll lettering at 3.97×](NOTES-35-evidence/last-poll.png), [timing and flags](NOTES-35-evidence/qa-windows.csv), [separate memory replay](NOTES-35-evidence/qa-tiles.csv). HTML above GL as in the first gate. Mean absolute RGB differences on the two full native pairs were 0.76 and 2.90 levels out of 255 per channel, with 0.61% and 2.97% of pixels differing by more than 32 in any channel. Averages over static art can hide small local differences. The poll crop uses independent replays so posters can be at different scroll positions. Names and speech remain enabled for timing. No synthetic chat.

All 12 final visits completed without runtime exceptions or context losses. Forced loss in the freeze recovered to HTML. All three posters were in GL at every sampled window. One atlas entry was pending at 60 wide1 and one at uncapped out1. Each cleared by the following sample. This is separate from the compositor flag. The atlas did not fill. The scenery counter ranged from 704.2 to 712.3 MiB. Lower tile usage does not imply less total VRAM. The earlier 95 ms return did not recur. Worst GL callback gaps were 53.5 ms on Edge in2, 60.3 ms on 30 wide2, 55.4 ms on 60 out2 and 54.9 ms on uncapped hold2. Good averages still allow an occasional hitch.

The new surface eliminated the sustained misses in these visits. Crowd mix, timing and one pair per OBS setting limit causal claims. The final uncapped recovery is slower than the first gate but now reports 0 incomplete presentations. Next profile a busy return with many simultaneous reactions and speech, separate canvas clearing and text costs from compositor work and inspect the layer tree at a 40+ sample. Keep the native assets, the four depth tests and the zero-missing test. No production changes.

### Edge

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-final-1-dom | 55–55 | 307–371 | 318.43 | 46.02 | 54 | 6229 |
| qa-final-2-gl | 44–46 | 29–40 | 107.06 | 66.13 | 2 | 35220 |
| qa-final-3-gl | 40–41 | 28–36 | 105.47 | 63.72 | 0 | 36545 |
| qa-final-4-dom | 40–42 | 289–336 | 353.35 | 79.13 | 25 | 6654 |
| qa-final-5-dom | 40–42 | 284–353 | 307.80 | 62.51 | 26 | 6673 |
| qa-final-6-gl | 46–52 | 29–41 | 105.72 | 63.47 | 0 | 28936 |

DOM had 45 of 9038 presented with missing content, including 18 of 3431 during travel. Layers 284–371, median close 318.43 MiB.

GL had 1 of 48594 presented with missing content, including 0 of 18013 during travel. Layers 28–41, median close 105.72 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 83.46 / 574.13 | 6.88× | 82.96 / 517.84 | 6.24× | 15.20 / 2.70 | 25.40 / 8.70 | 11.85 / 1.71 | 8.39 / 2.37 | 0 / 1 |
| in | 77.83 / 380.41 | 4.89× | 77.27 / 370.57 | 4.80× | 21.40 / 4.20 | 28.40 / 53.50 | 12.74 / 2.57 | 6.92 / 2.06 | 7 / 0 |
| hold | 83.16 / 498.91 | 6.00× | 83.05 / 487.58 | 5.87× | 15.60 / 2.70 | 28.00 / 16.80 | 11.88 / 1.97 | 4.00 / 1.79 | 3 / 0 |
| out | 78.40 / 426.63 | 5.44× | 77.60 / 414.38 | 5.34× | 16.90 / 3.40 | 40.40 / 46.00 | 12.66 / 2.31 | 6.32 / 2.11 | 11 / 0 |
| wide again | 72.40 / 336.70 | 4.65× | 72.29 / 332.93 | 4.61× | 21.80 / 4.40 | 33.80 / 12.20 | 13.69 / 2.91 | 9.69 / 2.53 | 24 / 0 |

### Portable OBS 30

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-30-1-dom | 44–46 | 305–359 | 237.41 | 61.73 | 6 | 2339 |
| qa-obs-30-2-gl | 47–51 | 27–39 | 105.73 | 62.89 | 0 | 2339 |

DOM had 3 of 1168 presented with missing content, including 2 of 450 during travel. Layers 305–359, median close 237.41 MiB.

GL had 0 of 1169 presented with missing content, including 0 of 454 during travel. Layers 27–39, median close 105.73 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 30.05 / 29.92 | 1.00× | 30.05 / 29.92 | 1.00× | 36.20 / 36.60 | 38.80 / 39.60 | 10.86 / 3.38 | 11.13 / 5.93 | 0 / 0 |
| in | 30.05 / 30.16 | 1.00× | 29.92 / 30.16 | 1.01× | 35.70 / 36.30 | 39.50 / 38.70 | 15.57 / 3.31 | 9.11 / 5.70 | 0 / 0 |
| hold | 29.91 / 29.90 | 1.00× | 29.80 / 29.90 | 1.00× | 35.60 / 36.40 | 54.20 / 38.50 | 12.43 / 2.90 | 5.79 / 5.11 | 0 / 0 |
| out | 30.01 / 30.07 | 1.00× | 29.88 / 30.21 | 1.01× | 35.70 / 35.90 | 39.10 / 39.70 | 14.82 / 3.71 | 9.32 / 5.48 | 2 / 0 |
| wide again | 29.98 / 29.85 | 1.00× | 29.65 / 29.40 | 0.99× | 37.30 / 37.50 | 61.20 / 60.30 | 17.47 / 4.23 | 13.69 / 6.02 | 1 / 0 |

### Portable OBS 60

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-60-1-dom | 46–50 | 301–348 | 394.22 | 108.88 | 8 | 4425 |
| qa-obs-60-2-gl | 46–48 | 26–36 | 124.34 | 81.64 | 0 | 4695 |

DOM had 4 of 2076 presented with missing content, including 4 of 819 during travel. Layers 301–348, median close 394.22 MiB.

GL had 0 of 2347 presented with missing content, including 0 of 903 during travel. Layers 26–36, median close 124.34 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 57.23 / 60.06 | 1.05× | 57.06 / 60.06 | 1.05× | 23.50 / 19.10 | 40.50 / 22.10 | 11.41 / 1.98 | 10.08 / 3.98 | 0 / 0 |
| in | 52.74 / 59.99 | 1.14× | 52.74 / 59.99 | 1.14× | 34.20 / 19.40 | 44.40 / 25.10 | 13.86 / 2.81 | 8.64 / 3.79 | 4 / 0 |
| hold | 58.78 / 60.13 | 1.02× | 58.67 / 60.13 | 1.02× | 20.40 / 19.70 | 35.00 / 22.50 | 12.53 / 3.00 | 4.70 / 3.61 | 0 / 0 |
| out | 56.00 / 60.00 | 1.07× | 55.87 / 60.00 | 1.07× | 27.80 / 19.50 | 37.10 / 55.40 | 13.71 / 2.60 | 7.89 / 3.66 | 0 / 0 |
| wide again | 42.47 / 60.07 | 1.41× | 42.36 / 59.96 | 1.42× | 37.00 / 19.30 | 51.00 / 22.40 | 15.64 / 2.80 | 16.22 / 3.88 | 0 / 0 |

### Portable OBS unlimited

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-unlimited-1-dom | 45–45 | 297–347 | 309.88 | 57.81 | 231 | 7136 |
| qa-obs-unlimited-2-gl | 51–56 | 30–39 | 113.52 | 70.48 | 0 | 24767 |

DOM had 103 of 3001 presented with missing content, including 47 of 1111 during travel. Layers 297–347, median close 309.88 MiB.

GL had 0 of 12263 presented with missing content, including 0 of 4660 during travel. Layers 30–39, median close 113.52 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 83.57 / 412.42 | 4.93× | 83.24 / 400.76 | 4.81× | 16.70 / 3.90 | 23.10 / 9.50 | 11.64 / 2.39 | 17.71 / 4.01 | 0 / 0 |
| in | 71.94 / 335.37 | 4.66× | 72.07 / 333.11 | 4.62× | 22.60 / 5.60 | 44.80 / 11.40 | 13.76 / 2.94 | 16.59 / 3.94 | 45 / 0 |
| hold | 80.17 / 379.86 | 4.74× | 80.28 / 377.75 | 4.71× | 16.90 / 4.10 | 24.70 / 54.90 | 12.40 / 2.60 | 11.29 / 3.49 | 55 / 0 |
| out | 74.82 / 288.72 | 3.86× | 74.82 / 287.12 | 3.84× | 17.50 / 5.90 | 29.30 / 10.60 | 13.31 / 3.42 | 15.30 / 4.45 | 2 / 0 |
| wide again | 73.23 / 198.98 | 2.72× | 73.12 / 198.87 | 2.72× | 24.50 / 8.00 | 33.50 / 15.30 | 13.12 / 4.97 | 22.54 / 6.25 | 1 / 0 |

### Reproduction

Use the [job 34 setup](NOTES-34-lobby-rewrite.md#reproduction), the job 35 TIMING claim, the same private real poll draft and an isolated relay on 18781 and QA server on 18782. Leave A34_FIRST unset for a full series. With the working tree at the revision of interest, set `$env:A35='1'`. This uses cache/a35 and the dedicated portable A35 profile and collection. The guard checks for competing work, Blender and weekly usage before visits. Commands below omit the individual exit checks for readability. Stop if a command fails. Always close the exact QA instance in a finally block.

```powershell
node roxy3d/tools/glfloor-tour.mjs edge qa-freeze gl
node roxy3d/tools/glfloor-tour.mjs edge qa-depth gl gl
node roxy3d/tools/glfloor-tour.mjs edge qa-roll gl
node roxy3d/tools/glfloor-tour.mjs edge qa-life gl
node roxy3d/tools/glfloor-tour.mjs edge qa-reaction gl
node roxy3d/tools/glfloor-tour.mjs edge qa-final dom gl gl dom dom gl
foreach ($rate in @('30','60','unlimited')) {
  pwsh -NoProfile -File ./roxy3d/tools/glfloor-obs.ps1 $rate
  try { node roxy3d/tools/glfloor-tour.mjs $rate "qa-obs-$rate" dom gl }
  finally { pwsh -NoProfile -File ./roxy3d/tools/glfloor-obs.ps1 close }
}
node roxy3d/tools/glfloor-evidence.mjs qa
$env:A35_PRESENTED='1'
node roxy3d/tools/glfloor-table.mjs qa-final-1-dom qa-final-2-gl qa-final-3-gl qa-final-4-dom qa-final-5-dom qa-final-6-gl
foreach ($rate in @('30','60','unlimited')) {
  node roxy3d/tools/glfloor-table.mjs "qa-obs-$rate-1-dom" "qa-obs-$rate-2-gl"
}
```

For intermediate pairs use the group revision and `edge qa-street dom gl` (substitute sheets, art or speech), then `glfloor-evidence.mjs qa street`. Use the latest reducer with A35_PRESENTED=1 and A35_GROUP=street to read the matching CSV. Leave A35_GROUP unset for full gates. Raw traces, profiles, native input snapshots and browser state stay local. The frozen QA captures deliberately retain the original sprite controller and body updates behind the switch. The timed arms use the real renderer and unpaused clocks. The lobby's director, appearance presets, special events, winter packs and multi-hour memory behavior need separate coverage.
