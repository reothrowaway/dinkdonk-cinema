# Christmas lobby revision 09 · 6 Dec 2026

## Revision 09c production · 6 Dec 2026

[Assembled 1280×720 still](xmas/prod09/lobby-final.png) · [Production manifest](out10x9/manifest.json) · [Six SHA-256 receipts](xmas/prod09/pack-hashes.json) · [Motion, flash and seam checks](xmas/prod09/playback.json)

All 2,522 files passed a separate readback after staging. Counts including each checksum index are 2,206 in `out10x9`, 200 in `out10x9m`, 6 in `out10x9l`, 64 in `out10x9items`, 14 in `out10x9ps` and 32 in `out10x9poll`. Each pack lists its new, changed and byte-identical files. The four frozen revision 08 packs still match their original signed inventories.

The signed stage assembles within 0.388 mean RGB codes per channel of the native lit reference at stream size, including the independent switches. The 99th-percentile difference is 3/255. The 4K native wrap has RMS 0.089 and peak 2/255. The TV wrap peaks at 1/255. Both shipped VP9 loops decode to 144 frames at 24 fps and repeat their 48-frame cycles exactly at the comparison resolution. All 24 door, street, WC and menu checks passed. The reported still includes the page actors and outdoor snowfall. Its SHA-256 is `cd44f36281aaadd809a2cdf5dd1b25156d609a5c4db5bbae06d5d0db306fd3a0`.

The garage and EXIT share the street’s cold night light. The practical over the shutter draws 37.5 W, down from 75 W, and the lens emission is halved. Its warm lens and the EXIT lettering remain legible. The cutaway wall blocks warm spill from the lobby. The exterior face of the shared masonry changes to blue-gray at the end of the interior wall. A sample on the shutter went from RGB (107, 79, 47) in 09c to (71, 100, 142) in the canary. The interior reference stayed within two codes per channel. [Alley canary](xmas/prod09/east-canary-east.png) · [Full-room canary](xmas/prod09/east-canary-base.png)

The production scene hides the four train cars from the camera, shadows and indirect rays. The page draws the engine, two coaches and caboose on the fixed 1.05 m rail. The engine headlamp and the cars’ windows use emission strength 12. Each of the three car designs has 96 distinct headings at both resolutions, with a 46×44 logical cell and foot anchor (23, 29). The original west parcels and trunk preserve the reviewed 09c look. The reindeer, Santa, moving snowman and four breakable icicles also draw from separate sprites.

The preflight spans 576 frames at 24 fps and includes a complete train lap, Santa’s roof walk, the snowman hit, the falling icicles and outdoor snowfall. All 48 room lighting phases are distinct. At the wrap the largest channel difference is 2/255 and the RMS is 0.164/255. The largest area with an assembled frame-to-frame channel change above 51/255 is 0.45%. The dry interior test region had zero added snow pixels. [Full draft](xmas/prod09/cheap-full-length.mp4) · [Measurements](xmas/prod09/preflight.json)

The single paid launch returned 300 files with matching SHA-256 digests. The local editable master has the same digest as the scene rendered on the pod. No pods or network volumes remain. The rechecked rate is $0/h. Revision 09c cost $1.51 and brought the whole makeover to $3.91 against the $8 cap. [Native return](xmas/prod09/native-return.json) · [Editable production master](xmas/prod09/production.blend)

The cloud CRT and jukebox switch pairs differed by only one code. Their stored scene values are the off state. The independent switches use the production plan’s on strengths (CRT 0.32, pink 2.10, teal 1.40) and enable their practical lights for the on captures. Five focused 2× exposures use the same production file on the local CPU. The room loop and stage plates use the cloud return. Each shipped switch is the positive RGB difference between successive native exposures, split at foreground objects where needed.

### Production wiring for Claude

Select `out10x9` for the winter lobby. Resolve the marquee, portrait, TV/jukebox and poll folders from `brief104.layer_packs`, and the snack and bridge layers from `xmas.items_pack`. The current shared poll loader has a fixed `out10tpoll` root. Give it the selected manifest’s poll root when enabling these packs. Use the independent TV and jukebox layers once. Their lamps and tube emission are off in the base exposure.

Apply all 45 absolute moves and 23 obstacle boxes before allocating arrivals, seats or queues. The wet-floor sign’s shipped registration is already at its destination. Restore the bench seat and bench gnome. Use the 22 tree and parcel depth bands for the train and walkers. Start with five wrapped parcels and zero page-drawn gifts. The three delivery marks are available to Santa. Use the train, roof, snowman and icicle contracts under `xmas` and draw falling snow in the page. Put the first nutcracker behind the moving poll cloth while the poll is deployed.

The production tree hides 47.36% of register B’s clerk card at (8.20, 3.75) and 40.93% of its customer card at (8.20, 5.05). Use registers A and C for winter, or move B’s marks before opening it. Both roles at A and C have zero tree overlap. All 118 routed pairs passed in both directions. The normal layout still applies outside winter mode.

`tv_yule.png` is an 8-column, 6-row RGB atlas of 48 frames, row-major. The logical frame is 32×24 px. The `@2x` atlas uses 64×48 px per frame. Play at 24 fps and repeat the two-second cycle three times on the six-second room clock. Use the TL, TR, BR, BL quad in `tv_yule.screen_quad`.

STATUS: DONE-PACKS

## Revision 09c · 6 Dec 2026 · layout A

[1280×720 lobby still](xmas/rev09/lobby09c.png) · [revision 08 / ImageGen / Blender comparison](xmas/rev09/compare-lobby09c.jpg) · [labelled floor plan](xmas/rev09/floor-plan09c.png) · [editable Blender scene](xmas/rev09/lobby09c.blend)

The full fir moved from (12.80, 6.52) to **(10.00, 6.08)**. The extra 0.44 m toward concessions clears the end of the queue rope. The skirt, five wrapped parcels and 18 practical lights moved with it. The scene retains 09b’s native amber interior, cold street fill and surface fixes. Only the lowest outlying branch and ornament tips lift above the rolling stock. The new rail has a 1.05 m centreline radius about (9.99, 5.96). The dark track bed separates the brass rails and individual ties from the red carpet. The weather still adds falling snow to the Cycles exposure using the scene’s diffuse light pass. [Raw render](xmas/rev09/beauty09c.png)

### What the fixed camera sees

The locomotive, two green coaches and red caboose emerge on the right between the concessions and the bench. In twelve native Blender exposures, their lights travel across the open arc, disappear behind the cabinet, marquee and lower fir, and return. The display is partially hidden for part of each 18.85 s lap. At rail height, 70 of 360 real camera rays reach the centreline without hitting another surface, with a further 25 hitting clear storefront glazing first. Sampling the registered moving sprites against the tree, room and marquee slices gives at least half of one car visible at 169/360 angles and at least a tenth at 201/360. These measurements describe the rail surface and the taller cars respectively. [Native phase crops](xmas/rev09/layout09c/motion/) · [measurements and hashes](xmas/rev09/verification09c.json)

### Clearance and access

| Check | Result |
|---|---|
| Full lap, including heading quantization | Swept radius 1.14883 m. The outer envelope clears the rear rope by 10.24 mm, the bench by 61.83 mm and concessions by 196.17 mm. All 11 fixture tests pass. |
| Inside the loop | At the 0.2795 m car roof, the nearest low lamp clears by 2.0 mm, the nearest wrapped parcel by 18.3 mm and the skirt by 112.9 mm. Minimum clearance between cars is 16.0 mm including independent heading rounding. |
| Walkers | 118/118 labelled route pairs pass in both directions. All 34 public standing marks have an entrance round trip. The two ticket staff marks are behind the counter. The fir covers zero foreground pixels on all 36 standing cards. |
| Bench and tree interactions | Restore the bench seat at (11.90, 6.66) and the bench gnome at (12.20, 6.10). The sitter has a two-corner approach. The seated gnome is placed directly. Both cards clear the tree, as do the look and Santa cards. All 25 look offsets pass. No opaque gift pixels are hidden at the three new drop points. |
| Obstacle capacity | 23 of 24 boxes used: 12 for the measured tree and parcels, eight for the full car sweep and one each for the two nutcrackers and the relocated wet-floor sign. |

[Fixture measurements](xmas/rev09/layout09c/footprint.json) · [sweep, parcel hulls and individual sight lines](xmas/rev09/layout09c/sweep.json) · [route endpoints, both paths and card coverage](xmas/rev09/layout09c/routes.json)

### Wiring for Claude · layout A

The **09c sprite contract** is the current draft. Resolve its file paths relative to `xmas/rev09/`. The original 09 contract is archived in `sprite-contract09.json`. Merge the revised fields into the future winter manifest. Initialize from normal layout 3 after its normal furniture merges, then apply the 45 absolute `xmas.tree.moves` once. The existing frozen pack continues to describe revision 08. [Current contract](xmas/rev09/sprite-contract09c.json)

| Move kind | Page consumer |
|---|---|
| `treeFoot`, `treeLook`, `santaDelivery`, `giftMark` (new) | Absolute targets mirror `xmas.tree.tree/look/santa/gifts[index]`. Look (11.89, 5.55), Santa (11.57, 5.83), drops (11.03, 4.99), (11.52, 5.17), (11.40, 5.53). Use the direct fields for face, look and delivery. Keep five rendered parcels, zero page gifts at load. |
| `queueEntry`, `queueSlot`, `gateSlot` (new) | Patch `LAYOUTS[3].queueEntry`, `.slot(i)` and `.gateSlots[index]` before arrivals and rehydration. Keep 14 queue slots. Six positions change in the first row. Standing IDs 11–24 follow the queue. Use the obstacle-aware route for queue entry, advancement, counter and return journeys. |
| `snackSlot` (new) | Override each specified customer target by zero-based register and place in line when serving, advancing and restoring the snack queue. Register C uses (10.80, 4.78), (11.43, 4.80), (11.93, 5.06). Staff keep their register. |
| `hangout`, `standing` (new standing kind) | Update `HANGOUTS` and corresponding `SPOTS.lobby` group centres to (11.30, 7.50), (6.90, 6.20), (5.90, 8.37). Use radii 0.42, 0.42 and 0.27. Standing IDs 25–36 are one-based audit IDs. `group` and `member` are zero-based. Use their absolute `to` for the four ring positions per group. |
| `cat`, `janny`, `gnome`, `bench` | Apply each cat/janitor’s stored corners in spot-to-HUB order. Retain the normal index of each relocated spot. Restore the bench when `to` exists and restore the bench gnome if it was previously removed. Two other floor gnomes move. The sitter enters via (10.015, 8.275), (11.50, 7.01) and leaves in reverse order. |
| `clawLead` (new) | In the lane branch of the claw trip, replace (8.20, 6.60) with (5.59, 6.69), then follow `claw.way_in_uv` through (5.59, 7.31), (11.47, 7.30), (11.68, 8.52) to (12.32, 8.50). Reverse those waypoints to the new lead, then use `return_to` (8.00, 6.60). Merge only `way_in_uv` into the existing claw block. |
| `wetFloorSign` (new) | In `stepLobbyLife` shift the intermittently drawn sign from (10.20, 6.40) to (10.96, 8.36), including its fallback. Translate the registered `WET_SIGN.x/y` by (−72, +81.6) stage px, preserving its crop anchor, and set its floor z to 2932. Its new box is in the obstacle array. |

**Train and depth.** Set θ = −0.53 + 0.35t/1.05 − i·0.421/1.05 radians for car i in engine, coach, coach, caboose order. Put it at (9.99 + 1.05 cos θ, 5.96 + 1.05 sin θ). Use heading θ + π/2 and the nearest of 96 cells with wraparound. Cells are 46×44 stage px with anchor (23, 29). Project the car foot at rail height 2.87 px, order by its floor z, and draw guests in front of floor toys. Keep the track, contact shadow and light in the base exposure. Draw the cars as moving layers. Use the registered near-room and marquee pieces over them. The 22 tree depth bands reconstruct the relocated 266×344 parent cutout at (974, 571) pixel-for-pixel at 1× and 2×, including the parcels. Use either the parent for a flat preview or the bands for walking guests and the moving train.

**Review scope.** The renders and sprite checks ran locally. All 652 referenced images resolved, all 19 previous 09b review files matched their hashes and all 1,812 frozen fallback files passed SHA-256. Page wiring, live playback and production await Claude’s review and go.

## Revision 09b · 6 Dec 2026 · owner layout decision

The full-size tree and the bench, claw and east wall leave too little carpet for a railway around the skirt and its parcels. The review still keeps the existing test rail so the owner can judge the lighting and gift arrangement. The options below are drawn to the same scale. [Floor plan](xmas/rev09/train-layout09b.png) · [1280×720 still](xmas/rev09/lobby09b.png) · [lobby comparison](xmas/rev09/compare-lobby09b.jpg) · [raw Cycles exposure](xmas/rev09/beauty09b.png) · [editable scene](xmas/rev09/lobby09b.blend)

### Native light and surfaces

The room uses amber practicals behind the glass, warm transom and sconce emission, the existing A/B neon circuit in amber glass, merlot wool and warm wall finishes. On the street, area lights supply cool sky fill. Curb fixtures light the damp charcoal road and irregular strips of crushed snow between the four wheel tracks. The storefront panes transmit the room behind them. The roof sign and claw retain their own colors. Removing the old pink fascia finish and replacing the restroom parapet snow at its physical edge eliminated color left over from the earlier dressing.

These readings use the same regions as revision 09. The hue column is the HSV hue of the 09b median RGB, in degrees. The roadway includes small warm pools.

| Region | 09 raw RGB | 09b raw RGB | Viewer RGB | 09b hue |
|---|---|---|---|---|
| Interior | 123, 65, 38 | 101, 48, 23 | 100, 50, 31 | 19° |
| Concessions | 140, 92, 61 | 118, 65, 30 | 110, 59, 33 | 24° |
| Road | 75, 49, 53 | 70, 65, 68 | 61, 42, 37 | — |
| Roof | 78, 94, 150 | 75, 93, 150 | 105, 106, 143 | — |

The back-bar speckle is visible before weather. In a 263×129 Cycles crop, disabling the three 1,000 W snack action lights and three menu washes reduced pixels above 173 in all RGB channels from 3,609 to 1,252. With the old glass panels, menu-paper faces and miniature lens mesh also hidden, that reading fell to 1,062. The final set retires the snack floods, reduces the menu washes, uses satin metal and enamel on the cases, and lights golden kernels behind clear guards. The nutcrackers, globe and falling-ice actors retain their approved geometry.

The five parcels have individual ribbons and contrasting paper. The native fir and star emission and the floor bounce restore the glow. Using one fixed tree polygon and the same warm-highlight threshold gives 2,081 bright pixels in 09b, 1,346 in raw 09 and 1,305 in revision 08. The concession swag now has pendants 0.254–0.292 m across. The stars and flakes are 1.52 times their old width. Other changes are the longer static sill fringe, a cinched fabric sack and matte gray-brown reindeer. The twelve reindeer poses are distinct and have clear atlas borders. [Train and gifts](xmas/rev09/compare-item-train09b.jpg) · [baubles](xmas/rev09/compare-item-baubles09b.jpg) · [stars](xmas/rev09/compare-item-stars09b.jpg) · [roof party](xmas/rev09/compare-item-roof09b.jpg) · [sill ice](xmas/rev09/compare-item-icicle09b.jpg)

### Railway clearance and walker routes

The measured skirt occupies U 11.952–12.826 and V 5.851–6.947. The east wall at U 13 leaves 0.174 m beside it. The physical track and ties measure 0.184 m across, before allowing any clearance. Four parcels extend beyond U 12.95. The skirt also overlaps the bench footprint in plan. With the current rail centered at (12.45, 6.95), only 85 of 360 centerline samples have a clear camera ray past the fir, parcels, bench and claw. This counts claw glazing as an intervening surface. The ring misses the trunk. [Dimensions and sight lines](xmas/rev09/layout09b/fit.json)

| Test | Result |
|---|---|
| Existing 0.435 m test rail, new gifts | The measured car sweep is 0.54335 m in radius. The 22 obstacles pass 47/47 bidirectional checks. All 36 standing marks retain their previous access result. The removed sitter remains inaccessible. [Traces](xmas/rev09/layout09b/routes.json) |
| 1.05 m rail around this skirt and all five gifts | Center (12.79, 6.40). The outer sweep reaches U 13.95. The first gift-delivery route also fails. [Traces](xmas/rev09/layout09b/wide/routes.json) |
| Wrap around the bench, skirt and gifts together | The conservative outer footprint reaches U 13.164. The cat, janitor and standing mark 26 lose access. The claw approach still passes. [Traces](xmas/rev09/layout09b/wrap/routes.json) |

**A. Move the full tree west.** At a proposed foot of (10.00, 6.52), a 1.05 m rail around the current skirt and all five parcels clears the physical bench and claw. This preserves the full-size tree. The route preflight with the old marks shows what would need moving: the queue, four hangout targets, cat and janitor, and eight standing marks (17, 25, 26, 27, 29–32). The old removed bench seat becomes accessible. The look, Santa and delivery marks would also need to follow the display. The camera view and replacement marks need a new draft after selection. [Preflight](xmas/rev09/layout09b/option-a/routes.json)

**B. Keep the display in the bench-end bay.** Center a smaller fir at (12.45, 6.95), with the skirt and four small gifts inside a 0.60 m diameter. Lift or taper the low branches enough to expose the front of the 0.435 m rail. This retains the current rail sweep and claw approach. The revised silhouette, present spacing and visible arc would need a new draft after selection.

### Wiring and reproduction

The saved scene supplies the native materials, lights, view transform and HDR glare at any resolution. The review still adds one outside snowfall frame to its raw exposure. The flakes take their illumination from the scene's Cycles diffuse direct plus indirect passes. The dry-room sample is byte-identical to the raw render. The earlier revision 09 finish, subject grades and revision 08 receiver deltas do not enter 09b. [Checks and SHA-256 receipts](xmas/rev09/verification09b.json)

After layout and production approval, use this scene for the 2× base, lights-off exposure, phases, switched street and door states, and layer captures. Build the walkers' light_floor from the registered 18% floor receivers under the same rig. Render the mist illumination, catch, height and rim from this scene. Recut the tree and its depth bands with the selected parcels, then run deliveries, claw access and all standing marks again. The current 09 sprite contract describes the previous draft. The 09b reindeer sheet uses its existing 132×151 cell, anchor (66,118), eight columns and twelve frames. [1× atlas](xmas/rev09/deer09b/reindeer.png) · [2× atlas](xmas/rev09/deer09b/reindeer-atlas.png)

Scripts are in commit 715fbf45. All 1,812 frozen fallback files passed SHA-256. The draft ran on the local RTX 3050. Additional RunPod spend was $0, cumulative $2.41. Production awaits the owner's choice and Claude's go.

**09b handoff (superseded by layout A).**

## Earlier revision 09 submission

[Three-panel lobby comparison](xmas/rev09/compare-lobby09.jpg) · [1280×720 weather still](xmas/rev09/lobby09.png) · [editable Blender scene](xmas/rev09/lobby09.blend) · [viewer’s target](xmas/feedback/user-concept-6dec.png)

The draft uses the approved revision 08 camera and scene. The ticket counter, concessions and front glass have warm practicals. The carpet has an oxblood woven finish. Snow stays blue above the roofline, the roof sign keeps its cyan, and the entry spill ends at the near curb. The snowman stands on the near vehicle lane. The fine snowfall is one separate exposure for this still. The page supplies motion.

## Visual references and sheets

I started with Google Images queries using the eight subject phrases in the brief. Google’s results pages were inaccessible through the search tool, so I used the following photo and illustrated references. The full-room ImageGen edit used the viewer’s concept and the revision 08 still. Each prop has its own ImageGen study. The runtime art comes from the editable meshes.

| Piece | Reference detail adopted | Review |
|---|---|---|
| Nutcrackers | The narrow plinth, tall shako, bright cuffs and gold braid of a commercial two-meter soldier. [Christmas Tree Warehouse](https://christmastreewarehouse.co.uk/product/2m-red-and-gold-metal-nutcracker-soldier-commercial-christmas-display-prop/) | [Nutcrackers](xmas/rev09/compare-item-nutcracker09.jpg) |
| Train and parcels | A black steam boiler, short coupled cars, lit coach windows and cupola caboose on twin rails. The viewer’s image supplies the gift arrangement. [Lionel Christmas catalog](https://www.lionelstore.com/Catalogs/13christmas.pdf#page=16) | [Tree train](xmas/rev09/compare-item-train09.jpg) |
| Roof party | Forked antlers and traced harnesses give the reindeer a readable profile next to the sleigh’s curved runners. The viewer’s sack is open toward Santa. [Manchester Arndale installation](https://manchesterarndale.com/christmasdecorations/) | [Santa, reindeer and sleigh](xmas/rev09/compare-item-roof09.jpg) |
| Street snowman | Hand-rolled snow in an actual traffic lane. Three balls, a brimmed hat, scarf, carrot and twig arms make the breakup readable in silhouette. [Lexington street photograph](https://www.reddit.com/r/pics/comments/1qnhr4q/someone_built_a_snowman_in_the_middle_of_the_road/) | [Intact, hit and flat](xmas/rev09/compare-item-snowman09.jpg) |
| Icicles | Unequal clear tapers descend from the stone lintels, with a bright edge above the shop windows. [New York Community Board 1 façade photo, p. 8](https://manhattancb1.cityofnewyork.us/wp-content/uploads/board-meeting-presentations/2026/February-2026-PP.pdf#page=8) | [Ledge ice and shatter](xmas/rev09/compare-item-icicle09.jpg) |
| Snow globe | A low turned base, glass sphere, miniature fir and suspended snow grains under the ticket-counter lights. [Original Viennese Snowglobe Manufacture](https://schneekugel.at/?___store=en) | [Ticket-counter globe](xmas/rev09/compare-item-globe09.jpg) |
| Stars and flakes | Open five-point stars and branching six-arm snowflakes in warm-white outline, suspended on different wire lengths. [Commercial illuminated motifs](https://aachristmas.com/collections/snowflakes-and-stars) | [Corridor pendants](xmas/rev09/compare-item-stars09.jpg) |
| Back-bar ornaments | Red lacquer, reflective gold, small gold caps and warm miniature bulbs on a narrow run above the worktop. [Festive Lights commercial collection](https://festive-lights.com/products/connectpro-60cm-pre-lit-outdoor-christmas-wreath-with-gold-red-baubles) | [Concession baubles](xmas/rev09/compare-item-baubles09.jpg) |

## Light and registration

Measured median sRGB values below use identical stage regions in the unfiltered images. The road measurement follows the traveled strip. The roof region includes the new reindeer. The complete mask definitions and chroma readings are reproducible. [Measurements](xmas/rev09/verification.json) · [measurement code](winter09_verify.py)

| Region | Revision 08 | Revision 09 | Viewer target |
|---|---|---|---|
| Interior | 75, 54, 46 | 106, 50, 31 | 100, 50, 31 |
| Concessions | 87, 59, 44 | 124, 74, 50 | 110, 59, 33 |
| Road | 65, 42, 52 | 44, 43, 46 | 61, 42, 37 |
| Roof region | 73, 96, 153 | 78, 94, 150 | 105, 106, 143 |

The concessions remain brighter than the viewer’s bar. The roof group and cars are smaller than in the ImageGen room edit to preserve the scale of the doors and toy track. On the street the 90th-percentile channel spread falls from 86 to 12 of 255. For L4, use neutral blue-charcoal around #2c2b2e with small amber pools under lamps. For L6, sample the warm interior at the walker’s foot and retain the blue roof light. Judge with cinema filters off. The three existing staff/janitor cap sprites retain a readable white band and red crown over the new concessions.

The near upper restroom wall is bare to approximately x 410 in the still. The top of the ticket partition and the right run above the garage/exit are clear. Wreaths remain on the three theater doors. The marquee keeps its prior geometry, snow cap and blank faces. The single still contains the event actors for inspection. Production must expose the clear floor/roof beneath the actors and preserve the separate receiver and subject masks.

## Wiring for Claude

**File index.** Every sprite filename, 1×/2× variant, cell, anchor, direction, placement and cutout depth is in the review contract. File paths resolve relative to `roxy3d/xmas/rev09/`. The stage is 1920×1080. All dimensions below are logical pixels and all alpha is straight. Sheet indices are row-major. Draw at logical size when reading the doubled texture. [Machine-readable contract](xmas/rev09/sprite-contract.json) · [review hashes](xmas/rev09/review-sha256.json)

| Key | Files under `sprites/`, with a matching `@2x.png` | Placement and draw order |
|---|---|---|
| `xmas.train.cars` | `train-{engine,coach,caboose}-{00..15}.png`, each 46×36, anchor (23,29) | Place each car at its own arc-length sample on the floor, under walkers. Heading 00 points toward +u, 04 toward +v, 08 toward −u, 12 toward −v. Use the nearest of 16 tangent directions. |
| `xmas.tree.cutout` | `xmas_tree.png`, (1152,666), 245×325, and `tree-front-*.png` | Five wrapped parcels belong to the fir. For the moving train use the individual first-visible depth bands. Each band has its own rectangle and z in the contract. Their union rebuilds the parent pixel-for-pixel at both resolutions. Use the parent alone for a flat tree preview. |
| `occluders.corridor_standee_1` | `corridor_standee_1.png`, (1056,280), 86×208, z 1390 | Nutcracker foot (3.60,0.30). Replace the old rectangle and foreground cutout. |
| `occluders.corridor_standee_2` | `corridor_standee_2.png`, (1270,393), 90×202, z 1747 | Narrow nutcracker at (7.18,0.29). Native cutout alpha has zero overlap with every animated pose of all three theater doors. |
| `xmas.roof.reindeer` | `reindeer.png`, 12 cells, 132×151, anchor (66,118) | Feet (1554,109.5) and (1609.5,121.5). Loop at 8 fps with a different phase for the second animal. Bobbing head, moving ears and raised forehoof. |
| `xmas.roof.santa` | `santa-idle.png`, `santa-out.png`, `santa-back.png`, `santa-rummage.png`, 106×153, anchor (53,125) | Body scale follows the walkers. Roof-only stage path (1755,180) → (1740,135) → (1688,107) skirts the sleigh on its back side. Return along the reverse path. Walk at 19 px/s, 8 frames at 8 fps in each direction. Play the 8-frame rummage at the sack and idle between trips. |
| `xmas.snowman` | `snowman-intact.png`, `snowman-hit.png`, `snowman-flat.png`, 167×162, anchor (83,111) | Tile (5.4,11.0), stage foot (564,842), in the +u near lane. Draw intact on the road, trigger the ten-frame burst at 16 fps when the vehicle’s front reaches it, then draw flat beneath the vehicle. Restore on the next event cycle. |
| `xmas.icicles` | `icicle-1.png` through `icicle-4.png`, 16×44, anchor (8,3). Shared `shatter.png`, 8 cells, 100×88, anchor (50,42) | Hang on the west façade in front of the lintels. Drop vertically to the registered sidewalk point and play the 8 frames once at 16 fps. Keep the hanging copy hidden through impact and regrow from the root. |

**Train motion and depth.** `xmas.train.path` has center (12.45,6.95), radius 0.435 tiles and rail height 2.87 stage px. The engine advances 0.35 tiles/s. Each following car’s center trails by 0.393 tiles along the arc. At start, place the engine at angle −0.14 radians in the u,v plane. Decrease the angle with time. Place each center at (u + r cos θ, v + r sin θ) and choose heading θ − π/2. Keep the track in the base exposure. To composite, order overlapping car and tree pixels by the car foot’s `1000 + round(100*(u+v))` against the individual tree-band z values. Give guests precedence over floor toys. The claw, bench, near glass and other first-hit room geometry already hold out the tree and parcels. Apply the corresponding near-room cutouts over the train. Render the tree light and contact shadow into the base.

**Poll screen.** The first cutout preserves the existing poll selector’s filename stem. The taller hat extends above the old cardboard rectangle. Recut the base under the whole soldier. During lowering/raising, composite the overlapping part of the soldier behind the moving cloth and case. Retain any exposed hat or boots in the behind-screen pass. Suppress the walker-front duplicate while the screen is down, restore it once the cloth clears it, and keep soldier 2 visible. Reuse the poll timer and its reset handler. [Native door overlap checks](xmas/rev09/sprite-checks.json)

**Gifts, obstacles and paths.** At load draw the five baked parcels in the tree slice. Set `gifts_at_load` to zero, replacing the two initial page sprites. All three original apron marks remain available for Santa’s later deliveries at (12.95,7.60), (12.85,7.85) and (12.85,8.20). Each is reachable and has zero covered gift pixels against the registered foreground. The look spot is (12.75,4.60) and the Santa delivery spot is (12.75,8.40). [Runtime fields](xmas/rev09/sprite-contract.json)

Use the new `xmas.tree.obstacles` array directly. Its 22 boxes cover the measured fir and parcels in 12 strips, the full rolling-stock sweep in 8 strips, and both soldier plinths. The train’s maximum swept radius is 0.54335 m, including the coach’s outside corners. The rail and cars clear the bench, the claw and the east limit by 6.65 mm at their closest approach. The fir still overhangs the already-closed bench seat. The fir touches the VOYAGER footprint in plan but has zero intersections with its actual modeled surfaces. The five revision 08 NPC/standing moves remain active. Keep the bench sitter and bench gnome disabled, keep cat at (11.05,5.95) and janny at (10.95,5.65), and keep the hangout center at (10.25,5.65). [Measured footprint](xmas/rev09/footprint.json) · [surface intersections](xmas/rev09/standee-surface.json)

Set `claw.way_in_uv` to [(11.47,7.30), (11.68,8.52)]. Keep the play point (12.32,8.50). The actual page router passed the outward and return legs of all 47 checks, including 25 look-jitter samples, three deliveries, both NPCs, all four relocated hangout positions, three door approaches, queue, ticket service and the public bench-end standing spot (11.76,8.50). All 36 standing marks retain their revision 08 access result. The removed sitter remains unreachable. [Route traces](xmas/rev09/routes.json)

**Exterior event placement.** The sleigh, traces and sack are static roof details at stage feet (1714.5,168) and (1776,189). Draw roof actors above the roof, behind the sign and nearer vent silhouettes. The snowman’s u=5.4 clears the bus center 0.16, taxi center 9.73 and crossing around 9.5. Use the existing near-lane vehicle and draw its body over the flattened snow. The review still includes subtle contact shadows. In the page, follow each moving roof actor with a soft foot shadow and keep the road shadow below the snowman.

| Falling icicle | Root, stage px | Sidewalk impact, stage px |
|---|---|---|
| 1 | (102,310.5) | (102,478.36) |
| 2 | (159,354) | (159,506.86) |
| 3 | (241.5,399) | (241.5,548.11) |
| 4 | (288,429) | (288,571.36) |

The static sill ice remains on the ledge between those roots. For a drop, trigger the walker reaction at the landing point. Subtract the sprite’s projected root-to-tip length from its final falling root Y so the tip makes contact at the declared point. Use the shatter sheet’s own anchor at impact.

## Production handoff and checks

The reviewer gets one fixed-camera still, nine comparison sheets, the packed editable scene and 172 sprite/cutout PNGs across both resolutions. All 16 directions of each car are distinct. Every moving sheet has distinct intended poses and a transparent margin in every cell. Actor atlases use the room camera and incident colors and directions sampled at their marks. The full scene supplies the exact first-hit cutouts. [Sprite contract](xmas/rev09/sprite-contract.json) · [verification](xmas/rev09/verification.json)

After production approval, render a clean base with the review actors and the two soldiers camera-hidden. Include actor lighting only where the corresponding page layer can retain registration. Rebuild the phase minimum and additive loop from the new light, recut both foreground soldiers, door sheets, WC and street states, and recompute catch/height/rim/light. Compare the TV, jukebox, independent marquee, leader and poll patches with the new base in both switched states. Give changed patch families their revision 09 folders, update `brief104.layer_packs` and `xmas.items_pack`, and retain the Yule screen quad and phase clock. The current review covers stills, sprite frames, floor paths and depth. Live event timing, switched-state seams and the complete production loop await that gate.

All 1,812 frozen revision 08 files passed SHA-256 against the final receipts. Revision 09 rendered on the local RTX 3050. Additional RunPod spend was $0, cumulative makeover spend $2.41 of $8. C: had over 14 GiB free and weekly usage reached 90% before resetting to 0% at handoff.

Revision 09c and its current wiring contract are at the top of this file.

STATUS: REVIEW
