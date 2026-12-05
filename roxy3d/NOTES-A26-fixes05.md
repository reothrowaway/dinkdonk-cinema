# Christmas production review 05, Step A

5 Dec 2026 · `experimental/christmas`

The [1280×720 lobby still](xmas/fixes05/lobby-fixes05.png) combines the corrected native exterior, bench and street crops with the separately registered fir and C9 strand. The four linked PNGs below are crops of the 3840×2160 camera grid. The still and native proofs are local to the Christmas worktree.

| Native crop | Changes and checks |
| --- | --- |
| [Front marquee, 812×614](xmas/fixes05/marquee-2x.png) | Removed the old roof and fascia snow intersections. An editable rolled cornice spans the metal roof, with the rounded corners, overhanging lip, small icicles and 12–18 cm nominal depth. It uses subsurface powder, the registered cool sky color inside the approved snow and warm light under the lip. The boards remain blank. All 35 top-row lenses use the four original animated materials. Every lens changed in the emission-off comparison, by 193–242 codes in its 9×9 test window. |
| [Tree corner, 520×658](xmas/fixes05/tree-2x.png) | Lowered the exposed trunk tip inside the crown, removed the projected gold on the two outer folds and restored pavement beneath the floor edge. The 2.50 m fir retains its approved outline and foot (12.775, 5.475). The bench has a padded right arm and piping inside its existing seat footprint. The tree render uses the bench as a foreground holdout, followed by its native antialiased matte after optical bloom. The previous cut crossed 44 opaque pixels of the finished bench. The new cut crosses zero of 13,181. Tree layer remains (1277, 711), 116×195, depth 2825. |
| [West block, 726×756](xmas/fixes05/west-2x.png) | CAFE, VIDEO RENTAL and CABGE use editable Blender type on modeled signboards. Twelve upper windows have real frames, mullions and colored bulbs. The displays have warm practicals and the awnings have modeled striped fabric and piping. The live window slots still accept the original alternate materials, and the video-shop lettering follows its neon state. |
| [Street, 1384×1184](xmas/fixes05/street-2x.png) | Continued the broken snow and four wet tracks across the west join. Restored native paving detail beneath the street wire. The peak mean difference between adjacent 2× columns at stage x 54–62 through the road fell from 15.04 to 4.75 on the 8-bit image. The C9 bulbs use the 36 modeled glass envelopes, saturated red, green, blue and amber, and bloom derived from the glass coverage. Vehicle-depth checks passed with the revised 675×320 festoon cut. |

The first Step A crop exposed a gray snow surface and an obscured café sign. The second pass added the registered snow color and fingertip-sized relief along the lip, mounted the café fascia in the visible bay, and verified the corrected trunk and bench silhouette. The final crop surfaces, light changes and native alpha mattes came from RunPod. Local assembly and verification used the CPU. [Native measurements](xmas/fixes05/verification.json)

## Manifest and production handoff

The [exact manifest fields](xmas/fixes05/manifest-fields.json) set `weather` to `snow` and `xmas.items_pack` to `out10xitems`. The tree includes the reviewed coordinates, Santa, three gifts, cat/janny moves and all 12 crown strips under `xmas.tree.obstacles`. The bench gnome move is exactly `{"kind":"gnome","from":[12.2,6.1]}`. The same merge function used by the final assembler passed a check against the native 110-layer lobby manifest.

For Step B, load the editable full-tree master and run the [native worker](winter_render26.py) with `--review05` so passes share the corrected geometry, text, materials and light states. Use `winter_receiver26.corrected(image, rect, review05=True)` on the RGB exposures before differences, including the marquee light minimum and street alternates. The exposure correction matches the published 2× street and tree grade pixel for pixel. Use the [two layer records](xmas/fixes05/new-layers.json) and their staged 1×/2× files. All 80 staged static file hashes passed. Apply `python roxy3d/winter_fix_pack26.py --final-manifest roxy3d/out10x/manifest.json` after assembling the runtime layers and before generating checksums. The incomplete lobby pack stays unpublished during review.

## RunPod

Two Step A crop allocations on RTX 4090s completed in 241 and 214 seconds at $0.89/hour. The settled Step A charge is **$0.1127**. Total makeover spend through Step A is **$0.3752**. The account reported zero pods, zero network volumes and $0/hour after cleanup. [Settlement receipt](xmas/fixes05/pass2/settlement.json)

The last full-quality 4K frame measured 65.74 seconds warm, or 54.76 frames/hour. The incremental final estimate is **$1.96–$4.22** at the same rate. The upper end adds 15% to the canary projection for the revised set and subsurface snow. Projected total is **$2.34–$4.60** against the $8 cap. Projected remaining balance is **$5.14–$7.40**, above the $1 reserve. The full final suite awaits Claude's go.

STATUS: REVIEW-FIXES
