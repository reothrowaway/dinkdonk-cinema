# Job 101 · Blizzard fall and ripples · 21 Dec 2026

Queues 122 and 123, `blizzard/101` in `standby-city`, based on `7bcfaae7`. Local review only. The pictures and measurement files below stay in the ignored [job101 folder](three/p82/out/job101/).

## Pictures

| View | Before | After | Comparison |
|---|---|---|---|
| Wide | [01](three/p82/out/job101/01-wide-before.png) | [01](three/p82/out/job101/01-wide-after.png) | [Same frame](three/p82/out/job101/01-wide-pair.png) |
| Sign at 4× | [02](three/p82/out/job101/02-sign-before.png) | [02](three/p82/out/job101/02-sign-after.png) | [Pair](three/p82/out/job101/02-sign-pair.png) · [Surface only](three/p82/out/job101/02-ripples.png) · [Owner crop](three/p82/out/job101/00-owner.png) |
| Shelter, street and drifts at 4× | [03](three/p82/out/job101/03-street-before.png) | [03](three/p82/out/job101/03-street-after.png) | [Pair](three/p82/out/job101/03-street-pair.png) |
| City at 0.14 | [05](three/p82/out/job101/05-city-before.png) | [05](three/p82/out/job101/05-city-after.png) | Blizzard |

[Motion strip](three/p82/out/job101/04-strip.png) · [0.00 s](three/p82/out/job101/04-motion-000.png) · [0.25 s](three/p82/out/job101/04-motion-250.png) · [0.50 s](three/p82/out/job101/04-motion-500.png) · [Lobby with speech](three/p82/out/job101/08-chat.png)

The full frames are 2560×1440. The pairs use the same camera, traffic, weather time and real cast within each shot. The strip takes the same 680×600 area of the wide frame each time. I held the room still and advanced the actual weather update in five 50 ms steps per interval. At the sign the gust crosses the lettering and thins toward the end. The cast and type stay readable at wide. Individual trails can cross the lettering at 4×.

## References and decisions

The [owner's wording on Google Images](https://www.google.com/search?tbm=isch&q=ah%20so%20the%20snow%20falling%20did%20change%3F%20can%20it%20be%20switched%20back%2C%20made%2050%25%20more%20instense%3F%20That%20does%20not%20just%20mean%20making%20it%2050%25%20more%20but%20also%20adding%20the%20streak%20or%20blur%20effect%20that%20it%20has%2C%20turbulence%2C%20etc) was inaccessible and image search was rate limited. I used direct sources and web searches for night storms and street lighting.

- [Matt Walter, Durham after dark](https://commons.wikimedia.org/wiki/File:Blizzard_of_2022_-_Flickr_-_matt.walter.jpg) and [Mark Friedman, streetlights at the start of a blizzard](https://flickr.com/photos/mark-friedman/55114632450/). I inspected the Durham photo and used the mix of grains and streaks described in the second photo. Kept the existing local lamp tint and dark gaps.
- [Buffalo, Main Street, 24 Dec 2022](https://commons.wikimedia.org/wiki/File:Main_Street_in_Cold_Spring,_Buffalo,_New_York_during_December_2022_blizzard_-_20221224_-_01.webm). I decoded frames at 1, 3, 6, 9, 13 and 16 seconds. Visibility changed dramatically in successive views. I used a moving front and quieter pockets, keeping the cinema visible through the strongest gust. [Toronto night walk](https://www.youtube.com/watch?v=F1i8xaeWKJc) provided additional context via its description.

In `shared/three-snow.js`, FALL returns to 1. LIT stays at .25 and AIR at .5. Three offsets per seed replace two, including the west roof. That is 68,304 → 102,456 candidate instances (+50%) before outdoor masking, occlusion and thinning. No additional seed storage or draw pass. The original points, camera, cutaway masks and world resolution stay intact. The distant City extension keeps its own shader and shares the weather inputs with the local volume.

A traveling wave accelerates the snow. A rolling displacement varies with depth and height. The projected derivative of both displacements controls the trail angle and stretch. Some flakes stay compact. The rest get a soft leading grain and a tapered tail. The visible increase varies with the gust.

## Surface check

One constant blend in `carved()` pulls the shaded snow toward a blue-gray midtone. The original color weight is .41, chosen after the .55 trial reduced visible contrast by only about 30%. Bare vent footings, the rim, side frost, relief geometry and packed road are unchanged.

For the surface comparison I hid only the falling strips in both versions. Display luma uses 0.2126 R + 0.7152 G + 0.0722 B on 8-bit RGB. Contrast is population standard deviation. Coordinates are x, y, width, height in the full PNG. The [measurement script](three/p82/out/job101/measure.mjs) also checks the changed pixels across each frame.

| Sample | Mean before → after | Contrast before → after | Reduction |
|---|---:|---:|---:|
| Sign 4×, 1600, 240, 900, 340 | 73.03 → 66.29 | 23.78 → 14.01 | 41.1% |
| Sign 4×, 1700, 800, 800, 380 | 64.80 → 61.86 | 22.81 → 12.20 | 46.5% |
| Sign 4×, all changed pixels | 61.08 → 61.42 | 25.16 → 13.88 | 44.8% |
| Wide, all changed pixels | 72.13 → 73.38 | 32.56 → 21.31 | 34.6% |
| Street 4×, all changed pixels | 116.86 → 114.38 | 21.22 → 13.83 | 34.8% |
| Packed road 4×, 70, 1080, 640, 300 | 71.24 → 71.24 | 22.55 → 22.55 | 0% |

These are surface readings. The brighter moving streaks raise the combined exterior brightness when a gust passes.

## Other weather

The original Snow and Snowstorm point shader, seed buffer and draw ranges are unchanged. I replayed each real scene four times in one frame, alternating the old and new carving shaders and streak meshes. The comparison kept the mesh and material IDs, camera and weather clock fixed. The Blizzard weight was zero for both presets. Each image has 3,686,400 pixels.

| Preset | Different pixels | Original vs original | Updated vs updated | Largest RGB channel difference |
|---|---:|---:|---:|---:|
| Snow [before](three/p82/out/job101/07-snow-before.png) · [after](three/p82/out/job101/07-snow-after.png) | 382 | 372 | 404 | 1 of 255 |
| Snowstorm [before](three/p82/out/job101/06-snowstorm-before.png) · [after](three/p82/out/job101/06-snowstorm-after.png) | 381 | 338 | 298 | 1 of 255 |

No visible change. The PNGs are not byte-identical. [Pixel results](three/p82/out/job101/pixel-results.json) include the second comparison. The first check with cloned materials gave larger differences of up to 23 levels. Replacing just the shader source in place eliminated those larger differences. The wide and 4× Blizzard pairs used clones, and the final City and preset checks used the in-place method.

The owner's relay was offline. The packaged relay ran on 18782, the isolated server on 18781 and the browser debug port on 18783. Both the server and page used real DGG with everyone admitted. The first sandbox browser disconnected before navigation. An early intercepted HTML test blocked the browser socket, so the accepted checks served a temporary local HTML file directly. The paired and verification runs logged zero console errors. The comparison images capture the WebGL canvas. The separate chat screenshot includes the speech layer.

## Uncapped Blizzard wide

One 30-second hold per version on the RTX 3050 laptop, muted headless Edge at 2560×1440, DPR 1. I used a local copy of [tour.mjs](three/p82/tour.mjs) with headless mode, hidden launch and output paths in job101. Flags were `B lobby 0 <tag> short wideonly profile lean shots`, with `EXTRA=morerain=6&director=0&streamhost=0`. Both runs loaded the actual cinema page with everyone=1 and fps=0. No comparison hooks. [Baseline](three/p82/out/job101/baseline.json) · [Final](three/p82/out/job101/final.json) · [Profiles and traces](three/p82/out/job101/profiles/) · [Final screenshot](three/p82/out/job101/final-wide.png).

| Version | GPU mean / p99 / max, ms | Estimated GPU at 30 / 60 | GL p99 / worst, ms | GL intervals over 33.3 ms | MHz | W | Peak board MiB | People at end |
|---|---|---|---|---:|---:|---:|---:|---:|
| Before | 17.21 / 18.55 / 20.41 | 51.6% / 103.3% | 34.4 / 38.5 | 21 | 1664 | 74.53 | 3233 | 40 |
| After | 17.58 / 18.43 / 18.76 | 52.7% / 105.5% | 19.4 / 36.4 | 1 | 1659 | 74.63 | 3268 | 46 |

Both reported power limiting (0x4), near the 75 W reference. Mean GPU cost rose 0.37 ms (+2.1%). Peak board memory rose 35 MiB across different crowds. The 1,743 and 1,706 GPU timer samples estimate a comfortable average 30 fps budget on this GPU alone, with occasional longer draw intervals. Neither run fits a 16.7 ms average. One hold each cannot establish a pacing improvement or predict OBS load. No trace loss or console errors. One aborted bus image request during baseline loading returned HTTP 200 on recheck.

The dark rectangular roof northeast of the cinema in City view is visible in both versions. The existing city layout is outside this weather change. The final City pair used the exact 0.14 camera zoom. The temporary root QA page was removed. All recorded browser and QA service PIDs exited and ports 18781–18783 cleared. JavaScript syntax and Git whitespace checks passed. No commit, merge, package, live change or deployment.
