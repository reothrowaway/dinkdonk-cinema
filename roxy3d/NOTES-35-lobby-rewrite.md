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
