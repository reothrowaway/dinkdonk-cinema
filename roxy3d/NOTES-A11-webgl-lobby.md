# A11 · WebGL lobby, phase 2a

1 Dec 2026. Branch `experimental/webgl-lobby`, based on brief commit `06730db2`. Open `lobby-qa.html?everyone=1&glroom=1`. The QA page imports both GL scripts only when requested. Add `&glab=1` for `DD_GLAB.freeze(true|false)`, `view('dom'|'gl')` and `stats()`. The capture tool also uses `camera(x,y,z)` to change the framing of a frozen crowd.

## What draws the frame

The manifest supplies 41 whole occluders and 110 slices. The GL list registers all 151 placements, the plate, 14 wall tops and 35 placements from the merged packs. Each whole sliced parent fills seams at its lowest child depth. Each wall top samples the lit plate through its expanded footprint before the matching face. The 159 × 99 restroom side-wall slice uses two rectangles for its L-shaped trim. Front glass and the marquee follow the page's actual zoom opacity. Hidden pieces, including the disabled bridge board, follow their source's visibility.

One WebGL2 context draws the selected plate, wall geometry, emotes, contact shadows, tickets, concessions, hats and umbrella cells. It sorts by numeric CSS depth and breaks ties by tree order. Ordinary opaque indoor walkers enter the same draw list as the walls. Door clips, wet reflections, compound fades and moving CSS cells use GL-painted parts inside the original actor group. The shared emote atlas supplies ordinary bodies. CSS-driven sheets use the wearer's current cell and transform. Native animated PNGs and GIFs use their encoded frame delays and an independently clocked decoder.

The browser still composites multiple canvases. Each consecutive set of GL quads can share one bitmap until a native layer needs to paint. The presenter occupies the first quad's original stacking position. Additive layers retain their own blend with the backdrop. Changed bitmaps share a GL drawing buffer and copy to their destinations at 1:1 backing pixels. The camera, stage scale, device pixel ratio and local sprite scale determine the backing sizes, rounded up. A close-up samples the original textures again. Lost WebGL contexts return the view to the DOM.

### Remaining browser layers

- The additive light-loop and foreground-rain videos, procedural weather passes, sky lights, dry pavement repair, ground spill and reflections retain their current positions. The GL plate follows the page's base-versus-lit-still selection.
- Vehicles and their lights, roof water, prints, splashes, animated doors, sheets, street life, staff/NPC specials and timed-event props keep their existing HTML, SVG, video or canvas implementations.
- The projector, poll, LED signs, marquee lettering and bulb chases, posters, fixture overlays, menus, TV and jukebox effects retain their authored slots. Merged static art participates in the GL list.
- Names, bubbles, stickers, auras, pseudo-elements, room looks and HUD remain browser-painted. Rare variant cells use their actual CSS background position. Missing or pending assets and CSS-only item fallbacks keep the native rendering. The legacy DOM sources remain available for A/B, decode failure and room logic.

## Reproduce the comparison

Use the isolated worktree server on 18781 and the real DGG relay on 18784. The seed was the owner's authorized saved room from `../standby-perf60/cache/room-state-18781.json`. The relay remained connected during capture. Headless Edge used CDP on 18782, a 1920 × 1080 viewport and DPR 1. The source plate was 3840 × 2160 and the light video had decoded. The capture turned automatic events off and held the cinema filter off for both views. The A/B hook held room frames, CSS animations, video, independent rAF effects and incoming room events. The tool checked the figure IDs before and after each comparison. Chromium can continue animating native image pixels inside a frozen DOM.

```powershell
node roxy3d/tools/lobby-glab.mjs cache/a11/scored
node ../standby/roxy3d/qa-night/tools/gldiff.mjs cache/a11/scored/wide-dom.png cache/a11/scored/wide-aa.png
node ../standby/roxy3d/qa-night/tools/gldiff.mjs cache/a11/scored/wide-dom.png cache/a11/scored/wide-gl.png
node ../standby/roxy3d/qa-night/tools/gldiff.mjs cache/a11/scored/close-dom.png cache/a11/scored/close-aa.png
node ../standby/roxy3d/qa-night/tools/gldiff.mjs cache/a11/scored/close-dom.png cache/a11/scored/close-gl.png
```

The six original PNGs and `run.json` are local evidence under `cache/a11/scored/`. They include real chat. The runner records the default page, GL alone, both comparisons, console diagnostics and live renderer samples.

## Frozen-frame results

The same 52 chat walkers were present throughout the six captures. Both GL frames drew 59 emotes including staff and other figures, 51 item cards, 175 visible plate/prop placements and all 14 wall tops. The 359 submitted sprites included the contact shadows and the two-piece restroom trim. Forty figures shared the world draw list with the occluders. Edge reported the light video at ready state 4. A separate connection to the test relay received live MSG, JOIN and QUIT frames.

`gldiff` counts a pixel when any RGB channel exceeds the threshold. Screen coordinates below start at the upper left. Both views have 2,073,600 pixels.

| Camera | Comparison | Pixels differing at all | Pixels above 8/255 | Maximum |
|---|---|---:|---:|---:|
| Wide, 1× | DOM / DOM | 6,733 (0.32%) | 3,022 (0.146%) | 226 |
| Wide, 1× | DOM / GL | 214,810 (10.36%) | 9,694 (0.467%) | 221 |
| Close, 2.4× at (890, 575) | DOM / DOM | 14,832 (0.72%) | 10,399 (0.501%) | 219 |
| Close, 2.4× at (890, 575) | DOM / GL | 1,195,106 (57.63%) | 63,744 (3.074%) | 227 |

- Wide, the worst 64 × 64 cell was (1024, 448), with 1,240 pixels above threshold. It contains AlienPls moving between GSN and wcat. The same cell led A/A with 811 pixels. Across the image, 9,313 of the 9,694 above-threshold pixels lay inside DOM emote boxes. The second and third cells, (1152, 768) and (1024, 704), cover moving faces in the crowd and behind the marquee. The sign and rain remain in front of the figures in those crops.
- Close, the worst cell was (1408, 320), with 2,058 pixels above threshold around AlienPls. It also led A/A with 1,877. The next cells at (1664, 1024) and (1344, 832) contain SpeedLaugh and NOPERS among overlapping figures. Their silhouettes or expressions advance between samples. Native-image playback in Chromium and the GL decoder have independent start times. Matching CSS cells now handles Blink's interpolated offsets such as MiyanoHype's `calc(0% - 224px)`.
- Close, 43,828 of 63,744 above-threshold pixels lay inside emote boxes. The largest residual cell outside those boxes was (896, 320), with 922 pixels at the Dear Leader portrait. Its facial detail and lettering are sharper in the GL close-up. The register keys and wall edges show smaller sampling differences. The GL pass samples source textures at a 2.5-pixel backing density for this 2.4× camera, and the DOM compositor magnifies its own raster. The observed close-up difference includes both animation and art resampling.

### Renderer statistics

Eight live samples per settled camera, before the freeze. Times cover the renderer's JavaScript call, GL submission and bitmap presentation calls. Room simulation, final browser composition and OBS frame delivery fall outside that timer.

| Camera | Live sprites | GL draws per sampled frame | Median renderer ms (range) | Frozen input textures | Frozen bitmap surfaces | GL scratch color surface |
|---|---:|---:|---:|---:|---:|---:|
| Wide | 359–363 | 41–104 | 6.2 (5.1–9.9) | 199.68 MiB | 28.41 MiB | 16 MiB |
| Close | 366–367 | 49–110 | 8.85 (5.7–15.4) | 199.68 MiB | 128.20 MiB | 20 MiB |

Both frozen views had 122 bitmap presenters. Repainting only changed runs took 6 GL draws in the frozen wide view. Reframing the same scene took 359 draws in the close view. The texture estimate includes RGBA inputs, decoded animated textures and the shared 4096-square mipmapped atlas. Surface estimates use RGBA8 dimensions. Driver allocations, multisampling, video decoders, DOM caches and browser compositor storage are additional.

**Console and scope.** No new page exceptions or console errors. Default and A/B pages both reported the existing missing `roxy3d/fly/transition/transition-camera.json` (HTTP 404) and its idle-preparation warning. The default page loaded the 2× plate with zero GL presenters and no A/B hook. GL alone showed the GL view with no A/B hook. The comparison covers these two cameras and one live crowd. Door, vehicle, poll and event permutations and portable OBS frame timing await later phases.

The test server, relay and recorded Edge processes exited. Ports 18781, 18782 and 18784 had no listeners at handoff. The worktree had no room-state file before QA, and its temporary seed was removed.
