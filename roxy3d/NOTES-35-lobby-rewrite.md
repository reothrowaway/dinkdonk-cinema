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
