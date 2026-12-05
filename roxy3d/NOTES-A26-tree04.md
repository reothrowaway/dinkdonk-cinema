# Christmas lobby fir and replacement canary

5 Dec 2026 · Job 26 · `experimental/christmas`

## Tree for independent review

Open the [1280×720 lobby still](xmas/tree04/lobby-tree04.png) and the [three-panel tree sheet](xmas/tree04/tree-comparison04.jpg) at 100%. The still combines the corrected registered 4K lobby, the separately ordered festoon, and the 2× fir cut before reducing to stream size. Each panel crops a 1280-wide frame at the same scale. Panel one shows the compact tree from the preceding canary, panel two the owner's revision-03 ImageGen reference, and panel three the new Blender tree. The [editable Blender scene](xmas/tree04/winter-full-tree.blend) and review images are local worktree artifacts.

The foot is **(12.775, 5.475)**. The actual modeled star tip is **2.500 m** high. The silhouette is **114.9 stage pixels** wide, equivalent to **1.354 m** across the camera. Its greatest plan diameter is 1.379 m. The revised tree uses the approved branch tiers, individually modeled needle sprays and red and gold baubles, a beveled gold star, a pleated red skirt and steady emissive multicolor bulbs on a physical spiral. The rear and wall-facing branches are trimmed around the fixtures. The concept fills more of its corner and its bulbs are spaced less regularly. Foreground furniture can cover the lower tips. The registered layer is **(1277, 711), 116×195, z_index 2825**, with a 232×390 cut at 2×. [Layer record](xmas/tree04/layer.json) · [Both winter placements](xmas/canary/new-layers.json)

## Physical and card clearance

| Test on the final mesh | Result |
| --- | --- |
| Bench, claw, standee, counter and jukebox solid footprints | Zero intersecting mesh triangles |
| Open entrance leaves and conservative swings for all three screen doors | Zero intersecting triangles |
| Three screen-door sheet rectangles on the stage | Zero crown pixels |
| East wall and guest routing limit | 0.020 m and 0.010 m of clearance |
| 36 standing cards, 28×50 pixels each | 32 clear. The four below are behind the tree. |

| Standing card (u, v) | Pixels covered out of 1,400 | Card covered |
| --- | ---: | ---: |
| 11.97, 4.14 | 116 | 8.29% |
| 12.36, 4.26 | 41 | 2.93% |
| 12.76, 4.50 | 70 | 5.00% |
| 11.42, 4.93 | 108 | 7.71% |

The [full clearance table](xmas/tree04/clearance.json) includes the front/behind flag for every card, old and replacement marks, solid intersections and the 12 strips enclosing the actual plan footprint. The route check uses the page's guestRoute function with these strips and its normal 0.14 m guest padding. It checks every segment and both endpoints. All 14 original destinations pass outbound and return, including the three screen doors, four dance spots and both ticket spots. Both connecting claw legs also pass in both directions. [Route results and waypoints](xmas/tree04/routes.json)

## Page marks

| Mark | Previous canary (u, v) | Full fir (u, v) | Final card overlap and depth | Route waypoints out / back |
| --- | --- | --- | --- | --- |
| Look | 11.85, 5.65 | 11.85, 5.65 | 8.21%, behind | 3 / 3 |
| Cat | 12.85, 7.12 | 12.85, 7.12 | 0%, front | 4 / 4 |
| Janny | 12.20, 5.40 | 11.66, 5.52 | 1.14%, behind | 3 / 3 |
| Gnome by bench | 12.20, 6.10 | 11.54, 6.64 | 0%, behind | 3 / 3 |
| Gnome by dance area | 12.60, 4.35 | 12.60, 4.35 | 1.14%, behind | 4 / 4 |
| Santa | 12.33, 5.76 | 12.91, 6.57 | 6.14%, front | 3 / 3 |
| First gift at load | 12.58, 5.84 | 12.76, 6.21 | 0.23%, front | 4 / 4 |
| Second gift at load | 12.86, 5.84 | 12.96, 6.13 | 0.23%, front | 4 / 4 |
| Third gift mark | 12.35, 5.84 | 12.77, 6.47 | 0%, front | 4 / 4 |

The old janny spot lost 98.43% of its card. The old bench gnome, Santa and all three previous gift marks failed routing. The three gifts now occupy the camera-facing apron. The page supplies the gifts and falling snow.

The [wiring data](xmas/tree04/wiring.json) contains the final `xmas.tree` object, including moves keyed to the QA page's *native* cat, janny and gnome coordinates. Cat and janny routes run from the new spots toward the NPC hub (8.6, 6.6). Both hub round trips passed. Claude's page integration should pass `routeAnchors.obstacles` to Christmas guestRoute calls. The current QA ambientPath passes layout alone. The bench gnome also needs its Christmas item entry `layers["gnome-1"]` registered at the new spot, with its cut and draw depth corresponding to the new foot. The current item loader matches the spot coordinates exactly. [Batch B source manifest](out10titems/manifest.json)

## Replacement RunPod canary

The worker installed the EGL dependencies from the Ubuntu release repositories. A single RTX 4090 completed two 3840×2160 exposures at 256 samples and a registered door crop. The full cheap animation batch ran in three concurrent Blender processes. The returned archive passed SHA-256 at both ends and contained 184 files. Pod and volume counts returned to zero after termination. The [local ledger](xmas/tree04/cloud/ledger.json) and [settled cleanup receipt](xmas/canary/recovery-settlement.json) hold exact figures.

| Measurement | Result |
| --- | ---: |
| Cold full-quality 4K frame | 69.665 s, 51.68 frames/hour |
| Warm full-quality 4K frame | 65.738 s, 54.76 frames/hour |
| 1048×808 native crop (524×404 stage rectangle) | 10.515 s |
| Cheap parallel animation batch | 550 s |
| Allocation wall time | 813 s at $0.89/hour |
| Replacement charge | $0.1938 |
| Makeover spend including job 25 and the earlier canary | $0.2548 |
| Remaining allowance under the $8 cap | $7.7452 |
| Projected final launch at the measured rate | $1.96–$3.67 |
| Projected total makeover spend | $2.22–$3.93 |
| Projected balance after final | $5.81–$7.52 |

The projection charges 50 full-grid exposures at the measured warm/cold times and 187 crops (63 depth, 50 door/restroom, 26 street, 48 TV) at 1–2.5 times the measured crop cost. It adds 50–100 crop equivalents for the marquee and 0.6–1.5 hours for worker startup, transfer, remaining effects and assembly. The fixed-camera benchmark excludes the foreground fir and festoon, which ship as separate registered layers. The account held $9.4782 at settlement. Actual production time still depends on the final crop workload and available GPU rate.

The returned cheap draft has 48 distinct lobby phases and 48 distinct TV phases. Emission-off and the temporal minimum reconstruct every phase exactly with unsigned additive frames. The 8-bit lobby seam measures RMS 0.153, with one channel three codes apart. The TV seam is exact. All eight door animations close, and all 13 street alternates change pixels inside their crops. The four decoded proofs and [motion report](xmas/tree04/cloud/motion.json) are under `xmas/tree04/cloud/`. Claude's independent tree review and final go are pending.

STATUS: REVIEW-TREE
