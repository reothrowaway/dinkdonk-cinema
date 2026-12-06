# Job 26 winter runtime packs

The owner approved revision 08 on 5 Dec 2026. Step B uses its fixed camera, shelter-material marquee cap, cleared upper bulb row, west shopfronts, bank, bollard, tree and C9 strand. The final cloud scene packs the registered receiver textures and links the reviewed fir and its practical lights. The camera excludes the fir mesh from the background exposure. Its illumination and contact shadow stay in the room. The tree and street festoon have their own registered sprites.

The packed editable production scene is [final08.blend](xmas/final26/final08.blend). Its SHA-256 is `a29964ddc63b6e62473c354f14f51beec20c3c88cad3aa6b4059420965c1de3a`. The two independent layers in the assembled still are restored by the pack compositor.

## Page wiring

- Select `out10x/manifest.json`. Read `brief104.layer_packs` for `out10xm`, `out10xl` and the existing `out10tps`. Read `xmas.items_pack` for the menus and bridge patches in `out10xitems`. The existing poll pack and vehicle sprites keep their registrations.
- The coordinate system is 1920×1080. A file named `@2x.png` doubles the texture or individual cell, with the same logical placement. Read each parent and its depth slices from the manifest. The freestanding tree is at (1210, 690), 143×261, z 2932. The street festoon is at (0, 760), 675×320, z 69000. Their entries also appear in `render_layers` for flat compositors. Draw each just once.
- Pass all 12 rectangles from `xmas.tree.obstacles` to the guest routes. Use the tree foot (12.8, 6.52), look mark (12.75, 4.6), Santa mark (12.75, 8.4) and all three gift marks from the manifest. Apply the cat and janny moves and their routes. Drop the gnome at (12.2, 6.1) and the bench seat at (11.9, 6.66). Move the hangout from (11, 5.35) to (10.25, 5.65). Approach the claw via `claw.way_in_uv`, (11.68, 7.3) and (11.68, 8.52).
- The page draws all gifts, including two under the tree at load, Santa's additions, marquee text and falling snow. Read the four winter mist maps from the pack root for snow lighting and surface masking. Thawing boot prints remain available. The weather, shelter and vehicle switches follow the presence of their manifest keys.
- Use `items.cap_santa`, `cap_santa_usher`, `janny_hat`, `cocoa`, `gift` and `gift_floor` with their registered anchors. The janny hat registers at (72, 24) in the penguin's 144×128 image. The menu keys are `soda`, `soda-alternate`, `nachos` and `nachos-alternate`. The bridge replacements use the existing item manifest shape.
- Draw the blank marquee body and its depth slices using `out10xm/marquee.json`. Its existing letterboard quads locate page text. Add the canopy and ground chase sheets at their listed depths. The 48-sample light cycle repeats three times in the six-second, 24 fps background video. Foreground sheet grids, durations and clock offsets are specified per entry. The independent lamps and claw controls share the existing page wiring.
- `tv_yule` is a row-major 8×6 PNG sheet with 48 frames at 24 fps. Each cell is 32×24 at 1× (`tv_yule.png`) or 64×48 at 2× (`tv_yule@2x.png`). Use the four full-precision stage points in `tv_yule.screen_quad`, ordered top left, top right, bottom right, bottom left. They round to (1010.88, 551.32), (1040.88, 566.32), (1040.88, 592.78), (1010.88, 577.78). Select `floor(masterElapsedSeconds * 24) % 48`. The sheet contains the rectified screen, including the moving fire.


## Production and verification, 6 Dec 2026

[Assembled 1280x720 still](xmas/final26/lobby-final.png) and [full-resolution fallback](out10x/full@2x.png). The still uses phase zero of the shipped 4K VP9, the registered depth stack, idle poster bulbs, default menus, Dear Leader, tree and festoon. Against the native reference plus the two independent layers, the stream still has a mean absolute RGB difference of 0.462/255. The 99th-percentile channel difference is 2/255. I checked the still at stream size.

| Pack | Files verified, including checksum inventory | 1x/2x PNG pairs |
|---|---:|---:|
| [out10x](out10x/manifest.json) | 1,540 | 766 |
| [out10xm](out10xm/marquee.json) | 202 | 99 |
| [out10xl](out10xl/leader.json) | 6 | 1 |
| [out10xitems](out10xitems/manifest.json) | 64 | 30 |

The four installed directories passed a second full SHA-256 read-back, 1,812 files in all. Each pack contains a copy list and a validation report. The copy lists compare against the original packs' verified inventories. [Hashes of all four checksum inventories](xmas/final26/pack-hashes.json).

- The return contains 201 signed native files from one A40 allocation. The 3840x2160 camera rendered 48 distinct phases, an independent repeat of phase zero and an emission-off exposure. The temporal minimum plus the unsigned difference reconstructs every uncompressed camera phase exactly. The emission-off comparison changed 294,182 pixels by more than four codes.
- Both returned VP9 streams decoded to 144 frames at 24 fps. Each has 48 distinct phases and three matching cycles in the 480x270 per-frame read-back. The native endpoint has RMS 0.08281/255 and a largest channel difference of 3/255. All 48 rectified TV cells are distinct and their largest endpoint difference is 2/255. The largest fraction of the full native frame changing by over 51 codes in one step was 0.0506%. The same TV test peaked at 2.08% of its small screen. [Native checks](xmas/final26/motion.json) and [decoded video, sheet and still checks](xmas/final26/playback.json).
- All eight doors have six distinct native poses in a 16-cell, 18 fps open-hold-close sheet with transparent endpoints. Both WC indicators, all 13 paired street alternates and both states of each holiday menu passed. The door-open bus and taxi variants also omit roof rain. The four regenerated mist-map pairs match their cloud sources byte for byte. [Switched-state checks](xmas/final26/state-verification.json).
- Native first-hit depth, straight-alpha foregrounds and a second capture through the glass and canopy preserve walker ordering as those surfaces fade. The four separately switched marquee circuits supply the ground spill. The original additive TV and jukebox controls remain in out10tps. The revised main and marquee manifests have 153 moving sheet entries and 230 one-cell entries between them. The 2x RGBA cell areas total about 531 MiB before browser-specific caching. Claude owns the page wiring and on-stream performance check.
- The first depth pass stopped on a unary shader operation. It resumed on the same pod, alongside the ongoing light workers. All returned files were independently signed on the pod and checked on receipt. The four packs and editable artwork are local to the experimental worktree.

The A40 allocation lasted 2.5765 hours at $0.59/hour for the GPU. The settled final charge including storage was $1.53. Total makeover spend was $2.41 of $8 and the balance was $7.33. RunPod confirmed zero pods, zero network volumes and $0/hour. Removing the temporary native frame cache left 14.9 GiB free on C:. Codex weekly usage was 87%. [Completion receipt](xmas/final26/completion.json).

STATUS: DONE-PACKS
