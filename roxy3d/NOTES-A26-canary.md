# Christmas production 26, first launch

5 Dec 2026 · `experimental/christmas` · Design approval and production changes from `xmas/a26/review-03.md`. Paths below are relative to `roxy3d/`. Staged art is local to this worktree.

## RunPod and the release gate

The first allocation was a secure A40 in EU-SE-1 at $0.59/hour. It ran for 77.79 seconds (0.02161 hours). The authenticated upload and Blender archive passed SHA-256. Blender 5.2.3 started, then its headless compositor failed to load `libEGL.so.1` before frame 1. The controller terminated the pod in its cleanup handler. There are zero remaining pods and volumes from this job, and account spend returned to $0/hour. The immediate termination receipt predates the balance settlement.

| Ledger | USD |
| --- | ---: |
| Balance before launch 1 | 9.684630003 |
| Balance after settlement | 9.671967620 |
| Launch 1 actual | 0.012662383 |
| Job 25 actual | 0.048350 |
| Makeover total through this gate | 0.061012 |

**A40 frames per hour are unmeasured.** For planning, job 25 allowed 3.00–5.50 RTX 4090 hours for the lobby and 0.35–0.80 for decorations. The Brief 104 estimate equated 3.9–5.5 A40 hours to 2–3 RTX 4090 hours. Using 1.83–1.95× and another half hour for startup gives $3.91–$7.54 at $0.59/hour; the settled balance would then have $2.13–$5.76 remaining before a replacement canary charge. This leaves room under the $8 working target on paper. A successful cloud benchmark must replace these estimates before final production. The revised worker checks the EGL loader and installs the headless GL dependencies before it opens Blender. A replacement allocation and the subsequent final launch each require Claude's go.

## Lobby fixes and clearance

- The rear fascia has 1.5× bows and 28 more 120 mm gold ornaments at approximately 0.60 m spacing. The three door polygons average 68.23 in approved 03, 57.78 in the reference and 51.42 in the corrected native crop on the 8-bit scale. The first native pass came in at 45.68.
- Plowed the bank across bus u=0.2–1.8, taxi u=9.0–10.0 and curb point u=7.4–7.9. Removed all 67 clumps intersecting the stop cuts and four touching the snowball area. Component bounds clear the arrival lane through v=10.05. Exposed wet ground in each opening. The road retains centerlines v=10.71, 11.29, 12.46 and 13.04 for its four wet tracks. See `xmas/canary/curb-clearance.json`.
- The far-sidewalk wire and bulb meshes follow the approved strand; the final extraction uses camera visibility so the roof and cars cannot clip it. A pavement fill removes the photographed wire and cores from the underlying render. Its independent alpha goes above the vehicles at z=69000. The fir is a separate alpha layer for walker depth sorting. The room master used for the base, animated phases and street states excludes both layers. The marquee boards take page lettering, the tree apron takes page gifts, the street takes page vehicles and airborne snow comes from the page shader.
- Swept the actual bus, taxi and both sedan sprites through each lane (v=11 and 12.75) in 0.1-tile increments. No body pixel above 25% alpha intersected the festoon above the same threshold. In page coordinates the foreground cut is (0, 760, 676, 320). The original-foot fir cut is (1247, 767, 35, 169). See `xmas/canary/festoon-traffic.json`.
- `winter_clearance26.py` projects the actual 2.20 m fir triangles, checks all 36 standing cards, all door bounds, the bench and visitor marks. `winter_routes26.mjs` imports the same `guestRoute` used by the page. It checks all 14 original destinations both ways, both claw legs and the extra named positions. Full figures are in `xmas/canary/clearance.json` and `routes.json`. Claude owns tile and mark changes in the page.

| Test | Current foot (12.72, 6.65) | Proposed foot (12.775, 5.475) |
| --- | --- | --- |
| Bench / actual sitter card | 984 / 0 overlapping pixels | 0 / 0 |
| 36 standing cards and front doors | Cards (10.601, 4.951) and (11.42, 5.77) intersect by 4 and 10 pixels. All front doors clear. | All clear |
| Original 14 route round trips | All reachable | All reachable |
| Claw way in, turn and player spot | (12.95, 7.0) unreachable both ways. Turn and player spot reachable. | All reachable, both claw legs direct both ways |
| Cat / janny | Both reachable. Cat card overlaps 251 pixels in front of fir, janny clears. | Both clear |
| Gifts, Santa, look | Gifts 1 and 2 unreachable both ways. Gift 3, Santa and look reachable. | All original marks clear and reachable |

The measured plan radius is 0.2161 m. The nearest tested clear foot moves 1.18 m along the same wall. For a coherent gift cluster there, the additionally tested marks are look (11.85, 5.65), Santa (12.33, 5.76) and gifts (12.58, 5.84), (12.86, 5.84), (12.35, 5.84). All are reachable both ways. At that foot, move the isolated tree layer +74, −34 stage pixels and change its depth from 2937 to 2825. These are proposed placements.

## Native artwork and loops

- The 3840×2160 fixed camera renders the marquee, doors, fir and shopfronts at their native 2× scale. Native PNGs are in `xmas/canary/crops/`. Woven pine now has additional modeled needle sprays and the marquee cap has a granular material. The storefronts and arcade keep their original native fixtures and alternate objects. Several receiver surfaces still use diffuse color registered to the 1672×941 design.
- 280 original fixture meshes regained their material assignments. Shop states use the original window materials, neon dips, door alternates and 18 recovered objects. Old lit cores and receiver spill are masked from the projected finish. The physical circuits drive the marquee, neon, claw and Yule log. Independent emission-off exposure, a 48-state temporal minimum and unsigned additive differences reconstruct every local phase exactly.
- The local 640×360 OptiX proof has 48 distinct lobby phases and 48 distinct Yule phases. A six-second 24 fps encode contains 144 frames. The full-frame mean brightness step peaks at 0.00988/255 for the lobby and 0.38278/255 for the TV. The lobby seam has RMS 0.1519/255 and a maximum difference of 2. The Yule seam is exact. The emission-off comparison changes 14,997 pixels by more than 4. All 13 street alternates change pixels inside their test images. All eight door animations return to the closed pose. Separate full-duration proof files in `xmas/canary/` are `lobby-loop.mp4`, `tv-yule.mp4`, `prop-chases.mp4` and `doors.mp4`. `motion.json` records thresholds, counts and timing. These measurements come from the local GPU.
- Six pairs in `out10x/items/` use `cap_santa`, `cap_santa_usher`, `janny_hat`, `cocoa`, `gift`, and `gift_floor`. `xmas/canary/items.json` has the anchor, dimensions and paths for each. The 15-frame original cpMOP head track is [72,24] in its 144×128 source on every frame.
- The standalone `out10xl/leader.json` draws the portrait at (839,455), 59×112, depth 1675. Its checksums cover both scales and the manifest. The four newly rendered batch B menu states retain the original registered bounds, 112×76 at (1178,590) and 116×78 at (1295,648), and original partition depth. The 44 inherited item-pack PNGs, including its six transparent bridge occluder placeholders, match `out10titems` by SHA-256. See `xmas/canary/unchanged-batch-b.json` and `staged-static-hashes.json`.
- Regenerated the native catch, height, rim and irradiance maps at 1× and 2×. The offscreen check ran the QA page's snow shader against these maps for 144 frames. Every channel stayed zero across 623,403 protected pixels. Flakes covered 4.62–4.78% of the exposed area per frame. The largest whole-frame mean brightness step was 0.2734/255. The local six-second `xmas/canary/snow-proposed-tree.mp4` shows the proposed tree foot, both foreground layers and the page snow shader. See `xmas/canary/snow-check.json`.
- For final lobby assembly use `weather: "snow"`, put the approved tree foot, look, Santa and three gift marks under `xmas.tree` and set `xmas.items_pack` to `out10xitems`. The two independent placements are in `xmas/canary/new-layers.json`. Use the Yule frames on the existing TV quad. Keep the existing moving vehicles and all byte-identical inherited content. Omit rain-only effects; keep thawing footprints. The winter base, complete paired door and street tiles, animated marquee cut in `out10xm`, bridge recuts in `out10xitems`, and verified complete winter runtime manifest are held for the final launch. Production wiring belongs to Claude.

## Auditorium draft 16

`qa11/cinema_layout_16.json` uses the draft 15 camera, screen polygon, routes, corridor, 135 seats and five door poses in each light state. There are 237 slices per state, including 78 winter depth bands. The assembler copied the original exterior slate and film polygon from draft 15 after rendering each light state. At 1× it preserves 99,632 film pixels and at 2× 398,384, with maximum difference zero. Outside slate is RGB (12,15,18) up and (2,3,3) down. `qa11/draft16-checksums.json` covers 10,289 files and has SHA-256 `47e5d46973f87d1ac17d64a75583e511c219032baa24fbcd8464bb474f50cc0f`. The native static renders took 53.74 s up and 48.11 s down on the RTX 3050. For the page, select this layout and its up/down plates together. The projection contract is unchanged.

## Local render rate and handoff

The RTX 3050 rendered the corrected 3840×2160 lobby exposure at 256 samples in **530.88 seconds** (6.78 such frames/hour). The 640×360 animation exposures took a median 6.99 s per phase, with another 1.33 s for the TV cut. The first 4K run took 541.50 s and revealed flat reflective tracks and broad untextured areas under the historic light masks. The second capture retains the original broken wet tracks. The 2× registered diffuse pass restores neutral snow and slush detail under those masks. It preserves independent emitter changes and excludes the three plowed openings. For final assembly, apply `winter_receiver26.corrected` on the same camera grid to **each RGB exposure before** computing temporal minima, additive frames, street differences or door cuts. Jukebox, TV, portrait and foreground alpha use their own cuts. The registered still is `xmas/canary/benchmark/registered-4k.png` (SHA-256 `1a5d0964c594a93ef394cc0c78e91a250e367c96f85f5e3f5f30ef6a3fc4a824`). `xmas/canary/lobby-proposed-tree.jpg` shows that still with the proposed fir placement at stream size. The page wiring awaits Claude.

The local files passed a second read-back of the 10,289 auditorium hashes and all 80 staged lobby hashes. All five review videos decoded end to end. Four run for 144 frames at 24 fps and the eight-door sheet proof runs for the original 16 frames at 18 fps. The GPU measurements above are local. Production approval depends on a successful cloud canary and Claude's tree placement decision.

STATUS: REVIEW-CANARY
