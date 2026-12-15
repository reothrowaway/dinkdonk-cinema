# Job 38 • Installed OBS recording test • 15 Dec 2026

**Hold promotion.** The GL lobby uses much less CPU at the owner's 30 fps. It eliminated the measured incomplete presentations and improved the longest return, flight and poll-tour gaps. The worst individual zoom-in went from 40.1 to 42.2 ms. Uncapped, GL gave 1.74× as many presentations across the whole poll tour and more than twice as many during travel. Wide shots, recovery and return had severe pauses. Those pauses show up in the recordings. The result fails the requirement for more headroom without a new problem.

## What ran

- `experimental/lobby-rewrite` at e1adece2. A is the unchanged `lobby.html`. B is the unchanged `lobby-gl-candidate.html` at SHA-256 `02d69166a1adc4108b8861d869cb0223a60a750659eb7780c65b789f46487936`. Christmas default, everyone=1, no synthetic crowd or CPU stress. Same auditorium throughout. Installed OBS 33.0.3. No stream. The stream service and multi-output configuration were excluded from the copy.
- Copied Moobies 1440p transitions and Angelthump h264 1440p. Kept the 2560×1440 canvas and both 2560×1440 browser sources. NVENC H.264, CBR 8,000 kbps, P5, 1920×1080 at 60 fps. Only browser rates changed, with the job 37 high ceiling and frame limiter and GPU vsync disabled for uncapped. Disabled capture of desktop and microphone audio and omitted the owner's VLC watcher script. Referenced the same Game Capture offscreen in the lobby to keep the hook active while the film scene was off program.
- **Media substitution.** I could not locate a 2160p x265 feature on the mapped Z: drive. Used `flame-game.of.thrones.s04e01.2160p.uhd.bluray.x265.mkv` on Z: instead. This is a TV episode. FFprobe confirmed 3840×2160 10-bit HEVC at 24000/1001. Installed VLC 3.0.21 looped it muted with separate preferences. Its log confirmed D3D11VA on the RTX 3050. OBS logs confirmed a shared texture from vlc.exe for every recording. A separate headless Edge instance loaded DGG chat.
- The packaged relay used 18781, the branch server 18782, the temporary film bridge 18783, chat browser 18784, authenticated OBS control 18785 and OBS browser debugging 18789. Room records were live. Both rooms loaded. The auditorium reached 135 seated guests with an open, keyed screen on each scored visit. The late lobby was quiet. Results do not cover a full evening crowd.
- One visit starts with a six-second wide and three poll cycles of 2.5 seconds in, three held, 2.5 out and three wide. Real eight-film draft and full-resolution weather loop. Then one minute of the camera director, a flight to the auditorium, about six seconds of the film, five seconds warming the lobby, a hard cut and five seconds back. Used ordinary page commands. Separate trace exports between phases add unscored time. The flight window includes preparation, video and cut detection. Film uses the auditorium renderer. Return starts at the cut request.

## What the recording showed

[HTML wide](NOTES-38-evidence/html-wide.jpg) · [GL wide](NOTES-38-evidence/gl-wide.jpg) · [HTML close](NOTES-38-evidence/html-close.jpg) · [GL close](NOTES-38-evidence/gl-close.jpg)

The first two 30 fps recordings after the bridge correction show the same framing, snowy exterior, signage, decorations, poll perspective and legible posters. The guests, speech, animated faces and poster scroll phase vary. No black blocks or empty lobby in those samples. A 160×90 crop inside the projected screen changed over consecutive half-second intervals in both recordings. Only decoded lobby frames are included.

For an independent check of uncapped delivery, decoded the matched poll recordings to 320×180 luma at the recorded 60 fps. Counted consecutive frame differences with mean absolute change ≤0.025 on the 0–255 scale. The longest such wide runs were **117, 150, 117 and 100 ms** in GL and zero in all four HTML visits. Even at exactly zero difference, GL repeated the downsampled picture for 67–83 ms. A quiet picture can give small differences. The check confirms the severity of the wide slowdown without equating every trace gap with a recorded freeze. The one sampled recording per arm at 30 and at 60 had no such run during the poll tour.

## Reading the numbers

- Rows with arrows read HTML → GL. Rates count distinct CEF PipelineReporter STATE_PRESENTED_ALL sequences starting within each marked window, restricted to the renderer PID that emitted the page mark. Gap is the maximum interval between their paired async end events inside one sample, in ms. Gaps across window boundaries are excluded. Missing counts use each presented sequence's own missing-content flag. A dropped sequence does not enter that count. OBS can encode a repeated image without reporting a skipped frame.
- Renderer and GPU process are CPU ms per full browser presentation from process CPU deltas. The GPU process includes other sources. It is not a GPU execution timer. R/E is render-lagged / encoder-skipped frames. Log counts cover complete recordings. Timed counts use OBS GetStats deltas. Board peaks are 500 ms NVIDIA samples in measured windows, including VLC and OBS. The highest was 5,757 of 6,144 MiB in HTML (387 MiB free). GL peaked at 5,655 (489 MiB free). Shorter spikes could be missed.
- Crowd is the time-weighted window-end walker count for the poll tour or all lobby windows, excluding the auditorium. HTML counts non-staff walker nodes and GL reports active people. Matching used group averages, not identical casts. 30 used two ABBA blocks in one launch. 60 ran AB and BA. The second visit of each launch gave the closest comparable pair with poll and full-tour averages within 15%. Across the other two 60 visits the HTML/GL poll gaps were 50.7/36.2 ms, missing 10/0 and skips zero. The other GL flight reached 137.5 ms.
- Uncapped used fresh launches for each scored visit after two difficult same-process switches. Three complete ABBA blocks were available. Selected eight preserving ABBA ABBA order by minimizing the larger relative crowd difference across the two averages, using crowd only. Visits 1, 6, 7, 8, 9, 10, 11 and 12 in chronological order. The differences were 12.0% and 7.4% relative to the smaller mean. These visits were not all adjacent. All twelve results are also pooled below. Across all six fresh runs each, GL had 45 render and 45 encoder skips versus nine each in HTML. All were during flights. The matched subset alone makes that risk look smaller.
- Startup clocks start at OBS process launch or at changing the running HTML input URL to GL. OBS recording began once control was available. Browser marks cover attachment through second 60. The unobserved launch interval is excluded, and the URL switch has no renderer continuity across navigation. Ready means real room, populated lobby, playing 4K loop and, for GL, ready actors. The first six seconds after readiness are also shown separately. No OBS skips in either startup recording. These are one-off diagnostics.

### OBS 30

| Arm | Poll crowd | Lobby crowd | Peak MiB | Log R/E | Timed R/E | Missing / shown | Worst ms | Flight s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 17.70 | 14.71 | 5757 | 1/1 | 1/1 | 81/19775 | 136.7 | 54.8 |
| B | 15.51 | 14.66 | 5510 | 0/0 | 0/0 | 0/19762 | 42.2 | 54.6 |

| Poll tour | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 29.93 | 46.4 | 13.64 | 12.36 | 5757 | 0/0 | 38/4672 |
| B | 29.92 | 42.2 | 3.72 | 7.04 | 5510 | 0/0 | 0/4670 |

| Window | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Settled | 29.99 → 29.99 | 41.7 → 35.8 | 12.26 → 3.43 | 14.39 → 7.42 | 5602 → 5270 | 0/0 → 0/0 | 0/720 → 0/720 |
| In | 29.98 → 30.02 | 40.1 → 42.2 | 13.81 → 3.63 | 11.94 → 6.95 | 5757 → 5438 | 0/0 → 0/0 | 6/900 → 0/901 |
| Close | 30.01 → 29.99 | 44.5 → 36.0 | 11.78 → 3.57 | 7.65 → 6.10 | 5702 → 5510 | 0/0 → 0/0 | 1/1081 → 0/1080 |
| Out | 30.01 → 29.99 | 46.4 → 36.1 | 13.44 → 3.78 | 11.64 → 6.99 | 5715 → 5503 | 0/0 → 0/0 | 2/901 → 0/900 |
| Recovery | 29.71 → 29.68 | 40.5 → 35.7 | 16.49 → 4.09 | 16.71 → 7.87 | 5709 → 5497 | 0/0 → 0/0 | 29/1070 → 0/1069 |
| Director | 29.95 → 29.95 | 72.8 → 41.7 | 12.60 → 3.72 | 12.79 → 7.34 | 5597 → 5345 | 0/0 → 0/0 | 42/7188 → 0/7189 |
| Fly-through | 29.98 → 30.00 | 136.7 → 36.4 | 11.80 → 3.17 | 8.20 → 5.92 | 5509 → 5373 | 1/1 → 0/0 | 1/6570 → 0/6558 |
| Auditorium | 30.04 → 29.99 | 35.5 → 36.7 | 4.96 → 5.02 | 9.27 → 5.69 | 5477 → 5297 | 0/0 → 0/0 | 0/745 → 0/744 |
| Return | 29.99 → 30.04 | 39.8 → 36.3 | 12.75 → 3.76 | 14.08 → 7.35 | 5526 → 5319 | 0/0 → 0/0 | 0/600 → 0/601 |

### OBS uncapped

| Arm | Poll crowd | Lobby crowd | Peak MiB | Log R/E | Timed R/E | Missing / shown | Worst ms | Flight s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 7.55 | 7.02 | 5441 | 9/9 | 9/9 | 35/94602 | 352.1 | 64.1 |
| B | 8.46 | 7.54 | 5655 | 8/8 | 8/8 | 0/90445 | 1179.9 | 55.2 |

| Poll tour | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 157.65 | 44.7 | 12.29 | 11.95 | 5171 | 0/0 | 17/24632 |
| B | 273.95 | 262.5 | 7.29 | 8.63 | 5058 | 0/0 | 0/42771 |

| Window | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Settled | 164.50 → 6.46 | 33.7 → 214.9 | 11.27 → 207.49 | 14.11 → 377.49 | 4880 → 4536 | 0/0 → 0/0 | 0/3952 → 0/155 |
| In | 151.17 → 333.54 | 41.6 → 262.5 | 12.88 → 5.97 | 12.06 → 6.98 | 5065 → 4910 | 0/0 → 0/0 | 9/4545 → 0/10017 |
| Close | 183.40 → 587.21 | 35.6 → 171.0 | 11.25 → 4.15 | 7.39 → 3.88 | 5138 → 4956 | 0/0 → 0/0 | 0/6613 → 0/21153 |
| Out | 158.93 → 348.52 | 44.7 → 158.3 | 12.44 → 6.47 | 11.33 → 6.93 | 5093 → 5058 | 0/0 → 0/0 | 1/4774 → 0/10467 |
| Recovery | 131.66 → 27.17 | 31.2 → 211.6 | 13.90 → 65.85 | 17.04 → 88.01 | 5171 → 4821 | 0/0 → 0/0 | 7/4748 → 0/979 |
| Director | 150.16 → 60.47 | 70.8 → 444.3 | 12.48 → 24.53 | 14.74 → 40.26 | 5034 → 4669 | 0/0 → 0/0 | 18/36042 → 0/14514 |
| Fly-through | 99.20 → 107.52 | 352.1 → 1179.9 | 20.29 → 7.02 | 20.81 → 15.54 | 5441 → 5655 | 9/9 → 8/8 | 0/25441 → 0/23740 |
| Auditorium | 270.05 → 376.16 | 27.0 → 302.4 | 4.88 → 3.47 | 6.99 → 4.96 | 5077 → 5086 | 0/0 → 0/0 | 0/6700 → 0/9333 |
| Return | 89.22 → 4.35 | 59.6 → 527.5 | 20.09 → 279.04 | 25.69 → 562.27 | 5081 → 5090 | 0/0 → 0/0 | 0/1787 → 0/87 |

### OBS 60

| Arm | Poll crowd | Lobby crowd | Peak MiB | Log R/E | Timed R/E | Missing / shown | Worst ms | Flight s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 7.35 | 5.61 | 5596 | 0/0 | 0/0 | 11/9883 | 59.7 | 54.7 |
| B | 6.47 | 5.71 | 5357 | 0/0 | 0/0 | 0/9259 | 52.3 | 54.7 |

| Poll tour | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 59.78 | 59.7 | 13.53 | 13.21 | 5596 | 0/0 | 8/2334 |
| B | 59.93 | 21.4 | 2.93 | 5.72 | 5357 | 0/0 | 0/2338 |

| Window | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Settled | 59.92 → 59.99 | 20.8 → 18.9 | 12.53 → 2.84 | 16.48 → 6.39 | 5474 → 5094 | 0/0 → 0/0 | 0/360 → 0/360 |
| In | 59.97 → 60.11 | 21.1 → 21.4 | 13.93 → 2.99 | 12.49 → 5.76 | 5596 → 5277 | 0/0 → 0/0 | 0/450 → 0/451 |
| Close | 59.69 → 59.98 | 35.6 → 18.6 | 12.35 → 2.64 | 8.57 → 4.72 | 5586 → 5357 | 0/0 → 0/0 | 0/538 → 0/540 |
| Out | 59.62 → 59.97 | 59.7 → 18.6 | 14.32 → 2.88 | 13.07 → 5.51 | 5527 → 5357 | 0/0 → 0/0 | 0/448 → 0/450 |
| Recovery | 59.75 → 59.64 | 21.4 → 19.3 | 14.36 → 3.26 | 16.39 → 6.42 | 5591 → 5252 | 0/0 → 0/0 | 8/538 → 0/537 |
| Director | 59.97 → 59.95 | 21.2 → 19.6 | 11.52 → 3.31 | 13.28 → 5.95 | 5455 → 5246 | 0/0 → 0/0 | 3/3598 → 0/3597 |
| Fly-through | 60.00 → 48.52 | 36.7 → 52.3 | 9.65 → 2.77 | 5.64 → 5.16 | 5221 → 5001 | 0/0 → 0/0 | 0/3280 → 0/2652 |
| Auditorium | 59.81 → 59.99 | 34.7 → 25.7 | 4.61 → 4.22 | 7.21 → 4.19 | 5308 → 5064 | 0/0 → 0/0 | 0/371 → 0/372 |
| Return | 59.97 → 59.97 | 19.5 → 19.0 | 11.37 → 3.06 | 12.19 → 6.88 | 5309 → 5062 | 0/0 → 0/0 | 0/300 → 0/300 |

### Startup and live URL change, uncapped

| Source | Attach s | Ready s | Covered s | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HTML | 8.00 | 11.42 | 51.99 | 190.93 | 273.0 | 9.70 | 11.77 | 4825 | 0/0 | 0/9927 |
| GL | 3.49 | 9.55 | 56.30 | 14.51 | 684.2 | 97.60 | 161.58 | 4634 | 0/0 | 0/817 |
| HTML to GL | 1.30 | 7.05 | 58.70 | 18.79 | 331.2 | 73.92 | 125.93 | 4603 | 0/0 | 0/1103 |

| First six ready seconds | Crowd | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HTML | 6 | 201.56 | 12.6 | 9.13 | 11.34 | 4537 | 0/0 | 0/1210 |
| GL | 7 | 15.16 | 214.7 | 86.05 | 159.84 | 4445 | 0/0 | 0/91 |
| HTML to GL | 9 | 15.83 | 149.3 | 88.64 | 153.04 | 4588 | 0/0 | 0/95 |

### All completed fresh uncapped visits

| Arm | Poll crowd | Lobby crowd | Peak MiB | Log R/E | Timed R/E | Missing / shown | Worst ms | Flight s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 7.25 | 6.13 | 5497 | 9/9 | 9/9 | 53/142279 | 352.1 | 61.1 |
| B | 8.90 | 7.98 | 5655 | 45/45 | 45/45 | 1/124688 | 1179.9 | 55.3 |

| Poll tour | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 152.63 | 171.7 | 12.67 | 12.45 | 5171 | 0/0 | 26/35774 |
| B | 271.31 | 363.2 | 7.36 | 8.71 | 5058 | 0/0 | 1/63537 |

| Window | Presented/s | Max gap ms | Renderer | GPU process | Peak MiB | Skips R/E | Missing / shown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Settled | 162.72 → 6.69 | 33.7 → 363.2 | 11.37 → 197.22 | 14.28 → 364.98 | 4880 → 4648 | 0/0 → 0/0 | 0/5864 → 0/241 |
| In | 143.25 → 344.70 | 171.7 → 262.5 | 13.51 → 5.79 | 12.88 → 6.70 | 5108 → 4930 | 0/0 → 0/0 | 13/6460 → 0/15526 |
| Close | 177.00 → 575.41 | 37.9 → 171.0 | 11.65 → 4.29 | 7.79 → 3.98 | 5138 → 4956 | 0/0 → 0/0 | 1/9572 → 1/31095 |
| Out | 153.76 → 339.30 | 58.9 → 224.9 | 12.85 → 6.63 | 11.83 → 7.07 | 5093 → 5058 | 0/0 → 0/0 | 1/6930 → 0/15285 |
| Recovery | 128.45 → 25.72 | 49.2 → 211.6 | 14.20 → 68.91 | 17.53 → 93.18 | 5171 → 4821 | 0/0 → 0/0 | 11/6948 → 0/1390 |
| Director | 154.08 → 44.83 | 70.8 → 444.3 | 12.17 → 32.20 | 14.35 → 54.28 | 5034 → 4669 | 0/0 → 0/0 | 27/55476 → 0/16141 |
| Fly-through | 103.58 → 98.17 | 352.1 → 1179.9 | 19.63 → 7.56 | 19.64 → 17.11 | 5497 → 5655 | 9/9 → 45/45 | 0/37983 → 0/32568 |
| Auditorium | 274.48 → 330.71 | 27.0 → 373.8 | 4.82 → 3.89 | 7.06 → 5.76 | 5077 → 5086 | 0/0 → 0/0 | 0/10215 → 0/12314 |
| Return | 94.21 → 4.26 | 59.6 → 622.3 | 19.01 → 276.97 | 24.49 → 572.04 | 5081 → 5090 | 0/0 → 0/0 | 0/2831 → 0/128 |

## Exceptions and handoff

- One preliminary HTML visit ended with four render and four encoder skips. The free-space guard prevented the next visit. C: dropped below the required 10 GiB floor twice, to 8.23 GiB before timing and 5,960 MiB after that visit, then recovered after OBS exit. All recordings were on Z:. I removed the two job 37 package scratch trees after matching their contents to the retained ZIP, then the inactive job 33–37 Edge test profiles. Added a ten-second disk check for subsequent visits. Final free space was about 23 GiB.
- The first GL warm return failed because the bridge only recognizes production and QA lobby names. Added the candidate filename in the disposable loopback bridge and restarted the 30 series. No production bridge change is needed for a page promoted to lobby.html. A trial at the candidate URL needs the same recognition in its test bridge. An earlier HTML/GL pair before this correction is excluded.
- Two further uncapped GL attempts after another source visit are excluded from the fresh-launch tables. One had a 1,142 ms poll-tour presentation gap and never cut within the initial 80-second timeout. The other showed a 153.1-second flight window, with video position 48 seconds at 140 seconds elapsed. The cut and return worked but the trace export timed out. Its poll gap was 323.5 ms. Neither recording logged OBS skips. The GL application, Chromium under uncapped load and the transition video have not been isolated from one another. Fresh GL launches still showed the wide pauses.
- Investigate uncapped wide and return delivery, plus flight contention, before a live trial. Repeat the matched test with a busier relay and the intended feature film when available. Keep the live HTML lobby in place.
- Closed installed OBS and VLC, stopped the isolated browser and services and checked 18780–18789. Verified SHA-256 of user.ini, vlcrc, original collection, profile basic.ini and streamEncoder.json against their preflight copies. Removed the QA collection and profile, temporary preferences and backups, all 31 recordings and the temporary recording folder. Traces remain local. No live page edit, deployment or release.
