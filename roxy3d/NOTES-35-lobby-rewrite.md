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
