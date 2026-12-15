# Lobby rewrite | Astra 34

Experimental branch `experimental/lobby-rewrite`, based on 5ca4f015. See [the brief](ASTRA-34-lobby-rewrite-phase2.md), [Review taken](LOBBY-REWRITE-PLAN.md#review-taken-astra-job-33-14-dec-2026-notes-33-lobby-rewritemd) and [the original floor](NOTES-33-lobby-rewrite.md).

## Part A | Why the poll used so much tile memory

The 441.7 MiB label included several painted elements. Chrome's layer tree showed 252×288 hold layers and small projector layers. The four picture clips did not each have a dedicated layer. On the first close approach I changed one part at a time in the job 33 floor. These are exploratory Edge dumps at the close hold, in MiB, from the active provider identified by its plate. A previous HTML provider sometimes remained in the same process after a short warm-up, so these rows exclude it.

| Probe | Active pool | What it showed |
|---|---:|---|
| Original | 511.69 | 441.73 labeled poll-render-layer, 186 resources |
| All four picture bands invisible | 438.20 | 368.25 still labeled poll-render-layer. Text and posters alone cannot explain this. |
| One full picture over four holds | 311.23 | 241.28 left on the grouped layer. The header stayed sharp. |
| Four pictures, transform hint on hardware only | 262.84 | Hardware down to 4.73. Picture and synthesized clips now labeled separately, 115.41 and 72.75. |
| One picture, transform hint on both | 77.05 | The header blurred. Reject. |
| One picture, image hardware, no outer clip, live raster scale | 262.95 | 188.27 labeled picture even without the polygon. |
| One picture at 8× layout scale, inverse transform, image hardware | 128.92 | 16.22 picture, 34.88 clip, 4.73 hardware, sharp text. Selected. |
| Same at 12× | 219.38 | Clip alone cost 97.63. No reason to spend that here. |

**Diagnosis.** At the close zoom a single 252×288 box at 5.29 device pixels per stage pixel needs about 7.7 MiB of RGBA. Even all four at full size cannot account for 368 MiB. The allocations build up while the CSS camera changes raster scale. Separating the hardware and fixing its raster scale cuts those allocations. The picture and its polygon clip can accumulate their own versions as well. This points to scale retention across the spring, with some additional cost from the four copies. The trace labels cannot assign individual tiles to exact scales. The transparent soft-light descendant stayed in place for all selected runs.

**Change.** Keep HTML. For the lowered non-winter poll, copy the populated picture once at the original 223.68×134.3 parallelogram. Remove the internal seams. Use one fixed layout scale and cancel it around the upper-left corner. Leave CSS card animation running and keep the four z tests in the fragment shader. The four cloth holds and six additive projector pieces are independent images at their existing positions and z. They still blend against the room. No changes to the shared poll driver or art packs. This test takes a snapshot of the draft. It does not implement a live update mirror, the rolling sheet, winter fabric, or actors crossing the hardware outside the picture.

### Investigating the 114.6 ms return

In the saved job 33 final-6-gl out3 trace, BeginMainThreadFrame starts were 114.639 ms apart from 1,765.437 ms into the return. RequestMainThreadFrame paused for 111.220 ms, DrawFrame for 105.191 ms. The longest BeginFrame gap was only 18.614 ms. The compositor kept receiving frame opportunities. The page stopped producing new frames for this interval. There was no missing flag. The original trace lacks task stacks, so the exact cause remains unknown.

### Gate method

Use job 33's 2560×1440, DPR 1, out10t test with the 4K additive loop, 8 real draft options, everyone=1 and real DGG chat on the isolated 18781/18782 pair. The HTML control runs lobby-qa.html with the director off and four bands, each with 14 cards including wraps. The floor runs concepts/lobby-glfloor.html with one 14-card picture. The floor still has simplified paths and omits staff, speech, weather beyond the loop, moving props, traffic, events and filters. These results only measure the lower bound on renderer work.

Each fresh navigation gets 6 seconds wide, then three cycles of 2.5 seconds in, 3 seconds hold, 2.5 seconds out and 3 seconds wide. The spring keeps settling during the hold windows. Each timing trace uses blink.user_timing and disabled-by-default-devtools.timeline.frame. A separate single-cycle replay samples memory at wide, hold, out and wide again. Dumps and screenshots never enter the timing windows.

- The plan calls for at least 2× uncapped headroom against the same-session control, separately while settled and moving, and zero missing reports. Check both page callbacks and full presentation. Cap checks target the configured rate. No averaging wide with zooms to pass.
- Presented/s counts distinct (frame source, layer tree, sequence) tuples with STATE_PRESENTED_ALL in PipelineReporter, using the trace event start inside each window. Exclude partial and dropped reports. A single sequence can have more than one report. CEF sometimes attributes the reporting tree to a different process than the page. These are isolated browser reports, not a count of encoded video frames.
- All paired entries read HTML / floor. Gap p95 and worst are in ms. Main thread and GPU process are CPU ms per callback. Pool is the renderer's cc/tile_memory total in MiB at close, including any residual provider. Poll labels sum the active provider's poll-render, pscr and synthesized clip labels when identifiable. They can include other content and omit grouped work. Missing counts browser-wide has_missing_content flags. No missing reports cannot guarantee correct pixels.
- Per view, pool callback and presentation counts over actual elapsed time within each visit. Use the median visit rate for Edge and compute ratios from unrounded rates. Use median window p95, maximum gap and summed missing reports. See [timing windows](NOTES-34-evidence/windows.csv) and [memory samples](NOTES-34-evidence/tiles.csv).

### Poll text check

Native Edge pixels at the end of the first close memory replay. HTML control above the floor in each crop. The camera springs were at nearly the same zoom, with slightly different subpixel positions. The letter strokes and movie count remain distinct. The internal vertical join through the header is gone. This tests the building draft at this zoom and DPR. It does not cover every countdown, roll state or display scale.

![Header and title at the close hold](NOTES-34-evidence/header.png)

![Movie count at the close hold](NOTES-34-evidence/count.png)

### Headless Edge

Edge 159.0.4402.55, GPU raster enabled, ANGLE D3D11 on the RTX 3050 Laptop GPU. One series straddled local midnight on 14–15 Dec 2026. A missing weekly-usage reading stopped the guard before the sixth visit. Rechecked at 35% and resumed only that visit in a fresh headless profile, after an unmeasured HTML page supplied the poll. The five completed visits stand. The guard now retries an empty reading and still stops if it cannot verify usage.

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| final-1-dom | 53–55 | 311–359 | 302.40 | 48.73 | 69 | 6548 |
| final-2-gl | 47–55 | 24–25 | 125.16 | 55.20 | 0 | 103357 |
| final-3-gl | 55–55 | 24–25 | 125.16 | 55.20 | 0 | 101896 |
| final-4-dom | 54–55 | 332–381 | 345.24 | 75.78 | 36 | 6014 |
| final-5-dom | 46–55 | 316–366 | 381.72 | 79.13 | 35 | 6210 |
| final-6-gl | 55–55 | 24–25 | 125.16 | 55.20 | 0 | 101626 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 78.61 / 1938.81 | 24.66× | 78.61 / 700.96 | 8.92× | 16.20 / 0.70 | 26.80 / 3.90 | 12.55 / 0.49 | 8.07 / 1.21 | 0 / 0 |
| in | 69.12 / 1168.29 | 16.90× | 68.33 / 734.71 | 10.75× | 22.20 / 1.20 | 38.20 / 34.80 | 14.37 / 0.84 | 7.99 / 1.70 | 25 / 0 |
| hold | 74.79 / 1295.06 | 17.32× | 74.46 / 704.01 | 9.45× | 18.10 / 1.00 | 31.10 / 6.30 | 13.21 / 0.76 | 4.66 / 1.54 | 9 / 0 |
| out | 73.27 / 1109.78 | 15.15× | 72.74 / 727.60 | 10.00× | 16.80 / 1.20 | 75.40 / 95.70 | 13.58 / 0.89 | 7.71 / 1.73 | 18 / 0 |
| wide again | 63.82 / 1161.14 | 18.19× | 63.82 / 748.54 | 11.73× | 25.20 / 1.20 | 39.00 / 6.40 | 15.51 / 0.85 | 10.61 / 1.73 | 88 / 0 |

**Edge clears the rate and missing-content gate.** All three floor close samples were 125.156 MiB vs 510.50–511.69 before. Each had 55.203 MiB of poll and clip labels. The corrected floor had zero flags in 306,879 reports. HTML had 140 in 18,772. Wide again had 88 of the 140. The floor's lowest presentation ratio was 8.92×. Its expensive close hold in job 33 is much cheaper in this test.

**The return stall recurred.** The nine floor return maxima in visit order were 5.9, 42.2, 6.5 / 6.1, 3.7, 5.5 / 6.1, 2.8, 95.7 ms. In final-6-gl out3, 844.653 ms into the return, the main frame trace paused for 95.527 ms. RequestMainThreadFrame and DrawFrame paused for 95.992 and 96.326 ms. BeginFrame kept arriving with at most 18.378 ms between requests. No missing-content flag accompanied either the original or the new outlier. The new stall also occurred after a profile restart, so five preceding measured navigations are not necessary. The separate memory replay cannot establish instantaneous tile use during the stall. Keep a task-level capture of a recurrence on the follow-up list. The improved p95 does not erase the longer worst gap.

### Portable OBS 32.2.2

The isolated A34 portable collection keeps just the 2560×1440 lobby browser and 60 Hz output. Fresh process per pair. Custom 30, synchronized 60, then custom 1000 with the rate limit and GPU vsync disabled. No streaming, recording, movie, second room or injected load. HTML first each time. Real crowds varied between visits.

#### Custom 30

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| obs-30-1-dom | 54–56 | 321–370 | 330.33 | 55.57 | 13 | 2314 |
| obs-30-2-gl | 55–55 | 23–24 | 125.16 | 55.20 | 0 | 2343 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 30.08 / 30.10 | 1.00× | 30.08 / 30.10 | 1.00× | 37.70 / 34.50 | 41.40 / 35.50 | 14.11 / 0.76 | 11.36 / 3.14 | 0 / 0 |
| in | 29.01 / 30.05 | 1.04× | 29.14 / 30.05 | 1.03× | 38.90 / 34.40 | 68.30 / 35.10 | 17.03 / 0.97 | 10.99 / 3.35 | 12 / 0 |
| hold | 30.00 / 29.93 | 1.00× | 30.11 / 30.04 | 1.00× | 37.30 / 34.50 | 48.40 / 36.00 | 15.52 / 1.15 | 6.72 / 3.06 | 0 / 0 |
| out | 29.64 / 29.89 | 1.01× | 29.64 / 29.89 | 1.01× | 38.80 / 34.30 | 65.00 / 97.20 | 17.58 / 1.35 | 11.43 / 3.14 | 0 / 0 |
| wide again | 27.05 / 29.96 | 1.11× | 26.72 / 29.74 | 1.11× | 62.50 / 34.50 | 84.50 / 35.10 | 21.84 / 1.03 | 16.84 / 3.17 | 1 / 0 |

#### Synchronized 60

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| obs-60-1-dom | 54–55 | 320–369 | 407.27 | 109.86 | 427 | 4313 |
| obs-60-2-gl | 51–54 | 23–24 | 125.16 | 55.20 | 0 | 4682 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 53.36 / 60.00 | 1.12× | 53.36 / 60.00 | 1.12× | 33.10 / 17.60 | 39.40 / 18.60 | 12.64 / 0.56 | 10.58 / 2.56 | 0 / 0 |
| in | 50.16 / 60.08 | 1.20× | 50.29 / 60.08 | 1.19× | 34.20 / 17.60 | 47.60 / 18.30 | 15.47 / 0.86 | 9.09 / 2.64 | 190 / 0 |
| hold | 59.07 / 59.86 | 1.01× | 58.96 / 59.86 | 1.02× | 19.90 / 17.70 | 35.40 / 74.70 | 14.36 / 0.89 | 5.11 / 2.55 | 236 / 0 |
| out | 52.09 / 60.01 | 1.15× | 52.09 / 60.01 | 1.15× | 33.10 / 17.60 | 39.60 / 18.40 | 14.08 / 0.86 | 8.49 / 2.54 | 0 / 0 |
| wide again | 37.74 / 60.06 | 1.59× | 37.30 / 59.73 | 1.60× | 39.10 / 17.70 | 63.00 / 18.40 | 17.01 / 0.87 | 16.49 / 2.60 | 1 / 0 |

The floor held both caps on average. The 30 fps visit had a 97.2 ms gap on out3 (96.953 ms between main frame starts), while the synchronized 60 visit had a 74.7 ms gap during a hold. Zero missing reports in both visits. The 60 fps floor's close GPU-process CPU fell to 2.55 ms per callback vs HTML's 5.11. Its main-thread cost there was 0.89 vs 14.36 ms.

#### Uncapped

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| obs-unlimited-1-dom | 55–56 | 306–362 | 283.27 | 69.62 | 208 | 7052 |
| obs-unlimited-2-gl | 49–51 | 23–24 | 125.81 | 55.86 | 0 | 91384 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 77.44 / 1680.11 | 21.70× | 77.44 / 846.81 | 10.93× | 16.90 / 0.90 | 25.60 / 15.10 | 12.48 / 0.49 | 19.40 / 1.53 | 0 / 0 |
| in | 67.90 / 1046.01 | 15.41× | 67.90 / 973.12 | 14.33× | 23.10 / 1.30 | 41.60 / 17.80 | 14.49 / 0.92 | 18.44 / 1.97 | 0 / 0 |
| hold | 70.86 / 1187.45 | 16.76× | 70.86 / 957.96 | 13.52× | 17.50 / 1.20 | 30.30 / 94.60 | 14.05 / 0.80 | 12.79 / 1.91 | 188 / 0 |
| out | 68.47 / 1001.61 | 14.63× | 68.20 / 924.45 | 13.55× | 19.40 / 1.40 | 30.90 / 4.50 | 14.37 / 0.96 | 18.22 / 2.08 | 20 / 0 |
| wide again | 67.91 / 1061.40 | 15.63× | 67.58 / 939.29 | 13.90× | 25.80 / 1.30 | 32.90 / 5.10 | 13.99 / 0.90 | 24.46 / 2.01 | 0 / 0 |

**Part A passes.** The lowest uncapped OBS gain was 14.63× on callbacks and 10.93× on fully presented sequences. All six floor visits had zero missing flags. The six close samples were 125.16–125.81 MiB. The uncapped visit had a 94.6 ms gap on hold3. The outliers justify continued checks, especially in the third cycle. These are isolated browser numbers for the simplified floor.

### Reproduction

Use the [job 33 prerequisites](NOTES-33-lobby-rewrite.md#reproducing-the-measurements) with a Codex job 34 TIMING claim. This version uses cache/a34 for output and a dedicated portable A34 collection. The QA relay and server still use 18781 and 18782. A33_DRAFT_FILE can supply a private copy of the real draft. Start with A34_FIRST unset. To resume an interrupted series set A34_FIRST to the next visit number and pass only the remaining arms. A leading gl visit loads the real HTML poll first. Clear the override afterward.

```powershell
node roxy3d/tools/glfloor-tour.mjs edge final dom gl gl dom dom gl
node roxy3d/tools/glfloor-table.mjs final-1-dom final-2-gl final-3-gl final-4-dom final-5-dom final-6-gl
$ErrorActionPreference='Stop'
$pwsh="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe"
foreach($rate in @('30','60','unlimited')){
  & $pwsh -NoProfile -ExecutionPolicy Bypass -File ./roxy3d/tools/glfloor-obs.ps1 $rate
  if($LASTEXITCODE){throw 'QA initialization failed'}
  try {
    node roxy3d/tools/glfloor-tour.mjs $rate "obs-$rate" dom gl
    if($LASTEXITCODE){throw "incomplete tour $rate"}
  } finally { & $pwsh -NoProfile -ExecutionPolicy Bypass -File ./roxy3d/tools/glfloor-obs.ps1 close
     if($LASTEXITCODE){throw 'QA close failed'}
  }
}
foreach ($rate in '30','60','unlimited') {
  node roxy3d/tools/glfloor-table.mjs "obs-$rate-1-dom" "obs-$rate-2-gl"
}
node roxy3d/tools/glfloor-evidence.mjs
```

The timing and memory CSVs are generated under cache/a34. Save only their numeric evidence and the two native poll crops. The first HTML and first GL close screenshots use the suffix -tiles.png. Header crop (705,148) measures 446×205, count crop (1560,563) measures 300×180. The traces and profiles stay private.

## Part B | QA lobby

Use [lobby-qa.html](../lobby-qa.html) with `?everyone=1&xmas=0&glroom=1`. With no glroom switch the QA lobby keeps its original HTML renderer and seasonal default. Requesting GL alone selects the rainy pack because it is the one with depth data. An explicit winter request, a different art directory, the optional bridge, setup failure, exhausted atlas, draw exception or context loss returns to glroom=0. The fallback keeps the selected season and the other query options.

### Rendering

- The page still owns movement, queues, staff, speech, the camera, events, light classification, weather, the matched background and additive 4K video or lit fallback. It records pose, sprite dimensions, rare key, flip, item anchors, shadow scale, foot inset, door quad and brightness alongside the existing state. Use the same effective z (event override, through-door or frontV) for each body and its attachments. Incidentals such as event-specific CSS animations still need their own poses. Hidden DOM bodies keep receiving simulation updates. They must be removed from the hot path in a later pass if that work is material.
- [gl-lobby2.js](../shared/gl-lobby2.js) renders a transparent WebGL2 canvas directly at stage scale × devicePixelRatio. The inverse CSS matrix cancels the parent transform. The shader receives the actual rounded camera and samples the original textures. There is no 4× magnified bitmap of a wide walker. The foreground image stays in the camera world at z 1400. Its two nearest depth samples use strict greater-than and the fragment shader puts the foreground color back at soft edges. Three or more overlapping depths and partially covered surfaces of different colors remain approximations.
- The GL draw list interleaves glass, canopy, standee and people by depth. The 36 fading pieces take the same quantized camera opacity independently. The static slices, wall tops, corresponding item sprites and walker nodes have display:none while GL is active. The shared emote atlas supplies CSS sheet cells, GIFs, local animated WebP, fixed positions and tinted rare variants. An additional decoder handles standalone animated CDN WebP when available. The catalog during this check listed 308 PNG, 38 GIF and one AVIF as primary URLs, so the extra CDN WebP path was not exercised. A pending emote change keeps the last ready frame. Name chips use measured text and custom cells. Gradient labels, sparkle timing, shadow falloff and shiver are approximations. The probe in the existing emote loader samples CSS on asset preparation. The GL frame loop does not read computed styles or browser animations.
- The poll driver continues to mirror its live contents, card animation, density changes and roll. GL mode displays one rescaled picture, hides three copies and lifts the hold and projector backgrounds into image children. The shader uses the four original depth bands only over the lowered picture. The screen hardware and roll edges are still HTML. The control retains all four visible panes.
- Budget before driver overhead is about 85.3 MiB for the mipmapped 4096² emote atlas, 64 MiB for the 4096² fixture sheet, 63.3 MiB for two depth textures, 31.6 MiB for the foreground texture and 14.1 MiB per 2560×1440 color buffer. These allocations are separate from the compositor tile figures. The DOM image, video, upload surfaces and buffer count add to the footprint. No long-session eviction or saturation test here.

### Frozen checks

The comparison pauses one real room in Edge, blocks new room messages, stops animation callbacks, intervals, CSS animations and video, and changes only the display path and the camera. Both sides use the same positions, depth and poses, with the poll already converted. It is a walker and scenery check. The separately navigated HTML control checks the original poll. Hide labels and bubbles for the saved shots. Sheet animation phases and independently decoded animated images can differ. Each crop is native resolution, HTML above GL.

**Wide.** 55 chatters and six staff or other figures ready, no outstanding faces. The glass covers the inside queue, the outside umbrella stays in front and the canopy crosses the crowd. Staff caps sit behind the ticket partition and snack counter. There is a difference at the lower right glass where the HTML cat shows in front in the control. Some thin edges around hats, the lamp and the counter read harder in GL.

![Wide depth comparison](NOTES-34-evidence/qa-wide.png)

**Close at 2.6×.** The faded canopy crosses the same faces and tickets, the counter cuts off the clerk, and the wall cap stays above the ticket window. The animated center face is at another point in its cycle.

![Close depth comparison](NOTES-34-evidence/qa-close.png)

**Doors.** In separate freezes the existing QA door commands sent a real available chatter through screen 3 and another into a restroom stall. Screen 3 used z 901, a four-point clip and brightness 0.682. The ticket and silhouette align but the rim is brighter in GL. Stall 1 used z 1609 and brightness 1. Its left clip tracks the HTML edge behind the divider. This also shows the adjoining partitions and the top of the ticket wall. During the unforced GL timing visits the through-door hook saw screens 1–3 and stalls 1–2. No claim for every leaf angle or stall.

![Screen 3 threshold](NOTES-34-evidence/qa-screen.png)

![Restroom stall](NOTES-34-evidence/qa-stall.png)

**Separate poll holds.** The live QA page retained distinct glyphs and eliminated the internal hairline. These are the first control and candidate close memory replays with the same crop coordinates as Part A.

![Live poll heading](NOTES-34-evidence/qa-header.png)
![Live poll count](NOTES-34-evidence/qa-count.png)

**Recovery.** Forced WEBGL_lose_context on the walker canvas in headless Edge. The page navigated to glroom=0, initialized the HTML controller and displayed walker elements again. The expected fallback warning was the only diagnostic for the forced loss. No unforced context losses, runtime exceptions or console errors in the completed tours. The first test harness had compared a literal relay colon with a percent-encoded colon on recovery. The corrected harness verifies the decoded URL.

### Timing and memory

Same method and interpretation as Part A, now with both arms inside lobby-qa.html, **HTML / GL** throughout. Both use the same live poll driver and original director commands. No frozen poses in the timed windows. Independent real arrivals and paths keep these visits from being perfectly paired. [156 timing windows](NOTES-34-evidence/qa-windows.csv) and [48 tile dumps](NOTES-34-evidence/qa-tiles.csv). The highest observed atlas row end was 2027 of 4096. One of the 78 GL window samples had one pending face (Edge visit 6, out3). A snapshot cannot rule out shorter load delays.

#### Headless Edge

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-final-1-dom | 55–56 | 338–390 | 375.94 | 57.30 | 77 | 5869 |
| qa-final-2-gl | 50–54 | 186–207 | 212.40 | 65.92 | 12 | 10577 |
| qa-final-3-gl | 53–56 | 165–209 | 203.10 | 61.66 | 44 | 11350 |
| qa-final-4-dom | 51–55 | 315–371 | 322.16 | 69.65 | 48 | 6228 |
| qa-final-5-dom | 53–55 | 333–379 | 307.77 | 86.93 | 39 | 5976 |
| qa-final-6-gl | 54–56 | 176–207 | 158.88 | 61.31 | 58 | 11849 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 74.87 / 140.94 | 1.88× | 74.87 / 139.11 | 1.86× | 17.40 / 9.50 | 31.60 / 16.40 | 13.24 / 6.98 | 9.93 / 4.35 | 0 / 0 |
| in | 62.66 / 142.41 | 2.27× | 62.13 / 142.14 | 2.29× | 25.10 / 12.40 | 110.30 / 29.00 | 15.89 / 6.92 | 8.23 / 3.23 | 18 / 20 |
| hold | 70.37 / 161.39 | 2.29× | 70.26 / 159.72 | 2.27× | 18.10 / 8.70 | 33.70 / 17.30 | 14.08 / 6.12 | 4.28 / 2.66 | 12 / 6 |
| out | 69.01 / 138.47 | 2.01× | 68.61 / 137.94 | 2.01× | 18.90 / 10.10 | 58.90 / 24.80 | 14.46 / 7.13 | 7.37 / 3.34 | 54 / 86 |
| wide again | 60.45 / 121.29 | 2.01× | 60.45 / 119.41 | 1.98× | 26.30 / 13.20 | 36.60 / 82.50 | 16.50 / 8.16 | 11.40 / 5.08 | 80 / 2 |

All 114 GL missing reports also set checkerboarded_needs_raster. 86 came on returns. The slowest GL callback came in wide1 after the first return in visit 2 (82.5 ms, 84.12 ms between main frame starts), without missing content in that window. The longest gap inside any of the nine GL returns themselves was 24.8 ms. Wide and wide again are below 2× on presentation.

#### Portable OBS at 30

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-30-1-dom | 55–56 | 319–352 | 375.88 | 55.52 | 4 | 2328 |
| qa-obs-30-2-gl | 54–56 | 176–204 | 268.58 | 92.13 | 18 | 2342 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 29.99 / 30.11 | 1.00× | 29.99 / 30.11 | 1.00× | 37.70 / 36.50 | 40.60 / 38.50 | 13.36 / 7.31 | 12.19 / 7.76 | 0 / 0 |
| in | 29.45 / 29.90 | 1.02× | 29.32 / 30.03 | 1.02× | 37.60 / 36.40 | 66.40 / 42.00 | 15.92 / 8.89 | 10.18 / 7.81 | 4 / 6 |
| hold | 30.00 / 29.93 | 1.00× | 30.00 / 29.93 | 1.00× | 36.20 / 35.80 | 43.30 / 37.30 | 12.94 / 7.09 | 6.40 / 5.64 | 0 / 0 |
| out | 29.87 / 30.09 | 1.01× | 30.00 / 30.09 | 1.00× | 36.80 / 36.80 | 40.30 / 39.70 | 15.28 / 8.81 | 9.78 / 7.45 | 0 / 12 |
| wide again | 29.43 / 29.84 | 1.01× | 28.77 / 29.40 | 1.02× | 38.50 / 37.00 | 66.40 / 93.30 | 18.19 / 11.47 | 13.90 / 9.96 | 0 / 0 |

#### Portable OBS at 60

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-60-1-dom | 54–56 | 311–366 | 363.78 | 104.27 | 50 | 4302 |
| qa-obs-60-2-gl | 54–55 | 168–209 | 196.59 | 79.66 | 235 | 4670 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 54.49 / 60.10 | 1.10× | 54.49 / 60.10 | 1.10× | 32.30 / 19.00 | 40.90 / 21.50 | 12.65 / 6.24 | 10.63 / 5.68 | 0 / 0 |
| in | 49.24 / 59.63 | 1.21× | 49.37 / 59.63 | 1.21× | 35.00 / 18.90 | 63.60 / 38.90 | 15.64 / 7.73 | 9.82 / 5.04 | 0 / 155 |
| hold | 59.05 / 60.07 | 1.02× | 59.16 / 59.96 | 1.01× | 20.20 / 18.60 | 31.70 / 28.20 | 14.61 / 6.32 | 4.60 / 3.82 | 48 / 0 |
| out | 52.11 / 59.91 | 1.15× | 52.11 / 59.78 | 1.15× | 32.80 / 19.40 | 38.80 / 26.00 | 15.97 / 7.59 | 8.82 / 5.00 | 0 / 80 |
| wide again | 35.78 / 58.91 | 1.65× | 35.44 / 58.46 | 1.65× | 40.00 / 19.70 | 52.60 / 71.40 | 18.16 / 9.48 | 18.96 / 6.85 | 2 / 0 |

#### Portable OBS uncapped

| Visit | Crowd | Layers | Tile pool | Poll labels | Missing | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-obs-unlimited-1-dom | 51–56 | 313–356 | 297.84 | 45.69 | 38 | 7115 |
| qa-obs-unlimited-2-gl | 51–55 | 177–215 | 195.11 | 75.17 | 344 | 9318 |

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 74.89 / 129.01 | 1.72× | 74.22 / 129.01 | 1.74× | 17.60 / 10.60 | 25.00 / 13.80 | 12.95 / 7.64 | 22.15 / 9.23 | 0 / 0 |
| in | 65.49 / 113.18 | 1.73× | 64.96 / 112.78 | 1.74× | 26.30 / 15.80 | 34.40 / 22.70 | 15.06 / 8.74 | 19.96 / 9.77 | 30 / 165 |
| hold | 71.43 / 136.82 | 1.92× | 71.32 / 136.60 | 1.92× | 18.30 / 10.50 | 41.50 / 19.70 | 13.94 / 7.23 | 13.03 / 7.25 | 5 / 111 |
| out | 65.46 / 113.70 | 1.74× | 65.06 / 113.70 | 1.75× | 20.10 / 12.10 | 34.80 / 64.60 | 15.09 / 8.71 | 19.34 / 9.08 | 0 / 68 |
| wide again | 64.14 / 90.81 | 1.42× | 63.70 / 90.81 | 1.43× | 27.90 / 18.80 | 48.10 / 28.40 | 14.96 / 10.89 | 28.17 / 14.33 | 3 / 0 |

### Missing content on distinct presentations

“Presented” describes the update state, not whether all the pixels were ready. The second pass through the traces counts only distinct STATE_PRESENTED_ALL tuples whose own report has has_missing_content. Sum those window counts, keeping raw missing reports in the tables above. The OBS traces do not supply Edge's separate raster marker.

| Test | HTML flagged / presented | GL flagged / presented |
|---|---:|---:|
| Edge, three visits each | 66 / 7,831 | 57 / 16,634 |
| OBS 30 | 2 / 1,159 | 9 / 1,170 |
| OBS 60 | 24 / 1,951 | 117 / 2,328 |
| OBS uncapped | 14 / 2,656 | 171 / 4,537 |

**Phase 2 does not clear the performance gate.** Uncapped OBS presentation improves by 1.43–1.92× and the close pool drops from 297.84 to 195.11 MiB. At 60 the return settles at 58.46 presented/s versus 35.44. The cost per callback improves across all views. However, OBS flags more incomplete frames at every rate. At 60 all 235 GL missing reports came during travel. At 30 there is a 93.3 ms recovery gap. At uncapped there is a 64.6 ms return gap. These profiles do not identify the exact layer that missed. The simplified floor and full scene differ by many systems. Next isolate the remaining moving HTML and weather groups during approaches and returns using per-layer raster traces. Keep the 2× and zero-missing targets before promotion.

### Phase 3 depth work

The static foreground is one HTML image at 1400. The sprite canvas is one transparent layer at 2450. Neither can interleave individual pixels with HTML between its own sprites. This explains why an actor can correctly cross the baked counter while an animated item on the same counter sorts incorrectly.

| Area | Observed or expected conflict | Next work |
|---|---|---|
| Posters and signs | Confirmed in the wide freeze. The J6 date stickers are behind the baked poster. The tiny wall and menu labels, indicator LEDs, speaker faces, TV face and flicker can similarly fall below their supporting fixture or above a crossing guest. | Keep changing content and its support together at the support's depth. Check readability against the lit loop. |
| Street, traffic and stop | A bus, taxi, curb splash, headlight or door can no longer straddle a rider, pedestrian or glass. The HTML cat can appear through the front glass or a walker. | Move slices, riders, wheels, reflections, spray, doors and non-player characters into the sorted list, preserving the existing vehicle depth offsets. Keep ground light below the group. |
| Door leaves and glass | Walker visibility, darkness and the four-sided aperture follow stepThru. The animated door sheet and swinging entrance leaves still sort as whole HTML layers against GL. A near leaf or frame cannot reliably cover the entering body. | Draw each leaf at its dynamic depth, preserve its own fade, and check open, halfway and shut at the street, screens, stalls and restroom entrance. |
| Canopy and props | Marquee lettering, bulbs, high roof activity, the separate rain sheets, entrance neon, claw chase, jukebox tubes, TV glow, menu changes, gnome, pigeon, haze and beams can drift to the wrong side of glass, canopy or actor. | Port moving faces and additive parts with their own z and blend. Keep the receiver light under walkers. Confirm mixed bright edges. |
| Poll | The shader covers the lowered picture at its four depths. A crossing guest can still draw over the roller, casing, cloth margins, projector and rolling fabric. The single pane also changes stacking against other HTML. | Mask the current roll pose and projector at their real slice depths, including beam and standee swaps. Recheck glyphs and oversampling at zoom. |
| Events and weather | World-space queues, reaction effects, small litter, door incidents, fight or other timed overlays, traffic incidents, and weather between layers cannot all straddle a GL guest. HTML-only costume transforms or concealment can leave a GL body visible. | Share poses, visibility and attachments with event code. Preserve foreground weather, screen-space speech and the final look above the room. Keep behind-glass weather and floor marks in the correct passes. |

The remaining entries are an ordering audit from the layer boundaries, not claims that each timed event or incidental crossed a guest during the tour. Speech, appearance filters, transitions, individual rare rolls, winter, stream load and extended churn have no sign-off here. No live change or production release.

### Reproduce Part B

Use the same local setup and portable start/close loop as Part A. Replace the label inside the loop with `"qa-obs-$rate"`. The qa- prefix selects lobby-qa.html for both arms. Run the still checks separately from the tours.

```powershell
node roxy3d/tools/glfloor-tour.mjs edge qa-freeze gl
node roxy3d/tools/glfloor-tour.mjs edge qa-depth gl gl
node roxy3d/tools/glfloor-tour.mjs edge qa-final dom gl gl dom dom gl
node roxy3d/tools/glfloor-table.mjs qa-final-1-dom qa-final-2-gl qa-final-3-gl qa-final-4-dom qa-final-5-dom qa-final-6-gl
# After the three paired QA OBS visits
foreach ($rate in '30','60','unlimited') {
  node roxy3d/tools/glfloor-table.mjs "qa-obs-$rate-1-dom" "qa-obs-$rate-2-gl"
}
node roxy3d/tools/glfloor-evidence.mjs qa
```

All captures use a 2560×1440 viewport at DPR 1. For the native pairs crop x, y, width, height from each mode and stack vertically. Wide (620, 518, 1270, 785), close (820, 412, 920, 616), screen (950, 407, 660, 570), stall (946, 416, 668, 576). Keep raw dumps, screenshots, profiles and frame traces local.
