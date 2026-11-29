# Moody fly-through and Film shots

29 Nov 2026, Astra job 05, branch `art/moody-videos`. The editable scenes and review media belong in the live checkout's `roxy3d/fly/v11/` and `roxy3d/aud111/`. The builders and these notes belong in the video worktree. Local scene assembly, plate composition, calibration and inspection use the CPU. RunPod renders the full-length drafts.

## Scenes and playback

| Scene | Source and state | Cut |
|---|---|---|
| `fly/v11/production_A.blend` | `fly/v10/production_A.blend` with materials, lights, receiver collections and room additions from `lobby104/bundle104/bundle/pipe/scene.blend` | Starts at the out10t lobby. The 30 static marquee, poster and jukebox/TV layers from out10tm, out10tl and out10tps are composed with the base slices and marquee lettering for frame 1. The moving camera sees the physical models. The route's falling rain, impacts, canopy exclusion, doors, vehicle paths and exposure curve remain engaged. |
| `fly/v11/production_B.blend` | Fly v10 corridor and camera, Moody 04 **up**, frozen from master frame 1 | The audience is entering for seating. Global frames 1571–1600 use the draft-15 lights-up page plate. |
| `aud111/aud111.blend` | `aud-moody/roxy_cinema_moody04.blend`, **down**, frozen from frame 2 | T1 starts in Film framing and ends fullscreen. T2 returns from fullscreen and holds behind the back row. T3 returns from that hold to the wide dim plate. The camera-only screen writes its AOV for green coverage. |

The fly route uses 1,600 frames at 30 fps. Film uses 241, 301 and 331 frames at 30 fps. Camera matrices, screen-corner tables, timing and the opaque central-pose depth convention come from Briefs 97, 98 and 101. The final uses the original 1920 × 1080 color and two 960 × 540 depth tiles in one synchronized VP9 frame. The T2 hold includes a 3840 × 2160 still, its 1x counterpart and depth. The source rooms and everything visible on the route were already approved. There was no new subject to design or research.

Local CPU inspection reopened all three files and exercised the actual renderer's camera setup. A, B and Film use 59, 24 and 23 light-linking sets. The largest sampled camera-matrix differences from the approved rows were 0.000427, 0.000313 and 0.00000057 respectively. The sky dome is excluded from opaque depth through A frame 87 and visible again at 88. Both canopy-exclusion nodes survived. The rain evaluation found 82,880 vertices and different positions at frames 1, 2 and 9. Film's six boundaries select the expected projections. The house-state builder verified the animated light, material and world controls after freezing and advancing the timeline.

## Reproduction and staging

Use Blender 5.2.3 in background mode with two CPU threads to run `build_a05_scenes.py -- ART_ROOT A|B|shots`. Use the desktop project's Python with NumPy and Pillow for `stage_a05_videos.py ART_ROOT`. Run the resulting `make_endpoints.py` in each output folder with background Blender. `check_a05_scenes.py -- ART_ROOT A|B|film` does CPU inspection. `bundle_a05_drafts.py ART_ROOT` seals and verifies the shared draft archive. The cloud launcher is `run_a05_cloud.py ART_ROOT drafts`.

One draft queue covers both timelines and shares provisioning, storage and transfer. The first GPU worker for each scene writes a 320 x 180 OptiX lighting reference. Each worker probes its loaded scene against that shared reference. The draft allows 8 maximum and 4 minimum samples at 960 × 540. It samples alternate 30 fps poses with both sides of the fullscreen and hold cuts. The worker requests opaque depth at the opening fly frames and selected screen frames. After a successful download, `review_a05_drafts.py ART_ROOT` encodes both movies at their original lengths, decodes every presentation frame to verify both lengths, and builds the cuts still.

For the finals, `stage_a05_videos.py ART_ROOT --seal` builds two separate archives with the three OptiX references returned by the draft workers. Keep the downloaded `fly/v11/cloud-drafts/flythrough67-draft/references/` directory when resealing. After owner approval, Claude runs `run_a05_cloud.py ART_ROOT fly-final` or `shots-final` as appropriate. The helper uses a fresh credit check and ranked stock across volume-capable regions. It tunes up to four Blender workers per GPU. It verifies upload hashes, color/depth receipts and the downloaded archive before cleanup. `stage_a05_videos.py ART_ROOT --pack-final fly|shots` writes the finished player files under the corresponding new folder's `page/final/`.

The planning allowances are $2 for both drafts, $4.75 for the fly final and $3.25 for the Film final. The final GPU-hour limits are four pods × 1.15 h and three pods × 0.94 h. At $0.89/h those ceilings are $4.09 and $2.51 in GPU time, before storage and teardown. The previous fly final cost $3.06. Brief 101 estimated $1.00–2.10 for Film. The launcher checks current rates and the helper checks account credit immediately before provisioning.

## First draft attempt and correction

The helper launched two RTX 4090s in EU-RO-1 at 11:48. Each reached four Blender workers. An early read-back of frames 1 and 3 showed an abrupt loss of street and restroom light. The builder had copied world matrices from imported light objects before Blender evaluated them in a scene. I stopped the allocation, deleted both pods and the 20 GB volume, and verified zero pods and volumes in the provider inventory. The settled balance change was **$0.269878**. The retry deducts that amount from the draft allowance.

I corrected 211 stationary lamp matrices in the lobby and 42 in the arrival auditorium. Reopening the saved scenes verified all 277 and 133 stationary lamp matrices against the corresponding evaluated masters, with maximum element errors below 0.00000016. The Film scene uses the master directly. A denoised 480 × 270 CPU diagnostic at fly frame 3 took 66.6 s. At review scale, the street patch measured 99.1 on the page, 6.3 in the interrupted cloud draft and 102.8 after correction. The restroom measured 41.3, 8.7 and 44.0. Mean absolute luminance error across 10 × 10 blocks fell from 14.46 to 4.38 on the 0–255 scale. The arrival camera's raw lighting probe differed from the lights-up page plate by 0.58 on the same measure. The CPU reference renders took 55.4 s for the lobby, 8.1 s for arrival and 8.6 s for Film. The comparison is in `qa-night/videos-29nov/lamp-correction-check.jpg`.

The original fly camera motion and screen-speed scripts ran on the corrected route. Brief 101's motion checks passed for T1, T2 and T3, with camera rows identical to the approved shot files. Draft 15's four layout corners match draft 14's exactly. The original transition uses the static room art under live walkers. The comparison script also accounts for the closed poll roll the page draws over Brief 104.

| Corrected sealed archive | SHA-256 |
|---|---|
| `fly/v11/a05-drafts.tar.gz` | `94d20328e03f9ea42e1ff7c4115a5c73adfce7c98e8c23d80661a7f57801333f` |
| `fly/v11/roxy-cloud-bundle-a05.tar.gz` | `b91580d2e5018fb7182110f4de5c175fc7543ccdfb93fc88510c207da18e1cda` |
| `aud111/roxy-cloud-bundle-a05.tar.gz` | `080177fa2b6820f040bbb46bfd56b75bab923fd483cb13c1e1ccaf13001c859e` |

After funding, attempt 2 stopped during lighting calibration. The lobby OptiX probe exceeded the CPU reference tolerance in 2.473% of blocks against a 2% limit. Attempt 3 used one immutable OptiX reference per scene and retained the worker tolerance. The helper ranked availability and placed two RTX 4090s in EU-RO-1, with four Blender workers per GPU at $0.89 per GPU-hour. Both GPUs ran at 98-99% through much of the fly-through. The queue reported all 1,237 source frames complete at 13:29 UTC, 25 minutes after launch.

## Owner review delivery

Both H.264 files decoded end to end at 960 x 540 and 30 fps. The draft holds each alternate rendered pose to preserve the original runtime. The Film sequence includes the exact fullscreen and hold handovers.

| File in the live checkout's `roxy3d/` | Decoded frames | Duration | Bytes |
|---|---:|---:|---:|
| `fly/v11/flythrough-draft01.mp4` | 1,600 | 53.333 s | 12,569,399 |
| `aud111/shots-draft01.mp4` | 873 | 29.100 s | 2,054,322 |
| `fly/v11/cuts-draft01.jpg` | 7 side-by-side comparisons | | 316,114 |

The cut sheet shows the lobby entrance and lights-up arrival in the page framing, the keyed Film start, both fullscreen cuts, the matching T2/T3 back-row hold and the return to the lights-down wide shot. The lobby page includes its closed poll overlay. The owner waived decoded motion, flash, rain and occlusion checks for this job.

The helper verified the downloaded archive and its frame receipts, then deleted the second pod and the shared volume at 13:37 UTC. A separate provider inventory returned zero pods and zero network volumes. Cumulative RunPod spend from the account balance before and after the runs was **$1.25**, including the original $0.27. The two final allowances total $8.00, bringing planned spend to $9.25. Both final bundles passed offline verification before the owner reviewed the drafts.

## Final promotion map

On 29 Nov the owner approved both drafts. The final jobs launched in parallel at 13:42 UTC in EU-RO-1. For promotion, use the following paths relative to the live checkout's `roxy3d/`. Each filename goes into the same relative position under its destination directory.

| Staged directory | Live destination | Files to replace |
|---|---|---|
| `fly/transition-v11/` | `fly/transition/` | `transition.webm`, `transition-camera.json` |
| `aud111/page/final/` | `aud101/page/final/` | `T1.webm`, `T2.webm`, `T3.webm`, `T1-camera.json`, `T2-camera.json`, `T3-camera.json` |
| `aud111/page/final/` | `aud101/page/final/` | `t1_screen_corners.json`, `t2_screen_corners.json`, `t3_screen_corners.json` |
| `aud111/page/final/` | `aud101/page/final/` | `hold_t2.png`, `hold_t2@2x.png`, `hold_t2.json`, `hold_t2_camera.json`, `hold_t2_depth_tiles.png` |

Promote each video with its new camera table because the table carries that render's depth ranges. The fly player also loads the existing shared layout `qa11/cinema_layout_13.json` from its own URL. The auditorium packer writes a local `report.json` for inspection. The package lists the fourteen auditorium playback files above.

The three auditorium RTX 4090s ran four workers each. All 873 frames were rendered by 14:01 UTC, and the helper verified the download and deleted the last Film pod and volume by 14:06. The page-ready files decoded as VP9 at 1920 × 1620 and 30 fps. T1 has 241 frames (8.033 s), T2 has 301 (10.033 s), and T3 has 331 (11.033 s). Every exported camera pose matched its live row exactly. All three screen-corner files were byte-identical to the live files. Each new depth range matched its frame receipt. The hold at frame 542 matched the live camera and screen corners. The 1920 × 1080 and 3840 × 2160 plates and the 1920 × 540 depth strip decoded successfully.

The four fly-through RTX 4090s ran four workers each. All 1,600 frames were rendered by 14:33 UTC. The helper verified the 3.48 GiB archive and unpacked it locally before deleting the last fly pod and its volume at 14:47. The exported fly camera table, the three Film camera tables, and the T2 hold camera file are all byte-identical to their live counterparts.

The balance change from the common opening of the two final jobs to the post-cleanup reading was **$4.128872**. Both jobs drew from the same account at the same time, so this figure counts the concurrent interval once. Including the drafts, the total was **$5.38** of the $10 budget. A separate RunPod inventory query found zero pods and zero network volumes. The approved exception to the motion, flash and rain checks applied to these finals.

The staged fly-through decoded end to end as a 1920 x 1620 VP9 file at 30 fps, with 1,600 frames (53.333 s) and 68,487,912 bytes. The local records in `qa-night/videos-29nov/` are `fly-final-decode.json`, `shots-final-decode.json`, and `final-promotion.sha256`. The SHA-256 list covers all sixteen promotion files relative to the art root.
