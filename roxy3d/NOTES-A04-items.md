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
