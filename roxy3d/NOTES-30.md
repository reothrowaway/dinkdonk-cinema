# Job 30 · Christmas screen doors

13 Dec 2026 · Astra · `experimental/xmas-doors` · draft 01 only

[Screen 1 closed and open](xmasdoors30/doors-compare01.jpg) · [Snow frame](xmasdoors30/xmasdoors-draft01.png) · [Editable scene](xmasdoors30/xmas_doors30.blend) · [Builder](build_xmas_doors30.py)

The images, scene and work files are local to the job checkout. Opus review and the owner's look are pending. Nothing shipped.

## Design references

Started with Google Images for [christmas wreath on each door of double doors](https://www.google.com/search?tbm=isch&q=christmas+wreath+on+each+door+of+double+doors) and [garland swag over door frame](https://www.google.com/search?tbm=isch&q=garland+swag+over+door+frame). Google blocked the results in the research tool. I repeated both searches in the available image index, then searched for individual parts.

- [Matching wreaths on ribbon](https://www.soulandlane.com/wp-content/uploads/2022/11/Christmas-Wreaths-on-Wood-Double-Doors.jpg) and [Sheraton Grande Tokyo Bay's chapel entrance](https://prtimes.jp/main/html/rd/p/000000112.000015667.html) show the spacing on separate leaves, including a commercial setting.
- [Over-door wreath hanger](https://www.dicksmith.com.au/da/buy/sensual-sale-2pcs-adjustable-wreath-hanger-over-the-door-wreath-hook-hanger-for-christmas-wreath-decoration-8167795097732/) shows the return over the top and the bow. Here the ribbon itself folds over each door.
- [Mixed pine corners](https://shop.nationaltree.com/products/national-tree-company-mixed-pine-christmas-corner-swags-with-assorted-pinecones-set-of-two-26-in), [greenery supported above the doorway](https://shegaveitago.com/garland-hanging-curtain-rod-trick/) and [Danielle Moss's end fastenings](https://www.danielle-moss.com/how-to-hang-garland-around-your-front-door/) informed the fixed header and tied ends.
- [Pix/Capri Theatre corridor](https://rs.locationshub.com/Home/LocationDetail?rsLocationId=031-10124479), [tufted theater door panels](https://www.htmarket.com/hothprdopa.html) and [brass fingerplate](https://www.willowandstone.co.uk/products/aged-brass-fingerplate) informed the concept. The original Blender door hardware, leather and lighting are unchanged.

### ImageGen

Input [shipped views](xmasdoors30/screen1-door-closed-vs-open.jpg). Output [concept](xmasdoors30/work/concept.png). The prompt was

> Edit the attached reference of the actual miniature isometric cinema lobby. Make a clean two-up horizontal diptych with two equal portrait tiles filling the whole canvas edge to edge, matching the reference's first two photographs exactly in framing. Discard its black padding and captions. No text or border. Left tile shows the red leather double door closed. Right tile is the same door fully swung inward like the reference, with a mostly black opening, the left red leaf visible at a steep angle inside at left, right leaf out of sight. Preserve the registered elevated orthographic diagonal view, brass kick plates and push plates, oxblood button-tufted doors, red carpet, warm fixed jamb bulbs, lightbox on right, top star and dark moody magenta/cyan lobby lighting. Only change Christmas trim. Remove the entire low cross-door garland and all floating pieces. Replace the broken central wreath with TWO smaller complete spruce wreaths on the closed view, each centered at eye height on its own individual leaf, diameter about 70 percent of that leaf width, distinct open holes, slim crimson hanging ribbons, small ruby bows at top and a few tiny warm gold points. In the open view just ONE intact wreath follows the visible left leaf, foreshortened with the leaf in shadow. No greenery suspended in the black opening. Both pictures show exactly the same shallow curved evergreen swag with warm pin lights and little red tied ends fixed just ABOVE the door frame between the upper corners. Keep it high, clear of the opening. Cinematic detailed miniature 3D render.

## Model and checks

Copied the four inputs named in [the brief](ASTRA-30-xmas-doors.md) to `xmasdoors30/work/` read-only from the archive. Master SHA-256 verified before building and again afterward, `1d25fb0c7c750742530ef974a144465538fd225a90906dd01b4c4f20e8bfc385`. New scene SHA-256 `0eb8a2f971ec05b3621ddacf2d723bf809ceea55d12ca23f0faaa1380371ed4d`.

- Retired three old wreaths, their sprays and 33 mounted bulbs. Removed the doorway spans from the low wall cord, returned its ends toward the wall and removed or moved the associated whole lens islands. Left the fascia above, frame and jamb lights in place.
- Six linked, complete spruce rings with folded sprays, sockets, amber bulbs, claret bows and over-door ribbons. Each is a child of its upholstered slab, centered on its own 0.451-unit leaf at Z 1.016. Three fixed swags curve below the LED fields, with lamp strings and red bows at the ends. Their 0.083-unit dip keeps the center clear of the opening.
- The first open crop exposed bulbs on the far edge. Flattening the back, bringing the ring closer to the leather, recessing the lamps and toning down the ribbon reduced that edge. A thin green sliver of the far wreath can still be seen alongside the right jamb. It follows its leaf. The real left wreath rises in projection as the door swings inward. Compared with ImageGen the swags are shallower to clear the live title boards, the bows brighter and the original wall greenery still visible beside the openings. The concept stylizes the brass and padding.
- Reopened the saved file. All six rings fit within the leaf widths. Six distinct parent transforms remained constant relative to the leaves and all three swags stayed fixed through all 16 slots (matrix tolerance 0.0001). No unpacked external image paths. Only the requested views were rendered for the deliverables. No runtime page, walker or independent visual review in this pass.
- Panel 1 uses the actual 2× base plus shipped Screen 1 cells 0 and 10. Panel 3 uses the same native crop (2246,652 to 2522,1066) from the phase-zero Blender exposures. Panel 2 splits the ImageGen diptych. For the wide still the original 09c actor visibility is restored in memory, including the four-car train, soldiers, fir and festoon. Screens 1 and 3 hold at 79°. Screen 2 is exactly 39.5° for the still, between playback poses 2 and 3. The snow exposure uses the original `winter09_finish.flakes` at 1.625 s with the pack light map blurred by 2 px, as in `winter09_prod_pack.py`.

### Local reproduction and timing

From the repository root with Blender 5.2.3 on the path, in a fresh staging copy with the four inputs above. The builder refuses to replace an existing scene.

```text
blender -b -t 6 --factory-startup --disable-autoexec roxy3d/xmasdoors30/work/production.blend --python-exit-code 1 -P roxy3d/build_xmas_doors30.py -- build
blender -b -t 6 --factory-startup --disable-autoexec roxy3d/xmasdoors30/xmas_doors30.blend --python-exit-code 1 -P roxy3d/build_xmas_doors30.py -- compare
blender -b -t 6 --factory-startup --disable-autoexec roxy3d/xmasdoors30/xmas_doors30.blend --python-exit-code 1 -P roxy3d/build_xmas_doors30.py -- room
python roxy3d/xmasdoors30/work/finish.py
```

The local finishing script needs the concept, Pillow, NumPy and `winter09_finish.py` with `winter_receiver26.py` from `experimental/christmas` at `37d0d6d2` in work/. Cycles OptiX, RTX 3050 Laptop 6 GB, seed 26, adaptive 256 samples, denoised. First fitting 54.3 + 22.7 s. Final 332×488 crop from 3840×2160 took 54.1 s closed including setup and 29.7 s open with persistent data. The 1280×720 room took 145.6 s. OptiX disk cache was unavailable in the sandbox. All captures completed on the NVIDIA device.

## Production plan after review

Work in a separate staged copy. Preserve the existing clocks, projection, resolution, sign and poster registration, page ordering and pack boundaries. The 09c assembly references are `winter09_prod_pack.py`, `winter_final_layers26.py`, `winter09_prod_assets.py`, `winter_final_render26.py` and `winter_pack26.py` at the Christmas revision above.

| Surface | Evidence and action |
|---|---|
| Closed look in `out10x9/` | I inspected all three door crops in `base`, `bg`, `lit_bg`, `lit_bg_dry`, `full` and `lights_off`. All six PNG pairs show the old single wreath and low crossing. Replace the matched wall regions at both densities including the low cord returns and shadows. Rebuild the temporal minimum for base, the shared phase-zero background for bg and both lit plates, the assembled full fallback including cutouts and the separate off exposure. Keep clean plate pixels outside the work area. |
| Ambient light and glow | Decoded both 144-frame, 24 fps WebMs. `light_loop.webm` and `light_loop_2x.webm` contain additive variation across the doors. Recompute the local residuals against the new minimum for all 48 lighting phases and test phase 48 against 0. Repeat three times for six seconds. Re-encode both if changed. The manifest has null glow and disabled static glow. There is no separate closed-door glow image. |
| Depth and occlusion | At 2× no render-layer alpha or prop-loop signal hit the inner aperture test (stage center 900+60u, horizontal offset under 30 px, projected height 2–109 px above the sloping threshold). The wall ends do overlap depth slices. Recompute first-hit IDs around the trim, clean plates and corresponding `slices/winter_trim_*.png` plus `prop_loops/winter_light_winter_trim_*.png` as indicated by coverage. In a wider 56 px half-width, 19–121 px height band, inspect 1388_2, 1463_3, 1538_3, 1613_2, 1763_3, 1838_3, 1913_3, 2063_2, 2138_3 and 2213_3. This list is overlap, not a list of mandatory replacements. Keep moving wreaths out of static foreground slices. Protect the soldier, extinguisher, poster chase and sign overlays. No separate screen-leaf occluder is required. |
| Mist and floor | `catch`, `height`, `rim` and `light` are zero across all three tested wall areas. Leave these outdoor maps alone. `light_floor` has zero alpha over the door centers. Check its threshold samples for changed interior spill, and update the gray-card map only if needed. |
| Other layer packs | `out10x9items`, `out10x9l`, `out10x9m` and `out10x9poll` carry separate props, portrait, marquee and projector/cloth. No closed door replacements there. In `out10x9ps`, TV glow misses the doors. The 2× pink and teal jukebox deltas do reach the lower Screen 3 aperture (594 and 10 nonblack pixels respectively, up to 48.25 px above threshold). Recheck the switched exposures against the new wall. Regenerate affected tube deltas if residuals show the old cord. Keep front splits and registration intact. |
| Fly-through | Decoded the local shipped `roxy3d/fly/transition-xmas/transition.webm` from the main checkout without a player. Around 32–34 s the approach clearly shows the old ring and crossing strand. Plan a separate approved update of visible frames including the reveal, with synchronized color and both packed depth halves. Preserve the 1,600-frame camera table, route and clock. Verify transitions in portable QA OBS when changed. No transition files touched. |

### Whole-frame sheets

1. Reopen the edited master with the production visibility and lights, including the original shadow casters. Use the existing pose helper, inherited transforms and original 79° pivots. For slot i use k = min(i, 15−i, 5), amount = (1−cos(πk/5))/2. Render six distinct native states per screen at 3840×2160 with bleed, including the closed reference. The other doors stay closed. Use the manifest cells (1140,344,115,181), (1341,446,120,181) and (1524,536,115,181) at 1× and double all pixel coordinates at 2×.
2. Build clean RGBA from each entire exposure with an explicit geometry matte for the opening, leaf sweep, threshold and floor spill. Fully cover the closed core, include antialiased edges and preserve occlusion by static jambs. Exclude neighboring poster and ticker surfaces, the fixed header and outside wall. Avoid both the old pixel-difference threshold and copying any old sheet pixels. Downsample cells individually in premultiplied alpha, then store straight RGBA source-over at z 900.
3. Pack `doors/screen_1`, `screen_2`, `screen_3` PNGs with their @2x partners in 4×4 row-major order at 18 fps. Transparent slots 0 and 15 expose the new closed plates. Use 1–4, hold 5–10 and reverse 11–14. Check cell symmetry, endpoint alpha, full coverage, fixed lights and edges, first-motion continuity and all lighting states. Verify the staged manifests, copy lists, validation and SHA-256 files by readback. Test real chat at wide and director zoom including people crossing, with the actual ticker and posters, before promotion.
4. Local planning estimate from the larger crop timings, allowing 23–30 s per warm crop and ~30 s setup. Eighteen states take about 7–10 minutes. A conservative three-region refresh of 49 light exposures plus off per region adds about 58–75 minutes. Allow roughly 75–110 minutes overall for the localized renders, auxiliary passes and packing. This excludes QA, a possible full lighting rebuild and the separately scoped moving camera. No paid rendering authorized.

### Other door sheets

Checked the restroom entry and stalls 1–4 at both densities for frame structure (six unique cells each, mirrored playback, transparent endpoints). Compared closed room art with 2× intermediate and hold views. No leaf decoration remains floating when any opens. The greenery along the lower edge of stall 3 and the red bow, lights and greenery in front of stall 4 belong to the snow-capped foreground wall. Leave those five pairs unchanged.
