# Cinema headroom under 4K VLC game capture

2 Dec 2026 · `experimental/stream-load`

**The fixed WebGL auditorium leaves the most playback headroom with the real movie on screen.** At the owner's 30 fps setting, the fresh HTML reference had eight late frames during lighting changes and a 437 ms page gap on the cut into cinema. Fixed WebGL had zero late frames and a 57 ms cut gap. It averaged 60 fps synced and 168 fps in the separate uncapped probe. Fine bright flecks on some seat backs are visible in WebGL close-ups. The comparison and decoded-film evidence are in [Job 15b](#job-15b-webgl-with-the-film).

## Job 15 before the WebGL film fix

**In the original job 15 tests, the HTML rooms with the off room hidden and the legacy OBS looks disabled left the most usable headroom.** They preserve the film and full-resolution art. The separate uncapped HTML auditorium averaged 75–97 fps across equivalent configurations, with worst gaps of 439 and 305 ms. Keeping the off room drawing averaged 79 fps in that probe but had an 893 ms worst gap and substantially slower on-program OBS sources. The WebGL auditorium reached 150 fps in the probe while covering the movie.

The owner's 30 fps reference reproduced two separate hitches. The auditorium recorded **69 late gaps** on the first run and **25** on the repeat. Every late gap landed in a lighting change, and both runs reached **100 ms**. The first cut into the hidden auditorium had a **738 ms page gap**, then **755 ms** on the repeat. The lobby's regular scenario had zero late gaps in either run, but its first cut had a **409 ms gap**, then **656 ms**. OBS recorded all four room scenarios with zero render or output skips. A viewer can see a stalled browser source in a recording whose encoder meets every deadline.

At synced 60 the current auditorium averaged **51 fps**, with **681 late gaps**. During the four fades it averaged **34, 38, 36 and 25 fps**. The uncapped Edge copy under recording load averaged **75 fps** in the auditorium and **76 fps** in the lobby. Both uncapped room scenarios also produced OBS render and encoding skips.

**The WebGL candidate hid the movie.** The game-capture source showed VLC playing. A simultaneous program-scene capture showed a solid gray rectangle in its place. The decoded wide frames four seconds apart had identical center-screen luma in the synced WebGL run. The ordinary HTML recording showed the moving film in the same position. WebGL's three late auditorium gaps at 60 are measurements of this broken picture. The WebGL canvas uses an opaque context and draws the screen area above the underlying game capture.

**Both legacy browser shaders were already off.** I copied each filter's exact settings onto a held 1280×720 image in a temporary QA scene. Every decoded RGBA pixel matched between the bare image and the disabled filter in both rooms. Enabling the old filter changed the mean absolute RGB channel value by **6.576/255** in the lobby and **4.843/255** in the auditorium. The browser-source shader repeat therefore measures run-to-run variation. The auditorium color key and the film's live corner-pin shader stayed enabled throughout the performance tests.

**Keeping the off room drawing bought a shorter cut at a high cost.** On the synced-60 repeat with verified film, the page cut gap fell from **574 to 38 ms** into the auditorium and **302 to 61 ms** into the lobby. The room scenarios fell from **51 to 22 fps** and **58 to 30 fps**, respectively. The four auditorium fades averaged **10–14 fps**. The first successful VLC hook on this repeat came **8.12 seconds after the cinema cut**. Decoded wide, close and lighting frames then showed the movie. Under added uncapped Edge contention the two OBS sources averaged only **12 and 11 fps** when on program, even though the separate Edge room averaged 79 and 75 fps.

The first synced-60 attempt with both rooms drawing revealed a separate failure. Its recording showed the off-room lobby marquee through the auditorium aperture in the opening wide shot, first close-up and first fade. The VLC picture appeared later. OBS cut into cinema at **04:26:35.902** and first reacquired the VLC texture at **04:28:59.096**, approximately **143 seconds after the cut**. The hook was active for only **5.0 of 110.2 scenario seconds**. A moving center crop, an enabled film scene item and an open page aperture all seemed healthy during that failure. The collector retained the failed acquisition and gated the repeat on a successful game-capture hook.

At the owner's 30 fps, keeping both rooms drawing produced a **36 ms page cut gap in each direction**. VLC hooked after **4.05 seconds** and stayed hooked for the whole auditorium scenario. The rooms averaged **22 fps in cinema and 23 fps in the lobby**. The auditorium had **505 late gaps**, including a **467 ms** fade gap, and OBS reported **13 encoding skips**. Keeping the off room hidden preserved more playback headroom.

The two ordinary 30 fps recordings peaked at **5,332 and 5,038 MiB** on the 6,144 MiB board, leaving **812 and 1,106 MiB** at their tightest sampled points. In the repeated auditorium scenario the graphics kernel attributed local-memory peaks of **319 MiB to OBS**, **1,723 MiB to its browser helpers** and **782 MiB to VLC**. The first uncapped HTML recording reached **5,856 MiB**, leaving 288 MiB, and OBS began missing deadlines. The normal 30 fps runs reproduced the room hitches with substantially more memory available and a clean encoder.

On the successful remux test at synced 60, the auditorium averaged **52 fps** with **679 late gaps**, versus 51 fps and 681 on the first encode run. Its worst gap increased from 117 to **150 ms**. The lobby averaged **52 fps**. OBS had zero render and encoding skips in both remux scenarios. VLC's auditorium decode engine averaged **9.5%** on the remux versus **7.4%** on the original synced encode. Its local-memory peak was **784 MiB**. The remux was over twice the container bitrate, and its normal playback reproduced the same auditorium fade bottleneck.

The CPU stress run used eight duty-cycled workers on 16 logical processors and switched VLC back to the original encode. At synced 60, host CPU averaged **90.5% in cinema and 92.2% in the lobby**. The pages fell to **26 and 28 fps**, the auditorium fades ran at **12–14 fps**, and its cut gap reached **1,145 ms**. OBS still recorded both scenarios with zero render or output skips. CPU contention can reproduce additional judder even with room left on the GPU and an encoder meeting its deadline.

Adding the uncapped Edge room on top of the CPU workers pushed host CPU to **99.0 to 99.9%**. The on-program OBS source delivered **21 fps in cinema and 20 fps in the lobby**. The separate Edge pages averaged 72 and 56 fps, with worst gaps of 521 and 953 ms. OBS lost 30 render frames and skipped 32 output frames during that lobby scenario.

## What ran

The installed OBS 32.2.2 ran the owner's Advanced output profile in a copy of the scene collection named **QA real load**. OBS composited at 2560×1440 and recorded 1920×1080 at 60 fps. Its log confirmed NVENC H.264, CBR 8,000 kbps, preset P5 and AAC 320 kbps. Only the two browser-source rates changed for the 30 and 60 comparisons. The canvas, output rate, encoder, source dimensions, art and zoom resolution stayed at their stream settings.

VLC 3.0.21 played a muted, looping 2160p HEVC file from the owner's movie drive using D3D11VA. The encode and remux were both 3840×2160 Main 10 HDR at 23.98 fps. Their container-average bitrates were 31.064 and 69.225 Mbps. Windows attributed video decode to VLC on the RTX 3050. OBS reported a successful D3D11 shared-texture hook into VLC. The copied collection used its own game-capture source, color key, live corner pin and real film bridge. Each auditorium scenario selected the film and verified that OBS had enabled the film item and the page had opened the aperture. Two decoded wide frames per recording checked what reached the MP4.

The test served the live rooms and the experimental auditorium from `experimental/webgl-rooms` at `868a2646` on 18780. The full-house seed came from the requested 18773 room. An independent relay on 18781 delivered a real DGG roster and chat messages. The test bridge used 18782. The owner's Chrome process remained open. A separate headless Edge window showed the real DGG chat throughout the measured series so the browser workload could be reproduced without inspecting personal tabs. A setup recording that began before this window opened is excluded.

## Reading the results

The `today` legs use the saved HTML layout. `webgl` changes the auditorium renderer. `resident` draws the other browser source underneath the room on program. `shaders` explicitly disables the two already-disabled looks. `resident60` retains the failed movie acquisition and `resident60-film` is the valid film-on repeat. `ref30-retry` repeats the ordinary 30 fps reference after restarting QA OBS. `remux` changes only the movie on the ordinary layout. `cpu` adds CPU load to the ordinary encode. The `edge` suffix identifies a separate uncapped room running while OBS records.

- Each leg visits the auditorium and lobby in that order. The destination spends at least 30 seconds off program before a raw OBS Cut. The first 12 seconds are the cut window. The scenario begins 40 seconds after the cut. The lobby scenario lasts 86 seconds and the auditorium scenario lasts 110 seconds. Each uses the steps and commands from `stut60`, with the automatic camera director off so it cannot override the scripted zooms. Chat arrivals, camera follow targets, the cinema look and movie frames can vary.
- Step cells give **average fps / p95 gap ms / worst gap ms / late gaps**. The late threshold is 50 ms for custom 30 and 25 ms for synced 60. Uncapped Edge uses 25 ms as a common missed-60-deadline threshold. A gap crossing a step boundary is excluded. The before/after OBS counters cover each complete room scenario, including boundaries. OBS render time is the duration-weighted mean of its reported average-render-time samples at step boundaries.
- The cut's page gap uses callback delivery time and includes the wait from the switch request to the first callback. The decoded output column measures the longest nearly unchanged span in the first two seconds after the scene image changes. It uses mean absolute luma change below 0.20 at 240×135. Dark or slowly moving images can satisfy that threshold while the movie or a few chatters still move. Interpret it alongside the callback gap.
- Board memory and utilization come from NVIDIA at half-second intervals. Windows GPU Process Memory and GPU Engine counters use the RTX adapter LUID, sample approximately every two seconds and group matching PIDs. Per-process peaks can occur at different times. CEF includes the OBS browser helper processes. Edge includes the DGG chat and, in uncapped runs, the extra room browser. GPU engine percentages cover different engines. CPU is whole-host busy time and OBS's sampled process percentage.
- During uncapped legs the copied OBS sources remain synced to 60 and record the same scenario. A separate 2560×1440 Edge page runs that room with GPU vsync and its frame limit disabled. The OBS auditorium owns the corner-pin bridge and presents the movie. Standalone Edge uses the page's ordinary browser film treatment. These legs measure additional page headroom under contention and include the cost of the extra browser.

**Windows memory accounting.** The PDH columns marked with an asterisk are raw process-counter readings in MiB. The OBS counter rose past **11,000 MiB** during the first synced run on a **6,144 MiB** board. That reading cannot describe physical occupancy. NVIDIA board memory determines the headroom reported here. Microsoft documents inflated readings from the GPU Process Memory counter. [Microsoft's counter advisory](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/gpu-process-memory-counters-report-wrong-value)

A second sampler queried the graphics kernel for each process's local-segment `CurrentUsage` on the same adapter. It began during the first uncapped auditorium run. Its sample counts identify coverage. These are separate process-accounting figures, and summing them does not reconstruct board occupancy. [Windows graphics-kernel memory query](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/d3dkmthk/ns-d3dkmthk-_d3dkmt_queryvideomemoryinfo)

**Encoding counters.** The output column uses `GetStats.outputSkippedFrames`. The named `adv_file_output` status returned zero skips during the first uncapped leg. OBS's own stop log independently reported **117 frames skipped due to encoding lag** and **108 lost to rendering stalls** over that full recording, including cuts and warm-up. The two scenario windows accounted for 114 encoding skips and 105 rendering skips.

## Repeating a leg

Follow the OBS/VLC preflight and restoration steps in the job brief. Point both browser sources in the QA copy to the isolated server and relay before opening OBS. Start the bridge only after the QA collection is active. The driver checks the live collection and profile names, current recording/streaming state, video dimensions, source URLs and the VLC game-capture target.

Run `node roxy3d/tools/real-load.mjs <private-output-directory> <unique-label> <variant> <mode>`. The variants are `current`, `webgl`, `resident` and `shaders-off`. The modes are `30`, `60` and `edge`. The two memory samplers write `wddm.jsonl` and `resident-memory.jsonl` to that directory. The kernel sampler takes the NVIDIA adapter LUID from the Windows DirectX registry. The CPU stress helper uses half the logical processors with a 95 ms busy / 5 ms sleep cycle.

After OBS stops each recording, `real-load-frames.py <directory> <label> <ffmpeg>` decodes the path returned by OBS. `node roxy3d/tools/real-load-tables.mjs <directory> <labels...>` generates the tables. Supply `--obs-logs` followed by the dated OBS log paths to regenerate the normalized VLC hook timeline. The raw counters, frame times and recording paths are private local evidence.

Two setup attempts are excluded. Claude's recording guard stopped a 30 fps repeat at 05:00:06 and the next attempted recording at 05:02:01. Its log reported 4.00 and 4.01 GB against its 4 GB single-file limit. The finalized MP4s were **276.6 and 4.9 MiB**. In this OBS session the reported byte total carried over between recordings. I verified the completed evidence, deleted the 13 exact QA recording paths accumulated to that point (3.74 GiB), closed the QA OBS instance gracefully, restored the two INIs and verified the original collection, profile and VLC preferences. I reopened the QA collection for the remaining measurements. The guard reconnected with its original limits and over 34 GiB free.

The first remux attempt ended in an OBS crash during VLC hook acquisition at 05:24:30. OBS still answered websocket queries with recording active and unpaused. Its recording clock stayed at 54.299 s, its render counter at 52,662 and its output counter at 3,260 across repeated reads. Closing the QA VLC process did not resume them. The OBS crash log recorded an access violation. Its fault header and the timing do not establish which component caused it. The crash handler exited after declining clipboard copy. I restored the INIs, checked the originals again and started normal-mode QA OBS with the remux already playing. The incomplete recording has no scenario row.

## Board headroom across each recording

| Leg | Peak board MiB | Smallest sampled free MiB | Peak board % | Peak GPU busy % |
| --- | --- | --- | --- | --- |
| today30 | 5332 | 812 | 86.8 | 58 |
| today60 | 5077 | 1067 | 82.6 | 64 |
| today-edge | 5856 | 288 | 95.3 | 100 |
| webgl60 | 4730 | 1414 | 77.0 | 62 |
| webgl-edge | 5704 | 440 | 92.8 | 100 |
| resident60 | 4786 | 1358 | 77.9 | 70 |
| resident-edge | 5693 | 451 | 92.7 | 100 |
| shaders60 | 4315 | 1829 | 70.2 | 65 |
| shaders-edge | 5549 | 595 | 90.3 | 100 |
| resident30 | 5080 | 1064 | 82.7 | 76 |
| resident60-film | 5091 | 1053 | 82.9 | 75 |
| ref30-retry | 5038 | 1106 | 82.0 | 56 |
| remux60-retry | 4879 | 1265 | 79.4 | 77 |
| remux-edge | 5753 | 391 | 93.6 | 100 |
| cpu60 | 4742 | 1402 | 77.2 | 61 |
| cpu-edge | 5544 | 600 | 90.2 | 100 |

| Leg | First successful VLC hook after cinema cut, ms | Seconds hooked / auditorium scenario seconds |
| --- | --- | --- |
| today30 | 63 | 110.1 / 110.1 |
| today60 | 50 | 110.1 / 110.1 |
| today-edge | 17 | 110.2 / 110.2 |
| webgl60 | 60 | 110.1 / 110.1 |
| webgl-edge | 46 | 110.1 / 110.1 |
| resident60 | 143218 | 5.0 / 110.2 |
| resident-edge | 69 | 110.6 / 110.6 |
| shaders60 | 48 | 110.2 / 110.2 |
| shaders-edge | 48 | 110.3 / 110.3 |
| resident30 | 4050 | 110.1 / 110.1 |
| resident60-film | 8122 | 110.1 / 110.1 |
| ref30-retry | 23 | 110.1 / 110.1 |
| remux60-retry | 37 | 110.1 / 110.1 |
| remux-edge | 66 | 110.3 / 110.3 |
| cpu60 | 60 | 110.3 / 110.3 |
| cpu-edge | 61 | 110.6 / 110.6 |

## Auditorium

| Leg | Walkers | Page fps | Late | p95 ms | Worst ms | OBS render skips/frames | Output skips/frames | OBS render ms | Host / OBS CPU % | GPU / encode / decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today30 | 137 | 29 | 69 | 33.4 | 100 | 0/6606 | 0/6606 | 0.45 | 26.9 / 0.98 | 39.1 / 24.5 / 7.4 |
| today60 | 135 | 51 | 681 | 33.4 | 117 | 0/6608 | 0/6608 | 0.48 | 31.3 / 1.13 | 50.4 / 24.0 / 7.3 |
| today-edge | 136 | 75 | 577 | 29.8 | 439 | 14/6613 | 14/6613 | 1.09 | 71.1 / 1.96 | 76.5 / 21.6 / 6.9 |
| webgl60 | 138 | 60 | 3 | 16.8 | 33 | 0/6605 | 0/6605 | 0.49 | 25.4 / 1.13 | 43.6 / 24.0 / 7.4 |
| webgl-edge | 136 | 150 | 4 | 9.7 | 34 | 0/6609 | 0/6609 | 0.61 | 48.2 / 1.53 | 96.8 / 21.4 / 6.7 |
| resident60 | 137 | 19 | 1833 | 133.3 | 433 | 0/6609 | 0/6609 | 0.80 | 45.8 / 1.55 | 43.3 / 24.4 / 6.7 |
| resident-edge | 135 | 79 | 576 | 29.5 | 893 | 56/6636 | 85/6636 | 0.96 | 73.4 / 2.17 | 69.9 / 21.5 / 7.1 |
| shaders60 | 139 | 44 | 1264 | 50.0 | 117 | 0/6611 | 0/6611 | 0.53 | 36.3 / 1.26 | 48.8 / 24.1 / 8.1 |
| shaders-edge | 135 | 97 | 443 | 22.2 | 305 | 0/6620 | 0/6620 | 0.73 | 64.4 / 1.73 | 78.2 / 21.8 / 7.2 |
| resident30 | 135 | 22 | 505 | 100.0 | 467 | 0/6607 | 13/6607 | 0.61 | 40.4 / 1.30 | 45.2 / 24.4 / 10.8 |
| resident60-film | 136 | 22 | 2040 | 100.0 | 367 | 0/6607 | 0/6607 | 0.67 | 43.7 / 1.08 | 45.5 / 24.2 / 7.4 |
| ref30-retry | 135 | 30 | 25 | 33.4 | 100 | 0/6605 | 0/6605 | 0.45 | 22.7 / 0.76 | 35.3 / 24.3 / 7.4 |
| remux60-retry | 135 | 52 | 679 | 33.4 | 150 | 0/6608 | 0/6608 | 0.48 | 30.6 / 1.29 | 51.9 / 23.3 / 8.7 |
| remux-edge | 135 | 104 | 441 | 21.6 | 366 | 0/6620 | 0/6620 | 0.75 | 63.2 / 1.80 | 83.6 / 21.4 / 8.1 |
| cpu60 | 136 | 26 | 2110 | 83.4 | 267 | 0/6620 | 0/6620 | 1.05 | 90.5 / 2.08 | 40.9 / 24.9 / 7.8 |
| cpu-edge | 135 | 72 | 741 | 35.2 | 521 | 0/6634 | 0/6634 | 1.08 | 99.0 / 2.12 | 71.2 / 21.4 / 6.5 |

| Leg | Board peak MiB | PDH OBS* | PDH CEF* | PDH VLC* | PDH Edge* | PDH largest CEF PID* | 3D % OBS / CEF / VLC | VLC decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today30 | 4916 | 513 | 2887 | 784 | 137 | 2887 | 6.8 / 15.8 / 0.4 | 7.6 |
| today60 | 4936 | 10566 | 2848 | 784 | 173 | 2848 | 6.2 / 24.2 / 0.4 | 7.4 |
| today-edge | 5801 | 12704 | 2608 | 787 | 1731 | 2608 | 5.0 / 15.2 / 0.5 | 7.0 |
| webgl60 | 4108 | 36491 | 2319 | 784 | 145 | 2319 | 17.0 / 20.9 / 0.4 | 7.5 |
| webgl-edge | 5210 | 45692 | 2376 | 784 | 1253 | 2376 | 3.6 / 15.6 / 0.4 | 6.8 |
| resident60 | 4771 | 56327 | 2877 | 784 | 173 | 2877 | 11.9 / 19.1 / 0.1 | 6.8 |
| resident-edge | 5693 | 56348 | 2574 | 784 | 1644 | 2574 | 5.6 / 11.2 / 0.4 | 7.0 |
| shaders60 | 4105 | 65781 | 2328 | 784 | 114 | 2328 | 7.1 / 27.1 / 0.4 | 7.9 |
| shaders-edge | 5483 | 70300 | 2353 | 784 | 1789 | 2353 | 4.8 / 15.0 / 0.4 | 7.4 |
| resident30 | 5042 | 74205 | 3237 | 784 | 132 | 3237 | 8.7 / 22.9 / 0.3 | 6.6 |
| resident60-film | 5015 | 418 | 3191 | 787 | 156 | 3191 | 6.5 / 22.3 / 0.7 | 7.4 |
| ref30-retry | 4619 | 501 | 2845 | 785 | 137 | 2845 | 13.7 / 14.7 / 0.4 | 7.6 |
| remux60-retry | 4627 | 1084 | 2765 | 786 | 167 | 2765 | 3.6 / 27.1 / 0.5 | 9.5 |
| remux-edge | 5753 | 21504 | 2651 | 788 | 1510 | 2651 | 4.4 / 15.1 / 1.2 | 8.0 |
| cpu60 | 4252 | 24978 | 2379 | 784 | 158 | 2379 | 9.0 / 19.3 / 0.4 | 8.1 |
| cpu-edge | 5517 | 26304 | 2334 | 784 | 1634 | 2334 | 6.5 / 12.7 / 0.4 | 6.9 |

| Leg | Kernel samples | Local peak OBS MiB | Local peak CEF MiB | Local peak VLC MiB | Local peak Edge MiB |
| --- | --- | --- | --- | --- | --- |
| today30 | 0 | — | — | — | — |
| today60 | 0 | — | — | — | — |
| today-edge | 52 | 315 | 1211 | 785 | 1154 |
| webgl60 | 55 | 306 | 1620 | 782 | 142 |
| webgl-edge | 55 | 319 | 1135 | 782 | 950 |
| resident60 | 55 | 315 | 1882 | 782 | 91 |
| resident-edge | 55 | 315 | 2244 | 782 | 1192 |
| shaders60 | 55 | 306 | 1733 | 782 | 109 |
| shaders-edge | 55 | 315 | 1239 | 782 | 943 |
| resident30 | 55 | 325 | 1872 | 782 | 80 |
| resident60-film | 54 | 315 | 1853 | 785 | 71 |
| ref30-retry | 55 | 319 | 1723 | 782 | 134 |
| remux60-retry | 54 | 305 | 1713 | 784 | 161 |
| remux-edge | 55 | 315 | 1195 | 785 | 1180 |
| cpu60 | 55 | 318 | 1734 | 782 | 163 |
| cpu-edge | 54 | 303 | 1237 | 782 | 1012 |

| Leg | Before cut | First callback ms | Longest gap in first 2 s, ms | Cut render skips | Cut output skips | Scene change in MP4, ms | Longest near-static output, ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| today30 | hidden | 28 | 738 | 0 | 0 | 100 | 1017 |
| today60 | hidden | 25 | 574 | 0 | 0 | 83 | 1017 |
| today-edge | hidden | 21 | 526 | 0 | 0 | 100 | 717 |
| webgl60 | hidden | 46 | 56 | 0 | 0 | 100 | 1050 |
| webgl-edge | hidden | 44 | 73 | 0 | 0 | 100 | 1800 |
| resident60 | drawing | 20 | 97 | 1 | 1 | 117 | 2017 |
| resident-edge | drawing | 7 | 101 | 0 | 0 | 100 | 217 |
| shaders60 | hidden | 69 | 1385 | 0 | 0 | 83 | 1133 |
| shaders-edge | hidden | 48 | 667 | 0 | 0 | 117 | 933 |
| resident30 | drawing | 5 | 36 | 0 | 0 | 100 | 1633 |
| resident60-film | drawing | 21 | 38 | 0 | 0 | 133 | 1833 |
| ref30-retry | hidden | 24 | 755 | 0 | 0 | 133 | 817 |
| remux60-retry | hidden | 36 | 631 | 0 | 0 | 83 | 883 |
| remux-edge | hidden | 49 | 749 | 1 | 1 | 83 | 533 |
| cpu60 | hidden | 81 | 1145 | 0 | 0 | 100 | 1867 |
| cpu-edge | hidden | 109 | 1238 | 1 | 1 | 117 | 1233 |

| Step | today30 | today60 | today-edge | webgl60 |
| --- | --- | --- | --- | --- |
| settled wide | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 17 / 0 | 95 / 17.0 / 33 / 7 | 60 / 16.8 / 17 / 0 |
| zoom 2.6 follow #1 | 30 / 33.4 / 33 / 0 | 60 / 16.7 / 17 / 0 | 99 / 13.5 / 21 / 0 | 60 / 16.8 / 17 / 0 |
| back to wide #1 | 30 / 33.4 / 33 / 0 | 60 / 16.8 / 17 / 0 | 95 / 15.2 / 28 / 2 | 60 / 16.7 / 17 / 0 |
| zoom 2.6 follow #2 | 30 / 33.4 / 33 / 0 | 60 / 16.7 / 17 / 0 | 85 / 18.0 / 36 / 3 | 60 / 16.8 / 17 / 0 |
| back to wide #2 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 17 / 0 | 115 / 13.2 / 35 / 1 | 60 / 16.7 / 17 / 0 |
| zoom 2.6 follow #3 | 30 / 33.4 / 33 / 0 | 60 / 16.8 / 17 / 0 | 123 / 10.6 / 19 / 0 | 60 / 16.8 / 17 / 0 |
| back to wide #3 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 17 / 0 | 137 / 9.4 / 14 / 0 | 60 / 16.8 / 17 / 0 |
| lights down | 26 / 66.7 / 100 / 27 | 34 / 66.7 / 100 / 121 | 63 / 33.7 / 439 / 60 | 60 / 16.8 / 33 / 1 |
| settled dark | 30 / 33.4 / 34 / 0 | 52 / 33.4 / 50 / 59 | 82 / 19.7 / 50 / 8 | 60 / 16.8 / 17 / 0 |
| zoom follow (dark) | 30 / 33.4 / 34 / 0 | 51 / 33.4 / 50 / 39 | 58 / 27.7 / 34 / 24 | 60 / 16.8 / 17 / 0 |
| wide (dark) | 30 / 33.4 / 33 / 0 | 55 / 33.3 / 33 / 20 | 64 / 23.3 / 34 / 5 | 60 / 16.8 / 17 / 0 |
| lights up + zoom follow | 27 / 66.7 / 100 / 25 | 38 / 50.0 / 100 / 143 | 28 / 63.2 / 194 / 153 | 60 / 16.7 / 17 / 0 |
| wide | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 17 / 0 | 81 / 19.3 / 88 / 5 | 60 / 16.8 / 17 / 0 |
| lights down + wide | 28 / 66.6 / 67 / 13 | 36 / 50.1 / 83 / 132 | 39 / 54.6 / 100 / 127 | 60 / 16.8 / 33 / 2 |
| lights up | 29 / 33.4 / 67 / 4 | 25 / 66.8 / 117 / 159 | 35 / 56.6 / 90 / 151 | 60 / 16.7 / 17 / 0 |
| settled wide 2 | 30 / 33.4 / 34 / 0 | 59 / 16.7 / 50 / 8 | 62 / 25.3 / 137 / 31 | 60 / 16.7 / 17 / 0 |

| Step | webgl-edge | resident60 | resident-edge | shaders60 |
| --- | --- | --- | --- | --- |
| settled wide | 165 / 8.0 / 15 / 0 | 28 / 50.1 / 100 / 433 | 107 / 13.0 / 33 / 6 | 53 / 33.3 / 50 / 134 |
| zoom 2.6 follow #1 | 143 / 9.3 / 16 / 0 | 23 / 66.7 / 100 / 112 | 100 / 13.0 / 27 / 1 | 50 / 33.4 / 50 / 47 |
| back to wide #1 | 165 / 7.9 / 14 / 0 | 26 / 50.1 / 83 / 97 | 91 / 14.1 / 30 / 1 | 39 / 33.4 / 67 / 77 |
| zoom 2.6 follow #2 | 169 / 8.2 / 22 / 0 | 23 / 66.8 / 100 / 110 | 96 / 14.3 / 48 / 2 | 53 / 33.4 / 67 / 32 |
| back to wide #2 | 153 / 8.7 / 17 / 0 | 16 / 99.9 / 117 / 64 | 99 / 14.1 / 31 / 2 | 59 / 16.8 / 33 / 4 |
| zoom 2.6 follow #3 | 167 / 8.4 / 14 / 0 | 25 / 83.4 / 150 / 98 | 109 / 12.7 / 35 / 1 | 43 / 33.4 / 50 / 77 |
| back to wide #3 | 150 / 9.1 / 13 / 0 | 29 / 50.1 / 100 / 86 | 114 / 12.2 / 18 / 0 | 40 / 50.0 / 67 / 69 |
| lights down | 138 / 11.4 / 34 / 2 | 8 / 316.6 / 367 / 60 | 46 / 44.9 / 397 / 90 | 29 / 83.3 / 100 / 121 |
| settled dark | 141 / 9.4 / 15 / 0 | 18 / 83.4 / 200 / 139 | 104 / 14.8 / 30 / 3 | 47 / 33.4 / 67 / 96 |
| zoom follow (dark) | 132 / 9.8 / 17 / 0 | 15 / 150.1 / 183 / 71 | 91 / 15.5 / 25 / 0 | 46 / 33.4 / 67 / 64 |
| wide (dark) | 130 / 10.2 / 15 / 0 | 13 / 150.0 / 217 / 49 | 90 / 15.3 / 23 / 0 | 37 / 50.1 / 67 / 71 |
| lights up + zoom follow | 136 / 11.4 / 31 / 2 | 8 / 216.5 / 250 / 64 | 30 / 60.4 / 91 / 176 | 27 / 66.8 / 117 / 161 |
| wide | 144 / 10.6 / 16 / 0 | 16 / 116.6 / 133 / 62 | 49 / 28.9 / 539 / 22 | 59 / 16.8 / 33 / 3 |
| lights down + wide | 128 / 11.3 / 23 / 0 | 9 / 250.0 / 433 / 74 | 27 / 76.2 / 893 / 106 | 25 / 83.4 / 117 / 135 |
| lights up | 144 / 10.7 / 17 / 0 | 10 / 216.7 / 333 / 82 | 37 / 53.3 / 80 / 161 | 31 / 66.7 / 83 / 132 |
| settled wide 2 | 169 / 8.0 / 16 / 0 | 26 / 66.7 / 100 / 232 | 90 / 15.7 / 53 / 5 | 56 / 33.3 / 50 / 41 |

| Step | shaders-edge | resident30 | resident60-film | ref30-retry |
| --- | --- | --- | --- | --- |
| settled wide | 132 / 10.5 / 32 / 2 | 30 / 33.4 / 67 / 6 | 31 / 50.0 / 100 / 478 | 30 / 33.4 / 34 / 0 |
| zoom 2.6 follow #1 | 140 / 9.4 / 29 / 1 | 30 / 33.4 / 34 / 0 | 21 / 66.7 / 100 / 102 | 30 / 33.4 / 33 / 0 |
| back to wide #1 | 132 / 10.7 / 19 / 0 | 30 / 33.4 / 34 / 0 | 26 / 66.6 / 83 / 93 | 30 / 33.4 / 33 / 0 |
| zoom 2.6 follow #2 | 134 / 9.7 / 18 / 0 | 30 / 33.4 / 34 / 0 | 29 / 66.6 / 83 / 113 | 30 / 33.4 / 33 / 0 |
| back to wide #2 | 130 / 10.4 / 24 / 0 | 30 / 33.4 / 33 / 0 | 32 / 50.0 / 67 / 95 | 30 / 33.4 / 33 / 0 |
| zoom 2.6 follow #3 | 158 / 8.5 / 18 / 0 | 30 / 33.4 / 67 / 2 | 29 / 50.0 / 67 / 127 | 30 / 33.4 / 34 / 0 |
| back to wide #3 | 152 / 8.4 / 17 / 0 | 25 / 66.7 / 100 / 17 | 27 / 50.1 / 100 / 95 | 30 / 33.4 / 34 / 0 |
| lights down | 72 / 27.5 / 305 / 39 | 14 / 166.6 / 233 / 71 | 10 / 233.3 / 367 / 75 | 30 / 33.4 / 34 / 0 |
| settled dark | 102 / 14.5 / 63 / 5 | 22 / 66.8 / 100 / 54 | 18 / 83.4 / 167 / 139 | 30 / 33.4 / 34 / 0 |
| zoom follow (dark) | 75 / 20.4 / 31 / 4 | 26 / 66.7 / 100 / 16 | 19 / 99.9 / 100 / 89 | 30 / 33.4 / 34 / 0 |
| wide (dark) | 93 / 15.0 / 20 / 0 | 22 / 66.8 / 100 / 29 | 18 / 100.0 / 167 / 62 | 30 / 33.4 / 33 / 0 |
| lights up + zoom follow | 32 / 53.4 / 97 / 173 | 12 / 200.0 / 267 / 80 | 14 / 150.0 / 233 / 103 | 28 / 66.6 / 100 / 14 |
| wide | 74 / 20.2 / 33 / 5 | 16 / 100.0 / 267 / 42 | 33 / 50.0 / 67 / 91 | 30 / 33.4 / 34 / 0 |
| lights down + wide | 37 / 64.4 / 137 / 122 | 14 / 199.9 / 267 / 64 | 14 / 166.7 / 200 / 104 | 29 / 33.4 / 100 / 5 |
| lights up | 52 / 40.9 / 69 / 88 | 9 / 266.6 / 467 / 58 | 10 / 216.6 / 333 / 79 | 29 / 33.4 / 67 / 6 |
| settled wide 2 | 77 / 19.5 / 30 / 4 | 23 / 66.7 / 133 / 66 | 20 / 83.4 / 100 / 195 | 30 / 33.4 / 34 / 0 |

| Step | remux60-retry | remux-edge | cpu60 | cpu-edge |
| --- | --- | --- | --- | --- |
| settled wide | 60 / 16.7 / 33 / 1 | 167 / 7.9 / 17 / 0 | 35 / 50.0 / 83 / 422 | 100 / 18.4 / 58 / 31 |
| zoom 2.6 follow #1 | 60 / 16.7 / 17 / 0 | 136 / 9.7 / 18 / 0 | 26 / 66.6 / 100 / 115 | 99 / 14.9 / 36 / 5 |
| back to wide #1 | 60 / 16.8 / 17 / 0 | 134 / 10.1 / 18 / 0 | 36 / 33.4 / 67 / 87 | 88 / 15.8 / 33 / 4 |
| zoom 2.6 follow #2 | 60 / 16.7 / 17 / 0 | 127 / 10.1 / 15 / 0 | 39 / 33.4 / 50 / 102 | 85 / 16.7 / 31 / 3 |
| back to wide #2 | 60 / 16.8 / 17 / 0 | 136 / 9.3 / 22 / 0 | 30 / 66.6 / 83 / 87 | 105 / 13.5 / 40 / 3 |
| zoom 2.6 follow #3 | 60 / 16.7 / 17 / 0 | 139 / 10.6 / 18 / 0 | 34 / 33.4 / 67 / 120 | 104 / 15.4 / 36 / 5 |
| back to wide #3 | 60 / 16.7 / 17 / 0 | 122 / 11.0 / 19 / 0 | 35 / 50.0 / 67 / 91 | 112 / 13.1 / 25 / 0 |
| lights down | 31 / 66.7 / 150 / 121 | 69 / 26.7 / 366 / 36 | 14 / 133.4 / 167 / 109 | 39 / 62.5 / 521 / 95 |
| settled dark | 57 / 16.8 / 50 / 19 | 91 / 18.0 / 31 / 1 | 21 / 66.8 / 117 / 159 | 81 / 22.1 / 178 / 21 |
| zoom follow (dark) | 45 / 33.4 / 50 / 68 | 77 / 21.6 / 27 / 6 | 24 / 66.7 / 133 / 109 | 54 / 29.6 / 79 / 26 |
| wide (dark) | 53 / 33.4 / 50 / 23 | 101 / 14.5 / 23 / 0 | 18 / 100.1 / 150 / 68 | 62 / 25.3 / 41 / 13 |
| lights up + zoom follow | 36 / 50.0 / 83 / 159 | 36 / 49.9 / 98 / 167 | 12 / 150.1 / 267 / 95 | 24 / 81.2 / 199 / 163 |
| wide | 56 / 16.8 / 100 / 11 | 84 / 19.5 / 32 / 6 | 24 / 66.6 / 83 / 93 | 45 / 36.1 / 51 / 56 |
| lights down + wide | 40 / 50.0 / 67 / 124 | 54 / 41.3 / 94 / 97 | 13 / 150.0 / 233 / 102 | 32 / 79.0 / 101 / 120 |
| lights up | 34 / 50.1 / 83 / 147 | 44 / 44.9 / 84 / 124 | 14 / 133.3 / 183 / 112 | 29 / 61.8 / 85 / 171 |
| settled wide 2 | 59 / 16.7 / 33 / 6 | 100 / 15.5 / 55 / 4 | 32 / 50.0 / 67 / 239 | 94 / 22.8 / 68 / 25 |

| Paired run | OBS source fps with Edge open | OBS source p95 ms | Worst ms | Late at 60 |
| --- | --- | --- | --- | --- |
| resident-edge | 12 | 166.7 | 1767 | 1314 |
| shaders-edge | 28 | 83.3 | 200 | 2065 |
| remux-edge | 36 | 66.7 | 250 | 1408 |
| cpu-edge | 21 | 100.1 | 267 | 1952 |

## Lobby

| Leg | Walkers | Page fps | Late | p95 ms | Worst ms | OBS render skips/frames | Output skips/frames | OBS render ms | Host / OBS CPU % | GPU / encode / decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today30 | 44 | 30 | 0 | 33.4 | 34 | 0/5163 | 0/5163 | 0.42 | 27.4 / 0.93 | 36.6 / 25.0 / 19.9 |
| today60 | 48 | 58 | 169 | 16.8 | 67 | 0/5165 | 0/5165 | 0.44 | 31.0 / 1.21 | 44.0 / 25.3 / 20.0 |
| today-edge | 49 | 76 | 436 | 27.7 | 614 | 91/5171 | 100/5171 | 1.01 | 81.9 / 2.30 | 50.8 / 23.9 / 18.6 |
| webgl60 | 50 | 46 | 1077 | 33.4 | 67 | 0/5167 | 0/5167 | 0.50 | 41.2 / 1.39 | 50.9 / 25.3 / 18.1 |
| webgl-edge | 63 | 73 | 348 | 25.9 | 210 | 7/5171 | 7/5171 | 1.28 | 80.8 / 2.26 | 51.4 / 22.9 / 17.8 |
| resident60 | 50 | 24 | 1782 | 66.7 | 117 | 0/5167 | 0/5167 | 0.60 | 41.6 / 1.39 | 45.2 / 25.1 / 6.9 |
| resident-edge | 56 | 75 | 316 | 24.5 | 782 | 133/5175 | 145/5177 | 1.58 | 84.2 / 2.41 | 46.0 / 23.6 / 6.5 |
| shaders60 | 44 | 57 | 221 | 16.8 | 50 | 0/5164 | 0/5164 | 0.47 | 33.3 / 1.11 | 40.5 / 25.2 / 7.6 |
| shaders-edge | 52 | 96 | 151 | 19.2 | 212 | 3/5174 | 3/5174 | 0.96 | 76.2 / 2.00 | 54.3 / 24.2 / 7.0 |
| resident30 | 45 | 23 | 503 | 66.7 | 167 | 0/5167 | 0/5167 | 0.53 | 42.0 / 1.35 | 42.3 / 25.1 / 7.4 |
| resident60-film | 46 | 30 | 1735 | 66.6 | 133 | 0/5167 | 0/5166 | 0.59 | 38.8 / 0.97 | 45.8 / 24.5 / 7.2 |
| ref30-retry | 46 | 30 | 0 | 33.4 | 34 | 0/5165 | 0/5164 | 0.44 | 24.4 / 0.84 | 27.3 / 24.8 / 19.1 |
| remux60-retry | 46 | 52 | 598 | 33.4 | 67 | 0/5167 | 0/5167 | 0.52 | 41.0 / 1.45 | 46.0 / 24.5 / 23.6 |
| remux-edge | 56 | 77 | 382 | 26.4 | 592 | 3/5175 | 17/5175 | 1.10 | 81.6 / 2.17 | 56.5 / 23.2 / 18.3 |
| cpu60 | 48 | 28 | 1946 | 66.5 | 117 | 0/5170 | 0/5170 | 0.90 | 92.2 / 2.13 | 36.9 / 25.6 / 19.0 |
| cpu-edge | 53 | 56 | 758 | 35.1 | 953 | 30/5207 | 32/5207 | 1.42 | 99.9 / 2.23 | 56.8 / 22.8 / 17.7 |

| Leg | Board peak MiB | PDH OBS* | PDH CEF* | PDH VLC* | PDH Edge* | PDH largest CEF PID* | 3D % OBS / CEF / VLC | VLC decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| today30 | 5130 | 484 | 2996 | 770 | 178 | 2996 | 14.5 / 14.0 / 0.1 | 7.8 |
| today60 | 5073 | 11337 | 3043 | 772 | 148 | 3043 | 7.1 / 22.1 / 0.2 | 7.4 |
| today-edge | 5824 | 16254 | 2264 | 770 | 2007 | 2264 | 8.0 / 12.4 / 0.1 | 7.1 |
| webgl60 | 4729 | 43709 | 2933 | 770 | 179 | 2933 | 12.8 / 28.3 / 0.1 | 7.0 |
| webgl-edge | 5578 | 56154 | 2257 | 770 | 2128 | 2257 | 8.2 / 11.4 / 0.1 | 7.1 |
| resident60 | 4736 | 56300 | 2894 | 770 | 143 | 2894 | 11.4 / 25.0 / 0.1 | 7.0 |
| resident-edge | 5638 | 56278 | 2334 | 770 | 1846 | 2334 | 10.5 / 9.2 / 0.1 | 6.8 |
| shaders60 | 4136 | 67826 | 2343 | 770 | 130 | 2343 | 7.9 / 20.9 / 0.1 | 7.9 |
| shaders-edge | 5549 | 73866 | 2023 | 770 | 1911 | 2023 | 7.8 / 13.2 / 0.1 | 6.9 |
| resident30 | 5080 | 74210 | 3294 | 770 | 142 | 3294 | 13.5 / 21.7 / 0.1 | 7.3 |
| resident60-film | 5037 | 409 | 3251 | 771 | 123 | 3251 | 11.5 / 29.0 / 0.1 | 7.4 |
| ref30-retry | 4724 | 547 | 2978 | 770 | 175 | 2978 | 26.1 / 12.0 / 0.1 | 7.4 |
| remux60-retry | 4840 | 12219 | 2992 | 772 | 147 | 2992 | 14.7 / 23.3 / 0.1 | 10.2 |
| remux-edge | 5693 | 21573 | 2213 | 773 | 1986 | 2213 | 7.9 / 14.2 / 0.4 | 8.6 |
| cpu60 | 4476 | 25446 | 2655 | 770 | 147 | 2655 | 15.5 / 19.6 / 0.1 | 7.8 |
| cpu-edge | 5544 | 28210 | 2092 | 770 | 1952 | 2092 | 7.9 / 11.0 / 0.1 | 6.7 |

| Leg | Kernel samples | Local peak OBS MiB | Local peak CEF MiB | Local peak VLC MiB | Local peak Edge MiB |
| --- | --- | --- | --- | --- | --- |
| today30 | 0 | — | — | — | — |
| today60 | 0 | — | — | — | — |
| today-edge | 43 | 194 | 1478 | 768 | 1584 |
| webgl60 | 42 | 245 | 1856 | 768 | 121 |
| webgl-edge | 42 | 245 | 1349 | 768 | 1447 |
| resident60 | 43 | 271 | 1879 | 768 | 70 |
| resident-edge | 43 | 248 | 2118 | 768 | 1367 |
| shaders60 | 43 | 262 | 1735 | 768 | 126 |
| shaders-edge | 43 | 242 | 1189 | 768 | 1140 |
| resident30 | 43 | 286 | 1918 | 768 | 72 |
| resident60-film | 43 | 271 | 1901 | 769 | 70 |
| ref30-retry | 43 | 247 | 1824 | 768 | 171 |
| remux60-retry | 43 | 246 | 1814 | 768 | 144 |
| remux-edge | 43 | 240 | 1474 | 770 | 1137 |
| cpu60 | 43 | 247 | 1857 | 768 | 138 |
| cpu-edge | 43 | 239 | 1399 | 768 | 1296 |

| Leg | Before cut | First callback ms | Longest gap in first 2 s, ms | Cut render skips | Cut output skips | Scene change in MP4, ms | Longest near-static output, ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| today30 | hidden | 28 | 409 | 0 | 0 | 117 | 667 |
| today60 | hidden | 57 | 302 | 0 | 0 | 83 | 567 |
| today-edge | hidden | 73 | 352 | 0 | 0 | 117 | 400 |
| webgl60 | hidden | 48 | 300 | 0 | 0 | 100 | 500 |
| webgl-edge | hidden | 24 | 288 | 0 | 0 | 100 | 333 |
| resident60 | drawing | 58 | 82 | 0 | 0 | 100 | 67 |
| resident-edge | drawing | 30 | 71 | 0 | 0 | 383 | 50 |
| shaders60 | hidden | 34 | 305 | 0 | 0 | 100 | 317 |
| shaders-edge | hidden | 27 | 421 | 0 | 0 | 100 | 367 |
| resident30 | drawing | 29 | 36 | 0 | 0 | 217 | 50 |
| resident60-film | drawing | 11 | 61 | 0 | 0 | 133 | 50 |
| ref30-retry | hidden | 20 | 656 | 0 | 0 | 133 | 433 |
| remux60-retry | hidden | 18 | 281 | 0 | 0 | 83 | 433 |
| remux-edge | hidden | 24 | 442 | 0 | 0 | 83 | 483 |
| cpu60 | hidden | 109 | 421 | 0 | 0 | 117 | 733 |
| cpu-edge | hidden | 71 | 507 | 0 | 0 | 100 | 683 |

| Step | today30 | today60 | today-edge | webgl60 |
| --- | --- | --- | --- | --- |
| settled wide | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 50 / 6 | 102 / 23.9 / 122 / 90 | 47 / 33.4 / 67 / 240 |
| zoom 2.6 follow #1 | 30 / 33.4 / 33 / 0 | 59 / 16.8 / 33 / 7 | 65 / 32.8 / 388 / 25 | 42 / 33.4 / 50 / 85 |
| back to wide #1 | 30 / 33.4 / 33 / 0 | 59 / 16.8 / 33 / 3 | 42 / 39.5 / 147 / 66 | 45 / 33.4 / 50 / 56 |
| zoom 2.6 follow #2 | 30 / 33.4 / 34 / 0 | 58 / 16.8 / 33 / 10 | 52 / 38.2 / 99 / 42 | 52 / 33.4 / 33 / 41 |
| back to wide #2 | 30 / 33.4 / 34 / 0 | 55 / 33.3 / 33 / 19 | 42 / 32.3 / 614 / 24 | 40 / 33.4 / 50 / 77 |
| zoom 2.6 follow #3 | 30 / 33.4 / 33 / 0 | 56 / 33.3 / 33 / 18 | 64 / 33.4 / 217 / 31 | 44 / 33.4 / 50 / 76 |
| back to wide #3 | 30 / 33.4 / 34 / 0 | 50 / 33.4 / 67 / 35 | 71 / 23.8 / 31 / 11 | 54 / 33.3 / 33 / 23 |
| zoom 2.6 follow #4 | 30 / 33.4 / 34 / 0 | 56 / 33.3 / 50 / 18 | 70 / 24.5 / 30 / 16 | 50 / 33.4 / 33 / 49 |
| back to wide #4 | 30 / 33.4 / 34 / 0 | 54 / 33.4 / 33 / 26 | 49 / 47.0 / 156 / 46 | 35 / 50.1 / 67 / 72 |
| follow next arrival | 30 / 33.4 / 34 / 0 | 58 / 16.8 / 33 / 17 | 85 / 21.2 / 87 / 29 | 49 / 33.4 / 50 / 104 |
| wide | 30 / 33.4 / 34 / 0 | 58 / 16.8 / 33 / 9 | 77 / 23.4 / 33 / 14 | 36 / 50.0 / 67 / 111 |
| settled wide 2 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 33 / 1 | 78 / 22.9 / 70 / 42 | 49 / 33.4 / 67 / 143 |

| Step | webgl-edge | resident60 | resident-edge | shaders60 |
| --- | --- | --- | --- | --- |
| settled wide | 109 / 14.6 / 34 / 3 | 26 / 83.2 / 117 / 396 | 84 / 20.3 / 207 / 51 | 54 / 33.3 / 50 / 108 |
| zoom 2.6 follow #1 | 79 / 22.7 / 67 / 17 | 20 / 83.3 / 100 / 98 | 68 / 25.9 / 300 / 19 | 60 / 16.7 / 33 / 1 |
| back to wide #1 | 52 / 40.9 / 102 / 46 | 24 / 66.8 / 83 / 84 | 47 / 58.2 / 188 / 33 | 59 / 16.8 / 33 / 5 |
| zoom 2.6 follow #2 | 56 / 32.4 / 142 / 41 | 27 / 50.1 / 100 / 117 | 48 / 28.9 / 687 / 16 | 57 / 33.3 / 33 / 16 |
| back to wide #2 | 54 / 31.4 / 77 / 35 | 15 / 100.0 / 117 / 59 | 66 / 30.3 / 51 / 24 | 60 / 16.7 / 17 / 0 |
| zoom 2.6 follow #3 | 59 / 27.6 / 50 / 22 | 22 / 66.7 / 100 / 101 | 47 / 52.3 / 207 / 59 | 60 / 16.8 / 33 / 1 |
| back to wide #3 | 46 / 45.9 / 210 / 40 | 24 / 66.7 / 83 / 94 | 31 / 110.3 / 782 / 20 | 59 / 16.8 / 33 / 3 |
| zoom 2.6 follow #4 | 65 / 27.1 / 120 / 20 | 31 / 50.0 / 67 / 111 | 54 / 42.2 / 477 / 22 | 59 / 16.8 / 33 / 7 |
| back to wide #4 | 62 / 28.3 / 38 / 22 | 19 / 83.3 / 83 / 76 | 62 / 33.0 / 168 / 28 | 59 / 16.8 / 33 / 6 |
| follow next arrival | 72 / 22.0 / 36 / 11 | 27 / 66.6 / 83 / 219 | 81 / 21.6 / 185 / 30 | 56 / 33.3 / 50 / 36 |
| wide | 58 / 31.5 / 70 / 38 | 19 / 83.3 / 117 / 96 | 88 / 21.0 / 46 / 6 | 55 / 33.3 / 33 / 23 |
| settled wide 2 | 64 / 25.5 / 170 / 53 | 23 / 66.7 / 117 / 331 | 108 / 15.6 / 84 / 8 | 59 / 16.8 / 33 / 15 |

| Step | shaders-edge | resident30 | resident60-film | ref30-retry |
| --- | --- | --- | --- | --- |
| settled wide | 137 / 12.2 / 63 / 2 | 22 / 66.8 / 133 / 145 | 23 / 66.7 / 117 / 412 | 30 / 33.4 / 34 / 0 |
| zoom 2.6 follow #1 | 106 / 15.1 / 66 / 6 | 18 / 133.3 / 167 / 43 | 29 / 66.6 / 83 / 105 | 30 / 33.4 / 34 / 0 |
| back to wide #1 | 81 / 22.3 / 31 / 9 | 19 / 66.8 / 100 / 41 | 32 / 50.1 / 83 / 88 | 30 / 33.4 / 34 / 0 |
| zoom 2.6 follow #2 | 74 / 22.3 / 127 / 8 | 23 / 66.7 / 133 / 30 | 39 / 50.0 / 117 / 83 | 30 / 33.4 / 33 / 0 |
| back to wide #2 | 97 / 15.3 / 25 / 1 | 14 / 133.2 / 133 / 43 | 26 / 66.7 / 100 / 83 | 30 / 33.4 / 34 / 0 |
| zoom 2.6 follow #3 | 79 / 21.5 / 67 / 9 | 20 / 100.0 / 100 / 45 | 37 / 50.0 / 67 / 93 | 30 / 33.4 / 34 / 0 |
| back to wide #3 | 61 / 27.6 / 212 / 21 | 17 / 100.0 / 133 / 43 | 28 / 66.6 / 83 / 88 | 30 / 33.4 / 34 / 0 |
| zoom 2.6 follow #4 | 69 / 30.2 / 89 / 26 | 27 / 66.7 / 133 / 14 | 34 / 50.1 / 67 / 104 | 30 / 33.4 / 33 / 0 |
| back to wide #4 | 79 / 21.2 / 36 / 6 | 28 / 66.6 / 67 / 9 | 31 / 50.1 / 83 / 87 | 30 / 33.4 / 34 / 0 |
| follow next arrival | 95 / 17.2 / 36 / 9 | 26 / 66.7 / 100 / 35 | 42 / 33.4 / 83 / 155 | 30 / 33.4 / 34 / 0 |
| wide | 84 / 20.7 / 35 / 8 | 28 / 33.4 / 100 / 6 | 17 / 83.4 / 133 / 84 | 30 / 33.4 / 33 / 0 |
| settled wide 2 | 85 / 21.5 / 99 / 46 | 27 / 66.7 / 100 / 49 | 30 / 50.1 / 83 / 353 | 30 / 33.4 / 34 / 0 |

| Step | remux60-retry | remux-edge | cpu60 | cpu-edge |
| --- | --- | --- | --- | --- |
| settled wide | 48 / 33.4 / 50 / 202 | 109 / 15.1 / 592 / 14 | 26 / 66.7 / 83 / 458 | 68 / 27.1 / 468 / 100 |
| zoom 2.6 follow #1 | 55 / 33.3 / 33 / 25 | 49 / 42.1 / 170 / 55 | 31 / 50.0 / 67 / 115 | 65 / 32.4 / 64 / 33 |
| back to wide #1 | 58 / 16.8 / 33 / 9 | 49 / 44.0 / 153 / 51 | 27 / 66.6 / 83 / 88 | 58 / 34.4 / 61 / 34 |
| zoom 2.6 follow #2 | 58 / 16.8 / 33 / 11 | 64 / 35.1 / 127 / 44 | 32 / 50.1 / 67 / 107 | 53 / 34.5 / 65 / 55 |
| back to wide #2 | 58 / 16.8 / 33 / 8 | 68 / 30.6 / 48 / 29 | 23 / 83.3 / 100 / 82 | 44 / 49.2 / 98 / 54 |
| zoom 2.6 follow #3 | 60 / 16.8 / 33 / 1 | 72 / 23.5 / 37 / 15 | 25 / 66.7 / 100 / 120 | 56 / 36.5 / 77 / 43 |
| back to wide #3 | 59 / 16.8 / 33 / 4 | 49 / 38.8 / 195 / 43 | 28 / 50.1 / 67 / 96 | 45 / 41.8 / 172 / 52 |
| zoom 2.6 follow #4 | 59 / 16.8 / 33 / 6 | 65 / 32.8 / 71 / 31 | 37 / 49.9 / 67 / 101 | 70 / 27.2 / 49 / 27 |
| back to wide #4 | 59 / 16.8 / 33 / 4 | 48 / 43.1 / 147 / 46 | 27 / 66.8 / 83 / 89 | 52 / 35.6 / 70 / 41 |
| follow next arrival | 58 / 16.8 / 50 / 19 | 72 / 21.4 / 258 / 11 | 30 / 50.1 / 67 / 234 | 60 / 31.5 / 129 / 72 |
| wide | 40 / 50.0 / 67 / 78 | 67 / 27.5 / 45 / 25 | 27 / 50.1 / 100 / 108 | 39 / 41.5 / 953 / 38 |
| settled wide 2 | 43 / 33.4 / 67 / 231 | 88 / 18.0 / 100 / 18 | 30 / 50.1 / 117 / 348 | 42 / 45.9 / 175 / 209 |

| Paired run | OBS source fps with Edge open | OBS source p95 ms | Worst ms | Late at 60 |
| --- | --- | --- | --- | --- |
| resident-edge | 11 | 166.7 | 533 | 930 |
| shaders-edge | 30 | 50.1 | 133 | 1862 |
| remux-edge | 26 | 66.7 | 417 | 1874 |
| cpu-edge | 20 | 99.9 | 350 | 1562 |

## Restoration and evidence

After the last recording I closed the QA OBS instance gracefully and closed the job's VLC process. The restored `user.ini` and `global.ini` matched their preflight copies byte-for-byte. OBS again selected **Moobies 1440p transitions** and **Angelthump h264 1440p**. Checksums matched for the original collection, profile settings and VLC preferences. I removed the temporary collection, its backup and the isolated port's cache files. The test services, samplers, stress workers and browsers exited. All 20 recording paths returned by OBS were removed and checked, totaling **6,101,925,881 bytes**.

Private timing samples, per-process counters, decoded verification stills and hook events are in the ignored local folder `roxy3d/qa-night/a15/`. The report covers local recording with the stream encoder. Upstream delivery and the cause of the one OBS crash remain unverified.

## Job 15b: WebGL with the film

The five legs used the same 4K HEVC encode, installed OBS/VLC, NVENC profile, real DGG relay and full-house seed as job 15. The off-screen room stayed hidden. The QA server served `experimental/webgl-rooms` at `53950a1f`. The two live pages, the QA auditorium and its renderer matched that commit. There were 135–136 auditorium walkers in each run, no captured page exceptions, and a successful VLC texture hook for the entire measured auditorium scenario in all five legs. The labels below refer only to this new series.

| Auditorium | Page fps | Late frames | Worst frame gap | Page gap on cut into cinema | OBS render / output skips during scenario |
| --- | ---: | ---: | ---: | ---: | ---: |
| HTML at the owner's 30 fps | 30 | 8 | 100 ms | 437 ms | 0 / 0 |
| Fixed WebGL at 30 fps | 30 | 0 | 34 ms | 57 ms | 0 / 0 |
| Fixed WebGL synced at 60 | 60 | 15 | 33 ms | 50 ms | 0 / 0 |
| Fixed WebGL uncapped in Edge | 168 | 3 | 40 ms | 63 ms | 0 / 0 |
| Fixed WebGL synced at 60 with CPU stress | 53 | 686 | 67 ms | 209 ms | 0 / 0 |

At 30 fps, the WebGL auditorium met its frame deadline through all four lighting steps. The HTML reference averaged 29–30 fps during those steps but had individual gaps up to 100 ms. At synced 60 the four WebGL fades averaged **60, 60, 60 and 58 fps**. The first HTML 60 run in job 15 averaged **34, 38, 36 and 25 fps** in those same steps. Only the 30 fps reference was repeated in this sitting.

The uncapped WebGL auditorium had a p95 gap of **8.9 ms**. With the extra Edge page open, the on-program OBS auditorium still averaged **59 fps** with zero OBS skips. The unchanged HTML lobby averaged **52 fps in OBS** during its uncapped leg and OBS recorded six render skips and six output skips. Both 30 fps lobby runs had zero late frames during their regular scenarios. The raw page gap on the return to lobby was 501 ms in the reference and 337 ms in the WebGL run.

The encoded image switched to cinema **150 ms** after the cut request in both 30 fps recordings. The longest nearly unchanged span after that switch was **783 ms with HTML** and **500 ms with WebGL**. During the uncapped leg the same measure reached 1,850 ms with a 63 ms page gap. This whole-frame luma threshold also counts quiet movie shots as nearly unchanged. The clearest cut improvement is how quickly the auditorium page resumes delivering frames.

At 30 fps the auditorium's average GPU utilization fell from **33.5% to 27.7%**, its scenario peak board memory fell from **4,710 to 4,451 MiB**, and its OBS browser-helper local-memory peak fell from **1,725 to 1,622 MiB**. Whole-recording board peaks went the other way, from **4,806 to 4,978 MiB**. The uncapped recording peaked at **5,627 of 6,144 MiB**, leaving **517 MiB**. These measurements support a frame-timing gain. A fixed whole-board saving of 800 MiB did not recur.

With eight CPU workers active, the auditorium averaged **53 fps** at **79.5% host CPU**. The fades ran at **46, 51, 42 and 49 fps**. The unchanged lobby fell to **41 fps** at **85.3% host CPU**. OBS recorded zero render and output skips during both scenarios. The earlier HTML stress run averaged 26 fps in cinema under the same worker configuration, with higher measured host utilization. CPU contention can still produce visible gaps in both rooms.

### Film and room appearance

For each auditorium recording I decoded 1920×1080 frame pairs at wide, close and midway through each lighting direction. The screen's four corners came from the on-program page at the sample timestamps. I compared the same visible area inside the screen at each timestamp. The values below are mean absolute luma change on a 0–255 scale. The last column independently compares the VLC capture with the composed scene at the end of the auditorium scenario. The earlier opaque WebGL plate had produced zero change in the wide check.

| Leg | Wide | Close | Lights down | Lights up | Source / scene luma correlation |
| --- | ---: | ---: | ---: | ---: | ---: |
| ref30b | 3.37 | 3.16 | 1.25 | 1.06 | 0.986 |
| webgl30 | 10.54 | 14.08 | 7.58 | 1.79 | 0.996 |
| webgl60 | 10.78 | 92.89* | 5.45 | 19.40 | 0.989 |
| webgl-edge | 3.82 | 4.67 | 3.11 | 3.25 | 0.998 |
| webgl60-cpu | 7.60 | 35.79 | 3.36 | 6.92 | 0.997 |

\* The regular synced-60 close-ups followed patrons with at most 0.5% of the sampled screen interior in frame. A separate seven-second recording at synced 60 used the panel's screen camera. At 1.91×, the entire interior was visible and two frames 1.42 seconds apart showed different movie shots. This extra recording contributes only the starred visual check. The other close checks select the timed follow with the largest shared screen area, 26–41% of the interior.

At recording resolution the movie stayed within the angled screen in fixed WebGL. A dark HTML close-up showed a row of pale stair steps along the lower screen edge. The corresponding WebGL close-up had a clean diagonal edge. The films were at different playback times. The wall lights, teal glow below the screen, legible name labels and projector beam were present in the HTML and WebGL auditorium captures. Dust flecks were visible in the beam outside the screen. I saw no obvious beam, name or dust overlay across the movie in the inspected frames. Individual particle positions and exact glow colors vary with time and film content.

The remaining visible difference was at the seats. Thin light or gold-colored flecks showed along several dark seat backs in the WebGL close-up. The corresponding HTML seats looked smooth. The difference is easiest to see on the front accessible row at 1080p. All five lobby recordings showed the rainy lobby, chatters and chat bubbles after the return cut, and a populated lobby during the zoom.

The private proof sheets and matched seat crop are in `roxy3d/qa-night/a15b/`, alongside the raw counters. For future runs, pass `--film-samples` to `real-load.mjs`, then run `real-load-film.py <directory> <label> <ffmpeg>` before deleting the recording. The two samples come 2.00 and 3.25 seconds into each selected step. The five timed legs and the separate screen close-up produced six recordings totaling 1,695,492,014 bytes. All six were deleted. The original OBS INIs, live collection, profile settings and VLC preferences passed their post-run checksum checks. OBS again selected the owner's original collection and profile.

### Board headroom across each recording

| Leg | Peak board MiB | Smallest sampled free MiB | Peak board % | Peak GPU busy % |
| --- | --- | --- | --- | --- |
| ref30b | 4806 | 1338 | 78.2 | 61 |
| webgl30 | 4978 | 1166 | 81.0 | 38 |
| webgl60 | 5239 | 905 | 85.3 | 55 |
| webgl-edge | 5627 | 517 | 91.6 | 100 |
| webgl60-cpu | 4500 | 1644 | 73.2 | 55 |

| Leg | First successful VLC hook after cinema cut, ms | Seconds hooked / auditorium scenario seconds |
| --- | --- | --- |
| ref30b | 49 | 110.1 / 110.1 |
| webgl30 | 27 | 110.1 / 110.1 |
| webgl60 | 41 | 110.1 / 110.1 |
| webgl-edge | 35 | 110.3 / 110.3 |
| webgl60-cpu | 74 | 110.2 / 110.2 |

### Auditorium

| Leg | Walkers | Page fps | Late | p95 ms | Worst ms | OBS render skips/frames | Output skips/frames | OBS render ms | Host / OBS CPU % | GPU / encode / decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ref30b | 135 | 30 | 8 | 33.4 | 100 | 0/6606 | 0/6606 | 0.46 | 23.4 / 1.12 | 33.5 / 24.0 / 7.4 |
| webgl30 | 135 | 30 | 0 | 33.4 | 34 | 0/6604 | 0/6604 | 0.43 | 16.5 / 1.16 | 27.7 / 23.9 / 7.0 |
| webgl60 | 135 | 60 | 15 | 16.8 | 33 | 0/6605 | 0/6606 | 0.48 | 20.7 / 1.24 | 42.7 / 24.1 / 7.4 |
| webgl-edge | 135 | 168 | 3 | 8.9 | 40 | 0/6616 | 0/6616 | 0.57 | 39.6 / 1.32 | 97.9 / 21.5 / 6.5 |
| webgl60-cpu | 136 | 53 | 686 | 33.3 | 67 | 0/6614 | 0/6614 | 0.88 | 79.5 / 1.73 | 45.3 / 24.1 / 7.2 |

| Leg | Board peak MiB | PDH OBS* | PDH CEF* | PDH VLC* | PDH Edge* | PDH largest CEF PID* | 3D % OBS / CEF / VLC | VLC decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ref30b | 4710 | 494 | 2837 | 784 | 129 | 2837 | 7.6 / 13.6 / 0.4 | 7.6 |
| webgl30 | 4451 | 534 | 2648 | 784 | 98 | 2648 | 12.8 / 8.1 / 0.4 | 7.5 |
| webgl60 | 4465 | 20037 | 2624 | 784 | 165 | 2624 | 13.9 / 20.5 / 0.4 | 7.4 |
| webgl-edge | 5356 | 31076 | 2411 | 785 | 1204 | 2411 | 3.1 / 15.6 / 0.4 | 6.6 |
| webgl60-cpu | 4091 | 78130 | 2158 | 785 | 145 | 2158 | 14.0 / 23.4 / 0.4 | 7.5 |

| Leg | Kernel samples | Local peak OBS MiB | Local peak CEF MiB | Local peak VLC MiB | Local peak Edge MiB |
| --- | --- | --- | --- | --- | --- |
| ref30b | 54 | 306 | 1725 | 782 | 124 |
| webgl30 | 55 | 321 | 1622 | 782 | 93 |
| webgl60 | 55 | 306 | 1568 | 782 | 161 |
| webgl-edge | 55 | 306 | 1142 | 783 | 948 |
| webgl60-cpu | 54 | 321 | 1702 | 782 | 139 |

| Leg | Before cut | First callback ms | Longest gap in first 2 s, ms | Cut render skips | Cut output skips | Scene change in MP4, ms | Longest near-static output, ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ref30b | hidden | 36 | 437 | 0 | 0 | 150 | 783 |
| webgl30 | hidden | 29 | 57 | 0 | 0 | 150 | 500 |
| webgl60 | hidden | 34 | 50 | 0 | 0 | 150 | 767 |
| webgl-edge | hidden | 32 | 63 | 0 | 0 | 133 | 1850 |
| webgl60-cpu | hidden | 112 | 209 | 0 | 0 | 150 | 1000 |

| Step | ref30b | webgl30 | webgl60 | webgl-edge |
| --- | --- | --- | --- | --- |
| settled wide | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 33 / 0 | 60 / 16.7 / 17 / 0 | 182 / 7.3 / 40 / 1 |
| zoom 2.6 follow #1 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 33 / 0 | 60 / 16.8 / 17 / 0 | 183 / 7.2 / 12 / 0 |
| back to wide #1 | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 33 / 0 | 60 / 16.8 / 17 / 0 | 221 / 6.1 / 10 / 0 |
| zoom 2.6 follow #2 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 33 / 0 | 60 / 16.8 / 17 / 0 | 182 / 7.5 / 19 / 0 |
| back to wide #2 | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 17 / 0 | 159 / 8.4 / 14 / 0 |
| zoom 2.6 follow #3 | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 17 / 0 | 165 / 8.2 / 14 / 0 |
| back to wide #3 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 17 / 0 | 169 / 7.8 / 12 / 0 |
| lights down | 30 / 33.4 / 67 / 2 | 30 / 33.4 / 33 / 0 | 60 / 16.7 / 33 / 1 | 154 / 9.5 / 34 / 1 |
| settled dark | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 17 / 0 | 147 / 8.8 / 16 / 0 |
| zoom follow (dark) | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 17 / 0 | 133 / 9.7 / 15 / 0 |
| wide (dark) | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 17 / 0 | 127 / 10.1 / 17 / 0 |
| lights up + zoom follow | 30 / 33.4 / 67 / 1 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 17 / 0 | 133 / 11.2 / 18 / 0 |
| wide | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 33 / 0 | 60 / 16.8 / 17 / 0 | 191 / 7.1 / 11 / 0 |
| lights down + wide | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 17 / 0 | 155 / 10.3 / 23 / 0 |
| lights up | 29 / 33.4 / 100 / 5 | 30 / 33.4 / 34 / 0 | 58 / 16.8 / 33 / 14 | 172 / 9.0 / 27 / 1 |
| settled wide 2 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 17 / 0 | 193 / 7.1 / 13 / 0 |

| Step | webgl60-cpu |
| --- | --- |
| settled wide | 59 / 16.8 / 33 / 30 |
| zoom 2.6 follow #1 | 60 / 16.7 / 33 / 1 |
| back to wide #1 | 59 / 16.7 / 33 / 2 |
| zoom 2.6 follow #2 | 60 / 16.8 / 33 / 1 |
| back to wide #2 | 58 / 16.8 / 33 / 7 |
| zoom 2.6 follow #3 | 57 / 16.8 / 33 / 14 |
| back to wide #3 | 60 / 16.7 / 33 / 1 |
| lights down | 46 / 33.4 / 50 / 105 |
| settled dark | 43 / 33.4 / 34 / 138 |
| zoom follow (dark) | 57 / 33.2 / 67 / 15 |
| wide (dark) | 54 / 33.3 / 50 / 22 |
| lights up + zoom follow | 51 / 33.4 / 67 / 71 |
| wide | 58 / 16.8 / 33 / 9 |
| lights down + wide | 42 / 33.4 / 67 / 128 |
| lights up | 49 / 33.4 / 50 / 85 |
| settled wide 2 | 54 / 33.3 / 50 / 57 |

| Paired run | OBS source fps with Edge open | OBS source p95 ms | Worst ms | Late at 60 |
| --- | --- | --- | --- | --- |
| webgl-edge | 59 | 16.8 | 50 | 139 |

### Lobby

| Leg | Walkers | Page fps | Late | p95 ms | Worst ms | OBS render skips/frames | Output skips/frames | OBS render ms | Host / OBS CPU % | GPU / encode / decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ref30b | 35 | 30 | 0 | 33.4 | 34 | 0/5163 | 0/5163 | 0.41 | 20.6 / 1.30 | 23.4 / 25.0 / 18.9 |
| webgl30 | 37 | 30 | 0 | 33.4 | 34 | 0/5163 | 0/5163 | 0.41 | 21.9 / 1.31 | 24.5 / 24.7 / 19.8 |
| webgl60 | 40 | 59 | 114 | 16.8 | 50 | 0/5165 | 0/5165 | 0.43 | 27.3 / 1.45 | 39.8 / 24.9 / 18.5 |
| webgl-edge | 49 | 161 | 11 | 10.7 | 93 | 6/5172 | 6/5172 | 0.77 | 66.7 / 1.63 | 76.7 / 22.4 / 17.2 |
| webgl60-cpu | 40 | 41 | 1344 | 50.0 | 100 | 0/5173 | 0/5173 | 0.84 | 85.3 / 1.72 | 35.2 / 25.5 / 20.7 |

| Leg | Board peak MiB | PDH OBS* | PDH CEF* | PDH VLC* | PDH Edge* | PDH largest CEF PID* | 3D % OBS / CEF / VLC | VLC decode % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ref30b | 4702 | 485 | 2870 | 770 | 126 | 2870 | 17.4 / 11.2 / 0.1 | 7.7 |
| webgl30 | 4877 | 520 | 3068 | 770 | 166 | 3068 | 16.3 / 10.4 / 0.1 | 7.8 |
| webgl60 | 5239 | 29653 | 3297 | 770 | 128 | 3297 | 18.1 / 25.3 / 0.1 | 7.7 |
| webgl-edge | 5572 | 43535 | 2230 | 771 | 1957 | 2230 | 5.0 / 15.1 / 0.1 | 7.1 |
| webgl60-cpu | 4500 | 81086 | 2724 | 771 | 151 | 2724 | 16.5 / 19.7 / 0.1 | 7.4 |

| Leg | Kernel samples | Local peak OBS MiB | Local peak CEF MiB | Local peak VLC MiB | Local peak Edge MiB |
| --- | --- | --- | --- | --- | --- |
| ref30b | 43 | 247 | 1810 | 768 | 119 |
| webgl30 | 43 | 258 | 1857 | 768 | 161 |
| webgl60 | 43 | 247 | 1846 | 768 | 106 |
| webgl-edge | 42 | 241 | 1242 | 769 | 1163 |
| webgl60-cpu | 43 | 243 | 1885 | 768 | 103 |

| Leg | Before cut | First callback ms | Longest gap in first 2 s, ms | Cut render skips | Cut output skips | Scene change in MP4, ms | Longest near-static output, ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ref30b | hidden | 24 | 501 | 0 | 0 | 150 | 483 |
| webgl30 | hidden | 21 | 337 | 0 | 0 | 150 | 383 |
| webgl60 | hidden | 27 | 272 | 0 | 0 | 150 | 333 |
| webgl-edge | hidden | 21 | 199 | 0 | 0 | 133 | 267 |
| webgl60-cpu | hidden | 42 | 446 | 0 | 0 | 133 | 767 |

| Step | ref30b | webgl30 | webgl60 | webgl-edge |
| --- | --- | --- | --- | --- |
| settled wide | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 33 / 2 | 170 / 8.9 / 65 / 2 |
| zoom 2.6 follow #1 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 33 / 0 | 56 / 33.3 / 33 / 20 | 209 / 8.9 / 19 / 0 |
| back to wide #1 | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 34 / 0 | 58 / 16.8 / 33 / 10 | 173 / 12.0 / 22 / 0 |
| zoom 2.6 follow #2 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 33 / 0 | 55 / 33.3 / 50 / 23 | 131 / 13.8 / 93 / 1 |
| back to wide #2 | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 33 / 0 | 59 / 16.8 / 34 / 5 | 122 / 15.6 / 31 / 1 |
| zoom 2.6 follow #3 | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 34 / 0 | 58 / 16.8 / 33 / 8 | 174 / 10.8 / 32 / 1 |
| back to wide #3 | 30 / 33.4 / 33 / 0 | 30 / 33.4 / 34 / 0 | 53 / 33.3 / 33 / 27 | 139 / 15.3 / 83 / 1 |
| zoom 2.6 follow #4 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 33 / 0 | 58 / 16.8 / 33 / 11 | 145 / 12.5 / 32 / 1 |
| back to wide #4 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 33 / 0 | 60 / 16.8 / 17 / 0 | 137 / 14.7 / 41 / 1 |
| follow next arrival | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.7 / 33 / 5 | 178 / 8.9 / 31 / 1 |
| wide | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 59 / 16.8 / 33 / 3 | 179 / 8.4 / 17 / 0 |
| settled wide 2 | 30 / 33.4 / 34 / 0 | 30 / 33.4 / 34 / 0 | 60 / 16.8 / 17 / 0 | 146 / 10.6 / 35 / 2 |

| Step | webgl60-cpu |
| --- | --- |
| settled wide | 46 / 33.4 / 50 / 256 |
| zoom 2.6 follow #1 | 54 / 33.3 / 67 / 23 |
| back to wide #1 | 42 / 50.0 / 84 / 55 |
| zoom 2.6 follow #2 | 43 / 33.4 / 100 / 73 |
| back to wide #2 | 30 / 66.7 / 67 / 82 |
| zoom 2.6 follow #3 | 33 / 50.0 / 83 / 113 |
| back to wide #3 | 30 / 50.1 / 83 / 85 |
| zoom 2.6 follow #4 | 27 / 66.7 / 83 / 112 |
| back to wide #4 | 29 / 50.1 / 67 / 92 |
| follow next arrival | 44 / 33.4 / 50 / 146 |
| wide | 31 / 50.1 / 67 / 109 |
| settled wide 2 | 46 / 33.4 / 50 / 198 |

| Paired run | OBS source fps with Edge open | OBS source p95 ms | Worst ms | Late at 60 |
| --- | --- | --- | --- | --- |
| webgl-edge | 52 | 33.4 | 150 | 628 |

STATUS: done - Verified moving film and measured fixed WebGL under normal, uncapped and CPU-stressed recording loads.
