# Christmas makeover, Job 26

5 Dec 2026 · Astra · Stage 2a · experimental/christmas

## Stage 3 - marquee and curb bank, 5 Dec 2026

The [revision 08 handoff](NOTES-A26-fixes08.md) includes the marquee beside the bus shelter and rooftop at stream size, both native exterior crops, the registered lobby still and production replay checks.

## Stage 3 · fir, marquee and street review · 5 Dec 2026

The [revision 07 handoff](NOTES-A26-fixes07.md) links the still and four native crops, the sidewalk comparison, routes, layer registration and latest RunPod figures.

## Stage 3 · larger bench-end tree · 5 Dec 2026

The [tree and page handoff](NOTES-A26-tree06.md) includes the three-panel comparison, native base and tree layer, new claw approach, per-card coverage and moves for Claude.

## Stage 3 · six review fixes · 5 Dec 2026

The [Step A handoff](NOTES-A26-fixes05.md) links the 1280×720 lobby still and four native crops, the light and holdout measurements, final manifest fields and the settled crop cost. The final launch awaits Claude's go.

## Stage 3 · full fir and replacement canary · 5 Dec 2026

The [tree review handoff](NOTES-A26-tree04.md) contains the registered lobby still, stream-size comparison, measured clearances, final page marks and replacement RunPod results. The final launch awaits Claude's go.

## Stage 3 · first production launch · 5 Dec 2026

The approved 03 designs moved into production. The [canary handoff](NOTES-A26-canary.md) records the first RunPod charge and failure, local animation and snow checks, draft 16 verification, and the proposed move for the lobby fir. Final production is held for Claude's decision.

## Revision 03 · 5 Dec 2026 · owner's 150% Christmas direction

| Fixed camera | Three-panel comparison | New ImageGen concept | Clean Blender still | Editable scene |
|---|---|---|---|---|
| Lobby | [Lobby 03](xmas/compare-lobby03.jpg) | [Snowbound cinema](xmas/concept-lobby03.png) | [1280 × 720](xmas/draft-lobby03.png) | [Lobby](xmas/styled_xmas_lobby03.blend) |
| Auditorium, house up | [Lights up 03](xmas/compare-aud-up03.jpg) | [House up](xmas/concept-up03.png) | [1920 × 1080](xmas/draft-aud-up03.png) | [Auditorium, frame 1](xmas/styled_xmas_aud03.blend) |
| Auditorium, house down | [Lights down 03](xmas/compare-aud-down03.jpg) | [House down](xmas/concept-down03.png) | [1920 × 1080](xmas/draft-aud-down03.png) | Same scene, frame 2 |

Item sheets · [Cashier](xmas/compare-item-cashier03.jpg) · [Usher](xmas/compare-item-usher03.jpg) · [Janny](xmas/compare-item-janny03.jpg) · [Cocoa](xmas/compare-item-cocoa03.jpg) · [Gift](xmas/compare-item-gift03.jpg) · [Yule log](xmas/compare-item-yule03.jpg) · [Dear Leader](xmas/compare-item-leader03.jpg) · [SODA](xmas/compare-item-soda03.jpg) · [NACHOS](xmas/compare-item-nachos03.jpg) · [Editable items](xmas/styled_xmas_items03.blend)

The built-in ImageGen tool edited the registered revision 02 lobby and house-up plates. For house down it used the new house-up installation and the registered revision 02 dark plate together. The three resulting concept files are the unretouched review targets. The plow ridges, stage flowers and hanging pine use the existing research plus photographs of Broadway after a storm, snow and icicles in Chicago, and the holiday stage at Powell Hall. [Broadway snowbanks](https://www.loc.gov/pictures/item/2016794896/) · [Roof icicles](https://texashistory.unt.edu/ark:/67531/metadc2012958/) · [Powell Hall poinsettias](https://slso.org/photos-holidays-25/)

**Lobby.** Rounded, lofted snow caps cover the roofs, HVAC, awnings, sign rails, shelter and marquee. Icicles extend beneath the exposed lips. Two rows of irregular clumps form each curb bank, breaking down to a low lip at bus boarding. The paved walking path, snowball marks and traffic tracks stay open. Four wet ruts carry the neon through broken slush. Cross-street C9 festoons, lit fascia swags, window strings, bows, ornate door surrounds, and a larger fir carry the decoration into the building. The west wreath stays on the visible pier at u=5.45. Both marquee faces use plain warm opal. The native counter stays dry. The concept shows a white cap above the back bar, which I interpreted as a decorated concession valance indoors.

The tree stands at (12.72, 6.65). Only its crown leans. The three camera-side gift marks and Santa's mark stay registered. All gifts and falling flakes belong to the page. The clean lobby still is panel 3 itself. The gift item sheet previews the two gifts placed at load. The moving cars own both lanes.

**Auditorium.** The wall garlands have two sweeping ropes per bay, three large wreaths, velvet tails and a short return around the corner. A second run hangs from the stage apron. Four potted poinsettias flank the stage and the larger star-topped tree stands at the approved stage-right mark. Both house states render from the same geometry. The needles, bows and petals use diffuse surfaces. Separate glass lenses, positioned from the reference highlights and raycast onto the boughs, carry the miniature bulbs. The screen polygon is protected after rendering.

**How the paint works.** The fixed camera supplies UV coordinates on the editable surfaces. The lobby retains native relief, glass, dimensional trimmings and reflections. Local paint supplies the intricate color patterns of snow, bulbs, storefronts and door recesses. The auditorium uses a clean fabric texture beneath the separate wall decorations. A neutral diffuse exposure in each light state measures incident illumination so the fabric color can be recovered without doubling the sconce highlights. The boughs share their daytime pigment across both states and dim under the actual lamps. The measurements below include the contribution of the projected artwork. They describe the visible match from this camera.

**Janny.** The wider ivory cuff and the 1.5× side pom are modeled in the hat mesh. The fitted sprite uses a 34-pixel-wide hat on the original 144 × 128 cpMOP frame, with its bottom brim at y=24. The other eight designs use their approved revision 02 transparent renders. The nine 03 sheets use their existing item concepts.

### Match at stream size

Both images are sampled on the complete 1920 × 1080 stage, using Lanczos scaling for the 1280 × 720 lobby draft and the ImageGen targets. The masks cover fixed polygons on the architecture. Y is mean display-space Rec. 709 luma, on a 0–255 scale. RGB MAE is the mean absolute error across pixels and channels, also on a 0–255 scale. The 02 column compares the previous render with the **new** concept. The final column is local luma SSIM, where 1 is an exact match. The [measurement script](measure_christmas26.py) records the polygons and filtering.

| Camera / region | Concept Y | Blender 03 Y | 02 RGB MAE | 03 RGB MAE | 03 SSIM |
|---|---:|---:|---:|---:|---:|
| lobby / roofs | 102.7 | 103.7 | 94.5 | 10.3 | 0.849 |
| lobby / road | 64.4 | 65.9 | 45.8 | 11.6 | 0.828 |
| lobby / sidewalks | 124.3 | 127.6 | 75.8 | 11.7 | 0.823 |
| lobby / marquee | 151.1 | 153.1 | 74.3 | 21.4 | 0.743 |
| lobby / doors | 58.1 | 68.4 | 39.0 | 21.0 | 0.641 |
| lobby / tree | 77.1 | 85.0 | 59.6 | 19.0 | 0.783 |
| lobby / windows | 78.6 | 85.9 | 56.4 | 17.2 | 0.774 |
| aud-up / wall | 40.8 | 41.6 | 27.4 | 8.3 | 0.781 |
| aud-up / wall swags | 44.3 | 43.6 | 35.0 | 10.7 | 0.740 |
| aud-up / stage | 26.5 | 26.9 | 27.6 | 9.4 | 0.698 |
| aud-up / stage tree | 49.3 | 50.7 | 41.3 | 13.6 | 0.727 |
| aud-down / wall | 12.4 | 11.6 | 11.6 | 5.5 | 0.799 |
| aud-down / wall swags | 15.5 | 12.7 | 21.1 | 8.6 | 0.654 |
| aud-down / stage | 14.5 | 14.7 | 23.2 | 7.8 | 0.691 |
| aud-down / stage tree | 27.4 | 21.6 | 32.3 | 13.0 | 0.551 |

The roof, road and sidewalk means are within four levels of the new target. The remaining visible differences are the marquee's rigid rail and straight opal faces, the spacing and brightness of the small door and window bulbs, and the darker body of the stage-right tree with the house down. The comparison sheets retain the real cinema lettering, doors and gray film surface. Claude's independent review of the visual match is pending.

At 960 × 540, 902 olive needle pixels sampled in the three wall wreaths averaged green 59.8 with the house up and 13.5 down. The same concept pixels averaged 56.0 and 13.7. In both auditorium stills all 99,632 film pixels match the approved original in every RGB channel. The janny's forehead column has nine ivory pixels in a 24-pixel-high fitted hat (37.5%).

### Rebuilding the current draft

Run `prepare_christmas26.py` with Pillow and NumPy to prepare the fabric underpaint and lamp positions. Use background Blender for `build_christmas26.py -- aud-up --prepare-only`, then `calibrate_christmas26.py -- up` and `-- down`. Build the final lobby and auditorium with `build_christmas26.py -- lobby`, `-- aud-up` and `-- aud-down`. The item exposure is `render_christmas_items26.py`. The room master files pack their paint images. `assemble_christmas26.py` also rebuilds the twelve sheets from the retained PNGs after scratch cleanup. The downstream recut inventory in round 02 applies to the new snow geometry, including all 13 street states, three door sheets, both marquee faces and all four mist maps at 1× and 2×.

### New ImageGen prompts

**lobby**

> Edit the supplied locked orthographic isometric cinema plate IN PLACE. Wide 16:9. Preserve every architectural silhouette, roof border, billboard, poster, three doors, dry indoor floor, concessions, original neon DINK DONK CINEMAS sign, perspective, and exact framing. 150% Christmas in a late 1990s downtown cinema after a blizzard: extravagant luminous garlands threaded with multicolor C9 bulbs, warm fairy lights, deep green, red velvet bows, masses of brass and red baubles, door wreaths. Multicolored festoon lines across the outdoor street and facade windows, lights on canopy, tree and counters. Enlarge the single lit traditional tree on the bench end at 66% width, 86% height; keep its base and floor toward camera clear of gifts. Outside, model rounded pillow-thick white-blue snow blanketing EVERY roof, top surface, sign cap, HVAC, marquee and bus shelter. Scalloped overhangs, small clear icicles, snow drifts on ledges, curb-high plowed lumpy banks on both walks, compressed darker path and four black water-gloss tire tracks in chunky slush reflecting magenta, cyan and gold. Keep the two blank ivory marquee faces blank. Keep the bus stop, lanes and entrances open. NO gifts, people, vehicles, lettering on the marquee, snow inside or falling snow ANYWHERE. Air completely clear. A highly detailed tactile cinematic miniature. Keep all framing exactly matching the input.

**up**

> Edit this exact wide 16:9 isometric locked-camera auditorium in place, house lights UP. Keep frame, architecture, curtain, wall edges, scale, exit doors, seats, aisle and corridor and especially the plain grey film rectangle absolutely registered. In the existing room build an extravagant lush traditional late-90s 150% Christmas theatrical installation, believable in a working cinema: long continuous deep cascading garlands of thick dark evergreen, deep velvet bows, gold and red baubles and steady warm-white mini lights across the entire LEFT wall between sconces with a big wreath in each bay. Continue the greenery in generous scallops under the screen along the entire stage lip; a small grouping of red poinsettias in brass pots at stage ends, a decorated 2.5m fir with brass star at the existing far-right tree position. Deep gold warm light with warm ruby accents on the pine and cloth; only lamps and star glow. Cozy yet still clearly late-night cinema. Keep the whole audience seating bank, paths, film rectangle and edges exactly as given. Absolutely no decoration across the film rectangle, no gifts, no snow, no new architecture or seats. Full wide room. Keep black surround.

**down**

> The FIRST image is the approved Christmas installation with the house lights up. Edit it in place into the SAME fixed camera house-lights-down state, based on the SECOND image which gives the exact lighting, red emergency sconces, dark seats, cyan floor and original film polygon. Preserve all garland loops, bows, pots, stars, bulbs, tree, seats and architecture at exactly their original pixel locations from the FIRST image. Wreaths and pine should go about three times darker than house-up, bows become dark oxblood silhouettes, only REAL miniature incandescent bulbs, the tree star and faint spill glow, no glowing red tinsel or material on leaves. No new strings or lights. Full room. Grey film pixel area must stay neutral unchanged. No gifts, snow or people. Cinematic tender Christmas darkness.

### Local delivery

The local RTX 3050 rendered the final lobby in 69.34 s, auditorium up in 15.16 s, auditorium down in 13.75 s and the revised hat in 7.16 s. Each local run checked the shared reservation, filtered tasklist, GPU and disk. Blender reopened all three editable masters and verified their packed paint images, the blank board materials, the tree and gift coordinates, the emission-free auditorium foliage and the cropped item camera. The two production source .blend files still match the Job 25 SHA-256 values.

All 36 sheets decoded. All twelve 03 sheets rebuilt byte-identically after cleanup. Rounds 01 and 02 retain their comparison sheets. Round 03 retains its current concepts, editable masters and clean drafts. Removing 72 superseded files recovered 192,722,278 bytes, leaving about 7.0 GiB free on C:. Stage 2a RunPod charge **$0.00**, cumulative makeover charge **$0.048350**, weekly Codex usage **56% used**.

## Revision 02 · historical review set

Claude accepted all points in the [first Opus review](xmas/a26/review-01.md). Review panel 3 against panel 2 at room scale. The snow, marquee and gift decisions below supersede the corresponding round 01 notes.

[Lobby 02](xmas/compare-lobby02.jpg) · [Auditorium up 02](xmas/compare-aud-up02.jpg) · [Auditorium down 02](xmas/compare-aud-down02.jpg)

**Lobby.** Thin blue-gray roof snow now covers the upper surfaces continuously, with ±10% fine-grain material variation. Camera rays identified the additional HVAC cabinets and fans on the far roof. Their tops now catch snow. Four dark wet tracks, two per lane, break up the road. Slush builds up along the curbs and between the tracks. Glossy surfaces pick up the pink fascia, cyan shop sign and warm marquee. The near and far traffic centers in the QA page are v=11 and v=12.75. I removed the parked sedan from the draft to clear both paths for the moving sprites.

The west wreath moved to u=5.45 on the glass pier. Both piers and the three working screen doors have lighter needles, scarlet bows and seven warm bulbs per wreath. The transoms carry pine and bows. Six scallops on the marquee front and two on the east return hang below the existing bulb row. Both board faces are blank for page lettering. C9 strings on the tops and sides of the four shop windows use ruby, amber, green and blue. The bench-end fir has a fuller crown, scattered warm lights and an emissive brass star.

All round 02 room plates contain settled snow only. The lobby plate leaves the three camera-side gift marks clear. Only the comparison sheet overlays the two opening gifts, at (12.62, 6.98) and (12.84, 6.92), using the separately rendered floor sprite. The page owns both opening gifts and Santa's later additions. The third mark remains (12.48, 7.06).

**Auditorium.** The three long pine swags have a 0.29 m center drop, heavier sprays and a bow at each mount. The short right return forms one shallow curve. The wreath bows face the camera. The tree keeps the approved position and height, with denser boughs, scattered lamps, a lit star and warm spill at its foot. Twenty-five steady amber pilots run under the screen. A full RGB comparison against each approved house state found zero differences among all 99,632 film pixels.

| Item | Round 02 change |
|---|---|
| [Cashier](xmas/compare-item-cashier02.jpg) and [usher](xmas/compare-item-usher02.jpg) | Domed velvet crowns flop to side poms. Ivory cuffs use displaced fur geometry. The cashier wears red and the usher burgundy. |
| [Janny](xmas/compare-item-janny02.jpg) | Broad forehead band, right-hand flop and larger pom. The sheet shows the actual fit on cpMOP. |
| [Cocoa](xmas/compare-item-cocoa02.jpg) | Glossy brown drink surface below an ivory rolled rim, with three cube marshmallows. |
| [Wrapped gift](xmas/compare-item-gift02.jpg) | Lifted the crimson paper and widened the ribbon loops. The sheet shows separate carried and floor exposures. |
| [Yule log](xmas/compare-item-yule02.jpg) | Three comparable flame tongues, each with a bright core, orange middle and red tip, over glowing bricks and split logs. |
| [Dear Leader](xmas/compare-item-leader02.jpg) | Shortened the printed cap by 15%, darkened the ink and added a narrow keyline. |
| [SODA](xmas/compare-item-soda02.jpg) and [NACHOS](xmas/compare-item-nachos02.jpg) | All four messages use Batch B's bold condensed type in near-black on warm opal. Both ends of the long stocking message clear the frame. |

All nine item designs shared the round 02 item exposure scene. The Yule log is a still for this review. The board text is most legible at its native room scale in a zoom.

### Production recuts after approval

- **Marquee and snow.** Build `out10xm` from the blank winter body, its depth slices and matching chase pieces. Preserve the existing text quads and the page-controlled marquee fade. Check the west wreath at the 75% see-through zoom setting. Keep falling flakes out of every winter plate and light loop. Omit the foreground rain video from the winter pack. The page supplies falling flakes through `SNOW2_FS`. Use the tree's single occluder slice and preserve all three floor marks for the page.
- **Street states.** Recut all 13 overlays from registered winter base/state pairs at 1× and 2×. These cover `window_1_dark` through `window_3_dark`, `window_4_lit` through `window_6_lit`, `neon_pink_off`, `neon_video_off`, `door_cabge_open`, `door_noodles_open`, `dog_up`, `snarkers_up` and `snarkers_glint`. Retain each manifest rectangle and depth relationship. Preserve source-over for the first 12 and plus-lighter for the glint. Composite each over the winter base and check the surrounding snow, lamps and closed-door trim for holes. Crop the Batch B bridge patches from the registered winter street.
- **Screen doors.** Recut `screen_1`, `screen_2` and `screen_3` from winter doorway and floor exposures. The existing 1× (x, y, w, h) rectangles are (1140, 344, 115, 181), (1341, 446, 120, 181) and (1524, 536, 115, 181). Preserve the matching 2× cells, 4 × 4 row-major sheets, 16 frames at 18 fps, straight alpha, source-over and depth 900. Keep both endpoints transparent. Check each opening against the closed winter plate for static wreaths, transom foliage, door spill and neighboring poster edges.
- **Mist maps.** Regenerate `catch`, `height`, `light` and `rim` at 1× and 2× from the same winter camera. Check roof and HVAC tops, marquee and shelter lips, the dry interiors and covered pavement, and the exposed street against the page snow mask. Verify placement and dimensions and record fresh hashes with the staged packs.

### Round 02 checks and cost

Display-space Rec. 709 luma (0–255) dropped from 46.7 to 38.2 over the full lobby. The fixed far-roof rectangle (x 1100–1139, y 78–101) dropped from 34.3 to 11.3. Over the road at u=2–7, v=10.55–13.5, the mean dropped from 49.9 to 33.2. Along the four track centers the lower quartile was 9.3 and the median was 18.3, including the reflected lights. The two original Blender inputs still match the Job 25 SHA-256 values.

Final local RTX 3050 exposures took 52.44 s for the lobby, 14.61 s for lights up, 15.43 s for lights down and 17.73 s for the item exposure. The shared claim, filtered tasklist and GPU were checked before each render. Both rounds decoded successfully, each with 12 sheets, three room PNGs, 13 item PNGs and three editable scenes. Cleanup removed 26 superseded render, atlas, preview, log and cache files (13,772,253 bytes). Stage 2a RunPod charge **$0.00**, cumulative makeover charge **$0.048350**. Weekly Codex usage was **52% used**. Claude resumes this session for independent Opus review.

## Round 01 review set

Read each sheet from left to right. The comparison JPEGs are local to the Christmas worktree.

[Lobby 01](xmas/compare-lobby01.jpg) · [Auditorium up 01](xmas/compare-aud-up01.jpg) · [Auditorium down 01](xmas/compare-aud-down01.jpg)

| Item | Comparison | Registration or design detail |
|---|---|---|
| Counter staff | [Cashier](xmas/compare-item-cashier01.jpg) | Folded red velvet, ivory cuff and side pom. |
| Usher | [Usher](xmas/compare-item-usher01.jpg) | Same cut in burgundy, with gold cord above the cuff. |
| Janny | [cpMOP](xmas/compare-item-janny01.jpg) | Small cut fitted to frame 0 of the original penguin. Draft footprint 29 × 20 in the 144 × 128 emote, bottom brim anchored at (72, 23). In all 15 frames the closest integer translation of the head patch (x 53–89, y 17–48) against frame 0 was (0, 0), searched ±6 horizontally and ±4 vertically. |
| Cocoa | [Cup](xmas/compare-item-cocoa01.jpg) | Open cranberry paper cup, rolled rim, kraft sleeve, cocoa and three marshmallows. |
| Wrapped gift | [Carried and under tree](xmas/compare-item-gift01.jpg) | Crossed gold ribbon on oxblood paper. Separate transparent takes at Santa’s hand position and at the middle floor mark. |
| CRT | [Yule log](xmas/compare-item-yule01.jpg) | Four flame tongues, ember cores, two crossed split logs and dark firebrick. The local sample news picture and the concept are projected into the same TV aspect and tilt as the render. |
| Portrait | [Dear Leader](xmas/compare-item-leader01.jpg) | Printed cap built over the original portrait. Original plaque, frame, lamp and lettering. |
| SODA board | [Both states](xmas/compare-item-soda01.jpg) | EGGNOG SLOP  $2.75 and CODE DESTINY: 0% OFF. |
| NACHOS board | [Both states](xmas/compare-item-nachos01.jpg) | HOT COCOA  $3.25 and NOTHINGBURGER STOCKING. |

[Approved layout and positions](NOTES-A25-xmas-blockout.md)

## Research used for styling

Started with the owner's words in Google Images for both settings. The web reader could not open Google's results pages. Follow-up searches and the Job 25 references supplied the photo and catalog references below. [Lobby search](https://www.google.com/search?tbm=isch&q=%22Christmas+makeover%22+cinema+lobby) · [Auditorium search](https://www.google.com/search?tbm=isch&q=%22Christmas+makeover%22+cinema+auditorium)

- The Michigan Theater's 1994 photograph supplied the tinsel reference. The Cineworld supplier's installation and decorated-fir photos informed the branch layering and side placement. The scaled floor space comes from the approved blockouts. [Ann Arbor District Library](https://aadl.org/BN065_065_005) · [Cineworld Bolton](https://beechs-xmas-trees.co.uk/blogs/news/cineworld-bolton-xmas-trees-supplied) · [Supplier photo gallery](https://beechs-xmas-trees.co.uk/pages/customer-gallery)
- The glass-door and balcony greenery at Shea's and the Atlanta Symphony stage treatment informed the shallow wall swags, wreath spacing and stage lip. The C9 lamp catalog shows painted colored bulbs, their tapered shoulders and separate sockets. [Shea’s, cover](https://media.sheas.org/wp-content/uploads/2024/03/17143916/Sheas-Call-Board-Holidays-November-December-2024-FINAL.pdf#page=1) · [Atlanta Symphony, p. 10](https://pac.uga.edu/wp-content/uploads/2025/05/ASO_Messiah.pdf#page=10) · [C9 bulb catalog, p. 11](https://www.birddogdistributing.com/content/pdf/BDD-2016-Holiday-Catalog.pdf#page=11)
- Second Avenue and Josh Sorenson’s theater photographs show accumulation on the marquee and the dark, reflective traveled street below. Belfast supplies the contrast between slushy road and packed walk. The Manhattan collection includes snow-covered parked vehicles. [Second Avenue](https://photocontest.smithsonianmag.com/photocontest/detail/walking-along-2nd-avenue-on-a-snowy-night-in-new-york-city/) · [Sorenson](https://unsplash.com/photos/a-theater-marquee-lit-up-at-night-in-the-snow-rQF9d-MRYBM) · [Shelter and road](https://www.geograph.org.uk/photo/5697411) · [Manhattan winter streets](https://commons.wikimedia.org/wiki/Category:Snow_in_Manhattan,_New_York_City)
- The deep red velvet crown, wide pale band and weighted pom come from Santa’s Little Workshop and the Fancy Dress costume photograph. The three fits share those parts. Alabama Theatre staff supply the cinema setting. [Velvet hat](https://www.santaslittleworkshop.co.uk/products/velvet-santa-hat) · [Hat and pom](https://www.fancydress.com/products/velvet-santa-costume-hat) · [Theater staff](https://yellowhammernews.com/birmingham-couple-brings-holiday-cheer-to-the-alabama-theatre/)
- The cup supplier’s photograph shows the white rolled lip and kraft sleeve. The Hallmark box and wrapping guide supplied the fitted lid, crossing ribbon and tied loops. [Hot-cup catalog, p. 45](https://ralik.ca/docs/documentation/polarpak%20touch%20product%20catalog%202020.pdf#page=45) · [Red gift box](https://www.hallmark.com/gift-wrap/gift-boxes/4.2-solid-red-small-square-gift-box-499EBC4888.html) · [Hallmark gift wrap](https://ideas.hallmark.com/articles/christmas-ideas/how-to-wrap-christmas-presents/)
- WPIX’s 1970 promotional photograph supplied the close hearth framing. The existing CRT determines the picture window. The backlit rail signs supplied the dark type, clear tracks and warm opal face. The portrait uses the existing out10tl subject and the same hat references as staff. [WPIX promotional photograph](https://www.spokesman.com/stories/2006/dec/22/hd-adds-fuel-to-yule-duel/) · [Changeable-letter lightbox](https://pretende.com/en/offer/lightboxes/lightbox-with-changeable-content/) · [Concession menu catalog, p. 29](https://signsecret.com/wp-content/uploads/2023/02/sign-2000-sign-catalog-compressed.pdf#page=29)

## What is in the scenes

The bench-end fir at (12.72, 6.65) has a stand, trunk, 19 tiers of irregular boughs, silver tinsel, small cranberry and brass baubles, warm lamps and a brass star. Three parcels occupy the approved camera-side marks. The lobby scene stores the tree, visitor, Santa and gift coordinates as a JSON custom property. I placed the entrance wreaths on the glass piers at (6.82, 9.075) and (12.20, 9.075), z 1.63 m. Both clear the marquee footprint. Above the three working screen doors are pine wreaths and transom swags. The short ticket and snack-counter runs use dimensional greenery. The street marquee has pine on the front and east return with its original bulb row. Four shop windows have colored C9 sockets. The imported Batch B J6 poster carries a small red CHRISTMAS sticker.

Snow is modeled on the exposed surface of the production meshes. World-space grain breaks up the caps. Four irregular tracks expose dark road material between two curb ridges. The shelter and entrance canopy exclude snow below their footprints. A parked claret sedan occupies the far curb outside the travel lanes. The first render showed several roof caps below their roofs. A ray check found reverse-wound upper faces in the source meshes. The corrected builder selects the upper evaluated faces by elevation and slope. The atmospheric flakes in the final still come from a CPU transcription of the QA page’s steady-snow pattern. It uses today's light, catch and height maps plus a conservative dry-room and shelter mask. The editable lobby master contains the settled snow. The page supplies falling flakes in production.

The auditorium uses the approved stage-right tree at (16.83, 0.48). The three left swags and wreaths, one right return and low steady stage pilots use the draft 15 camera and its two original light states. The assembler clips all changes out of the film polygon using the four corners in cinema_layout_15.json. Direct RGB comparisons found zero changed pixels among 99,632 protected pixels in each final PNG.

The item camera uses Brief 104's original orientation and room lighting. The carried gift is exposed at Santa's mark and the floor version is the middle parcel from the lobby. The janny sheet composites the hat onto an original cpMOP frame. The SODA and NACHOS meshes carry two editable text bodies apiece. Both messages are visible in the separate item exposure scene. The Yule log is an original modeled still. Animation and page wiring belong to the production stage.

## Independent review handoff

Please judge the nine item sheets at their room scale as well as the room sheets. The Blender hats have a softer, simpler highlight and less visible fur than the concepts. The printed portrait cap is brighter and taller. The auditorium wreaths sit lower than the ImageGen placements because the model uses Job 25’s approved mounts. The gift bow is narrower in the model. The wide lobby has the real protruding marquee, which the ImageGen edit simplified to a narrow strip at the glass. The miniature is darker around the lobby wreaths and shows more broken coverage on the large roofs. Claude owns the independent Opus review and the decision about revisions.

## Render and spend record

| Delivered exposure | Native size | Local RTX 3050 render time |
|---|---:|---:|
| Lobby | 1280 × 720 | 59.84 s |
| Auditorium up | 1920 × 1080 | 17.29 s |
| Auditorium down | 1920 × 1080 | 17.39 s |
| Item exposure | 5× the 1× stage grid, cropped to the subjects | 18.06 s |

Blender 5.2.3 ran in background mode. The local slot was checked through WORKING-ON.md, filtered tasklist and nvidia-smi before each render. The room stills used Cycles OptiX, up to 256 samples and denoising. The item exposure used up to 96 samples. Earlier local iterations included the 62.01 s initial lobby, the first item exposure and a 15.94 s intermediate item exposure. Two auditorium render logs warned that the default OptiX disk cache could not open. Both renders completed, and later runs used a writable cache in the local draft folder.

Job 26 Stage 2a RunPod charge **$0.00**. No job 26 pods or volumes allocated. Job 25’s recorded charge was **$0.048350**, the cumulative makeover spend through this handoff. Weekly Codex usage began at 49% used and read 51% used at handoff. Both source scene hashes still match Job 25’s records. Final delivery checks decoded the three room PNGs, nine item sheets and three room sheets.

## ImageGen prompts

The built-in ImageGen tool generated each concept independently. The edit targets were out10t/full.png, the two approved draft 15 source stills, the current cap, soda, cpMOP and Dear Leader images, and Batch B's two current board images. The wrapped gift and fireplace were generated from their individual briefs. Each original tool output is in xmas/concept-<name>01.png.

**lobby**

> Edit target: supplied locked 16:9 orthographic Blender lobby. Preserve the exact pixel registration, all architecture, signs, counters, deep black shadows and moody magenta/cyan practicals. Late-90s cinema Christmas makeover: bench-end miniature slender fir (feet at 66% width, 86% height; height only 11% of frame), silver tinsel, small cranberry and brass baubles, warm painted C9s, little brass star; three burgundy parcels on camera side. Pine garland on the front and right of the entrance marquee, existing lamp row; wreaths with red bows on three distant working red screen doors. Sparse painted bulbs in four shop windows. Blue-grey scuffed thin snow on outside sidewalks, shelter, exterior roofs, awning edges, parked car roofs and billboard lips. Dark wet asphalt wheel ruts in granular plowed slush reflecting pink/cyan; sheltered pavement dry. One sparse outdoor snowfall frame. Snack bar CRT fireplace. Keep all furniture, signage and indoor carpet entirely dry. Preserve today's interior exposure, no added text.

**up**

> Edit this exact late-1990s Blender isometric auditorium plate at its fixed camera. Same architecture, seats, wall treatments, exit signs, house exposure and 16:9 composition. Gray film rectangle entirely untouched. Add three shallow dark-green pine swags to the upper LEFT side wall one between each original neighboring sconce, a red bow tied wreath below each. Smaller wreath and swag on narrow right end wall beyond the curtain. Tiny dim steady amber pinbulbs spaced along turquoise stage lip below screen. One small slender 1.5m traditional green fir with tiny warm fairy lights, red/brass baubles, silver tinsel and brass star at the extreme right end of stage just outside right speaker. Absolutely no decoration across the picture or seats.

**down**

> Edit this exact late-1990s Blender isometric auditorium plate at its fixed camera. Same architecture, seats, wall treatments, exit signs, house exposure and 16:9 composition. Gray film rectangle entirely untouched. Add three shallow dark-green pine swags to the upper LEFT side wall one between each original neighboring sconce, a red bow tied wreath below each. Smaller wreath and swag on narrow right end wall beyond the curtain. Tiny dim steady amber pinbulbs spaced along turquoise stage lip below screen. One small slender 1.5m traditional green fir with tiny warm fairy lights, red/brass baubles, silver tinsel and brass star at the extreme right end of stage just outside right speaker. Absolutely no decoration across the picture or seats. This is the house-lights-down state, keep it dark.

**cashier**

> An isolated beautifully rendered 1990s cinema staff Santa hat sprite, facing camera in 3/4 orthographic isometric view looking down at it by 30 degrees. Counter-light amber from above-left, soft magenta cyan on shaded edges. Deep red velvet, folded and flopped to the right, a broad ivory fur band and one ivory pom ending at the side. Helmet-sized, compact, reads at 24px, no face, no hanger, no letters. Supplied cap is a scale/framing reference only. Center, transparent.

**usher**

> An isolated beautifully rendered 1990s cinema staff Santa hat sprite, facing camera in 3/4 orthographic isometric view looking down at it by 30 degrees. Counter-light amber from above-left, soft magenta cyan on shaded edges. Deep red velvet, folded and flopped to the right, a broad ivory fur band and one ivory pom ending at the side. Helmet-sized, compact, reads at 24px, no face, no hanger, no letters. Supplied cap is a scale/framing reference only. Center, transparent. Usher's variant: burgundy velvet and a thin brass cord above its fur band.

**janny**

> Precisely edit this cpMOP penguin sprite. Preserve exact penguin, mop, puddle, square framing and transparent surround. Fit a small deep red velvet Santa cap with short flopped point to right and ivory band and pom just above its eyes. Do not cover eyes or orange beak. No other changes.

**cocoa**

> Reference is the soda being replaced. One tiny cinema paper cocoa cup, tapered cranberry paper with one plain kraft sleeve, white rolled lip, exposed dark cocoa and three distinct ivory marshmallows. From 30 degrees above, isometric, a prop in a moody 90s Blender cinema, warm top light, muted magenta and cyan on edges. No straw, no text, centered on transparency.

**gift**

> One small burgundy square wrapped gift box, old-fashioned matte paper, warm antique gold ribbon crossed on top and wrapped around the sides, neat little two-loop gold bow. Isometric Blender prop, view from above at 30 degrees showing top and two sides. Preshaded with warm key and violet shadow. Center on transparent, no lettering or surrounding items.

**yule**

> One 4:3 analog CRT picture insert, full bleed, without a TV cabinet. Close static shot of two charred split logs crossing on a low glowing red ember bed and three large yellow-orange licking flames against soot-black firebrick. 1960s broadcast fireplace seen on a late 90s cinema snack counter CRT, simple legible flame silhouettes, just a hint of analog scanlines, no text.

**leader**

> Edit this exact isometric illustrated red-gold DEAR LEADER poster cutout, retaining its backing, original design, face likeness, position and readable lettering. Give the painted subject a small traditional dark red Santa hat with ivory fur trim and a pom, printed in the same flat screenprinted poster style with the existing light and perspective. Maintain transparent border.

**soda**

> Edit this exact isometric cream backlit cinema readerboard, maintain angle, proportions, warm cream, black frame. Show two separate identical boards on transparent, one above the other, isolated with a gap. Upper state has ONLY the precise black condensed rail-set message "EGGNOG SLOP  $2.75"; lower state ONLY "CODE DESTINY: 0% OFF". Each panel has one single line, no other heading, clear rail lettering.

**nachos**

> Edit this exact isometric cream backlit cinema readerboard, maintain angle, proportions, warm cream, black frame. Show two separate identical boards on transparent, one above the other, isolated with a gap. Upper state has ONLY the precise black condensed rail-set message "HOT COCOA  $3.25"; lower state ONLY "NOTHINGBURGER STOCKING". Each panel has one single line, no other heading, clear rail lettering.

STATUS: REVIEW
