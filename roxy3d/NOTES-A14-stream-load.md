# Cinema frame timing under stream load

2 Dec 2026 · `experimental/stream-load` · Live room pages from main `6b48b745`.

At the owner's **30 fps**, the full-load auditorium had **one 67 ms page gap**, during lights up, across 110 seconds. The full-load lobby's worst gap was **34 ms**, with zero late gaps across 86 seconds. OBS reported zero missed renders or encoding skips in either scenario. The first cut was a separate, larger hitch: **466 ms** in the full-load auditorium and **213 ms** in the full-load lobby. In both 30 fps rooms the 6–12 second cut window had zero late gaps.

At **60 fps**, the two rooms behaved differently. The lobby counted **1 / 6 / 4** late page gaps for baseline, recording and full load. The auditorium counted **54 / 27 / 435**, with a worst full-load gap of **100 ms**. Four lighting steps accounted for 423 of those 435 gaps. The page averaged 41–47 fps in those eight-second lighting steps and 60 fps in the first settled wide shot. OBS still met its 60 fps output deadline, so an intact encoded frame count can coexist with visible judder in the auditorium.

I repeated the 60 fps auditorium test and added a two-room control. With both rooms resident and NVENC recording, **film off** produced **13** late gaps during fades. **Film on** produced **423**, then **276** on the repeat. The two film-on runs reached **4,522 and 4,474 MiB** of total GPU memory used, compared with **4,062 MiB** with the film off. Both film-on runs had zero OBS render and encoding skips. The first place to investigate for 60 fps is the auditorium page's fade while the keyed film is showing. This experiment measured the combined cost of decoding the film, opening the page's aperture, applying the OBS filters, updating the corner pin and rendering the film glow. It cannot assign the extra time to any one of them.

## What ran

- An RTX 3050 Laptop GPU with 6,144 MiB and driver 621.01 ran portable OBS 32.2.2. A dedicated A14 profile and scene collection used a 2560×1440 canvas and output. Both browser sources also ran at 2560×1440, DPR 1. The 30 fps sources used custom 30 and the 60 fps sources synced to the 60 fps output.
- The server on 18780 started from the supplied full-house seed. Its relay on 18781 received live DGG messages. Both live pages used `?everyone=1`. The stage kept its native art and zoom settings. The camera director was off for the scripted moves. The room population and follow targets could change with real chat.
- **Baseline** ran one browser room. **Record** added local MKV recording at the same output resolution and frame rate. The OBS encoder log confirmed NVIDIA NVENC H.264, CBR 10,000 kbps, P5, high quality tuning, quarter-resolution multipass, High profile, a 250-frame keyframe interval, two B-frames, eight-frame lookahead and adaptive quantization. The audio track used stereo AAC at 160 kbps.
- **Full** kept recording and added the other browser room in a separate scene, with shutdown and refresh on activation disabled. A looping, hardware-decoded 1920×1080 H.264 local intro at 24 fps played under the keyed auditorium through the worktree's real corner-pin bridge on 18782. The screen picker held the film on screen during the lighting scenario. The media source was muted. Two decoded recording frames at 76 and 84 seconds showed different film images inside the auditorium screen. Media status and cursor samples verified playback during both rooms' scenarios.
- Each destination loaded hidden for 30 seconds. The source scene for the cut was blank in the single-room legs and the other room in the full-load legs. The first 12 seconds after the cut were measured separately. The regular scenario began 40 seconds after the cut and used the steps, durations and commands from `stut60.mjs`: 110 seconds for the auditorium and 86 seconds for the lobby. A separate headless Edge pass ran the same steps without a frame-rate cap.

## Reading the tables

Each step cell gives **late page gaps / worst gap in milliseconds**. A gap counts once if two consecutive page animation timestamps within the step are more than 1.5 frame intervals apart. The thresholds are 50 ms at 30 fps and 25 ms at 60 fps. “Lost intervals” sums the additional rounded intervals in each gap. Like the original harness, the step tables omit gaps crossing a step boundary.

OBS render skips and encoding skips are before/after differences from obs-websocket `GetStats`. I cross-checked the encoding counters against the named active recording output, `simple_file_output`. Each denominator is the number of OBS frames in that window. Recording was already active before the cut and throughout the scenario. NVIDIA device utilization and dedicated memory were sampled every 250 ms. GPU, NVENC and NVDEC percentages describe different engines. CPU is whole-host busy time over the scenario and mean sampled OBS-process CPU.

First-cut windows use the time when the cut request was sent and the page's actual callback delivery time. A fast first callback can precede a long pause while the room redraws. These timings do not establish when the first changed image reached a viewer's display.

The counts describe individual runs with real arrivals, departures and random follow targets. File recording exercises rendering and encoding without an uplink, ingest server, player or viewer network. The local 1080p24 clip also sets the limit on what this run says about movie decoding.

I discarded an early lobby baseline after finding a second room still resident. The replacement verified the exact number of loaded room URLs through DevTools. An early recording startup check returned before the encoder became active. A later portable OBS session exited during output discovery before a lobby run began. The retry waited for active recording and queried the named file output directly. None of those setup attempts contributed frames to the tables.

## Auditorium at 30 fps

| Scenario step | Baseline | + recording | + film and both rooms |
| --- | --- | --- | --- |
| settled wide | 0 / 34 | 0 / 34 | 0 / 33 |
| zoom 2.6 follow #1 | 0 / 34 | 0 / 34 | 0 / 34 |
| back to wide #1 | 0 / 34 | 0 / 33 | 0 / 34 |
| zoom 2.6 follow #2 | 0 / 34 | 0 / 33 | 0 / 33 |
| back to wide #2 | 0 / 33 | 0 / 33 | 0 / 34 |
| zoom 2.6 follow #3 | 0 / 34 | 0 / 33 | 0 / 34 |
| back to wide #3 | 0 / 34 | 0 / 34 | 0 / 34 |
| lights down | 0 / 34 | 0 / 34 | 0 / 33 |
| settled dark | 0 / 34 | 0 / 34 | 0 / 33 |
| zoom follow (dark) | 0 / 34 | 0 / 34 | 0 / 33 |
| wide (dark) | 0 / 34 | 0 / 34 | 0 / 34 |
| lights up + zoom follow | 0 / 34 | 0 / 34 | 0 / 34 |
| wide | 0 / 34 | 0 / 34 | 0 / 34 |
| lights down + wide | 0 / 34 | 0 / 34 | 0 / 34 |
| lights up | 0 / 34 | 0 / 34 | 1 / 67 |
| settled wide 2 | 0 / 34 | 0 / 34 | 0 / 34 |

| Condition | Walkers / seated | Late / gaps | Lost intervals | OBS render skips / total | Encoding skips / total | GPU % | NVENC / NVDEC % | Peak GPU MiB | Host / OBS CPU % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 136 / 135 | 0 / 3289 | 0 | 0/3305 | off | 15.3 | 0.0 / 0.0 | 2438 | 19.9 / 0.25 |
| record | 136 / 135 | 0 / 3290 | 0 | 0/3306 | 0/3306 | 16.8 | 27.1 / 0.0 | 2684 | 16.1 / 0.72 |
| full | 136 / 135 | 1 / 3289 | 1 | 0/3306 | 0/3306 | 24.0 | 27.0 / 3.7 | 4387 | 15.4 / 0.95 |

## Auditorium at 60 fps

| Scenario step | Baseline | + recording | + film and both rooms |
| --- | --- | --- | --- |
| settled wide | 2 / 33 | 0 / 17 | 4 / 33 |
| zoom 2.6 follow #1 | 0 / 17 | 0 / 17 | 0 / 17 |
| back to wide #1 | 0 / 17 | 0 / 17 | 0 / 17 |
| zoom 2.6 follow #2 | 0 / 17 | 0 / 17 | 0 / 17 |
| back to wide #2 | 0 / 17 | 0 / 17 | 2 / 33 |
| zoom 2.6 follow #3 | 0 / 17 | 0 / 17 | 2 / 33 |
| back to wide #3 | 0 / 17 | 0 / 17 | 0 / 17 |
| lights down | 15 / 50 | 5 / 50 | 87 / 83 |
| settled dark | 2 / 33 | 0 / 17 | 2 / 33 |
| zoom follow (dark) | 0 / 17 | 1 / 33 | 0 / 17 |
| wide (dark) | 0 / 17 | 0 / 17 | 1 / 33 |
| lights up + zoom follow | 8 / 50 | 9 / 50 | 120 / 100 |
| wide | 0 / 17 | 0 / 17 | 0 / 17 |
| lights down + wide | 8 / 33 | 9 / 33 | 89 / 67 |
| lights up | 18 / 33 | 3 / 33 | 127 / 67 |
| settled wide 2 | 1 / 33 | 0 / 17 | 1 / 50 |

| Condition | Walkers / seated | Late / gaps | Lost intervals | OBS render skips / total | Encoding skips / total | GPU % | NVENC / NVDEC % | Peak GPU MiB | Host / OBS CPU % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 135 / 135 | 54 / 6536 | 59 | 0/6611 | off | 28.7 | 0.0 / 0.0 | 2518 | 16.0 / 0.67 |
| record | 135 / 135 | 27 / 6566 | 30 | 0/6612 | 0/6612 | 32.0 | 53.3 / 0.0 | 2850 | 17.1 / 0.77 |
| full | 135 / 135 | 435 / 6087 | 510 | 0/6613 | 0/6612 | 39.1 | 46.3 / 3.2 | 4522 | 20.8 / 1.59 |

## Lobby at 30 fps

| Scenario step | Baseline | + recording | + film and both rooms |
| --- | --- | --- | --- |
| settled wide | 0 / 34 | 0 / 34 | 0 / 34 |
| zoom 2.6 follow #1 | 0 / 34 | 0 / 34 | 0 / 34 |
| back to wide #1 | 0 / 33 | 0 / 33 | 0 / 34 |
| zoom 2.6 follow #2 | 0 / 34 | 0 / 33 | 0 / 34 |
| back to wide #2 | 0 / 33 | 0 / 34 | 0 / 34 |
| zoom 2.6 follow #3 | 0 / 33 | 0 / 34 | 0 / 33 |
| back to wide #3 | 0 / 34 | 0 / 33 | 0 / 34 |
| zoom 2.6 follow #4 | 0 / 33 | 1 / 67 | 0 / 34 |
| back to wide #4 | 0 / 34 | 0 / 34 | 0 / 34 |
| follow next arrival | 0 / 34 | 0 / 34 | 0 / 33 |
| wide | 0 / 33 | 0 / 34 | 0 / 34 |
| settled wide 2 | 0 / 34 | 0 / 34 | 0 / 34 |

| Condition | Walkers / seated | Late / gaps | Lost intervals | OBS render skips / total | Encoding skips / total | GPU % | NVENC / NVDEC % | Peak GPU MiB | Host / OBS CPU % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 39 / 0 | 0 / 2573 | 0 | 0/2585 | off | 16.5 | 0.0 / 11.0 | 3119 | 12.2 / 0.33 |
| record | 56 / 0 | 1 / 2571 | 1 | 0/2584 | 0/2584 | 19.3 | 27.8 / 11.9 | 3299 | 13.1 / 0.61 |
| full | 50 / 0 | 0 / 2571 | 0 | 0/2583 | 0/2583 | 21.2 | 27.8 / 15.0 | 4231 | 14.1 / 0.88 |

## Lobby at 60 fps

| Scenario step | Baseline | + recording | + film and both rooms |
| --- | --- | --- | --- |
| settled wide | 0 / 17 | 0 / 17 | 0 / 17 |
| zoom 2.6 follow #1 | 0 / 17 | 0 / 17 | 0 / 17 |
| back to wide #1 | 0 / 17 | 0 / 17 | 0 / 17 |
| zoom 2.6 follow #2 | 0 / 17 | 0 / 17 | 0 / 17 |
| back to wide #2 | 1 / 33 | 0 / 17 | 0 / 17 |
| zoom 2.6 follow #3 | 0 / 17 | 0 / 17 | 0 / 17 |
| back to wide #3 | 0 / 17 | 0 / 17 | 0 / 17 |
| zoom 2.6 follow #4 | 0 / 17 | 2 / 33 | 0 / 17 |
| back to wide #4 | 0 / 17 | 3 / 33 | 0 / 17 |
| follow next arrival | 0 / 17 | 1 / 33 | 2 / 33 |
| wide | 0 / 17 | 0 / 17 | 2 / 33 |
| settled wide 2 | 0 / 17 | 0 / 17 | 0 / 17 |

| Condition | Walkers / seated | Late / gaps | Lost intervals | OBS render skips / total | Encoding skips / total | GPU % | NVENC / NVDEC % | Peak GPU MiB | Host / OBS CPU % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | 59 / 0 | 1 / 5156 | 1 | 0/5168 | off | 28.8 | 0.0 / 11.1 | 3219 | 16.8 / 0.60 |
| record | 57 / 0 | 6 / 5151 | 6 | 0/5169 | 0/5169 | 31.2 | 55.6 / 12.1 | 3543 | 18.8 / 1.13 |
| full | 48 / 0 | 4 / 5154 | 4 | 0/5170 | 0/5170 | 39.5 | 55.7 / 16.0 | 4308 | 19.4 / 1.26 |

## First cut to a hidden room

| Destination | fps | Condition | First callback, ms | 0–2 s | 2–6 s | 6–12 s | OBS render skips / total | Encoding skips / total | GPU % | Host CPU % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| auditorium | 30 | base | 20 | 6 / 539 | 1 / 54 | 0 / 37 | 0/360 | off | 11.2 | 23.4 |
| auditorium | 30 | record | 14 | 5 / 406 | 1 / 68 | 0 / 37 | 0/361 | 0/361 | 14.6 | 24.4 |
| auditorium | 30 | full | 12 | 7 / 466 | 3 / 72 | 0 / 38 | 0/361 | 0/361 | 23.4 | 19.6 |
| auditorium | 60 | base | 14 | 8 / 364 | 4 / 119 | 0 / 19 | 0/721 | off | 31.9 | 19.8 |
| auditorium | 60 | record | 19 | 8 / 312 | 4 / 90 | 0 / 19 | 0/722 | 0/722 | 26.3 | 19.9 |
| auditorium | 60 | full | 10 | 9 / 409 | 8 / 95 | 1 / 34 | 0/722 | 0/722 | 36.1 | 28.3 |
| lobby | 30 | base | 14 | 5 / 103 | 0 / 38 | 0 / 38 | 0/361 | off | 13.4 | 11.5 |
| lobby | 30 | record | 20 | 4 / 105 | 0 / 37 | 0 / 38 | 0/360 | 0/360 | 17.3 | 12.0 |
| lobby | 30 | full | 10 | 4 / 213 | 0 / 38 | 0 / 39 | 0/361 | 0/361 | 16.0 | 15.2 |
| lobby | 60 | base | 10 | 4 / 152 | 0 / 22 | 0 / 25 | 0/721 | off | 24.1 | 18.4 |
| lobby | 60 | record | 18 | 6 / 115 | 0 / 24 | 0 / 23 | 0/720 | 0/720 | 47.3 | 22.4 |
| lobby | 60 | full | 38 | 5 / 161 | 0 / 22 | 1 / 25 | 0/721 | 0/721 | 32.7 | 21.5 |

## Auditorium at 60 fps with both rooms loaded

| Condition | Late / measured gaps | Late during four fades | Worst gap, ms | OBS render skips / total | Encoding skips / total | GPU % | Peak GPU MiB | Host CPU % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Film off | 50 / 6547 | 13 | 34 | 0/6614 | 0/6614 | 32.0 | 4062 | 19.2 |
| Film on | 435 / 6087 | 423 | 100 | 0/6613 | 0/6612 | 39.1 | 4522 | 20.8 |
| Film on, repeat | 283 / 6290 | 276 | 83 | 0/6614 | 0/6614 | 39.6 | 4474 | 19.6 |

## Uncapped page headroom

### Auditorium, 136 walkers

| Step | Average fps | Worst gap, ms |
| --- | --- | --- |
| settled wide | 224 | 11 |
| zoom 2.6 follow #1 | 193 | 22 |
| back to wide #1 | 179 | 11 |
| zoom 2.6 follow #2 | 208 | 12 |
| back to wide #2 | 217 | 12 |
| zoom 2.6 follow #3 | 206 | 12 |
| back to wide #3 | 192 | 11 |
| lights down | 167 | 33 |
| settled dark | 192 | 36 |
| zoom follow (dark) | 180 | 13 |
| wide (dark) | 171 | 12 |
| lights up + zoom follow | 144 | 25 |
| wide | 186 | 21 |
| lights down + wide | 155 | 18 |
| lights up | 146 | 24 |
| settled wide 2 | 200 | 18 |

### Lobby, 54 walkers

| Step | Average fps | Worst gap, ms |
| --- | --- | --- |
| settled wide | 348 | 16 |
| zoom 2.6 follow #1 | 295 | 35 |
| back to wide #1 | 259 | 15 |
| zoom 2.6 follow #2 | 269 | 34 |
| back to wide #2 | 210 | 16 |
| zoom 2.6 follow #3 | 206 | 16 |
| back to wide #3 | 192 | 16 |
| zoom 2.6 follow #4 | 193 | 17 |
| back to wide #4 | 179 | 17 |
| follow next arrival | 212 | 19 |
| wide | 214 | 16 |
| settled wide 2 | 241 | 31 |

## Evidence and reruns

The uncapped check used headless Edge at 2560×1440 with portable OBS closed. The opening wide shot averaged 224 fps in the auditorium and 348 fps in the lobby. The auditorium averaged 144–167 fps in the four lighting steps. Those figures show standalone page headroom. The recording and keyed-film measurements above are the ones that represent the stream workload.

The ignored worktree folder `roxy3d/qa-night/a14/` retains 14 OBS timing captures, two uncapped captures, service logs and two decoded film-check frames. The captures contain the raw timestamps, step markers, OBS counter snapshots and device samples used here. All 12 MKV files from completed runs and setup attempts (2.04 GiB total) were deleted. The portable QA profile and collection selectors were restored to QA. The test server, relay, bridge, portable OBS and headless browsers exited.

To repeat a leg, use this worktree's server on 18780, the packaged relay on 18781 and the sibling QA workspace's OBS lock. Start the established portable executable with profile and collection both named `A14`, an empty scene named `Blank`, websocket 4466 and DevTools 9333. Set Simple recording quality to “Same as stream” with the NVENC settings above and this worktree's `roxy3d/qa-night/a14/rec` directory. Run, for example, `node roxy3d/tools/stream-load.mjs auditorium 60 full`. The driver rebuilds the two test scenes in that collection. With OBS closed, `node roxy3d/tools/stream-load.mjs auditorium uncapped base` runs the headless check. `node roxy3d/tools/stream-load-tables.mjs` regenerates the tables from the local captures.
