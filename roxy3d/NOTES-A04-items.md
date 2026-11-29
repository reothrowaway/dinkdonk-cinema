# Batch B · Five Blender items for the moody lobby

29 Nov 2026 · Astra · Draft 01 for Claude's independent review

The editable scene, five comparison sheets, the 1280 × 720 lobby still and the transparent review layers are in the live checkout's local `roxy3d/items-b/`. The builder is [build_items_b01.py](build_items_b01.py) on branch `art/items-batches`. The working images and render measurements are in the live checkout's `roxy3d/qa-night/items-b-28nov/`.

## What the reviewer is seeing

Each left panel is a crop of a real page capture. The payphone, gumball, poster and menus use Claude's audit PNGs. A chat bubble crossed the payphone during the audit. The middle panel therefore uses the same crop of the unobstructed wide shot as its design reference. The audit's wide shot put the gnome behind the bench. For that sheet, A03's real-chat `today.png` shows the same CSS body clearly at floor spot 5. The middle panels are separate ImageGen drafts. Each right panel shows modeled geometry, cropped from the original dimetric camera. Only the gnome's emote head is composited over its body.

Google Images searches began with the five brief headings. The direct Google requests returned no usable image thumbnails. Component image searches, manufacturers' galleries, period photographs and the original audit supplied the references below. The 1998 Canton Cinema lobby photo and the first-generation concession photo show the service environment. [Canton Cinema 6, August 1998](https://archive.cantonpl.org/observer/1998/08_Aug%201998/08-09-1998.pdf) · [PVR concession history, pp. 26–27](https://archives.nseindia.com/corporate/BR_PVR_2021_2022_20220800084.pdf)

The four fixture prompts shared this opening. “Make one refined Blender-buildable art concept for this exact crop of a pre-rendered isometric cinema. Image 1 is the edit target. Keep camera, crop, scale and surrounding room fixed.” The gnome used its own complete prompt.

## Payphone

The AT&T brochure identifies the single-slot instrument and its mounting options. The 1D2 restoration pictures show the receiver, hook, cord, keypad, housing, instruction cards, coin hardware and wall-mounting studs. Bell System Memorial also shows the enclosure and wall plate. [AT&T public telephone brochure](https://www.telephonecollectors.info/index.php/browse/document-repository/catalogs-manuals/western-electric-bell-system/marketing-documents-by-date/13147-att-public-telephones-brochure-circa-1984/file) · [1D2 restoration and mounting](https://github.com/jcs/payphone) · [Bell System Memorial photographs](https://memorial.bellsystem.com/telephones-payphones.html) · [Instruction-card examples](https://payphonehistory.com/payphone-instruction-cards)

**Concept prompt.** Refine only the payphone within its existing exact outline. Period US Western Electric 1D2: satin stainless housing, narrow black wall backboard and shallow flat-top dark hood/side cheeks, black left handset, flexible armored cord with U loop, 3x4 keypad on right, single coin slot, pale upper card and lower return flap. Preserve the dull warm key and cyan reflected rim. Readable industrial surfaces.

The model has folded hood panels, a separate backplate and gasket, twelve numbered keys, two receiver cups, a curved grip, hook, ribbed cord, slot bezel, printed card and return flap. It sits on the ticket-wall plaster at world X 3.106. The real wall light leaves the cheek and handset darker than the concept. The cyan streak on the outside of the hood comes from the room.

## Gumball machine

The exploded parts reference identifies the globe seals, spinning mechanism, cap lock and dispensing wheel. The assembled counter machine and accessory stand establish how the cast body sits on the counter with its foot exposed. The parts catalog also shows the candy colors. [Carousel replacement parts and diagram](https://www.gumball.com/collections/carousel-gumball-machine-parts) · [Lid, globe, coin mechanism and rod sequence](https://www.gumball.com/pages/top-lid-carousel-gumball-machine-adjust-center-rod) · [Complete machine and optional pedestal](https://www.gumball.com/products/original-king-carousel-and-stand)

**Concept prompt.** Refine only this 1990s counter gumball vendor, clear round glass globe with loose colored balls in its lower half and air above. Cherry-red enamel low dome with lock, cast tapered red foot on the counter, silver coin crank and separate downturned chute. Match the existing size, subdued pink and cyan reflections and three-quarter angle. Keep its feet on the counter.

The glass shell reflects the actual fixtures. Individual candy meshes occupy staggered layers with an air gap above them. The assembled red foot rests on the granite at Z 0.600. The machine has a gasket, locking lid, coin entrance, crank, throat, flap and captive screws. Its bright register-side reflections and warm red cap differ from the darker burgundy concept.

## The J6 Video

The case references show the metal edge, protected paper insert and coming-attractions dater. The cassette shell, reel windows and recessed label provided the shallow printed motif. The wording and timing come directly from the page. [Bass poster cases](https://www.bassind.com/graphic-display-systems/movie-theater-displays/poster-cases/) · [Vista corridor installation](https://www.fastsigns.com/sub/57608/documents/catalog/Catalog_-web-compressed.pdf) · [VHS cassette photographs](https://www.sandiego.gov/sites/default/files/vhs_guide.pdf)

**Concept prompt.** Replace only the printed insert in the left wall frame. A sober 1990s documentary teaser on midnight navy paper with a restrained blind-embossed analog VHS cassette silhouette in upper middle, small gold COMING SOON, condensed ivory THE J6 / VIDEO low in the frame, a small footer A DESTINY PRODUCTION. Leave a dark band for runtime date stickers. Dark metal rim, restrained pink picture-light glint. Foreground projector and restroom partition overlap at precisely the existing edges. Remove the old stickers from this insert.

The insert uses editable Blender type, a shallow cassette relief and a narrow metal lip inside the existing frame. The projector really sits in front. I moved COMING SOON below the cassette so it remains visible. The runtime polygon cuts the bottom-left corner along the restroom wall. **Keep the six stickers live** on a transparent, clipped version of the current `.pst` parent. The render already contains the permanent print. Its blank band accepts the original 2024, SPRING, SOON, 2026, SOON™ and AFTER HL3 stack on the existing three-minute clock. The proof shows bare paper for review.

## Concession menu boards

First-generation cinema concessions establish the menu placement. The sign maker's gallery shows the physically separate letters, tracks, lightbox faces and dark perimeter cases. [Cinema concession history](https://archives.nseindia.com/corporate/BR_PVR_2021_2022_20220800084.pdf) · [Goodwin & Goodwin cinema signs and menu lightboxes](https://www.goodwinandgoodwin.com/sign-gallery/cinema-signs/)

**Concept prompt.** Refine only the two long diagonal concession menu strips. Thin bronze-black metal cases, amber-white opal acrylic lightbox, two very fine translucent retaining tracks with dark individual condensed changeable letters. First board POLITICS SLOP  $2.75; second board DRAMA SLOP  $5.25. Keep the exact positions, sizes, common perspective, and room. No additional copy. Match the existing warm pink counter spill.

Both boards have an editable case, diffuser, retaining tracks and two editable lettering objects. The title curves change together at frame 481, twenty seconds into the 24 fps timeline. The four lit images exist separately. They retain the page's POLITICS SLOP $2.75 / CODE DESTINY: 0% OFF and DRAMA SLOP $5.25 / NOTHINGBURGERS $3.50. The physical rails are finer at stream size than the ImageGen version.

## Garden gnome

Workshop photos show fired and painted clay. The standing-gnome photograph shows a belted tunic and boots. The manufacturer's Fritz figure is a further reference for the hands-in-pockets pose and feet. [Griebel workshop sequence](https://www.etta-bengen.de/media/Welt.pdf) · [Historical ceramic figures](https://www.usti.cz/images/turistum/tiskoviny/2015_brozura_lokalni_znacky_CZ_ENG.pdf) · [Griebel standing garden figures](https://zwergstatt-graefenroda.de/kategorie/alle/gartenzwerge/)

**Concept prompt.** Make a design draft over this precise fixed isometric camera crop. Preserve the original existing flat emote face and yellow-green pointed hat pixel for pixel, and keep the boot soles on the exact same spot. Replace only the blue CSS body with a tiny, real hand-painted cast ceramic garden gnome torso. Cobalt blue flared work coat, folded lapels, two arms with hands tucked into the coat pockets, a dark brown belt with squat brass rectangular buckle, two individually modeled rounded dark chestnut boot toes on a very thin clay foot base and a soft contact shadow. Body still only 17 pixels high under the original 24px emote at stage scale. Keep it short, stout, benign; match the current proportions. Magenta light from above right and dark blue fill from left. Preserve all floor crop, isometric angle, existing head and position. No added text.

The seven placements share mesh data. Each receives its own lighting from the 104 scene, from the bright floor pool to the shadow behind the claw machine. The handoff includes seven separately lit headless bodies. The draft shows the original 27 × 30 NiceMeMe PNG at the page's 24 px head height on spot 5. Its lower four pixels overlap the coat as in the page. The boots, sleeve glints and buckle read at room scale. The small pocket details are easiest to see enlarged. [DGG emote](https://cdn.destiny.gg/4.68.0/emotes/5fad994ca9712.png)

## Layer placement

All coordinates below are CSS stage pixels on the 1920 × 1080 stage. The `draft-layers/` files use straight RGBA. Each has a 1× PNG and an `@2x.png` at twice the listed dimensions. The rectangles include antialiasing and shadow margins. Place the PNG at the listed top-left without skew or brightness filters, which the Blender camera and materials already supply.

| File stem | Top-left | Size | Depth and behavior |
|---|---:|---:|---|
| `payphone` | 794, 483 | 50 × 75 | 1792, original 40 px fixture anchored at 799, 490 |
| `gumball` | 1165, 645 | 41 × 64 | 2343, original 33 px fixture anchored at 1169, 650 |
| `j6` | 761, 261 | 59 × 99 | Same stacking context as `#lifefx` (3), immediately below live stickers. Projector holdout and lower-left cut included |
| `soda`, `soda-alternate` | 1178, 590 | 112 × 76 | Original 105 × 14.5 face at 1181.5, 594, slope +0.5 |
| `nachos`, `nachos-alternate` | 1295, 648 | 116 × 78 | Original 109 × 14.5 face at 1298.5, 652.5, slope +0.5 |

For the menu swap, keep `buildSlop`'s existing horizontal clipping per `partition_right.depth_slices` and `sl.z_index + 1`. The five SODA slices use 1904, 2000, 2096, 2191 and 2287. The six NACHOS slices use 2000, 2096, 2191, 2287, 2382 and 2478. This preserves the clerks' foreground depth. The clock selects the regular or alternate pair every 20 seconds.

| File stem | Page spot (u, v) | Top-left | Size | Walker depth |
|---|---|---:|---:|---:|
| `gnome-1` | 12.2, 6.1 | 1249, 874 | 34 × 32 | 2830 |
| `gnome-2` | 10.55, 8.45 | 1009, 895 | 34 × 32 | 2900 |
| `gnome-3` | 10.6, 5.6 | 1183, 811 | 34 × 32 | 2620 |
| `gnome-4` | 12.6, 4.35 | 1378, 834 | 34 × 32 | 2695 |
| `gnome-5` | 9.2, 5.6 | 1099, 769 | 34 × 32 | 2480 |
| `gnome-6` | 11.6, 7.6 | 1123, 901 | 34 × 32 | 2920 |
| `gnome-7` | 8.0, 1.2 | 1291, 601 | 34 × 32 | 1920 |

Gnome files contain the complete figure below the neck, including the contact shadow. Position the same live head at the existing fractional spot anchor and keep the current room occluders. Spot 4's floor Y is 858.5. Its PNG origin rounds to the nearest stage pixel.

## Render and reproduction

The builder opens `lobby104/bundle104/bundle/pipe/scene.blend` read-only, adds the geometry to the interior receiver sets, packs the two typefaces and saves `items_b01.blend`. The saved scene opens with one visible gnome and the first pair of board lines. It retains the room geometry, original orthographic camera and light rigs. In the layer renders, the room stays available for lighting and reflections. The projector masks the paper. The transparent contact shadows under the loose props are modeled penumbras.

The two local OptiX draft exposures use 3× stage sampling, up to 192 Cycles samples, 48 minimum and a 0.012 adaptive threshold. The final still composites the five items over the approved 104d frame-zero weather image. The plate's SHA-256 is `7f5263d867340ad7e2a8d5038ad067da7b065e1d6aeed549b9996c375d5348a1`. This retains the approved room, rain, marquee and TV. Enlarged room backgrounds in the comparison sheets inherit the plate's 720p resolution.

To reproduce, run Blender in background mode with `--factory-startup --python-exit-code 1 -P roxy3d/build_items_b01.py -- build`, then use `main` and `alternate` as the last argument, following the brief's disk, GPU and usage checks before each render. Finally, run the same script with a Pillow-enabled Python and `--assemble`. The latter uses the retained ImageGen concept JPEGs and DGG emote from the QA directory, the original audit crops and A03's gnome capture.

The saved scene rendered the final main exposure in 19.46 seconds and the alternate menus in 11.78 seconds on the local RTX 3050. Internal checks found a missing poster header behind the projector, a stray globe edge in the SODA crop and an indistinct gnome collar. The final revision moves the header below the cassette, masks the menu diagonals, strengthens the collar and gives the payphone cord a larger transparent margin. All fourteen 1×/2× pairs have transparent borders. The alternate boards have different lettering, all seven body images differ, and the finished still matches the approved weather plate pixel for pixel outside the item rectangles.

Claude's independent comparison is the next review step. Page integration, production rendering and delivery to the hosted lobby or zip await the owner's review.

## Draft 02

29 Nov 2026 · Astra · Revision for Opus review

Opus passed the menu boards and requested changes to the payphone, gumball machine, J6 poster and gnome. Claude accepted points 1–7. The earlier zero-difference result used the 720p Brief 104d draft as its reference. Draft 02 uses the current production pack.

1. **Room and camera.** The 1280 × 720 still uses the 1920 × 1080 `out10t/full.png` with the reviewed layers placed in stage coordinates, followed by one BOX reduction. The five sheets take panel 3 directly from a separate 3840 × 2160 composition over `out10t/full@2x.png`. The first two panels keep the original captures and selected concepts. The menu images at both resolutions and in both lettering states match all eight approved PNGs byte for byte.
2. **Gnome boots and base.** Removed the fired-clay footplate at all seven spots. Lowered the boot soles to the floor and used dark chestnut with a rough finish and low specular reflection. The soft contact shadow sits directly beneath the boots. Spot 5 retains a small warm highlight on the right boot from the floor pool.
3. **Gumball machine.** Gave the cap and foot a darker burgundy enamel with a rougher finish. Trimmed the pile against the fixed camera's projected equator so even the rear balls leave open glass above. Enlarged the chrome collar at the foot of the globe and added three studs. The room's bright register reflection remains visible in the glass.
4. **Payphone.** Gave the faceplate and return flap a satin stainless finish and the folded hood a blue-grey steel finish. The dark handset now separates from the faceplate at room size. The cyan reflection remains on the lower left cheek.
5. **Gnome coat.** Extended and flared the hem over the boots, notched its front and tucked a tapered cream shirt under two folded, notched indigo lapels. The sleeves end over the pocket mouths. The raised pocket fronts hide the lower hands. All seven lit bodies share the revised mesh. The coat folds are easiest to see on the enlarged sheet.
6. **Live sticker proof.** `j6-stickers-proof02.jpg` shows all six cumulative phases, including SOON™ and AFTER HL3. A local headless fixture ran the sticker constructor and clock from the live page with its CSS, clip polygon, skew, rotations and Oswald font. The proof composites each state over the new poster. The opaque sticker faces land within the dark band's vertical span. Across the six states, their visible silhouettes, including shadows down to alpha 20/255, clear the projected bounds of VIDEO by at least **3.74 stage pixels** measured vertically along the sloping title edge. The existing three-minute clock remains the integration choice.
7. **J6 print and rim.** Flattened the paper, cassette relief and metal edge. A narrow pink catch follows the exposed top and right edges under the projector. I dropped **COMING SOON** and raised both title lines to leave clear space for the date stickers. The physical projector and restroom-wall cut still overlap the print.

**Pixel check.** An independent read of the delivered still compared it with `out10t/full.png` after the same 1280 × 720 BOX reduction. All **907,815** pixels outside the item rectangles matched exactly. **4,958** pixels changed inside. The 1× baseline SHA-256 is `870a34d507d2ca534de092d9418d5674e315cf17da5d8de1a957750d4c281e99`. The 2× panel source SHA-256 is `851788332211cbf2f067b601dc6c33232f25c4ec05cfb5b26d588ca999ea6e45`. These references are the pack's flattened stills. The live viewer adds timed light, chat and other runtime layers.

The local art folder contains `items_b02.blend`, `items-b-draft02.png`, five `*-compare02.jpg` sheets, the sticker proof and `draft-layers02/`. The original scene still has SHA-256 `52aa476230b42633b2c213457afa20b187d3edc93388bee78a2b674b84e817c5`. The final local OptiX exposure from the reopened revision took 18.59 seconds. Its measurements are in `roxy3d/qa-night/items-b-28nov/draft02/verify02.json` and `main-render.json`.

To reproduce, run [build_items_b02.py](build_items_b02.py) under background Blender with `-- build` and then `-- main`, using the disk and GPU checks above. With Pillow and NumPy in Python, run `--assemble --stickers` once to rasterize the live sticker phases, then `--assemble` to produce and verify the still and sheets. Draft 02 is ready for Claude's second review.

## Draft 03

29 Nov 2026 · Astra · Revision for Opus review

1. **Payphone.** Lowered the brightness and saturation of the folded blue-grey steel. At 1280 × 720 the hood roof measures 33.58 on the 0–255 luma scale, close to the midpoint of Draft 01 (15.65) and Draft 02 (49.03). The cyan glint still catches the lower left cheek. The satin faceplate measures **57.41**, compared with **187.47** on the illuminated TICKETS sign. Its linear luminance fell from 0.08419 to 0.04166, a **1.01-stop reduction** from Draft 02.
2. **J6.** Added a narrow shadow edge along the right side of the projector silhouette. It covers the sliver of the old pale print that showed through the cut. The previous print, title, sticker band and rim pixels are preserved outside this detail.
3. **Gnome.** Warmed the shirt V to cream under the blue lapels at all seven placements. The approved coat, hands, belt, boots, head and floor shadow retain their Draft 02 appearance.

**Measurements.** The values above are medians from the delivered still. Samples cover 33 bare faceplate pixels, 45 hood pixels and 105 pixels on the blank lit area inside the right end of TICKETS. Luma uses Rec. 709 weights on sRGB code values. The stop calculation uses the same weights after decoding sRGB to linear light. The sample polygons and results are in the local QA folder `qa-night/items-b-28nov/draft03/`.

**Pixel check.** All 907,815 pixels outside the Batch B rectangles matched the BOX-reduced `out10t/full.png` exactly. A second comparison against Draft 02 found only 906 changed pixels, all within the three revised item rectangles. The two gumball PNGs and eight menu-board PNGs match Draft 02 byte for byte. Comparison panel 3 uses `out10t/full@2x.png` at its native 3840 × 2160 resolution.

The local `items-b/` folder holds `items_b03.blend`, `items-b-draft03.png`, the payphone, J6 and gnome `*-compare03.jpg` sheets and `draft-layers03/`. The saved Draft 03 scene reopened and rendered in 18.43 seconds on the local RTX 3050. Draft 02's scene SHA-256 remains `cb0bd5b1f9b6a738dde9a29bf77e4f35cb8ab113ffd109bea176d71a7da0f971`. To reproduce, run [build_items_b03.py](build_items_b03.py) in background Blender with `-- build`, then `-- main`. Run the same script in Pillow/NumPy Python with `--assemble`. Claude's independent review of Draft 03 is pending.

## Batch C

29 Nov 2026 · Astra · Draft 01 for independent review

The fixed camera and lights come from Brief 104's frozen `lobby104/bundle104/bundle/pipe/scene.blend`. The still uses phase zero of `out10t/full.png`. The three-panel sheets use the November page audit, the selected ImageGen edit and the Blender layers over `out10t/full@2x.png`. The searchlight panel uses the wide audit capture because both lamps lie beyond the right edge of the skyline crop. The bridge sheet compares the same production frame before and after removal.

### References and design

- **City haze.** The DarkSky photographs show a warm patch of horizon light with a darker cloud silhouette above it. The report explains how urban lighting, low clouds and particles change the apparent brightness. I used several depths of amber air so the roof, the billboards and the apartment blocks interrupt the glow. [Ray Stinson's skyglow photographs](https://darksky.org/news/clouds-and-aurora-in-a-natural-setting/) · [DarkSky, environmental conditions and skyglow](https://darksky.org/app/uploads/2026/06/ALAN-State-of-the-Science-2026-EN.pdf)
- **Premiere beams.** Skytracker's installation photographs and oscillating xenon fixtures informed the small bright lens and slow sweep. The precipitation study's searchlight photographs show the effect of rain and mist on a shaft of light. The Blender volumes have a narrow aperture, radial falloff, slight divergence, broken density and finer vertical streaks. Both shafts originate at the original roof lenses. [Skytracker installations](https://skytrackerusa.com/) · [Fixture and sweep](https://skytrackerusa.com/faq/) · [Searchlights in precipitation](https://rmets.onlinelibrary.wiley.com/doi/full/10.1002/wea.4480)
- **Pigeons.** Cornell's perched and flying rock pigeons supplied the short bill, small head, slate breast, darker neck, paired wing bars, tail and pale underside. The ledge photograph supplied the clustered stance beside a bird lifting off. The takeoff study supplied the initial leg push before the first full downstroke. Each editable wing has folded, raised and driven shapes. At room size the head, tapered tail and switch from a low oval to a rising pair of wings read most clearly. The wing bars and feet are close-view details. [Cornell identification photographs](https://www.allaboutbirds.org/guide/Rock_pigeon/id) · [Ledge and takeoff photograph](https://www.swr.de/swraktuell/baden-wuerttemberg/ulm/drittes-taubenhaus-auf-parkhaus-in-ulm-eroeffnet-100.html) · [Heppner and Anderson, takeoff](https://digitalcommons.uri.edu/cels_past_depts_facpubs/78/)
- **TV window.** Maxi Cohen's night photographs show the cool cast of an unseen television escaping a domestic interior. The actual blue pane, mullion, pale lampshade and sill in the apartment audit crop determined the boundaries. A rectangular, animated light in Blender illuminates the shallow back wall, the gathered curtain on the right and the upper ceiling reveal. The exterior lamp shape and central mullion stay in front. [Maxi Cohen, *TV Nightscapes*](https://www.maxicohenstudio.com/tv-nightscapes)
- **Bridge removal.** For the pavement I used the cinema's own slab joints, periodic water, curb highlights and phase-zero rain. The exterior pavement photograph provided a visual check on how sharp reflections and dark wet concrete coexist. The reconstruction uses the ten disabled `B95 bridge board` meshes and matched Blender exposures of the sidewalk with and without their shadows and reflections. [Wet sidewalk at night](https://www.pexels.com/photo/wet-sidewalk-on-rainy-night-12384823/)

### ImageGen prompts

The built-in ImageGen tool received four fixed-camera production crops. The crops are listed as left, top, right, bottom on the 1920 × 1080 stage. The concept JPEGs are in the local QA folder. The haze generator added white letterboxing, which was trimmed for the sheet.

**Haze · (0, 0, 810, 192)**

> Edit this exact very wide fixed orthographic camera crop of a late-90s rainy cinema. Preserve the exact dimensions, framing, near roof with wet rings, billboards, camera and warm rectangles of the apartment windows. Show restrained urban sodium skyglow in the distant air around the dark buildings, based on photographs of low clouds scattering city light: uneven, broad amber umber pools with softer darker pockets, tapering toward the foreground roof silhouette with distance. The brightest value stays on lit windows. No dust sparkles, stars, sunrise, additional buildings or text. One cinematic still.

**Searchlights · (670, 0, 1340, 260)**

> Edit this exact fixed isometric crop. Keep the position, perspective, neon signage, billboards, windows, magenta weather and the two existing small dark roof fixtures (about 41% across and 68% down, 57% across and 89% down). From the left fixture fire a restrained cool silvery xenon premiere beam diagonally up LEFT. From the right fixture fire one diagonally up RIGHT. Each is a narrow shaft at the lens with a slightly divergent soft-edged cone in fine rain, gently stippled/uneven scattering. Keep everything else including lettering exactly as in the supplied image. No added lamps; no dramatic flares, broad white fans or third beam. One fixed-camera still.

**Pigeons · (420, 75, 600, 175)**

> Edit the same fixed isometric billboard close crop with the same roof, rain, shadows, and readable parts of the billboard art exactly as supplied. Add three very small perched urban rock pigeons standing on the thin sloping top metal edge at about 16%,26% and 78% across. Keep them small (about 5-7% of crop width for each bird). They have plump slate grey bodies, a smaller round head, folded wings with charcoal double wing bars and a tapered tail, feet gripping the edge. Subtle differences in pose; one looks back, two look across. Moody wet brownish metal edge light. No flying birds in this still, no bird closeup, no text additions.

**TV · (205, 409, 292, 498)**

> Edit this exact fixed isometric apartment-window crop. Keep its aperture, central dark mullion, brick, sill, exterior dog or pale shape and CAB lettering where they are. Inside the one blue window show a late-90s television reflecting soft, uneven powder blue light onto a softly folded sheer curtain on one side and a narrow pale ceiling reveal at the top. A brighter upper inside fold, dark edge falloff, muted blue. This is reflected light seen from the street, no visible television screen, added windows, people or new exterior light. Preserve framing exactly.

### Page layers and timing

Each position is measured from the top left of the 1920 × 1080 stage. The local `items-c/draft-layers/layers.json` gives the rectangles, cell sizes and playback order. PNGs with `@2x` have twice the pixel dimensions and the same stage placement.

| Item | Layers and placement | Playback |
|---|---|---|
| City haze | Bake `haze-base` into base/bg, `haze-lit_bg` into the lit fallback and `haze-lit_bg_dry` into the dry fallback, at (0, 0), 1920 × 220. The light-loop contribution stays separate. | Static. Retire the orange gradient when these background patches are present. |
| Searchlights | Add `beam-a` at (617, 0), 337 × 182, and `beam-b` at (1041, 0), 354 × 237. Roof anchors are (943.5, 176.2) and (1052.0, 230.5). The 5 × 5 atlases contain 25 ray-traced angles per lamp. Black contributes no light. | A sweeps -58° to -22° in 13 s. B sweeps +19° to +55° in 16 s and starts 5 s ahead. Reverse each sequence for a 26 s or 32 s round trip. Ease the angle between the extrema and blend adjacent frames. The two lights keep independent clocks. |
| Pigeons | `pigeon-1` through `pigeon-4` sit at the existing feet (448,153), (467,144), (561,97), (760,48). Each cell is 32 × 34 with its foot at (16,25). `pigeon-fly` has 10 columns of poses and four rows in perch order. The fourth bird sits on the second billboard. | Retain the bus-stop trigger, flight path, 140 ms stagger and original durations of 5.2, 5.7, 6.2 and 6.7 s. Play poses 0–4 across the first 180 ms, repeat poses 4–9 at 30 poses/s aloft, then return through 4–0 over the final 180 ms. |
| TV | `tv-flicker` at (234,433), 42 × 55 per cell. Fourteen RGBA pictures are arranged 7 × 2. Draw source-over behind the timed dog overlay so the curtain can shade as well as brighten. | Retain the 6.1 s page clock. Hold the fourteen exposures starting at 0, 6, 11, 19, 24, 31, 38, 45, 52, 61, 70, 78, 87 and 94 percent. |
| Bridge removal | `bridge-base` (shared by bg), `bridge-lit_bg`, `bridge-lit_bg_dry` and `bridge-full` replace (264,754), 204 × 216. The cleared RGBA parent is (297,797), 107 × 149. The two cleared RGBA slices are (303,805), 95 × 106, and (347,834), 51 × 105. | Static patch, with the original wet-light and foreground rain layers playing above the base. The cleared depth slices allow walkers to pass through the former board position. |

### Review checks

The delivered 1280 × 720 PNG differs from the BOX-reduced `out10t/full.png` at **26,161 pixels inside** the declared rectangles. All **710,088 outside pixels match exactly**. The baseline SHA-256 is `870a34d507d2ca534de092d9418d5674e315cf17da5d8de1a957750d4c281e99`. The final still was also inspected at 960 px wide.

For the sidewalk I reconstructed the original before frame from the lit background, the two sorted board slices and the original uncompressed phase-zero rain in `out10r_work/products/weather/f000.png`. The crop matched the delivered old full frame byte for byte at 1× and 2×. The after frame uses that same rain over the cleaned pavement. Only the board's lighting residual is transferred from the paired Blender renders. This verifies the rain in the review still. The running weather video and a moving walker through the former board position await page integration.

I re-read the exported atlases at both scales. Each lamp has 25 distinct cells. The pigeon atlas has 40 distinct cells, four rows of ten, with each row's first cell matching its perch PNG exactly. Airborne wings have clear margins on all sides. The TV has 14 distinct exposures and clean transparent borders. The smaller TV atlas runs from 89 to 113 in mean 8-bit RGB across its opaque interior. At 960 px the birds read primarily from their silhouette. The TV reads as a change in a single blue window.

The final local RTX 3050 exposures took **178.99 s** in total for the bridge pair (43.50 s), haze (12.29 s), 25 paired beam angles (74.13 s), ten four-bird poses (25.22 s) and fourteen TV exposures (23.85 s). Startup and assembly are excluded. The editable scene, still, five sheets and layers together occupy about 40.3 MiB under the live checkout's local `roxy3d/items-c/`.

To reproduce, run [build_items_c01.py](build_items_c01.py) with background Blender and `-- build`, then reopen the saved scene through the same script with each of `-- bridge`, `-- haze`, `-- beams`, `-- pigeons` and `-- tv`. Use the disk and GPU checks in the brief before each job. Run Pillow/NumPy Python with `--assemble`. The four selected concept JPEGs, original wide audit crop, render times and verification JSON live in `roxy3d/qa-night/items-c-29nov/`. If the audit crop needs to be recreated, assembly accepts `--audit-wide <1920x1080 audit PNG>`.

## Batch C draft 02

29 Nov 2026. Revised all three items flagged by Opus and took the optional skyline change. The four comparison sheets use the original page crops and selected ImageGen concepts, with new Blender panels from the 2× stage composite.

| Item | Change and check |
|---|---|
| Apartment TV | Two broad, curved voile folds catch a muted powder-blue CRT. The upper inside fold is brightest. In the displayed exposure of the exported 2× atlas, median 8-bit luma measures 89.13 in the pane interior, 62.05 at the jamb (30.4% darker) and 54.18 in the lower corner. The upper curtain shoulder measures RGB (146, 164, 178). All 14 exposures preserve the mullion and foreground lamp silhouette. |
| Pigeons | Re-shaded all four perches and all ten flight poses with rough slate feathers and darker heads and necks. Only warm billboard lamps and spill from their reflectors light the birds in these layers. At room size the folded backs, heads and tails give the birds their shape. The shaded third perch is the darkest. On bird four, median opaque-body luma fell from 143.64 to 89.37 and the 90th percentile from 177.70 to 135.26. |
| Searchlights | Broadened the outer shafts, feathered the upper third and added a small local glow at each lens. In the middle animation cell, at 35% of lens height above the top of the frame, full widths at half maximum grew from 9.75 to 17.50 stage px and from 13.50 to 23.75 stage px (1.79× and 1.76×). Both shafts reach zero at the top in that cell. Both retain 25 distinct angles, the 1.5° step and their original clocks. |
| City haze | Shaped the lower boundary of the distant sodium-lit cloud volume along the parapets. The near roofs and lit windows stand out against the amber cloud. A separate lateral taper softens the former vertical edge near x=305 in the 1280 frame. |
| Far sidewalk | All 14 approved bridge patches at 1× and 2× are byte-identical to draft 01. The former board area in the delivered 720p still also matches draft 01 pixel for pixel. |

The 1280 × 720 still differs from the BOX-reduced out10t/full.png at **20,228 pixels inside** the declared rectangles and **0 of 710,088 outside**. Source SHA-256 is `870a34d507d2ca534de092d9418d5674e315cf17da5d8de1a957750d4c281e99`. I checked the still at 960 px wide, the comparison sheets and the emitted atlases at both scales. Each fly-up row starts on its corresponding perch. Both scales have 40 distinct pigeon cells and 14 distinct TV cells.

The local live checkout holds `items_c02.blend`, `items-c-draft02.png`, four `*-compare02.jpg` sheets and `draft-layers02/layers.json` under `roxy3d/items-c/`. The stage rectangles and playback timings are listed under Batch C above. Draft 01's scene SHA-256 is `6906e58aa21f68a7cf01d53fc0c03e692c01ddf302df53c3206df5eeec5819e5`. Claude owns the page integration checks for beam B over the street marquee and for moving rain and a walker at the former board position.

To reproduce, use [build_items_c02.py](build_items_c02.py) with background Blender in this order: `-- build`, then `-- haze`, `-- beams`, `-- pigeons` and `-- tv`. Assemble with Pillow/NumPy Python and `--assemble`. Final RTX 3050 exposures took **133.20 s** total (haze 12.32 s, paired beams 89.28 s, pigeons 19.00 s, TV 12.60 s), excluding startup and assembly. The new art and layers occupy 40.8 MiB. Verification, measurements and render logs are in `roxy3d/qa-night/items-c-29nov/draft02/`.

## Batch D

29 Nov 2026. Draft 01 covers the auditorium phone, five floor-litter kinds, FLIPMYBURGER’s concession tray, the interval ices tray and the wearable paper glasses. The review still uses the 1920 × 1080 `qa11/cinema_draft_14.png`. The source for camera rotation and stage projection is `qa11/cinema_layout_14.json`. The orthographic camera is elevated 30° with a 45° azimuth. The sprite studio follows draft 14’s broad warm overhead seating pools and cool screen return. The lights-down exposure lowers the house key and keeps the screen return and the handset’s own light independent.

### Reference and model decisions

The initial image searches used the five item descriptions from the assignment. The page audit and the two auditorium art drafts supplied the setting. The following visual references informed the modeled parts.

| Item | References and translation into Blender |
|---|---|
| Phone | The late-1990s handset supplied the stub antenna, molded graphite casing, small screen, speaker grille and raised key rows. The night photographs informed the grip and light on the thumb pads. I used a cool display to preserve the existing texting cue, with separate soft spill reaching the lower face of any emote. [Science Museum Group, Nokia 6110](https://collection.sciencemuseumgroup.org.uk/objects/co8361924/nokia-6110-mobile-phone) · [Night phone portrait](https://unsplash.com/photos/person-looking-at-phone-in-dark-room-with-neon-light-FdYCZXpfXGI) · [Hand holding an illuminated handset](https://unsplash.com/photos/person-using-smartphone-camera-displaying-lights-nTSvjVD8n-c) |
| Litter | Popped pieces have a toasted center and pale irregular lobes. The tipped carton has a tapered, striped exterior, kraft interior and spilled flakes. The sideways cup has a rolled lid, band and bent straw. The wrapper has crimped ends and a folded fin seam. The ivory napkin folds back on itself. Four seeded variants per kind cover all twenty page variants. [Scoular’s butterfly popcorn photo](https://www.scoular.com/wp-content/uploads/2023/05/EB_SGGO_Popcorn-Brochure_web_230425.pdf) · [Graphic Packaging concession cartons, buckets, cups and lids](https://www.graphicpkg.com/custom-content/uploads/2023/11/concessions-product-line.pdf) · [Gold Medal serving supplies and straws](https://tandtcinema-us.com/wp-content/uploads/2022/12/Gold-Medal-Catalog-2022.pdf) · [Serv-Pak flow-wrap seals](https://www.serv-pak.com/guides/flow-wrap/) · [Tork two-ply folded napkin](https://www.torkglobal.com/US/en/product/napkins-tableware/refills/interfold-dispenser-napkins/800700) |
| Aisle vendor | A low walnut tray sits at the emote’s chest. The rear straps, side buckles, front lip and corner rivets belong to the carrier. The three blue lidded colas with yellow straws and two striped popcorn tubs stand separately, rear row first. The short straps keep the face visible at the page’s tray height. [Iowa Rotocast wearable carrier and harness](https://www.irpinc.com/products/hawker-elite) · [London Museum cinema usherette basket and carrying strap](https://www.londonmuseum.org.uk/collections/v/object-60663/basket/) · [Concession tubs and cold cups](https://www.graphicpkg.com/custom-content/uploads/2023/11/concessions-product-line.pdf) |
| Interval ices | The heavier oxblood chest box has buff carrying straps, brass fittings, an ivory rim and an outlined ICES inscription. Four small paper tubs sit in the insert. The strawberry stock tub lifts out at the page’s handoff point. A matching service tub, birch spoon and separate taste of strawberry support the existing hand-to-mouth action. [MAVtech Museum’s Frosty Jack tray](https://horowhenua.kete.net.nz/item/b1e802d2-835d-4fc3-ab44-fed56f658e9b) · [Former usherette’s account of straps, loads and aisles](https://www.edinburghmusicreview.com/blog/look-at-the-stars-life-as-an-usherette-in-the-60s) · [Paper ice cream tub and wooden spoon photos](https://www.haokelaopackaging.com/Content/upload/pdf/202336845/3oz-paper-ice-cream-tubs.pdf?rnd=642) |
| Cardboard 3-D glasses | A single die-cut ivory front has two actual openings, a shallow nose notch, folded temples and partially transparent acetate. Cyan is on picture left and red on picture right, following the page drawing. The fit model in the still has eyes behind both filters. [American Paper Optics filter colors](https://the3dmarket.com/products/anaglyph-electric) · [University of Arizona College of Optical Sciences, front and temple geometry](https://optics.arizona.edu/sites/default/files/2022-06/1_3D%20Pamphlet.pdf) |

### Comparison panels and ImageGen prompts

Panel 1 comes from headless Edge on a read-only loopback server in the live checkout, `auditorium.html?everyone=1&director=0&ctl=0` on port 18782. The audit still showed the seated room, but did not contain both tray events. A temporary review mount in the test browser displayed the page’s own phone CSS, litterImage outputs, VENDOR_TRAY SVG, interval-ices makeTray and wearGlasses drawing on the same dark matte. These are isolated captures of the actual drawings. The capture did not send a show command or create chatters. Panel 2 is the selected built-in ImageGen concept. Panel 3 comes from the reopened Blender scene’s transparent render, before downsampling to page size.

The five prompts shared this framing instruction:

> One centered product study for a subtle photoreal Blender miniature in a late-1990s purple-seat cinema. Plain solid near-black plum (#211e23) backdrop. Fixed orthographic camera elevated 30 degrees, looking down, broad soft house light from high picture left, restrained contrast, no outlines, no audience, no room, no captions or borders. Landscape 3:2 image, the complete subject within the middle 78% of the image, generous margins.

**Phone**

> A very small charcoal portrait handset held in two simplified cupped hands, facing us, leaning back slightly, its cool ice-blue lit rectangular screen illuminating only the inner thumb pads and creating a very restrained upward spill in the dark. Viewed mostly face-on, slight 3/4. Dark rounded casing, subtle speaker slit, solid screen without icons or letters. The hands disappear quickly into shadow below.

**Litter**

> A single group of five DISTINCT discarded concession objects on a dark carpet, ample gaps: top left a scatter of six irregular butter-ivory butterfly popcorn pieces, top middle one tipped-open red/cream striped tapered square carton spilling three kernels, top right one sideways white soda cup banded blue with white lid and bent straw; lower left one crinkled plum foil wrapper with bright wink at crimped edge; lower right a crumpled ivory paper napkin with distinct ridged folds. Deliberately equal importance, avoid overlapping. Objects clearly separated.

**Aisle vendor**

> A chest-worn cinema hawker tray ONLY, front edge almost horizontal with right side slightly receding. Shallow dark walnut/oxblood rectangular wood tray, aged brass low lip and corner rivets, harness attachments discreet, exactly THREE blue tapered paper colas with ivory lids, cream horizontal paper band and yellow straws in the back row, exactly TWO red/ivory vertically striped popcorn buckets filled with fluffy golden kernels in front filling gaps without obscuring colas. All five silhouettes readable. No branding or lettering. The cups occupy most of the tray.

**Interval ices**

> An old British cinema interval usherette tray, cropped to the tray and lower two tan straps rising diagonally inward with a gap in the middle. Rounded oxblood enamel chest box, ivory rolled rim, gold piping framing an ivory condensed serif 'ICES' on its front, top insert holding four distinct little cream paper ice-cream tubs some strawberry pink, some vanilla, one cocoa, rolled rims, small wooden spoons tucked at rear. Almost front-on, right side slightly receding. No vendor or costume, no poles. Show hardware and four tubs.

**Glasses**

> One classic pair of paper red/cyan anaglyph cinema glasses, front view slightly from above as if on a face. Die-cut warm ivory cardboard frame, two rectangular lenses with softly rounded corners, small nasal notch and narrow bridge. Picture LEFT lens translucent turquoise CYAN, picture RIGHT translucent cherry RED. Subtle board thickness, unprinted face and short folded temples glimpsed behind sides. No person, no logos. Broad essentially horizontal front, symmetrical and shallow.

### Page layers and placement

`items-d/draft-layers/layers.json` indexes straight-alpha PNGs at 1× and 2×. Each 2× cell has twice the listed pixel dimensions and the same logical anchor. Transparent padding belongs to its cell. Crop the cell before drawing. Lit and dark are separately rendered rows, in that order, except the dark-only phone. State selection, fades, busyness of the room, facing and events stay with the auditorium page.

| Sheet | 1× cell and layout | Page placement and order |
|---|---|---|
| phone | 29 × 29, one cell, dark | The handset housing center is at (14.5, 16.2) in the padded cell. Align it with the center of the old 7 × 10 outer phone box. Keep the existing left offset of −0.18 × emote width − 3 and top of −up − 11 for that old box. The glow and fingers travel with the phone in front of the chatter. Hide the whole sprite during the off phase. |
| litter-kernels / box / cup / wrapper / napkin | Each is 4 columns × 2 rows. Respective cell sizes are 28 × 13, 22 × 12, 18 × 9, 9 × 6 and 9 × 6. Columns are page variants 0–3. | Keep each kind’s existing fractional display width and height, multiplied by K × 2.6. The registration is (50%, 62%). Keep the seeded floor coordinate, flip and depthZ, including for the small paper and foil silhouettes. |
| vendor | 60 × 32, 7 columns × 2 rows | Draw the common tray, available colas 1–3, available popcorn 1–2, then the front lip, all in the same box. Width is max(20, emW × .95). Center it horizontally and set top to 4 − height. Remove the first remaining cell of the sold type. |
| ices | 65 × 45, 3 columns × 2 rows | Draw the loaded carrier with three permanent tubs, the removable strawberry tub, then the front lip. Left is −32.5 and top is −max(33, emH × .93). The removable tub sits at the original (29, 22) handoff point. |
| serving | 38 × 42, 3 columns × 2 rows | Separate tub, spoon and scoop. Keep the page’s (19, 29.3) serving origin, scale and handoff path. Translate/flip the spoon and scoop together. Drive scoop visibility with the event’s taste phase and keep its existing finger overlay. |
| glasses | 72 × 30, 1 column × 2 rows | Inside the emote box at left 17%, top 24%, width 66%. Keep the emote’s facing, scale and seated clipping, and the existing name hash for who wears them. |

The still uses one floor example of each litter kind, FLIPMYBURGER on the cross-aisle at (u 6.15, v 4.14), a phone at seat row F (u 6.1) and the glasses on an anonymous emote-sized fit model at row D (u 11.7). The foreground depth slices and diagonal seat-back cut come from draft 14. Mixing a phone cue with a house-up vendor in one still is intentional for this review. The interval ices tray is visible in its comparison and sheets.

**Moody draft 02.** Its red seats, warmer sconce pools and green screen-side carpet distinguish it from draft 14. The neutral sprites preserve the key from above, so their registrations and masks work in either look. If Moody is selected, I would give the dark paper undersides a faint burgundy return and the screen-facing edges a little more cool-green fill. The phone practical and the red/cyan filters already carry their own color.

### Verification and handoff

The delivered still matches draft 14 at all **2,068,495 pixels outside the placed rectangles**. Inside, 3,247 pixels changed. Source SHA-256 is `bcc0372fdeb8f7e7ca57c4725b1518a0b4b2e529cc803b8020e149ecfd5a8024`. I inspected the still at 960 px wide, the actual seat and aisle placements at native scale, and all five comparison sheets. The phone reads chiefly as the small blue display, and the two tiniest litter kinds read by silhouette and material color.

I reopened the twenty exported PNGs and checked cell dimensions, visible content, distinct variants and light levels. All **32 combinations** of the five sale items give distinct vendor images in each of the four scale/lighting combinations. Removing the sale tub from the ices tray changes only pixels under that tub. The 2× glasses have interior alpha of 178/255 for cyan and 186/255 for red, allowing eyes to show through. Mean lit/dark 8-bit luma of common substantial-alpha litter pixels was 152/55 for kernels, 85/24 for boxes, 134/47 for cups, 95/23 for wrappers and 178/64 for napkins.

The editable scene, five comparison JPEGs, auditorium still and runtime sheet candidates total **2.92 MiB** under the live checkout’s local `roxy3d/items-d/`. Reproduce with [build_items_d01.py](build_items_d01.py) in background Blender using `-- build`, `-- lit`, then `-- dark`. Each render reopens `items_d01.blend`. Use Pillow/NumPy Python with `--assemble` for the sheets and still. Final RTX 3050 exposures took **21.88 s lit and 24.35 s dark (46.23 s total)**, excluding startup and assembly. The original browser crops, selected ImageGen concepts, two review emote images, capture helper, timings and `verify.json` are in `roxy3d/qa-night/items-d-29nov/`. The two emote source assets are the public [FLIPMYBURGER](https://cdn.destiny.gg/4.68.0/emotes/69de32a6ee424.png) and [FeelsGoodMan](https://cdn.destiny.gg/4.68.0/emotes/665add4126d3f.png).

Claude’s independent comparison and the event checks on the integrated page follow this draft.

## Batch D draft 02

29 Nov 2026. Took all six art points from the independent review, including the optional litter polish. The five comparison sheets retain the original page drawings and ImageGen concepts. The glasses sheet shows both lighting states in the Blender panel.

| Item | Revision and check |
|---|---|
| Glasses, lights down | Added screen-lit transmission while retaining the lens alpha. On the exported 2× sheet the median cyan lens changes from RGB (0, 104, 122) lit to (0, 52, 65) dark. Red changes from (115, 0, 1) to (54, 0, 0). The dominant channels retain 50% and 47% of their lit values respectively. At 1× they retain 49.8% and 47%. The dark frame measures 101.6 in 8-bit luma. |
| Glasses, house lights up | Gave the die-cut front and temples their own warm ivory paper. The central bridge measures RGB (218, 199, 169), close to the review target of (215, 200, 170). Inspected the glasses on the fit head against draft 14 lit, draft 14 dim and Moody draft 02. |
| Aisle vendor | Gave the popcorn warm gold and amber folds and brought out the rolled brass front lip. At the same 2× crown sample, median RGB changed from (194, 171, 141) to (199, 122, 37). The neighboring cola lid measures (181, 168, 154). The front-lip sample rose from (84, 59, 33) to (128, 100, 61). The carrier and all three cola cells retain their original pixels. The still uses the page’s existing tray width and vertical anchor for Claude’s placement review. |
| Interval ices | Rebuilt the case as a rounded oxblood enamel shell with a raised back and a narrow rolled ivory front rim. A separate dark metal insert has four open wells and a recessed liner. Selling the strawberry tub reveals its well. The wider leather straps bend and twist around their sliders, with bound edges and brass fittings. Kept the ICES lettering and the separate serving tub, spoon and scoop. |
| Phone | Isolated the screen practical on the cupped hands and brought the thumbs forward. The keypad surround now reads as charcoal. At pixel (29, 36) in the 2× phone cell, draft 01 was RGB (25, 59, 77) and draft 02 is (21, 21, 20). The blue display and its face spill remain visible at room size. |
| Litter | Smoothed the foil folds and fin seam while retaining the crimped ends, and shifted the violet variant toward plum. The carton has a warmer kraft interior and slightly wider red ink stripes that retain more red after downsampling. The loose kernels, fallen cups and napkins match draft 01 byte for byte at both scales. |

**Verification.** Reopened the delivered 1920 × 1080 PNG and compared it to `qa11/cinema_draft_14.png` (SHA-256 `bcc0372fdeb8f7e7ca57c4725b1518a0b4b2e529cc803b8020e149ecfd5a8024`). There are **3,249 changed pixels inside the placed rectangles and 0 of 2,068,495 outside**. Inspected the wide still at 960 px, the five sheets and room-sized composites of the revised trays and glasses. Each combination of 1×/2× and lit/dark produces **32 distinct vendor stocks**. Removing the interval tub changes only pixels covered by its alpha: 130/121 pixels at 1× lit/dark and 444/412 at 2×. The serving sheets and layer index are byte-identical to draft 01.

**Page handoff.** The current `wearGlasses` mounts its drawing inside `w.em`. The parent receives the seated row’s brightness filter during fades and with the lights down (`auditorium.html`, rowLight and crowd-dark). For that nesting, use the lit glasses row and let the emote apply the lighting once. The dark row is for an independently composited overlay. This was checked in the page source. Claude owns the integrated page check and the vendor size/position adjustment.

**Files and reproduction.** The live checkout’s local `roxy3d/items-d/` holds `items-d-draft02.png`, `items_d02.blend`, five `*-compare02.jpg` sheets and the updated `draft-layers/`. The original scene still hashes to `03e27dddb28a393a0bc08c5589afdde7398257014c7eb1b19063f2bbb1217d5a`. Run [build_items_d02.py](build_items_d02.py) with background Blender using `-- build`, `-- lit` and `-- dark`, then with Pillow/NumPy Python using `--assemble`. The builder reopens draft 01 to create the new scene, stages the output, validates the stock and lens checks, then replaces the candidate sprites in the requested directory. Frames 1 and 2 in the saved scene select house-up and house-down lighting. Final RTX 3050 exposures took **22.08 s lit and 24.79 s dark (46.87 s total)**, excluding startup and assembly. The new art plus the current sheets occupies 3.02 MiB. Measurements and logs are in `roxy3d/qa-night/items-d-29nov/draft02/`.

## Production 01

29 Nov 2026. The approved B03 and C02 scenes supplied seven background Cycles/OptiX passes. The fixture and alternate-menu exposures used 384 samples at 3x. The paired bridge exposures used 512 samples at 2x. Haze and beam angles used 128 at 2x, pigeons used 168 at 3x and TV frames used 200 at 3x. The exports retain the production camera, holdouts, source-specific lighting, stage placements and both display densities.

| Pass | Render time, seconds |
|---|---:|
| Fixtures, then alternate menus | 44.31 + 25.46 |
| Bridge, both exposures | 124.66 |
| City haze | 24.16 |
| Searchlights, 25 paired angles | 245.78 |
| Pigeons, ten four-bird poses | 44.89 |
| TV, fourteen frames | 29.41 |

The staged and branch copies of `roxy3d/out10titems/` contain 30 image pairs, a placement and animation manifest, and a SHA-256 index. Both copies match byte for byte. Every image decoded to its declared dimensions. The index covers the 60 PNGs and the manifest. Its own SHA-256 is `a94f1c41a090f762562d8fbd8666ea6e815671731a7416f135e64757a6cab6e3`.

The J6 print accepts the original six live date stickers. Each menu has two print states. Each of seven gnome locations has its own lit body and contact shadow for the live NiceMeMe head. Each beam has a separate 5 x 5 additive atlas. The pigeon sheet has four rows of ten poses and the TV atlas has two rows of seven frames. The bridge pack contains the base and three fallback patches, plus empty replacements for the whole occluder and its two slices. The original and approved clean phase-zero plates provided two observations of the same additive rain. Recomposition matched both references pixel for pixel at each density.

The local owner still is `../standby/roxy3d/items-b/items-prod01-check.jpg`, 1280 x 720. On the native out10t/full.png composition, 55,260 pixels changed inside the item placements and zero changed outside before resizing and JPEG encoding. Rebuild with `build_items_production.py` for main, alternate, bridge, haze, beams, pigeons and tv, then run `export_lobby_items.py --assemble` with Pillow and NumPy.

## Wiring 01

29 Nov 2026. Both branch lobby pages load `shared/lobby-items.js` for out10t. A complete density must decode and match its manifest dimensions before the page switches drawings. The original poster stack still applies six date stickers at three-minute boundaries. The two menu prints change every 20 seconds and are clipped to the original snack-wall slices. The gnome uses the spot's own body under the live NiceMeMe head, with the existing 45-second choice and wide-shot hold. The payphone and gumball keep depth keys 1792 and 2343.

The city atmosphere sits behind the animated layers. The 25 beam angles crossfade on the original 13- and 16-second half-sweeps. Beam B draws at 3200, above the marquee's highest measured layer at 3191. The four pigeon rows follow the existing staggered bus-stop flight and return to their own perches. The apartment TV cycles through fourteen curtain exposures in 6.1 seconds. The bridge patch follows the background when the light loop falls back to a lit plate. Its original occluders and electronic text return with `?bridge=1`. Rain and walkers draw above the patch.

The package inventory found all 62 pack files against the full asset checkout. Both shared-script trees are copied by the existing builders. Both pages' five inline scripts and the new helper passed JavaScript syntax checks. The production still and the six owner screenshots are local review files in `../standby/roxy3d/items-b/`.

**Completed before the stop.** The isolated server used its own room state on port 18786. The owner's relay on 18765 refused connections. A temporary read-only relay on 18784 forwarded genuine messages from the same public Destiny.gg socket used by the hosted cinema. The wide capture counted 29 real walkers. In the instrumented lobby, browser hit testing placed one real chatter behind and ahead of the payphone (1768 and 1816 against 1792), behind and ahead of the gnome (2456 and 2504 against 2480), and above the cleared sidewalk (2753 against 0). The rain video advanced. Across 48 decoded foreground-rain frames, 308 pixels in the former panel area changed by more than four gray levels.

The checks exercised all six J6 sticker states, both states of both menus, and all five gnome spots enabled by this out10t layout. Both beam pairs changed angles and blend weights, and the apartment TV changed frames. The bus stop triggered the pigeon flight and the sprites returned to their perch cells. An earlier isolated pass observed airborne wing cells. The branch pages loaded both sprite densities across the two tests. The bridge override restored the board. A deliberately missing manifest (HTTP 404) restored the native fixture, menu, poster and beam drawings. The six completed 1280 x 720 JPEGs use the suffixes wide, payphone, j6, counter, skyline and bridge.

**Stopped at the owner's request.** The intercepted screenshot page logged Edge local-network-access errors for its direct browser socket. The room server continued receiving genuine chat. The separate unmodified-page run did not produce its final clean-console or four-bird cycle report before the stop. Those two checks remain unconfirmed on the unmodified pages. Further screenshots and browser checks were skipped. The earlier video was removed, and the owner canceled the recording deliverable.

## Batch D production

29 Nov 2026 (Astra). The approved D02 meshes now have separate exposures in the actual draft 15 room. The background Blender job opened `aud-moody/roxy_cinema_moody04.blend`, used its up04 and down04 light frames, and retained the room geometry for indirect illumination. The camera kept its production orientation. The phone used row F, the glasses row D, the vendor the cross aisle and the ices tray the service aisle. Floor pieces were exposed on the front floor and cross aisle, including the screen reflection there. These are representative light samples for moving props. The house plates were never rendered.

**A3 projection port.** A folded charcoal steel frame surrounds a rubber reveal, inclined optical pane and recessed projector lens. The separate model mounts at the back-wall cutaway at layout coordinates (7.1, 14.9, 580). Its finite volumetric throw opens onto the four corners of the screen. The on-light and beam store neutral alpha for the film to tint, with a black camera background during beam extraction. The frame and pane follow cinema port manufacturer references. [Specialty Theatre port construction](https://specialtytheatre.com.au/cinema-projection-ports/) and [Abrisa projection port windows](https://abrisatechnologies.com/application-notes/clearview-port-glass-windows/). The glazing angle and sightline use the [EDCF architectural projection guide](https://www.edcf.net/edcf_docs/EDCF_ABestPracticesGuide_Architecture_Projection.pdf).

**Pack.** `roxy3d/out10taud/` contains thirteen pairs of 1× and 2× PNG sheets. Each sheet has house-up first and house-down second. The twenty floor variants occupy five sheets. The vendor's tray, five sale items and front lip occupy seven columns. The ice tray, removable tub and lip use three, with a separate three-column sheet for the serving tub, spoon and scoop. The remaining sheets hold the phone with local screen bounce, glasses, port body, lit lens and shaft. Stage crops for body and lens are 50 × 49 at (535, 402). The beam crop is 958 × 477 at (535, 138).

**Production checks.** Checked each PNG's dimensions and populated cells at both densities. Compositing at each density and light state produced all 32 distinct vendor stocks and distinguishable stocked/sold ice trays. In both glasses sheets the median cyan green channel is 91 up and 50 down (55%), and the red channel is 143 up and 69 down (48%). Checked the 26 image hashes and manifest hash in both the branch and staged copies. SHA-256 of `checksums.json` is `e5d7a6dfb33c1c06531ac9d5cd89e3cf38ad77b4b8f14059011081ffa338c12b`.

**Reproduction.** Run `build_aud_item_layers.py` with background Blender and `-- lit` or `-- dark`, then `export_aud_item_layers.py --assemble` with Python, Pillow and NumPy. The 38 final exposures per state took 145.3 s up and 142.2 s down on the local RTX 3050, excluding startup, superseded exposures and assembly. The builder's `-- model` mode writes the editable A3 collection to the shared checkout at `roxy3d/items-d/projection_port15.blend`. Its source props are in `items_d02.blend`.

## Wiring D

29 Nov 2026 (Astra). Both auditorium pages select the pack only for draft 15. The helper decodes and checks a complete atlas density before switching artwork. A missing 2× sheet falls back to 1×. If neither density loads, phone, litter, trays, glasses and projector use the page drawings. Draft 14 takes its previous drawing path.

The page's house fade crossfades the two rendered rows. Glasses follow the emote's flip and seated lift. The face keeps its row-dependent brightness independently of the glasses. Phone visibility follows the original on/off timer. Litter keeps the seeded floor positions, depth and mop state. Vendor sales remove the sold cola or popcorn column, and the ices handoff keeps its movable spoon, scoop and tub. QA now includes the draft 15 vendor stock, glasses and interval-ices integration. The A3 shell stays visible with the film off. The lights-down film cue sets the brightness and RGB of the additive shaft and the lit lens. The existing beam switch and dust remain in place.

**Checked.** Node parsed the changed JS files and the three inline scripts in each page. A local module check exercised complete 2× loading, 1× recovery, native fallback after a missing sheet, and already-sold stock during an upgrade. The branch package inventory selected all 28 pack files against the staged art root. Running the whole inventory against the worktree alone stopped at its missing, unrelated fly-through video.

**Headless load.** One unmodified `auditorium.html?everyone=1` load ran at 1920 × 1080 on port 18786 with this worktree's port-specific room state. Port 18765 was offline. The temporary read-only relay on 18784 forwarded nine genuine public DGG chat messages to the page. All thirteen sheet definitions and the A3 beam mask were present. There were zero console errors, page exceptions or HTTP error responses. The brief load ended before any walkers appeared. The guarded Edge profile, server PID 31788 and relay PID 39792 were closed, and none of the three QA ports were listening afterward.

The final glasses exposure and tighter manifest validation were checked by pixel measurements, hashes and code checks after the single browser load. Event playback, final visual appearance and draft 14 were not separately browser-tested. The owner skipped screenshots and recording.
