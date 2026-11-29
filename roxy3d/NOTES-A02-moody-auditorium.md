# Moody auditorium, draft 01

28 Nov 2026 (Astra). House lights up. The comparison reads left to right as the current auditorium (draft 14), the ImageGen study and the first Moody Blender render. Open `roxy3d/aud-moody/compare01.jpg` in the live art checkout. The full panels, including the entrance corridor at the left edge, fit inside the sheet. The independent visual review is Claude's next step.

## References and concept

- Started with the owner's wording, “moody look for the auditorium.” The exact-phrase image search returned many fashion portraits. The cinema and fixture references below guided the design. [Google Images query](https://www.google.com/search?tbm=isch&q=moody+look+for+the+auditorium)
- The screening-room photos show red upholstery broken up by small warm pools. I used that separation on the existing seats. [Soho House, Electric Cinemas](https://api.production.sohohousedigital.com/sitecore/-/media/pdfs/private-hire-2024/soho-house-uk-private-events-web.pdf)
- The Art Deco auditorium informed the rhythm of isolated vertical lights on the side wall. In this room the existing pleated acoustic surface catches the grazing light. [G F Holding, Muswell Hill](https://gfholding.co.uk/projects/everyman-3/)
- The contemporary AMC advertisement was the period reference for the prominence of the wide screen and the tiered seating. The photographs used for this study do not establish a measured half-house dimmer setting. [AMC Megaplex Experience, 1 Oct 1998](https://archive.cantonpl.org/observer/1998/10_Oct%201998/10-01-1998.pdf)
- Concealed seat-mounted lights and illuminated stair noses informed the low amber markers. The geometry available here for a seat lamp is the aisle-facing metal end cap. [Tivoli Usher Seat](https://tivolilighting.com/tivoli-product/usher-seat/) · [Tivoli SoftStep II](https://tivolilighting.com/wp-content/uploads/Tivoli_Assets/Product_SpecSheet_Files/2926-SoftStep%20II_Titanium_02-18-2026.pdf)
- Local references were the old and Moody lobby base plates, Briefs 104c/104d and NOTES-104 stages 2–3. I used the Moody lobby's localized pools and low walkway fill. The auditorium uses old rose and garnet, with petrol teal confined to the stage and entrance.

ImageGen edited the lit `qa11/cinema_draft_14.png` from the fixed camera. The single selected result is `aud-moody/concept01.png`. Prompt used verbatim:

> Relight the supplied 1920x1080 isometric Blender still as a design study for the house-lights-UP preshow in this late-1990s cinema. Same 16:9 frame right to the edges, exact fixed orthographic cutaway, black surrounds, same room, all 135 seats in these exact rows, same stair aisles, railings, floor, wall heights, all four existing tall side-wall sconces, signs, screen corners, accessibility markings and open entrance corridor at left. Change lighting and surface color only. The visual theme is oxblood velvet and old rose against ribbed ink-blue acoustic walls. Give the four visible Art Deco sconces luminous pale apricot cores and shaped warm rose-gold washes down the ribs, darker spaces between. Velvet seats deep garnet with soft red rim highlights and visible seat contours throughout the rows; charcoal plum carpet just light enough to read the walkway. Thin warm amber nosings and small shielded row-end markers on both aisles. Trace the front stage edge in restrained petrol teal, a low grazing cove at the base, not an outline around the screen. Subtle red and green EXIT spill; cool petrol corridor with three softly warm-lit poster frames. Keep the screen blank, perfectly flat neutral gray, same position and dimensions, no projection beam or graphic. Keep outside background dark unchanged. No extra architecture, people, lamps, ceiling, fog, typography or decoration. Render like the supplied detailed pre-rendered game art.

## Editable scene

The input is `qa11/corridor/corridor_draft.blend`, the approved lit draft-13 hall with Brief 88's corridor built into it and subsequently used in Brief 90. The builder restores the full-room beauty layer and the opaque world before applying the materials and lights. All geometry comes from that scene. The source and saved scene have identical camera transforms, projection settings and geometry signatures for 3,033 mesh, curve and text objects, including evaluated vertices, topology, transforms and camera visibility. Layout 14 has 135 seats. The GLORP image is packed.

The following colors are Blender scene-linear RGB. Wattages are Blender light powers.

| Area | Lighting and materials |
|---|---|
| Sconce wall | Four existing point lights at 34 W and four downward pleat washes at 48 W, rose (1, .29, .145). The four existing cores use apricot emission (1, .51, .25) at 3.8. The ribbed wall keeps its existing texture. |
| Seats | Three garnet dyes (.25, .013, .029), (.22, .012, .026) and (.31, .026, .041) preserve the woven variation and bump. The row-linked rear fills use 82% of original power in (1, .64, .66). The preshow pools use 76% in (1, .53, .40). The velvet edge bounce is 76 W. |
| Floor | Plum carpet dye (.036, .018, .029). The broad carpet and fascia fill is 1,009.8 W in (.90, .54, .57). A low bounce term (.88, .70, .82) at .012 on the carpet and .006 on the seats preserves dark detail. The same .012 term carries through the runner. |
| Aisles | Emissive existing stair nosings in amber (1, .38, .085) at 1.2. Twenty-five aisle-facing end caps on raised rows use the same color at 2.0 with .65 W of local spill each. |
| Stage | A 32 mm teal insert in the existing carpet-top material, with five 4 W cove washes (.025, .61, .50). The existing curtain folds take a garnet dye and two 24 W warm red grazers. The screen's matte shader remains active for bounce. Camera rays see neutral .063 stock. |
| EXIT and corridor | Red EXIT spill 2.6 W and green 1.3 W. Three 7 W warm picture lights graze the existing poster frames. Existing corridor sconces use 9 W each with opal emission 1.5. The 132 W corridor bounce and 100 W lower-wall fill use cool green-blue to separate the entrance from the hall. |

## Measurements

Rec. 709 luma in display bytes (0–255). A camera ray on a nine-pixel grid identifies the visible surface. Both images use the same pixel positions. Values include edges and shadows. The 10th percentile describes the dark end of each distribution without treating a single shadow pixel as a whole walking surface.

| Visible surface | Samples | Draft 14 dark tenth / median | Moody minimum / dark tenth / median |
|---|---:|---:|---:|
| Front, cross aisle and tier carpet | 2,080 | 11.6 / 21.5 | 7.0 / 18.5 / 23.7 |
| Stair carpet and upper landings | 232 | 21.6 / 31.0 | 13.8 / 24.5 / 33.7 |
| Visible seats and upholstery | 1,325 | 24.7 / 41.4 | 4.1 / 20.8 / 30.5 |
| Corridor floor and runner | 370 | 3.9 / 10.7 | 17.4 / 22.1 / 31.3 |

The design target was 20–22 in the darker places people occupy. The hall carpet's dark tenth is 1.5 below 20. The seat dark tenth reaches 20.8, and shadows on every surface include pixels below 20. This still checks background contrast only. Walker readability with real chat remains for a page integration.

Across 90,318 pixels in the central 95% of the projected screen quad by width and height, all three channels stayed in the 58–60 range. The draft uses 1920×1080 native Cycles OptiX on the local RTX 3050, adaptive 64–384 samples, threshold .007, seed 341997, AgX Medium High Contrast and OptiX denoising. One render took 27.40 seconds. Draft 13's production set used a 4K master. The first draft requested here is a single 1080p beauty. The OptiX disk cache reported a write warning during rendering. The still saved successfully.

## Page integration and review

For a future complete Moody set, use its baked nosings, row-end lamps, stage cove and two EXIT halos in both states and suppress the Moody room's `.alamp.nose`, `.alamp.dot`, `.alamp.cove` and `.alamp.halo` layers (currently grouped under `aisle`). The live film, slides, film-dependent light spill, projector beam and chatter lighting continue to come from the page. A modeled projection port would require new geometry and is deferred.

Visible differences from the concept include a thinner, sharper teal cove, smaller pools at the aisle-end caps and brighter pools at the curtain bases. The corridor poster lights reach the artwork. The Blender sconce washes are concentrated closer to the lamps. Claude can give the concept and still to the independent reviewer for the next pass.

## Files

- Live art checkout, `roxy3d/aud-moody/` — `cinema_moody_draft01.png`, `concept01.png`, `compare01.jpg` (3466×780, 399,651 bytes) and `roxy_cinema_moody01.blend`.
- Branch `art/moody-auditorium` — `roxy3d/build_cinema_moody01.py`, this note and the dated entry in `roxy3d/PROGRESS.md`.
- Local evidence — `roxy3d/qa-night/moody-aud-28nov/` in the live checkout. See `render01.log`, `verify01.log`, `sample-points.json` and `luma01.json`.

## Draft 02

28 Nov 2026 (Astra). Took all six points from Opus's independent review and Claude's seat-back adjustment. The labeled sheet is `aud-moody/compare02.jpg`. Panel 3 is the revised house-lights-up render. The carpet now has a median of 19.8, down from 23.7 in draft 01 and below the current auditorium's 21.5. The brightest tenth starts at 33.5, up from 29.1 in draft 01 as the stage and aisle pools separate from the darker floor.

| Review point | Change in the saved scene | Check in the delivered still |
|---|---|---|
| 1. Oxblood lower wall and fire door | Gave the side wainscot, right flank and fire-door leaf separate finishes. Lit the stepped top bead. Limited the wall finish by position to keep the top cut edge dark. | At (520,416), the panel went from RGB 26/7/6 to **43/5/10**. The concept reads 41/3/10 there. At (819,340) the door reads **61/0/10**, and the right panel at (1600,684) reads **30/1/5**. |
| 2. Carpet and fascia fill | Reduced the broad fill 45%, from 1,010 to 555 W, the overhead seating pools 25%, and the hall carpet's low bounce from .012 to .010. The corridor keeps its own settings. | Carpet median is within the requested 18–24 band. The darkest tenth reads 14.0. All sampled walkable points are above zero. |
| 3. Aisle lights | Limited tread emission to the last third of each insert and reduced its strength from 1.2 to .36. Each of the 25 aisle-facing seat ends has a small amber lens on its existing arm, a brighter hinge cap and a 3.8 W local pool. | The full-width scratches have given way to short tread marks. Individual lamps are visible beside both stair runs. The far-side dots look smaller from this camera. |
| 4. Stage cove | Removed the bright insert. Five 24 W rectangular lights wash the apron, step face and adjacent carpet. The receiver list excludes the screen. | At (1280,548), RGB went from 23/14/14 to **9/51/44**, against 3/58/51 in the concept. The cove has a soft floor edge. |
| 5. Curtains | Halved the base lights to 12 W, widened their sources and limited them to the curtains. A 5.7 m, 15 W vertical area light grazes each drop, revealing the folds along their height. | The middle of the left curtain reads **48/2/6** against 49/0/9 in the concept. Its upper sample reads 37/1/3 and remains darker than the concept's 49/0/8. The speaker bases have lost their bright orange pools. |
| 6. Sconces and upper walls | Four 69 W downward washes and four 32 W upper washes reach the ribbed wall in amber. A low blue bounce brings out the ribs between lamps, with a separate 15 W reflection on the right acoustic panel. | At (463,322), below the second sconce, the wall went from 20/12/18 to **155/109/95**. The cone is broader and less bright than the concept at that point. The upper cut-edge sample remains black. |
| 7. Seat backs | Deepened the garnet dye and lowered the upholstery bounce from .006 to .0046. | Median seat luma fell from 30.5 to **24.2**. Red, orange and skin-tone emote separation is still a real-chat page check. |

Surface samples use the same nine-pixel grid, geometry labels and Rec. 709 display-byte luma as draft 01. RGB spot checks above use the median of a 7×7 patch about the stated stage pixel.

| Surface | Samples | Draft 01 dark tenth / median | Draft 02 minimum / dark tenth / median |
|---|---:|---:|---:|
| Front, cross aisle and tier carpet | 2,080 | 18.5 / 23.7 | 3.9 / 14.0 / 19.8 |
| Stair carpet and upper landings | 232 | 24.5 / 33.7 | 11.3 / 20.9 / 29.1 |
| Seats and upholstery | 1,325 | 20.8 / 30.5 | 1.7 / 15.9 / 24.2 |
| Corridor floor and runner | 370 | 22.1 / 31.3 | 17.4 / 22.1 / 31.3 |

Reopened both scenes and compared the fixed camera, all 3,033 evaluated geometry objects, the ten corridor/poster and EXIT lights, and the render settings. All matched. The screen interior measures 58–60 in each channel over the same 90,318 pixels, with at most one display byte between channels per pixel. The four draft-01 deliverables match their recorded SHA-256 hashes.

The first local pass exposed excessive curtain brightness and red along the upper cut edge. The corrected draft replaced that pass. The delivered 1920×1080 still took 27.12 seconds on the local RTX 3050, with the same OptiX, adaptive sampling and AgX settings as draft 01. The OptiX disk-cache warning recurred. The render saved, decoded and passed the geometry and screen checks. Claude can now send panels 2 and 3 for the next independent visual review.

The live art checkout holds `aud-moody/cinema_moody_draft02.png`, `aud-moody/roxy_cinema_moody02.blend` and `aud-moody/compare02.jpg` (3466×780, 396,250 bytes). The local art branch holds `roxy3d/build_cinema_moody02.py`. Evidence in `qa-night/moody-aud-28nov/` includes `luma02.json`, `verify02-final.log` and `render02-final.log`.

## Concept 03

29 Nov 2026 (Astra). The owner asked to see the auditorium with the house lights down and the visible fixtures carrying the room. ImageGen edited the full draft 02 still from the fixed camera. Four magenta sconce pools pick out the acoustic ribs. Cyan falls from the stage cove onto the front floor and appears in three pools along the entrance corridor. Amber lamps mark the two stair aisles. Between the pools the carpet falls nearly to black. Narrow highlights on the seat tops describe the rows. The blank gray screen retains its dark masking.

### References

- Started with the owner's wording on Google Images, then looked at installations and operating cues. At the Mathäser Dolby Cinema in Munich, lighting designer Anne Batisweiler describes the dimmed upward component of the stair light as the auditorium's only room light during the feature. The installation photograph shows how little light a tread needs to describe its edge. This informed the short amber pools beside each aisle. [Kinoplanung Batisweiler, Mathäser Dolby Cinema](https://kinoplanung.de/licht-fuer-ganz-grosses-kino/)
- A theater manager's account of Auditorium 4 describes wall sconces, screen spill, rear aisle lights and step-edge lamps that stay on as the house lights drop through trailer and feature cues. A witness describes breaks between the lit portions of the steps. This informed the dark intervals along the stair runs and the limited reach of the screen spill. [Auditorium 4 testimony in Dresdner v. Cablevision](https://law.justia.com/cases/new-york/other-courts/2015/2015-ny-slip-op-31730-u.html)
- The lighting designer's photographs of Mathäser Cinema 6 show colored architectural lighting against dark seating. The designer describes separate scenes for entrance, ads and trailers. I used the contrast between the colored surfaces and the dark seating. The magenta and cyan themselves come from the project's Moody lobby, `out10t/base.png`. [mbeam, Mathäser Cinema 6](https://mbeam.de/portfolio/immersive-cinema-light/?lang=en)

### ImageGen prompt

> Edit the supplied auditorium still in place. This is a lighting study for the same exact late-1990s isometric cinema a moment later, with the house lights down before the feature. Output one wide 1920x1080 16:9 image. Lock the orthographic camera, image borders and framing; the corridor is cut off exactly at the LEFT edge, the room apex is near the TOP at x=.46, and the closest plinth corner nearly touches the BOTTOM at x=.52. Preserve every row and individual seat silhouette, all 135 seat locations, both stair aisles, railings, front accessible row and its blue placards, all four long wall lamps, both EXIT signs, door leaves, speakers, curtains, posters, the precise screen shape, exterior surround and architecture. The film screen remains a clean, muted, flat neutral-gray quadrilateral in the same four corners. Keep all architecture and surfaces in registration. Only change where light lands.
>
> The owner's direction: the lamps are the ONLY light; the auditorium between their little pools is barely visible. Achieve a striking dark adaptation and strong localized falloff, in the magenta / cyan palette of the Moody lobby. Four existing wall sconces on the left acoustic ribs cast short, distinct berry-magenta fans, brightest next to each fixture; the dark gaps swallow the texture. Cyan lives at the front in a soft shallow cove on the stage lip (no neon outline), and on the corridor floor in isolated pools under existing fixtures and poster lights. Two small red and green EXIT sign halos. Low-mounted amber pinpoints at existing row ends and tiny tread markers throw individually readable short pools on the steps; black intervals between marks. Local cyan/neutral bounce from the screen reaches the closest seats only. Black-cherry velvet catches fine, irregular rims from these visible sources on curved tops of the nearer seats; enough residual bounce that all the banks are legible as seats at phone size. Tiny local highlights showing the two stair routes also at phone size. Suppress the flat red room wash: substantial near-black fabric and carpet between the lit pools, dark upper walls, curtains mostly silhouetted. Deep ink, pale pink lamp cores, saturated magenta near each core, small teal/cyan highlights. Like a real cinema at trailers with only shielded step lights, sconces, exit signs and a dim screen; no overhead, unmotivated rim lights, ambient fill, uniform purple gradient, smooth wall-wide wash, new lights, people, text overlays, atmospheric fog, lasers, starfield, decorations, crop or zoom. Crisp, quiet and dark. Same detailed pre-rendered visual style, the input picture with the lighting changed.

### Owner review

The selected image was generated at 1672×941 and resized as a whole frame to 1920×1080 for `aud-moody/cinema_moody_concept03.png`. The wall apex, screen, seat banks, stair aisles and left corridor visually align in the comparison. Exact per-seat registration and emote readability have not been tested in the page.

At the draft 02 sample positions, median display luma fell from 19.8 to 6.7 on the carpet, from 24.2 to 5.7 on the upholstery, and from 29.1 to 21.2 on the stair surfaces (0–255). These are samples of an ImageGen painting at matching coordinates. The darker center seats are easiest to distinguish by their top edges.

The three-panel sheet `aud-moody/compare-concept03.jpg` shows today's draft 14, Blender draft 02 and ImageGen concept 03 from left to right. Its 3466×810 JPEG is 390,197 bytes. The owner's choice on the concept is the next decision.

## Draft 03

29 Nov 2026 (Astra). Built the owner's approved concept 03 as a lights-down twin of Blender draft 02. The comparison sheet `aud-moody/compare03.jpg` shows today's draft 14, the approved concept and the Blender result. The editable scene is `aud-moody/roxy_cinema_moody03.blend`. The full-size still is `aud-moody/cinema_moody_draft03.png`.

The builder opens the saved draft 02 scene. It switches off the seating, floor, passage, curtain and corridor fills. The world contributes zero illumination to surfaces. Four existing wall sconces throw magenta up and down the acoustic ribs and graze the seat tops across the hall. The 25 amber aisle-end lamps each throw a short pool onto the adjacent tread. The red and green EXIT lights remain local. Five cyan cove lights wash the stage edge, and three poster lights pick out separate pools on the corridor runner. Finite area lights at the screen and its cross-aisle reflection supply the cool highlights on the front seats and accessibility plaques. The camera-facing film-screen shader is identical in both scenes.

Checked the saved scenes side by side. All 3,033 evaluated geometry objects matched, including transforms, vertices, topology, face material assignments and camera visibility. The camera, projection, exposure and render settings also matched. The same 89 materials and shader links are present. Thirteen materials differ only in emission strength, principally to remove the lights-up glow from carpet, seats and wall finishes. The draft 02 scene and still also matched their SHA-256 values from the start of the job.

| Surface | Draft 02 lights-up | Approved concept 03 | Draft 03 lights-down |
|---|---:|---:|---:|
| Hall carpet | 19.8 | 6.7 | 5.1 |
| Seat upholstery | 24.2 | 5.7 | 4.9 |
| Stairs and upper landings | 29.1 | 21.2 | 23.0 |
| Corridor floor and runner | 31.3 | 20.9 | 21.0 |

Values are median display luma on the same 0–255 scale and sample coordinates as draft 02. The seat tops and both aisle routes read at reduced size. The center upholstery is a little darker than the concept, and the stage cove is more continuous. Over 90,318 screen-interior pixels, the two Blender renders both measured 58–60 gray. Of those pixels, 89,371 matched exactly and the greatest channel difference was one display byte. The geometry check supports a future lights-up/lights-down pair. A page fade with real chat is still unverified.

The final 1920×1080 still took **36.07 s** on the local RTX 3050 with Cycles OptiX, adaptive 64–384 samples at .007, seed 341997, OptiX denoising and AgX Medium High Contrast. The comparison JPEG is 3466×810 and 368,126 bytes. The builder is `roxy3d/build_cinema_moody03.py`. The live checkout's `roxy3d/qa-night/moody-aud-28nov/` contains `render03-delivered.log`, `verify03-delivered.log` and `luma03.json`. The OptiX disk-cache warning recurred and the final render saved successfully.

## Polish 04

29 Nov 2026 (Astra). Open `aud-moody/roxy_cinema_moody04.blend` and select frame 1 for **House lights UP** or frame 2 for **House lights DOWN**. Both timeline markers select the same room and camera. Constant keyframes switch the practical lights, house emission and world lighting. The file opens on frame 1. Rebuild it with `roxy3d/build_cinema_moody04.py` in background Blender. Pass `-- --render up` or `-- --render down` to render a state from the saved scene.

The seven review points are below. RGB values are 9×9 medians in the 1920×1080 stills, except for the narrow bead, which uses the pixel on its crest.

| State and surface | Change | Previous → polish, RGB |
|---|---|---|
| Up · right acoustic panel | Reduced and warmed the blue reflection on the wall beyond the right curtain. | At (1600,540), 4/20/48 → 11/12/25. Target 11/12/21. |
| Up · wainscot bead | Lowered its emission and shifted it toward warm red. | At (520,409), 161/67/40 → 141/43/41. The more directly lit crest at (700,370) went from 175/88/63 to 162/71/62. |
| Up · entrance landing | Reduced the two approach lights and cooled the spill on the carpet. | At (610,524), 93/59/50 → 66/61/65, compared with draft 14 at 72/59/56. At (630,500) the new 52/44/47 is close to draft 14 at 50/42/42. |
| Down · right curtain and speaker | A low red light grazes the right pleats and grille. Only those meshes receive the direct light. | Curtain at (1535,515), 1/0/0 → 21/0/0 against the approximate 14/0/1 target. Speaker at (1521,638), 1/0/0 → 7/1/0. |
| Down · left sconces | Reduced the blue in the four wall washes and their reflections. | At (463,330), 120/16/66 → 119/5/42. |
| Down · EXIT approach | Three existing tread markers cast amber pools. A little reflected light now reaches the walking surface between them. | At (610,524), 19/0/2 → 29/9/3. At (630,500), 16/0/2 → 24/5/2. |
| Down · corridor | Broadened and softened the three poster-light pools, reduced their power, and added a red reflection at the door. | Floor at (90,832), 3/60/60 → 9/42/39. Door at (310,658), 1/0/0 → 11/0/0. |

Reopened the final scene and switched 1 → 2 → 1. All 3,033 evaluated geometry objects matched both source files in transforms, mesh positions, topology and face material assignments. Camera projection, exposure and render settings matched as well. All lights added for the down state read zero power on frame 1. Across 90,318 screen-interior pixels, both stills measured 58–60 gray. The largest channel difference from each previous state was one display value.

The final stills are `aud-moody/cinema_moody_up04.png` (39.92 s) and `aud-moody/cinema_moody_down04.png` (42.70 s), rendered at 1920×1080 on the RTX 3050 with Cycles OptiX and adaptive 64–384 samples. One additional down render was needed after the first curtain graze measured 5/0/0. The single up render supplies the upper-right panel. The 2312×1476 comparison `aud-moody/compare04.jpg` is 385,918 bytes and its four labels read at 500 px wide. Claude's independent visual review is next.

## Production 15

29 Nov 2026 (Astra). Claude's independent review passed polish 04. Draft 15 promotes frame 1 of `aud-moody/roxy_cinema_moody04.blend` to the normal plate and frame 2 to the dim plate. The two lights on the lights-up entrance landing received the optional warmer tint. At (610,524), the 9 by 9 median went from 66/61/65 in up04 to 71/59/57, against a target of 70/58/54.

The renderer `roxy3d/build_cinema_draft15.py` opens the approved scene in memory for each exposure. For each state it renders one opaque 3840 by 2160 plate and five cropped hinge positions on the same pixel grid. The packer `roxy3d/tools/package-cinema15.py` area-averages 2 by 2 source pixels for the 1920 by 1080 plates. The closed frame of each door comes from its room plate. Five opening poses, a held open pose and their reverse fill the original 4 by 4 sheet at 18 fps.

| Draft 14 runtime role | Draft 15 files under `roxy3d/qa11/` |
|---|---|
| Camera, 135 seats, route, screen corners, layer rectangles and z order | `cinema_layout_15.json` |
| Full auditorium including the corridor, up and down, 1x and 2x | `cinema_draft_15.png`, `cinema_draft_15@2x.png`, `cinema_draft_15_dim.png`, `cinema_draft_15_dim@2x.png` |
| 159 whole depth slices per state and scale, fallback for unbanded layouts | `draft15/slices/` and `draft15_dim/slices/` |
| 2,332 trimmed bands per state and scale, drawn in front of walkers | `draft15_bands/` and `draft15_dim_bands/` |
| Moving door and cutout for the fixed door pixels, both scales | `door_entrance.png`, `door_entrance@2x.png`, `door_static_cutout.png`, `door_static_cutout@2x.png` in both `draft15/` and `draft15_dim/` |

The earlier layout mixes draft 13 and 14 filenames. Each production slice and band uses the alpha of the exact file referenced by layout 14 at that scale, including the opaque overlap rows generated by `band-slices.mjs`. Its RGB comes from the new state's plate at the registered coordinates. Seats, rails, steps and doorway edges therefore retain their depth ordering. The corridor is part of each plate. Draft 14's separate corridor preview is outside the page's asset list. Aisle dots, stage cove and EXIT halos in draft 15 are part of the Blender art.

The exact promotion list is the 9,977 path keys in `roxy3d/qa11/draft15-checksums.json`, relative to `roxy3d/qa11/`. It covers one layout, four full plates, 636 full slices, 9,328 bands, four door sheets and four door cutouts. The JSON is the audit manifest and sits beside the runtime files. For the README pathspec recipe, the following prints every draft-15 path with its repository prefix:

```sh
node -e "for (const f of Object.keys(require('./roxy3d/qa11/draft15-checksums.json'))) console.log('roxy3d/qa11/'+f)"
```

Before the owner stopped page QA, the packer re-read the files and verified all 9,977 SHA-256 values. All 9,972 images with occlusion masks matched the draft-14 alpha byte for byte. The camera, 135 seat locations, screen corners, rails, stairs, aisles and walking route matched layout 14. In both delivered plates the 90,318 sampled screen-interior pixels measured 58-60 gray. The surround measured 12/14/17 with lights up and 2/2/3 with lights down. The production measurements are in the art checkout's `roxy3d/qa-night/moody-aud-28nov/production15-verified.json`. The numbered art and its checksum manifest are local for Claude's promotion step.

## Wiring 15

29 Nov 2026 (Astra). Both `auditorium.html` and `auditorium-qa.html` default to 15. Their existing two-digit `?draft=14` override selects the previous layout and plates wherever those assets are installed. For 15, the `baked_house_lights` flag makes the document and stage backgrounds transparent. The existing six-second crossfade blends the opaque full-room plates and their depth and door twins. At its down endpoint the dim plate reaches opacity 1. The existing `has-dim-art` logic excludes the legacy 45% brightness filter. The flag also suppresses the old CSS tread strips, dots, stage cove and EXIT halos already painted in the new plates. Chatters and their carried items still use their existing row lighting. Both pages declare an empty favicon for these OBS sources.

### Files outside the main page

- `auditorium-qa.html` carries the same default and lighting behavior for the QA room.
- `standby-server.js` and `web/server.js` resolve the seat layout for the local/packaged room and each hosted room, respectively. The page's `DRAFT` setting only selects browser art. Each server had an independent search list of 14 and 13. Both now prefer 15, then fall back to 14 and 13 for older installations. Otherwise the full checkout would seat by 14 and a draft-15 package could silently seat by the fly-through's historical layout 13. The coordinates agree today, but the active layout is the authority for room seat IDs and capacity.
- `package/art.js` keeps its default-draft discovery and now explicitly includes `roxy3d/qa11/cinema_layout_13.json` for the old fly-through. The flight player fetches that exact file to project seated chatters and the screen. The slim draft-15 layout lists only its own runtime images. Production and packaging scripts are listed under Production 15.
- The film pin reads the screen corners from the selected room layout. The T1/T2/T3 player reads its existing shot camera and corner tables. The carried-item sprites still come from `roxy3d/out10/`, and auditorium events use the existing room and walker interfaces. These paths required no edits to shared scripts or the OBS bridge.

### Handover at the existing video cuts

Decoded boundary frames from the existing flight and T1/T2/T3 files. The flight ends on the same wide room geometry, with the older purple seats and cooler lighting. The change to crimson seats and the new corridor lighting is visible at the cut to 15. T1 starts close to the screen with some old-room seats and wall visible, then goes to full keyed film. T2 starts on full keyed film and reveals the older room as it pulls back. T2's hold and T3's start match one another. T3 ends wide on the older dim palette, so its return to the crimson sconces and cyan floor pools in 15 is the clearest lighting change. These observations come from decoded frames and layout coordinates. A live OBS cut was outside this pass.

### Verification boundary

Completed the production-file and geometry checks above. `node --check` passed on `standby-server.js`, `web/server.js`, `package/art.js`, and all three inline script blocks in each auditorium page. The isolated room received real Destiny.gg chat via a temporary read-only connection on 18788 while the owner's usual relay on 18765 was offline. The test room reported 135 seats. The package-list command reached the legacy fly-through dependency and stopped because its ignored `transition.webm` was missing in this worktree. End-to-end package inventory and zip execution remain unverified.

The owner stopped browser acceptance and requested an immediate wrap-up. The page console, live sitter occlusion, stair/aisle/corridor walking, moving door, both complete fades, the down endpoint on screen, and the browser's `?draft=14` comparison remain unverified. No review screenshots or recording were delivered. The orchestrator stopped the isolated relay and server. At handoff their ports and the assigned Edge port were idle.
