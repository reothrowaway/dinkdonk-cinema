# Job 41 • Auditorium performance • 15 Dec 2026

On the same uncapped 1440p tour, complete presentations rose from 282.7 to 372.8/s (+32%). Renderer CPU fell from 5.23 to 3.97 ms per presentation (−24%). Wide framing rose from 234 to 394 and close from 334 to 535 full frames/s. The three rendered shots used the original key path and had little throughput change.

## Findings for review

**Keep the shorter filter.** Portable OBS used about 19% less board time per presentation at 30, 21% less at 60 and 21% less uncapped. The GPU process also used less CPU in all three tours. Uncapped OBS throughput stayed essentially flat. Its worst moving fade slowed from 150 to 140 full frames/s and still had a 117 ms gap. The reason to keep this is the reduced cost at the owner's normal 30 and at 60, with additional headroom in Edge. The uncapped Edge speedup does not predict an OBS speedup.

| Test | Full frames/s | Longest gap ms | Renderer CPU ms | GPU process CPU ms | Estimated board ms | Missing | Dropped |
|---|---:|---:|---:|---:|---:|---:|---:|
| Edge uncapped | 282.7 → 372.8 | 101.6 → 84.5 | 5.23 → 3.97 | 6.02 → 4.20 | 3.46 → 2.52 | 11 → 12 | 58,985 → 42,332 |
| Edge 60 | 86.8 → 82.4 | 95.6 → 106.5 | 4.03 → 4.17 | 3.21 → 3.14 | 4.25 → 4.22 | 9 → 4 | 175 → 203 |
| Edge 30 | 75.2 → 71.9 | 116.3 → 88.0 | 3.78 → 3.91 | 3.23 → 3.18 | 4.46 → 4.32 | 8 → 8 | 337 → 253 |
| OBS uncapped | 194.2 → 193.3 | 115.8 → 117.1 | 7.55 → 7.63 | 5.28 → 5.07 | 3.54 → 2.81 | 1,079 → 976 | 428 → 388 |
| OBS 60 | 59.7 → 59.9 | 130.0 → 52.8 | 9.38 → 9.41 | 4.99 → 4.26 | 4.46 → 3.53 | 125 → 122 | 16 → 6 |
| OBS 30 | 30.0 → 30.0 | 81.3 → 53.5 | 12.15 → 11.68 | 5.94 → 5.00 | 4.81 → 3.92 | 115 → 77 | 0 → 0 |

All totals above exclude load. The CPU and board columns use ms per complete presentation. Missing counts presented sequences flagged for missing content. Dropped counts trace reports, which can include superseded submissions. Neither counter measures OBS encoder skips.

### Visual check at 2560×1440

| View | Original | Candidate |
|---|---|---|
| Wide | ![Original wide](NOTES-41-evidence/before-wide.jpg) | ![Candidate wide](NOTES-41-evidence/after-wide.jpg) |
| Close | ![Original close](NOTES-41-evidence/before-close.jpg) | ![Candidate close](NOTES-41-evidence/after-close.jpg) |
| Fade | ![Original fade](NOTES-41-evidence/before-fade.jpg) | ![Candidate fade](NOTES-41-evidence/after-fade.jpg) |
| Film | ![Original film](NOTES-41-evidence/before-film.jpg) | ![Candidate film](NOTES-41-evidence/after-film.jpg) |

Compared at wide, 3×, about three seconds into the dim and with a bright moving test reel behind the transparent screen. Seat edges, emotes, lettering, light falloff and beam were preserved. Chat, motion, the slide dissolve and film frames differ between visits. A solid color behind the room separately checked the opening with the look on and off. These are separate visual visits. The browser test reel does not check the OBS corner pin.

## What cost the most

1. **Cinema look and projected film.** In a separate five-second on/off/on diagnostic at 118 seats, Pearl diffusion gave 241 / 272 complete presentations per second around 822 with the filter disabled. The WebGL room submitted 779 / 831 / 793 frames/s in the same order. The filtered spans each dropped over 5,200 reports, vs 88 with it off. Board busy time per complete presentation was 3.79 / 0.77 / 3.58 ms. Disabling the look was a diagnostic only. The first wide span overlaps late setup.
2. **Zoom and light changes with the film.** On the original ABBA tours, going dark while zooming in took 8.61 renderer CPU ms, 10.50 GPU-process CPU ms and about 5.15 board-busy ms per complete presentation. The in/out fade was next at 8.00 / 9.18 / 4.94, then the settled film at 7.87 / 9.76 / 4.80. By comparison, the wide fade down without film took 4.69 / 4.13 / 3.17. Peak board use came at T1, 2,634 MiB, just above the moving film fades at 2,622. Only four layers were reported at sampled window boundaries. Those counts cannot measure intermediate SVG filter surfaces.
3. **CPU and upload work.** The initial profile began with 72 guests seated and ended with 102. The largest named JavaScript self sample counts were glBuildFast (4,757), step (3,813), draw (3,334) and style (2,805). GC had 667. In the 118-seat diagnostic, each wide submission used one plate draw and one sprite draw. No texture uploads or mip rebuilds occurred during the three spans. Each span did stream 309–331 MB of vertex data. CommandBufferProxyImpl WaitForGetOffset totaled only 5.45 ms in the first five seconds. This does not look like the lobby’s hundreds of texture splits. I left the room renderer, atlases and frame scheduling alone.

## Change and checks

The old SVG chain extracted pure green, removed it before grading and composited it back over every auditorium frame. The pre-show and the transparent film opening have no intentional green key. The QA change bypasses those three operations there. The final green-channel clamp remains. The opening still applies the original alpha after the glow or echo. Manual green and the rendered shots still use the full key chain. This also means a stray pure-green pixel in an emote during normal seating is graded as part of the room.

The original and QA shot modules had identical SHA-256 hashes. The comparison used the original page and a QA-only script copy. No resolution, art, camera, filter strength, fade timing or animation cap changes. Checked the aperture with presets 0, 1, 5, 6, 7, 8, 9, 11 and 12, including a change during film. Checked the key node was present in T1 and on manual green, then absent after Stop and on clearing green.

## Measurement

- Source at 11ad2ed9. Isolated packaged DGG relay on 18781, branch server on 18782, local test bridge on 18783. Real chat with everyone=1. The room record and roster were checked on every visit. Edge ran headless at 2560×1440 with a fresh navigation per visit. Same seated follow target, 3× zoom, Christmas art, look 1 then 5. Automatic shows and follows off. The beach ball was requested through the panel protocol. T1 includes preparation and camera travel, T2 includes warm-up. The bridge acknowledged cuts locally. These runs do not time the OBS program switch.
- The first detailed timeline export ended during T2. I kept its separate CPU sample but excluded that export from the comparison. The first QA navigation failed because the server excludes cache files. I moved the copy to a served test path and restarted the candidate. A1 ran in its own Edge launch and B1, B2, A2 in another for the uncapped block. All scored windows have paired frame reports.
- Arrows read original → candidate. Tour excludes load. Pooled totals weight by actual duration or frame count. In the full Edge tours, zoom in and out each combine two moves. The down + in/out interval includes a reversal 2.6 s in. Gap is the longest within-window interval between paired PipelineReporter ends for distinct STATE_PRESENTED_ALL sequences starting in that renderer and window. [Chromium’s reporter](https://github.com/chromium/chromium/blob/main/cc/metrics/compositor_frame_reporter.cc) distinguishes full, partial and dropped updates. Complete presentations can include compositor-only updates. GL draws/s counts room plate draws, including the underlying room when visible during shots.
- Renderer and GPU process are CPU ms per full presentation. Board busy is an estimate from mean NVIDIA utilization sampled every 500 ms multiplied by elapsed time and divided by presentations. It includes other GPU work and is not a GPU execution timer. Heap is the largest end-of-window JS heap sample. VRAM is peak sampled board allocation. Shorter spikes can be missed. Never compare a displayed cap to the compositor counter alone.

## Edge comparison

The full tour ran about 136 seconds per visit. Each cap used original, QA, QA, original with fresh navigations. Uncapped ran first with `?everyone=1&fps=0` and the browser frame limit and vsync disabled. Then came 60 and 30 with explicit page caps. The bridge reported a keyed opening, with a playing local `roxy3d/out10/light_loop.webm` underneath it. The bright stills above used the cinema intro separately. The beach ball completed on every full visit. Window-end counts stayed at 118 seated except for 117 late in the second 30 candidate.

Uncapped main-thread CPU fell from 3.41 to 2.60 ms per full frame. Both original visits had fewer full frames than either QA visit. Peak heap held at 38 MiB and board allocation rose 17 MiB. The longest zoom-out gap worsened from 14.3 to 47.4 ms, return from 31.0 to 47.1 and load from 209.9 to 260.0. Loading includes startup through 1.15 seconds past ready. The separate first wide window can still include late work.

At 60 and 30, GL draws followed whole display steps at 53.9 and 27.0 per second respectively. Compositor-only updates pushed presentation counts above those rates. Fewer such updates in the candidate raised renderer CPU per complete presentation slightly. Dividing by the same number of room draws instead shows small CPU reductions and a larger drop in estimated board time. The 60 worst gap and dropped count went up. The full tables retain those regressions.

A separate matched 60 diagnostic at 118 seats collected heavier raster categories. Sum of RasterTask duration across processes per full frame, in ms, was 0.17 → 0.10 during load, 0.00 → 0.02 wide, 0.12 → 0.13 moving, 0.15 → 0.13 fading with film and 0.22 → 0.15 on settled film. These CPU durations can overlap. The lean comparison traces do not supply a raster breakdown for every window. The filter-off experiment cost less but lost the look, so it was rejected. Only the conditional filter advanced to ABBA.

### Edge uncapped

| Window | Full frames | Full/s | GL draws/s | Gap ms | Renderer | GPU process | Board busy | Heap MiB | VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tour | 76869 → 101244 | 282.7 → 372.8 | 395.7 → 453.2 | 101.6 → 84.5 | 5.23 → 3.97 | 6.02 → 4.20 | 3.46 → 2.52 | 38 → 38 | 2634 → 2651 |
| Load and reveal | 1059 → 1626 | 179.0 → 257.7 | 452.8 → 387.7 | 209.9 → 260.0 | 9.29 → 6.63 | 6.95 → 4.65 | 3.41 → 2.32 | 34 → 10 | 1938 → 1893 |
| Wide | 2346 → 3948 | 234.4 → 393.7 | 901.9 → 935.2 | 101.6 → 84.5 | 6.05 → 3.77 | 6.63 → 4.13 | 3.91 → 2.38 | 16 → 11 | 2544 → 2416 |
| In | 4349 → 6702 | 301.6 → 464.7 | 394.9 → 507.5 | 28.7 → 8.9 | 5.13 → 3.34 | 5.73 → 3.18 | 3.27 → 2.01 | 37 → 29 | 2378 → 2136 |
| Close | 2008 → 3215 | 334.0 → 534.5 | 439.3 → 579.9 | 9.9 → 7.8 | 4.48 → 2.72 | 4.52 → 2.32 | 2.99 → 1.78 | 15 → 14 | 2361 → 2103 |
| Out | 4309 → 6499 | 298.7 → 450.8 | 399.9 → 494.2 | 14.3 → 47.4 | 5.09 → 3.38 | 5.85 → 3.45 | 3.31 → 2.13 | 32 → 38 | 2260 → 2142 |
| Beach ball | 14384 → 21326 | 306.0 → 453.7 | 407.7 → 513.9 | 17.8 → 13.1 | 4.79 → 3.23 | 5.20 → 3.13 | 3.24 → 2.07 | 19 → 27 | 1974 → 1953 |
| Down | 3773 → 5115 | 308.5 → 418.5 | 376.9 → 441.8 | 54.0 → 34.3 | 4.69 → 3.45 | 4.13 → 2.50 | 3.17 → 1.93 | 33 → 28 | 1800 → 1795 |
| Dark | 1918 → 2663 | 318.7 → 442.4 | 378.6 → 453.6 | 10.4 → 9.6 | 4.78 → 3.39 | 4.38 → 2.49 | 3.08 → 1.91 | 20 → 33 | 1810 → 1815 |
| Up | 3808 → 5463 | 311.2 → 447.3 | 385.8 → 466.0 | 16.0 → 13.0 | 4.50 → 3.17 | 3.97 → 2.36 | 3.17 → 2.00 | 33 → 36 | 1840 → 1839 |
| Down + in | 2301 → 3048 | 188.3 → 249.4 | 295.9 → 319.8 | 63.4 → 53.9 | 8.61 → 6.44 | 10.50 → 7.29 | 5.15 → 3.91 | 35 → 31 | 2621 → 2609 |
| Up + out | 2847 → 3752 | 233.0 → 307.1 | 303.8 → 348.4 | 14.6 → 14.6 | 6.75 → 5.01 | 7.80 → 5.15 | 4.26 → 3.04 | 34 → 20 | 2409 → 2276 |
| Down + in/out | 3514 → 4434 | 201.7 → 254.5 | 270.8 → 289.9 | 47.1 → 35.6 | 8.00 → 6.37 | 9.18 → 6.54 | 4.94 → 3.81 | 38 → 30 | 2622 → 2605 |
| Film | 1669 → 2215 | 208.3 → 276.7 | 312.5 → 309.9 | 18.2 → 14.3 | 7.87 → 5.99 | 9.76 → 6.44 | 4.80 → 3.54 | 28 → 32 | 2521 → 2471 |
| Look 5 | 2148 → 2760 | 214.2 → 275.2 | 309.6 → 301.3 | 17.0 → 13.2 | 7.46 → 5.71 | 9.18 → 6.21 | 4.67 → 3.48 | 24 → 36 | 2472 → 2463 |
| T1 | 6269 → 6265 | 280.4 → 280.9 | 434.9 → 421.6 | 25.9 → 25.6 | 5.39 → 5.29 | 7.43 → 7.29 | 3.54 → 3.53 | 21 → 24 | 2634 → 2651 |
| T2 | 8638 → 8482 | 333.1 → 330.3 | 405.0 → 375.2 | 17.7 → 13.2 | 3.98 → 4.05 | 5.49 → 5.18 | 2.94 → 2.97 | 34 → 21 | 2207 → 2093 |
| T3 | 7152 → 7173 | 320.3 → 321.2 | 388.2 → 511.9 | 73.5 → 31.0 | 4.44 → 4.44 | 5.82 → 6.39 | 3.04 → 3.09 | 23 → 38 | 2087 → 2092 |
| Return | 3998 → 5977 | 306.7 → 458.5 | 371.0 → 483.2 | 31.0 → 47.1 | 4.47 → 3.06 | 4.47 → 2.60 | 3.16 → 1.98 | 28 → 33 | 2424 → 2410 |
| Recovery | 1438 → 2207 | 239.3 → 367.1 | 384.0 → 387.5 | 20.6 → 13.7 | 5.57 → 3.62 | 4.41 → 2.49 | 3.28 → 1.91 | 29 → 37 | 2080 → 1916 |

### Edge 60

| Window | Full frames | Full/s | GL draws/s | Gap ms | Renderer | GPU process | Board busy | Heap MiB | VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tour | 23610 → 22430 | 86.8 → 82.4 | 53.9 → 53.9 | 95.6 → 106.5 | 4.03 → 4.17 | 3.21 → 3.14 | 4.25 → 4.22 | 33 → 33 | 2584 → 2577 |
| Load and reveal | 397 → 401 | 68.7 → 69.6 | 40.5 → 41.1 | 200.5 → 203.2 | 14.92 → 14.83 | 5.82 → 5.43 | 4.05 → 4.04 | 26 → 29 | 1826 → 1853 |
| Wide | 772 → 708 | 77.1 → 70.7 | 53.4 → 53.1 | 95.6 → 106.5 | 4.30 → 4.65 | 3.67 → 3.21 | 3.94 → 3.88 | 20 → 16 | 2435 → 2462 |
| In | 1298 → 1277 | 89.9 → 88.6 | 54.1 → 54.0 | 29.5 → 29.7 | 3.22 → 2.99 | 2.84 → 2.67 | 3.91 → 3.77 | 24 → 24 | 2140 → 2313 |
| Close | 541 → 458 | 90.0 → 76.2 | 54.2 → 53.6 | 30.5 → 30.8 | 3.27 → 3.58 | 2.73 → 2.57 | 4.03 → 3.87 | 20 → 33 | 2153 → 2285 |
| Out | 1410 → 1400 | 97.7 → 97.0 | 53.9 → 54.0 | 48.7 → 21.3 | 2.69 → 2.84 | 2.68 → 2.36 | 3.87 → 3.80 | 28 → 25 | 2157 → 2201 |
| Beach ball | 4074 → 3802 | 86.6 → 80.9 | 54.1 → 54.0 | 30.3 → 30.5 | 3.52 → 3.51 | 2.90 → 2.76 | 4.13 → 4.45 | 21 → 29 | 1886 → 1883 |
| Down | 1195 → 904 | 97.7 → 73.9 | 53.9 → 54.0 | 58.7 → 49.3 | 4.07 → 5.33 | 2.33 → 2.40 | 3.65 → 4.18 | 27 → 15 | 1765 → 1715 |
| Dark | 527 → 435 | 87.5 → 72.3 | 54.3 → 54.0 | 20.7 → 28.9 | 3.45 → 4.00 | 2.41 → 2.57 | 3.94 → 4.43 | 28 → 27 | 1740 → 1740 |
| Up | 847 → 876 | 69.3 → 71.7 | 54.0 → 54.1 | 30.4 → 38.4 | 5.45 → 4.97 | 2.44 → 2.31 | 4.81 → 4.57 | 30 → 15 | 1770 → 1805 |
| Down + in | 1241 → 1246 | 101.5 → 101.9 | 53.7 → 53.8 | 29.5 → 57.8 | 5.28 → 5.07 | 3.96 → 3.62 | 4.58 → 3.82 | 16 → 32 | 2519 → 2390 |
| Up + out | 1050 → 860 | 85.9 → 70.4 | 54.0 → 54.2 | 30.9 → 30.7 | 5.20 → 5.90 | 4.07 → 4.00 | 4.32 → 4.26 | 29 → 31 | 2317 → 2149 |
| Down + in/out | 1789 → 1792 | 102.6 → 102.8 | 54.0 → 54.0 | 28.3 → 28.4 | 4.70 → 4.53 | 4.11 → 3.90 | 4.59 → 3.69 | 13 → 27 | 2552 → 2514 |
| Film | 824 → 823 | 102.9 → 102.6 | 54.1 → 53.7 | 19.9 → 19.6 | 3.60 → 3.84 | 3.91 → 3.86 | 4.35 → 3.70 | 25 → 31 | 2482 → 2357 |
| Look 5 | 1032 → 1028 | 102.7 → 102.5 | 53.7 → 53.7 | 20.6 → 11.2 | 3.49 → 3.51 | 3.85 → 3.74 | 4.27 → 3.79 | 18 → 16 | 2420 → 2387 |
| T1 | 1554 → 1560 | 69.3 → 69.1 | 53.4 → 52.9 | 30.1 → 30.4 | 4.83 → 4.76 | 3.90 → 3.91 | 4.87 → 5.02 | 33 → 32 | 2584 → 2577 |
| T2 | 1866 → 1871 | 72.4 → 72.9 | 53.9 → 53.9 | 30.7 → 29.0 | 4.05 → 4.27 | 3.16 → 3.22 | 4.83 → 4.84 | 32 → 33 | 2181 → 2163 |
| T3 | 1781 → 1503 | 78.9 → 66.8 | 54.1 → 54.3 | 38.4 → 47.9 | 4.10 → 4.80 | 3.19 → 3.62 | 4.32 → 5.53 | 17 → 24 | 2115 → 2098 |
| Return | 1336 → 1339 | 102.5 → 102.7 | 53.9 → 53.9 | 20.0 → 28.9 | 3.75 → 3.80 | 2.63 → 2.53 | 3.45 → 3.07 | 18 → 16 | 2446 → 2447 |
| Recovery | 473 → 548 | 78.7 → 91.1 | 53.9 → 53.9 | 20.8 → 29.0 | 4.41 → 4.47 | 2.58 → 2.76 | 4.09 → 3.84 | 28 → 21 | 2011 → 2001 |

#### Cost per room draw at 60 in ms

| Window | Renderer | GPU process | Board busy |
|---|---:|---:|---:|
| Tour | 6.48 → 6.38 | 5.16 → 4.80 | 6.84 → 6.46 |
| Load and reveal | 25.32 → 25.09 | 9.87 → 9.19 | 6.88 → 6.83 |
| Wide | 6.20 → 6.19 | 5.29 → 4.28 | 5.69 → 5.17 |
| In | 5.35 → 4.91 | 4.72 → 4.37 | 6.50 → 6.17 |
| Close | 5.42 → 5.09 | 4.54 → 3.65 | 6.68 → 5.51 |
| Out | 4.87 → 5.09 | 4.85 → 4.24 | 7.02 → 6.82 |
| Beach ball | 5.64 → 5.25 | 4.65 → 4.14 | 6.61 → 6.66 |
| Down | 7.38 → 7.28 | 4.23 → 3.28 | 6.62 → 5.72 |
| Dark | 5.56 → 5.35 | 3.89 → 3.45 | 6.36 → 5.92 |
| Up | 7.00 → 6.58 | 3.13 → 3.06 | 6.19 → 6.06 |
| Down + in | 9.97 → 9.60 | 7.48 → 6.85 | 8.65 → 7.24 |
| Up + out | 8.28 → 7.67 | 6.47 → 5.20 | 6.87 → 5.54 |
| Down + in/out | 8.93 → 8.63 | 7.80 → 7.42 | 8.72 → 7.02 |
| Film | 6.85 → 7.33 | 7.44 → 7.37 | 8.29 → 7.06 |
| Look 5 | 6.66 → 6.69 | 7.36 → 7.13 | 8.16 → 7.23 |
| T1 | 6.26 → 6.22 | 5.06 → 5.11 | 6.32 → 6.56 |
| T2 | 5.43 → 5.78 | 4.23 → 4.36 | 6.48 → 6.55 |
| T3 | 5.98 → 5.91 | 4.64 → 4.46 | 6.29 → 6.80 |
| Return | 7.13 → 7.24 | 4.99 → 4.81 | 6.56 → 5.84 |
| Recovery | 6.44 → 7.55 | 3.76 → 4.67 | 5.97 → 6.50 |

### Edge 30

| Window | Full frames | Full/s | GL draws/s | Gap ms | Renderer | GPU process | Board busy | Heap MiB | VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tour | 20458 → 19591 | 75.2 → 71.9 | 27.0 → 27.0 | 116.3 → 88.0 | 3.78 → 3.91 | 3.23 → 3.18 | 4.46 → 4.32 | 32 → 33 | 2582 → 2610 |
| Load and reveal | 394 → 375 | 64.0 → 61.1 | 22.3 → 22.3 | 145.1 → 155.7 | 14.69 → 16.10 | 5.57 → 5.44 | 4.20 → 3.30 | 17 → 23 | 1852 → 1823 |
| Wide | 292 → 388 | 29.2 → 38.8 | 27.0 → 27.0 | 116.3 → 88.0 | 8.24 → 6.55 | 5.68 → 3.62 | 5.93 → 5.42 | 24 → 27 | 2425 → 2412 |
| In | 1029 → 1145 | 71.4 → 79.3 | 27.0 → 26.9 | 49.5 → 41.4 | 2.80 → 2.59 | 2.59 → 2.49 | 3.93 → 3.44 | 29 → 31 | 2060 → 2123 |
| Close | 211 → 192 | 35.1 → 31.9 | 27.3 → 27.6 | 49.7 → 49.7 | 5.23 → 5.47 | 3.13 → 2.95 | 8.72 → 6.33 | 30 → 31 | 2019 → 2142 |
| Out | 1361 → 1312 | 94.2 → 90.9 | 26.8 → 27.0 | 49.8 → 50.4 | 2.49 → 2.50 | 2.70 → 2.43 | 3.77 → 3.45 | 30 → 33 | 2171 → 2211 |
| Beach ball | 3624 → 2844 | 77.1 → 60.5 | 27.0 → 26.9 | 49.0 → 49.3 | 3.12 → 3.62 | 2.89 → 2.74 | 4.20 → 4.56 | 32 → 23 | 1885 → 1816 |
| Down | 900 → 1098 | 73.6 → 89.7 | 26.9 → 27.2 | 57.5 → 50.0 | 4.39 → 3.83 | 2.37 → 2.29 | 3.63 → 3.67 | 28 → 17 | 1820 → 1828 |
| Dark | 405 → 463 | 67.3 → 76.8 | 26.9 → 27.7 | 41.2 → 40.4 | 3.16 → 3.58 | 2.43 → 2.68 | 4.20 → 4.30 | 11 → 27 | 1789 → 1859 |
| Up | 565 → 687 | 46.3 → 56.2 | 27.2 → 27.2 | 50.3 → 51.8 | 6.81 → 5.57 | 2.55 → 2.29 | 4.99 → 4.39 | 28 → 20 | 1835 → 1837 |
| Down + in | 1245 → 1241 | 101.8 → 101.6 | 27.0 → 27.0 | 49.3 → 39.1 | 4.08 → 4.38 | 3.54 → 3.71 | 4.36 → 3.77 | 17 → 19 | 2494 → 2499 |
| Up + out | 865 → 848 | 70.8 → 69.4 | 27.0 → 26.9 | 55.9 → 50.0 | 4.63 → 4.93 | 3.69 → 3.95 | 4.82 → 4.37 | 18 → 26 | 2224 → 2325 |
| Down + in/out | 1790 → 1790 | 102.6 → 102.4 | 26.9 → 26.9 | 28.3 → 29.0 | 3.99 → 3.83 | 3.97 → 3.55 | 4.30 → 3.52 | 32 → 29 | 2544 → 2461 |
| Film | 823 → 822 | 102.7 → 102.5 | 26.9 → 26.9 | 20.2 → 20.3 | 2.86 → 3.07 | 3.66 → 3.68 | 4.26 → 3.71 | 30 → 20 | 2427 → 2416 |
| Look 5 | 1031 → 1030 | 102.8 → 102.8 | 26.9 → 26.9 | 20.5 → 19.5 | 3.12 → 2.99 | 3.76 → 3.56 | 4.18 → 3.78 | 26 → 21 | 2359 → 2466 |
| T1 | 1274 → 1291 | 56.3 → 57.0 | 26.4 → 26.5 | 50.3 → 50.5 | 5.01 → 4.78 | 4.41 → 4.37 | 5.81 → 5.40 | 9 → 25 | 2582 → 2610 |
| T2 | 1814 → 1272 | 70.5 → 49.4 | 27.1 → 27.1 | 49.2 → 50.1 | 3.64 → 5.12 | 3.16 → 3.95 | 4.87 → 7.03 | 31 → 9 | 2197 → 2160 |
| T3 | 1392 → 1329 | 62.1 → 58.9 | 27.2 → 27.1 | 50.1 → 49.4 | 4.45 → 4.34 | 3.56 → 3.71 | 5.24 → 5.52 | 28 → 27 | 2184 → 2381 |
| Return | 1336 → 1332 | 102.6 → 102.2 | 26.9 → 27.0 | 19.3 → 38.5 | 3.34 → 3.31 | 2.44 → 2.51 | 3.57 → 2.94 | 12 → 20 | 2454 → 2392 |
| Recovery | 501 → 507 | 83.2 → 84.2 | 27.1 → 26.9 | 40.0 → 40.4 | 3.24 → 3.61 | 2.43 → 2.35 | 4.11 → 4.05 | 31 → 21 | 1952 → 1989 |

#### Cost per room draw at 30 in ms

| Window | Renderer | GPU process | Board busy |
|---|---:|---:|---:|
| Tour | 10.53 → 10.42 | 9.01 → 8.47 | 12.44 → 11.51 |
| Load and reveal | 42.25 → 44.08 | 16.02 → 14.90 | 12.07 → 9.04 |
| Wide | 8.91 → 9.42 | 6.14 → 5.20 | 6.41 → 7.78 |
| In | 7.40 → 7.64 | 6.86 → 7.33 | 10.40 → 10.16 |
| Close | 6.73 → 6.32 | 4.03 → 3.41 | 11.22 → 7.33 |
| Out | 8.73 → 8.45 | 9.48 → 8.19 | 13.21 → 11.64 |
| Beach ball | 8.93 → 8.12 | 8.26 → 6.16 | 12.00 → 10.22 |
| Down | 12.01 → 12.62 | 6.47 → 7.54 | 9.92 → 12.11 |
| Dark | 7.89 → 9.91 | 6.07 → 7.43 | 10.49 → 11.91 |
| Up | 11.59 → 11.53 | 4.34 → 4.73 | 8.49 → 9.08 |
| Down + in | 15.38 → 16.49 | 13.34 → 13.94 | 16.46 → 14.17 |
| Up + out | 12.13 → 12.71 | 9.69 → 10.18 | 12.64 → 11.26 |
| Down + in/out | 15.20 → 14.54 | 15.11 → 13.50 | 16.39 → 13.39 |
| Film | 10.91 → 11.67 | 13.94 → 14.02 | 16.23 → 14.10 |
| Look 5 | 11.93 → 11.39 | 14.37 → 13.58 | 15.97 → 14.40 |
| T1 | 10.67 → 10.31 | 9.40 → 9.41 | 12.37 → 11.64 |
| T2 | 9.48 → 9.33 | 8.22 → 7.20 | 12.69 → 12.81 |
| T3 | 10.17 → 9.43 | 8.13 → 8.06 | 11.97 → 11.99 |
| Return | 12.75 → 12.51 | 9.31 → 9.52 | 13.64 → 11.13 |
| Recovery | 9.97 → 11.31 | 7.46 → 7.36 | 12.63 → 12.68 |

## Portable OBS confirmation

Ran the established portable executable with a separate config derived from OwnerCopy2. DinkDonk Cinema and its 2560×1440 Browser 3 retained the enabled color key. This isolated the auditorium without the other scenes, the encoder or VLC. Same local bridge and test loop as Edge. The CEF layer samples ranged from 65 to 79. All scored windows ended at 118 seats.

The short tour ran about 65 seconds per visit, including one in/out cycle, static light fades, moves during both fades and recovery. At 60 the source used the native 60 output rate. At 30 it used a custom 30. Each capped confirmation ran A then B. For uncapped, disabled Chromium frame rate limiting and GPU vsync, used the existing 1,000 fps source ceiling and requested `fps=0`. These are browser presentation rates, independent of the OBS output rate.

All three uncapped pairs are included in order AB, AB, BA. Full counts per pair were 13,075 → 12,681, 12,680 → 12,847 and 12,076 → 12,128. The first original visit's JSON was overwritten during the repeat. Its frame trace and per-window summary survived. The second pair repeated AB, so the third reversed order. A single pair at a cap gives a short confirmation only. None of the three configurations demonstrates elimination of stalls.

At 30 the darkening zoom saved 0.78 estimated board ms per presentation with a similar maximum gap. At 60 the same move saved 1.26 ms, with a 48.2 → 44.5 ms maximum. Uncapped it saved 0.51 ms while renderer CPU rose from 11.63 to 12.68 ms per presentation. Look next at this window and its missing-content flags, especially compositing the moving room over the movie. Peak tour board allocation changed by −64 MiB at 30, +6 at 60 and −58 uncapped. No consistent memory saving across browsers.

### Portable OBS uncapped

| Window | Full frames | Full/s | GL draws/s | Gap ms | Renderer | GPU process | Board busy | Heap MiB | VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tour | 37831 → 37656 | 194.2 → 193.3 | 195.6 → 194.6 | 115.8 → 117.1 | 7.55 → 7.63 | 5.28 → 5.07 | 3.54 → 2.81 | 16 → 18 | 2725 → 2667 |
| Load and reveal | 1149 → 1224 | 110.2 → 120.6 | 105.9 → 114.9 | 376.4 → 355.7 | 13.82 → 13.29 | 6.05 → 5.20 | 3.70 → 2.96 | 9 → 11 | 1837 → 1828 |
| Wide | 4929 → 4914 | 328.2 → 327.2 | 331.0 → 330.1 | 110.6 → 102.1 | 4.15 → 4.20 | 2.77 → 2.73 | 2.70 → 2.06 | 13 → 18 | 2479 → 2374 |
| In | 2481 → 2572 | 229.3 → 237.6 | 229.8 → 238.0 | 13.7 → 13.4 | 6.10 → 5.87 | 3.76 → 3.41 | 3.19 → 2.34 | 12 → 15 | 2392 → 2285 |
| Close | 2356 → 2233 | 261.2 → 247.7 | 261.9 → 248.5 | 10.8 → 13.5 | 4.93 → 5.34 | 2.77 → 2.81 | 2.82 → 2.14 | 11 → 16 | 2318 → 2295 |
| Out | 2527 → 2651 | 233.5 → 245.0 | 234.3 → 245.7 | 16.8 → 16.2 | 5.69 → 5.43 | 3.79 → 3.25 | 3.09 → 2.31 | 10 → 13 | 2368 → 2360 |
| Down | 2880 → 3026 | 157.0 → 164.9 | 157.4 → 165.3 | 20.8 → 23.4 | 8.41 → 7.96 | 3.81 → 3.05 | 3.04 → 2.37 | 10 → 16 | 1964 → 1907 |
| Dark | 1892 → 1876 | 209.7 → 208.0 | 210.4 → 208.7 | 13.2 → 13.8 | 6.66 → 6.68 | 3.26 → 3.03 | 2.84 → 2.13 | 14 → 10 | 1964 → 1907 |
| Up | 3271 → 3306 | 178.5 → 180.3 | 178.8 → 180.5 | 19.6 → 21.5 | 7.12 → 7.11 | 3.13 → 2.71 | 2.88 → 2.23 | 16 → 10 | 1967 → 1909 |
| Down + in | 2751 → 2566 | 150.1 → 140.0 | 154.1 → 144.0 | 115.8 → 117.1 | 11.63 → 12.68 | 9.13 → 10.00 | 4.70 → 4.19 | 11 → 15 | 2632 → 2667 |
| Up + out | 3215 → 3131 | 175.3 → 170.8 | 175.7 → 171.5 | 33.0 → 25.9 | 9.53 → 9.92 | 8.25 → 8.38 | 4.51 → 3.69 | 10 → 14 | 2437 → 2463 |
| Down + in/out | 4088 → 4131 | 156.4 → 158.0 | 158.8 → 160.2 | 45.8 → 46.7 | 10.93 → 10.82 | 10.38 → 9.89 | 5.10 → 4.13 | 15 → 14 | 2660 → 2588 |
| Film | 2332 → 2407 | 194.1 → 200.1 | 196.7 → 201.1 | 22.5 → 15.5 | 9.03 → 8.60 | 9.39 → 8.77 | 4.75 → 4.03 | 15 → 18 | 2725 → 2523 |
| Return | 3556 → 3317 | 181.8 → 169.7 | 182.3 → 170.4 | 43.0 → 43.6 | 6.83 → 7.45 | 3.46 → 3.44 | 3.10 → 2.28 | 14 → 13 | 2517 → 2557 |
| Recovery | 1553 → 1526 | 172.2 → 169.3 | 172.8 → 170.0 | 20.4 → 20.1 | 7.29 → 7.42 | 3.34 → 3.05 | 2.87 → 2.27 | 13 → 11 | 2063 → 1963 |

### Portable OBS 60

| Window | Full frames | Full/s | GL draws/s | Gap ms | Renderer | GPU process | Board busy | Heap MiB | VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tour | 3879 → 3890 | 59.7 → 59.9 | 59.8 → 60.0 | 130.0 → 52.8 | 9.38 → 9.41 | 4.99 → 4.26 | 4.46 → 3.53 | 14 → 13 | 2606 → 2612 |
| Load and reveal | 121 → 146 | 31.1 → 45.3 | 26.5 → 41.9 | 374.4 → 255.0 | 32.85 → 27.70 | 16.03 → 6.60 | 5.07 → 4.29 | 6 → 11 | 1675 → 1812 |
| Wide | 294 → 297 | 58.7 → 59.3 | 59.1 → 59.7 | 130.0 → 52.8 | 6.28 → 7.06 | 4.99 → 3.66 | 3.77 → 2.93 | 14 → 10 | 2215 → 2285 |
| In | 217 → 217 | 60.1 → 60.2 | 60.1 → 60.2 | 26.8 → 19.2 | 7.20 → 6.99 | 4.60 → 3.72 | 3.99 → 2.99 | 12 → 10 | 2137 → 2173 |
| Close | 180 → 181 | 59.9 → 60.1 | 59.9 → 60.1 | 18.5 → 18.6 | 6.68 → 5.35 | 3.70 → 2.71 | 3.70 → 2.69 | 11 → 8 | 2138 → 2173 |
| Out | 216 → 217 | 59.9 → 60.0 | 59.9 → 60.0 | 24.4 → 19.7 | 6.60 → 6.04 | 4.91 → 3.63 | 3.98 → 2.95 | 9 → 12 | 2223 → 2243 |
| Down | 367 → 365 | 60.0 → 59.8 | 60.0 → 59.8 | 47.4 → 33.9 | 11.15 → 10.77 | 4.44 → 3.31 | 3.92 → 2.91 | 10 → 8 | 1885 → 1882 |
| Dark | 181 → 181 | 60.3 → 60.2 | 60.0 → 60.2 | 18.9 → 19.6 | 7.51 → 8.04 | 3.55 → 3.37 | 3.76 → 2.94 | 12 → 9 | 1889 → 1898 |
| Up | 366 → 367 | 60.0 → 60.1 | 60.0 → 60.1 | 18.7 → 19.2 | 9.99 → 10.51 | 3.13 → 3.16 | 3.70 → 2.96 | 7 → 9 | 1892 → 1929 |
| Down + in | 357 → 364 | 58.5 → 59.6 | 58.6 → 59.8 | 48.2 → 44.5 | 12.37 → 12.44 | 6.79 → 5.85 | 5.82 → 4.56 | 9 → 8 | 2606 → 2561 |
| Up + out | 367 → 367 | 60.0 → 60.0 | 60.0 → 60.0 | 19.1 → 19.9 | 10.54 → 10.60 | 5.34 → 4.42 | 5.04 → 4.00 | 12 → 12 | 2352 → 2352 |
| Down + in/out | 524 → 523 | 60.1 → 60.0 | 60.1 → 60.0 | 37.0 → 21.4 | 10.64 → 11.01 | 6.74 → 6.11 | 5.49 → 4.59 | 9 → 13 | 2592 → 2612 |
| Film | 241 → 241 | 60.1 → 60.1 | 60.1 → 60.1 | 19.4 → 20.4 | 8.44 → 9.42 | 6.79 → 6.74 | 5.49 → 4.68 | 12 → 9 | 2500 → 2457 |
| Return | 391 → 392 | 60.1 → 60.1 | 60.1 → 60.1 | 25.8 → 23.3 | 9.61 → 9.16 | 3.87 → 3.34 | 3.89 → 3.08 | 8 → 8 | 2537 → 2483 |
| Recovery | 178 → 178 | 59.3 → 59.2 | 59.9 → 60.2 | 19.4 → 18.9 | 8.83 → 8.09 | 3.95 → 3.13 | 3.85 → 2.99 | 8 → 10 | 2073 → 2001 |

### Portable OBS 30

| Window | Full frames | Full/s | GL draws/s | Gap ms | Renderer | GPU process | Board busy | Heap MiB | VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tour | 1946 → 1947 | 30.0 → 30.0 | 30.0 → 30.0 | 81.3 → 53.5 | 12.15 → 11.68 | 5.94 → 5.00 | 4.81 → 3.92 | 10 → 13 | 2634 → 2570 |
| Load and reveal | 86 → 85 | 24.5 → 26.3 | 22.5 → 23.8 | 326.4 → 210.8 | 42.03 → 39.55 | 12.01 → 7.56 | 5.18 → 4.68 | 6 → 10 | 1603 → 1761 |
| Wide | 151 → 150 | 30.1 → 30.0 | 30.1 → 30.2 | 81.3 → 53.5 | 8.42 → 8.18 | 6.80 → 3.96 | 4.71 → 3.27 | 7 → 8 | 2213 → 2302 |
| In | 108 → 108 | 29.9 → 29.9 | 29.9 → 29.9 | 36.5 → 35.3 | 7.89 → 7.17 | 4.92 → 3.29 | 4.11 → 3.30 | 9 → 8 | 2162 → 2235 |
| Close | 91 → 91 | 30.2 → 30.2 | 30.2 → 30.2 | 35.7 → 36.1 | 7.69 → 6.38 | 4.13 → 2.68 | 3.97 → 2.98 | 6 → 10 | 2166 → 2235 |
| Out | 108 → 108 | 29.9 → 29.9 | 29.9 → 29.9 | 35.6 → 36.3 | 6.76 → 6.89 | 5.57 → 3.28 | 4.30 → 3.30 | 8 → 7 | 2230 → 2296 |
| Down | 183 → 184 | 29.9 → 30.0 | 29.9 → 30.0 | 66.4 → 35.5 | 15.06 → 14.45 | 5.36 → 4.24 | 4.32 → 3.30 | 8 → 11 | 1885 → 1849 |
| Dark | 90 → 91 | 30.0 → 30.3 | 30.0 → 30.3 | 34.8 → 35.8 | 9.59 → 7.74 | 5.19 → 3.92 | 4.20 → 3.25 | 8 → 13 | 1897 → 1853 |
| Up | 184 → 183 | 30.1 → 30.0 | 30.0 → 30.0 | 36.3 → 43.2 | 14.01 → 13.74 | 4.68 → 4.04 | 4.09 → 3.25 | 7 → 11 | 1912 → 1868 |
| Down + in | 183 → 183 | 29.9 → 30.0 | 29.9 → 30.0 | 37.1 → 37.7 | 17.39 → 15.53 | 8.19 → 7.24 | 6.04 → 5.26 | 7 → 7 | 2543 → 2534 |
| Up + out | 183 → 184 | 30.0 → 30.1 | 30.0 → 30.1 | 35.9 → 36.6 | 14.67 → 14.30 | 5.88 → 5.91 | 5.13 → 4.45 | 6 → 9 | 2304 → 2291 |
| Down + in/out | 262 → 261 | 30.1 → 30.0 | 30.1 → 30.0 | 36.2 → 38.4 | 13.86 → 13.99 | 8.31 → 7.60 | 6.06 → 5.14 | 6 → 9 | 2634 → 2570 |
| Film | 120 → 121 | 29.9 → 30.1 | 29.9 → 30.1 | 36.6 → 36.1 | 9.36 → 9.26 | 6.70 → 6.56 | 5.51 → 4.69 | 7 → 10 | 2625 → 2391 |
| Return | 196 → 196 | 30.1 → 30.0 | 30.1 → 30.0 | 36.3 → 35.7 | 12.16 → 12.65 | 4.12 → 4.13 | 4.12 → 3.48 | 10 → 9 | 2441 → 2417 |
| Recovery | 87 → 87 | 28.9 → 28.9 | 29.9 → 29.9 | 35.3 → 35.6 | 10.23 → 9.43 | 3.99 → 3.61 | 4.15 → 3.34 | 6 → 13 | 1936 → 1949 |

## Installed OBS check and limits

A separate recording-only trial used the owner's installed OBS and VLC with disposable scene and profile copies, both rooms uncapped, a separate browser, NVENC and 4K HEVC on the network drive. Game Capture hooked VLC. The recording stopped after about five seconds when VLC's log had not confirmed hardware decoding. All five status samples showed zero render and encoder skips before camera movement. This gives no measured film or fade result under recording load. Nothing streamed.

The installed app remained open after the close command, with exit confirmation enabled. I stopped its verified job PID after recording had finalized. A retry reached the unclean-shutdown prompt. I stopped that startup before it could record. I restored and verified SHA-256 for user.ini, vlcrc, the original scene collection, profile basic.ini and streamEncoder.json. The job recording, copies and private preference backups were removed. The two empty startup markers from these launches remain outside the permitted edit list. OBS may ask about recovery at next launch.

## Branch handoff

Backed up the branch files and brought the QA change into both auditorium pages and shared/page-look.js. The only remaining page differences are the pre-existing QA counters and shot module name. Checked shared script syntax and parsed the inline scripts in both pages. First lobby check found the Christmas camera file missing from the worktree. Linked the existing ignored fly-through art for the retest. Both rooms then loaded with real chat at 30, the auditorium had 119 seated, and manual look selection, independent room settings and Off worked with no observed console errors or failed requests. The auditorium art was already present.

The live checkout, main, hosted site and release package are unchanged. Review this branch before promotion.
