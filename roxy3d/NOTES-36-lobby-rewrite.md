# Lobby rewrite phase 4 | 15 Dec 2026

## A. December room

The QA opt-in now follows the normal season. `?everyone=1&glroom=1` uses out10x9 with its own item, leader, marquee, prop and poll packs. Add `&xmas=0` for rain. The HTML default is unchanged. No live or existing pack edits.

Run `node roxy3d/tools/lobby-depth.mjs --check --xmas`. [Placement checks](out10x9depth/pieces.json) include 432 placements, 320 fixed. Both 3840×2160 depth images passed readback. 2,765,811 covered pixels, 583,116 with multiple depths, 82,029 soft over another depth and 78,677 with three or more (the lower depth approximation from job 33). The festoon at 69000 is a sprite outside the 16-bit depth range. The poll moves the trim and its light behind the cloth. GL uses the single mapped face and depth mask from phase 3 instead of the nested winter fabric canvases. The browser still draws the snow weather and short glints, puffs and text. The same simulation feeds train headings, roof figures and shadows, snowman states, falling ice, parcels, hats and TV frames to the sorted list. The snowman rebuild easing and shadows are approximate.

[Wide](NOTES-36-evidence/wide.png) and [2.6× close](NOTES-36-evidence/close.png) have HTML above GL, 2560×1440 per half. Same paused poses, speech and names hidden, original body and item writers retained, shared one-pane poll layout. Not an independent check of the four-pane text. Mean RGB difference per channel 0.95 and 2.50 of 255, 0.64% and 2.62% over 32 in any channel. Small lighting, timing and edge differences remain. Forced context loss returned to Christmas HTML without exceptions. 42 real chatters at freeze, 47 ready, 0 waiting. Scenery alone reported 958 MiB allocated before the other textures and buffers.

Use the job 35 setup with the job 36 timing claim and `$env:A36='1'` instead of A35. Run `node roxy3d/tools/glfloor-tour.mjs edge qa-freeze gl`, then `edge qa-winter dom gl` and `node roxy3d/tools/glfloor-evidence.mjs qa winter`. Timed controls have names, speech and the normal four-pane poll. Both use a live relay on 18781 and QA server on 18782. All raw traces stay local.

HTML / GL. Times in ms, pool in MiB. GPU process is CPU time in that process, not VRAM or hardware time.

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-winter-1-dom | 46–48 | 727–774 | 409.92 | 83.55 | 0 | 5125 |
| qa-winter-2-gl | 43–43 | 22–35 | 113.19 | 74.66 | 4 | 24727 |

DOM had 0 of 1681 presented with missing content, including 0 of 646 during travel. Layers 727–774, median close 409.92 MiB.

GL had 2 of 12188 presented with missing content, including 0 of 4269 during travel. Layers 22–35, median close 113.19 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 46.99 / 380.71 | 8.10× | 46.99 / 373.55 | 7.95× | 26.50 / 4.20 | 32.30 / 10.00 | 21.15 / 2.58 | 15.04 / 3.20 | 0 / 1 |
| in | 41.92 / 318.45 | 7.60× | 41.92 / 314.18 | 7.49× | 34.30 / 5.00 | 42.90 / 11.90 | 23.88 / 3.09 | 10.92 / 2.81 | 0 / 0 |
| hold | 45.15 / 392.23 | 8.69× | 44.93 / 387.68 | 8.63× | 27.70 / 3.60 | 35.20 / 26.70 | 22.14 / 2.51 | 5.61 / 2.14 | 0 / 1 |
| out | 43.09 / 257.52 | 5.98× | 42.96 / 254.06 | 5.91× | 29.90 / 6.00 | 36.40 / 18.80 | 23.43 / 3.81 | 10.53 / 2.90 | 0 / 0 |
| wide again | 38.24 / 245.14 | 6.41× | 37.91 / 242.26 | 6.39× | 38.10 / 6.40 | 43.40 / 15.40 | 26.26 / 4.01 | 17.70 / 3.76 | 0 / 0 |
