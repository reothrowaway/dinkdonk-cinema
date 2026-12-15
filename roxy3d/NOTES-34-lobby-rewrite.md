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
