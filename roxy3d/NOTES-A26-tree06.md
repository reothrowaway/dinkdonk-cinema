# Job 26 · Bench-end Christmas tree

5 Dec 2026 · experimental/christmas · Step A for Claude’s independent review

[Three-panel comparison at stream size](xmas/tree06/tree-comparison06.jpg) · [1280×720 lobby still](xmas/tree06/lobby-tree06.png) · [Native 2× corner](xmas/tree06/tree-corner@2x.png) · [Base with practical lighting and shadow](xmas/tree06/tree-corner-base@2x.png) · [Transparent tree at 2×](xmas/tree06/tree-layer@2x.png) · [Editable Blender collection](xmas/tree06/pass3/result/fir06.blend)

## What the camera sees

The tree stands at (12.80, 6.52), at the claw end of the bench, 0.15 m from the revision 03 foot. The star tip measures 3.200 m above the base. The crown spans 1.798 m across the camera. Its solid silhouette measures 102 × 164 px in the 1280 still against the approximate 97 × 160 px reference. The registered comparison shows the previous full fir, the ImageGen concept and the new tree at the same scale.

The upper crown carries full tiers of boughs, with an even skirt of drooping tips around the red tree skirt. There are 318 molded lamps, up from 160. Warm white dominates, with sparse colored bulbs. Suspended glossy red and gold baubles number 31, down from 61, with roughly twice the diameter. A 0.442 m folded five-point star catches the light at the tip.

The Cycles room master keeps the meshes visible to indirect and shadow rays and hides them from camera rays when rendering the base. The practical lamps stay on. The isolated tree uses the bench, claw cabinet and other room geometry as holdouts before adding bloom. In a 35,227-pixel floor sample, 21,726 pixels gained more than three luma codes from the lamps and 19,833 lost more than three to tree shadow. The 95th-percentile changes were +39.07 and −33.80 codes on a 0–255 scale. Nearer geometry removed 912 occupied pixels in the native 2× tree render. Bloom restored zero opaque pixels over those blockers.

Comparing the two 1280×720 stills, all changed pixels fall within x 739–973 and y 422–691. The fixes05 crops and the earlier staged pack remain in their review locations. [Geometry and light measurements](xmas/tree06/clearance.json)

## Page integration

Use the exact 12 conservative crown strips in `xmas.tree.obstacles` for every guest route. The crown clears the east wall by 0.0036 m. In plan, 93 triangles overhang the bench. Zero intersect the claw machine, Dear Leader standee, counter, jukebox or either entrance door swing. The furthest foliage reaches farther than the visible trunk skirt. [Manifest fields and all 12 boxes](xmas/tree06/wiring.json)

- **Claw.** The old east approach through (12.95, 7.00) fails. Set `claw.way_in_uv` to **[(11.68, 7.30), (11.68, 8.52)]** and keep the play point (12.32, 8.50). The guest router from (8.20, 6.60) turns at (9.845, 6.755) before the first approach point. All approach and return legs clear every strip with 0.14 m of foot padding.
- **Bench.** Drop the sole sitter at (11.90, 6.66). The tree covers 682 of its 1,400 pixels (48.71%) and blocks the foot route. Zero bench seats remain usable.
- **Talk ring.** Move its center from (11.00, 5.35) to **(10.25, 5.65)**. Preserve its 0.42 m offsets. New tree coverage for cards 29–32 is 0%, 6.57%, 0% and 0%. All four new spots pass outward and return routes.
- **Look and Santa.** Look (12.75, 4.60). The ±0.20 × ±0.15 m look jitter rectangle clears the padded crown and all 25 sampled jitter positions pass both ways. Santa (12.75, 8.40).
- **Page-drawn gifts.** Load two at (12.95, 7.60) and (12.85, 7.85). Santa adds the third at (12.85, 8.20). They sit on the reachable apron toward the claw. All three native gift silhouettes have 0% foreground or tree occlusion. All three marks pass both ways.
- **Cat, janny and gnomes.** Move cat (12.55, 6.85) → (11.05, 5.95) and janny (11.90, 5.60) → (10.95, 5.65). Their intermediate waypoints to the usual hub are (9.845, 6.045) and (9.775, 6.125), respectively. Drop the bench gnome at (12.20, 6.10) by omitting `to`. Keep the dancing gnome at (12.60, 4.35). The retained marks and NPC hub paths pass both ways. [All guestRoute paths, depth and coverage](xmas/tree06/page-audit.json)

Coverage below uses the page's 28 × 50 px card and an alpha threshold of 96/255 in nominal 1920 coordinates. Page depth determines whether the tree actually covers a card. Entries 1, 2, 34 and 35 have the same guest-router access result before and after the tree. The page uses its own staff/rope behavior there.

| Card | Original (u, v) | Page depth | Covered by tree | Page action |
|---:|---|---|---:|---|
| 1 | 3.45, 7.4 | Behind | 0.00% | Keep existing staff/rope behavior |
| 2 | 3.45, 6 | Behind | 0.00% | Keep existing staff/rope behavior |
| 3 | 4.85, 7.4 | Behind | 0.00% | Keep |
| 4 | 4.85, 6 | Behind | 0.00% | Keep |
| 5 | 11.9, 6.66 | Behind | 48.71% | Drop bench stop |
| 6 | 11.76, 8.5 | In front | 0.00% | Keep |
| 7 | 11.97, 4.14 | Behind | 0.00% | Keep |
| 8 | 12.36, 4.26 | Behind | 0.00% | Keep |
| 9 | 12.76, 4.5 | Behind | 0.00% | Keep |
| 10 | 12.93, 4.18 | Behind | 0.00% | Keep |
| 11 | 5.47, 7.4 | Behind | 0.00% | Keep |
| 12 | 6.09, 7.4 | Behind | 0.00% | Keep |
| 13 | 6.71, 7.4 | Behind | 0.00% | Keep |
| 14 | 7.33, 7.4 | Behind | 0.00% | Keep |
| 15 | 7.949999999999999, 7.4 | Behind | 0.00% | Keep |
| 16 | 8.57, 7.4 | Behind | 0.00% | Keep |
| 17 | 9.19, 7.4 | Behind | 0.00% | Keep |
| 18 | 9, 8.25 | Behind | 0.00% | Keep |
| 19 | 8.38, 8.25 | Behind | 0.00% | Keep |
| 20 | 7.76, 8.25 | Behind | 0.00% | Keep |
| 21 | 7.140000000000001, 8.25 | Behind | 0.00% | Keep |
| 22 | 6.52, 8.25 | Behind | 0.00% | Keep |
| 23 | 5.9, 8.25 | Behind | 0.00% | Keep |
| 24 | 5.28, 8.25 | Behind | 0.00% | Keep |
| 25 | 10.38, 7.62 | Behind | 0.00% | Keep |
| 26 | 11.22, 6.78 | Behind | 0.00% | Keep |
| 27 | 10.401000000000002, 6.801 | Behind | 0.00% | Keep |
| 28 | 11.22, 7.62 | Behind | 0.00% | Keep |
| 29 | 10.58, 5.77 | Behind | 0.00% | Move to (9.83, 6.07) |
| 30 | 11.42, 4.93 | Behind | 100.00% | Move to (10.67, 5.23) |
| 31 | 10.601, 4.951 | Behind | 29.21% | Move to (9.851, 5.251) |
| 32 | 11.42, 5.77 | Behind | 86.71% | Move to (10.67, 6.07) |
| 33 | 5.48, 8.77 | Behind | 0.00% | Keep |
| 34 | 6.32, 7.93 | Behind | 0.00% | Keep existing staff/rope behavior |
| 35 | 5.501, 7.951 | Behind | 0.00% | Keep existing staff/rope behavior |
| 36 | 6.32, 8.77 | Behind | 0.00% | Keep |

## Production handoff and accounting

The registered tree layer uses source-over at (1199, 690), 154 × 250 nominal pixels, depth 2932. [Layer metadata](xmas/tree06/layer.json) · [1× slice](xmas/tree06/slices/christmas_tree.png) · [2× slice](xmas/tree06/slices/christmas_tree@2x.png)

After approval, use the reviewed `fir06.blend` with `winter_render26.py --tree06-asset` and install the two reviewed slices. Apply `winter_fix_pack26.py --tree06 --final-manifest <assembled-out10x-manifest>` after assembling the runtime manifest. The merge retains the claw's play spot. Claude owns the page changes for the bench and talk ring. This review used the actual guest router offline while job 24 held TIMING. The live page and the full production plates await integration.

Three RunPod crop sessions took 193 s on an A40, 111 s on an RTX 4090 and 179 s on an A40. This tree review cost **$0.0881**. The settled makeover total is **$0.4633**, with **$9.2697** left and zero pods, volumes or hourly charges. The last production canary measured 65.74 s per warm 4K frame. Allowing another 15% above the previous upper estimate for the larger lit tree gives an estimated **$1.96–$4.86** for the final launch, or **$2.42–$5.32** cumulative. That would leave **$4.41–$7.31**. The enlarged tree has only been timed in the native review crop. [Settlement](xmas/tree06/pass3/settlement.json)

STATUS: REVIEW-TREE2
