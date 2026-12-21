# City view layout · 20 Dec 2026 · queue 109

**Round 5, polish** — [Blue Hour](city109/50-blue-hour.png) · [Snowstorm](city109/51-snowstorm.png) ·
[Blizzard](city109/52-blizzard.png) · [0.08](city109/53-far.png) · [Wide check](city109/54-wide-pixel-diff.png) ·
[Blockout, draft and page](city109/55-compare.png).

**Round 5, passed re-review** — [Blue Hour](city109/42-blue-hour.png) · [Snowstorm](city109/43-snowstorm.png) ·
[Blizzard](city109/44-blizzard.png) · [0.08](city109/45-far.png) · [0.50](city109/46-mid-zoom.png) ·
[Wide check](city109/47-wide-pixel-diff.png) · [Three-way comparison](city109/48-compare.png).

**Round 5, first build** — [Blue Hour](city109/33-blue-hour.png) · [Snowstorm](city109/34-snowstorm.png) ·
[Blizzard](city109/35-blizzard.png) · [0.08](city109/36-far.png) · [0.50](city109/37-mid-zoom.png) ·
[Wide check](city109/38-wide-pixel-diff.png) · [Three-way comparison](city109/39-compare.png).

**Round 4, draft 2 selected** — [Five Christmas nights and the approved layout](city109/25-drafts-sheet.png) · [Drafts and build costs](#round-4--five-christmas-nights).

**Round 3, approved** — [0.14 labeled neighborhood](city109/13-neighborhood-labelled.png) ·
[0.08 slider limit](city109/12-neighborhood-far.png) · [wide pixel comparison](city109/14-wide-pixel-diff.png).

**Round 2, approved above the foreground** — [0.14 labeled districts](city109/10-districts-labelled.png) ·
[0.08 slider limit](city109/09-districts-far.png) · [wide pixel comparison](city109/11-wide-pixel-diff.png).

**Round 1, superseded** — [0.14 labeled view](city109/06-blockout-labelled.png) ·
[0.08 slider limit](city109/05-furthest.png) · [normal wide after switching off](city109/07-blockout-wide.png).
These 1920×1080 stills are local to the `standby-city` worktree. No styled draft, Blender work or promotion.

## What changed

On `city/view`, the camera in 70321000 supersedes the first pullback in 80132dd5.
Append `?everyone=1&room=lobby&cityblock=1&city=1` to `cinema-3d.html` on a QA server.
Add `&cityz=0.08` for the far limit. Leave out `city=1` for wide or use the Lobby card to return.
The panel can override URL defaults. Use the QA relay address in `&relay=host:port` as well as on the server.

- A one-line dynamic import in `cinema-3d.html` loads `shared/three-city.js` only with `cityblock=1`.
  Claude's concurrent bubble commit eb3d585a picked up the import. The module is still local and must
  accompany that hook when sharing the experiment. No commit by Astra. No camera, settings or art file edits.
- The module adds one instanced box mesh to the lobby. Below 0.995 zoom in the normal lobby rig it switches
  the static meshes to alternate triangle indices to omit the old hexagon, distant buildings and oversized
  rear shell. The dark box behind the sign stands in for the shorter auditorium roof. Wide restores the
  original indices and hides the mesh. The cut is specific to the p63 export. Inspect it again if the GLB changes.
- **One extra draw per visible lobby color pass**, 4,478 boxes × 12 triangles = **53,736 added triangles**.
  The original Static group went from 2,615,967 indexed triangles at wide to 2,518,367 in City view.
  That omits 97,600, a net reduction of 43,864 for these two pieces combined. Counts come from the
  loaded geometry. Zero city draws at wide. Buffers remain resident while the flag is on.

## Layout and references

The three requested Google Images searches returned inaccessible pages. I repeated “zoom out so more of
the city is visible”, “downtown movie theater at night aerial” and “isometric city block night snow” in
image search and used the following references.

- [Portland's historic downtown grid, p. 12](https://www.portland.gov/bps/planning/documents/skidmore-old-town-historic-district-design-guidelines-2016/download#page=12)
  and [the city's block comparisons, p. 34](https://www.portland.gov/sites/default/files/2019-07/central_city_plan_fundamental_dg_2001.pdf#page=34)
  give a compact 200-foot square divided into eight lots and longer blocks elsewhere. I used the proportions
  of these lots, with the GLB setting the scale. Typical blocks are 25.5 × 19.5 scene units with two rows
  of parcels and an alley. The 40 × 25.6 cinema block accommodates the roughly 13 × 9 lobby, the video rental,
  café, east neighbors, a rear service row and parking. The existing opposite workshops anchor the facing block.
- [Fox Theatre entrances and parking](https://www.313presents.com/fox-theatre/parking-directions) and
  [the district map](https://www.313presents.com/assets/doc/10039_Parking_Map_Update_9-22_v3-7ee0fe73ef.pdf#page=1)
  informed the side-street lots. [Woodward Avenue and Grand Circus Park from above](https://www.fox2detroit.com/mornings/tbt-grand-circus-park-in-1926)
  suggested an open space among taller buildings. Here the pocket park sits just behind the workshops.
- [NACTO's downtown two-way street](https://nacto.org/publication/urban-street-design-guide/streets/downtown-2-way-street/)
  and [lane widths](https://nacto.org/publication/urban-street-design-guide/street-design-elements/lane-width/)
  informed the bus route and narrower side streets. The avenue meets Walk_doors-3-asphalt at X −12 and 23,
  Z 10.6–13.5, height 0.0133195864. Both extensions share that plane and width. Side streets are 2.5 units
  and the east crossing is 3.6. A visible change from wet asphalt to flat color remains at the two joins.
- [Winter Night City](https://icograms.com/templates/741/winter-night-city) and [the Crest Theatre](https://crest.theater/)
  informed the mix of low storefronts, stepped flat roofs and distant towers. Gray shops stay low around the
  cinema. Blue mid-rises and violet towers mark the outer streets. Ochre is parking and green is park space.
  The boxes use flat face colors. No new windows, vehicles, snow, lights or textures.

## Checks and open issues

One muted headless Edge at a time, `everyone=1`, real DGG traffic through the scratch package relay
on 18784 and test server on 18783. The first server predated the slider and ignored `cityz`.
Restarting that test server loaded the corrected schema. The slider and return toggle both worked.
The owner services were left alone. All test processes stopped. No speed, OBS or flight tests.

1. [Current city without boxes](city109/01-today.png) and [first grid](city109/02-grid.png) show the
   original full-size speech covering the lobby at 0.14. The first grid used the existing two-bubble option.
   The standard-sized bubbles still overlap even with that limit. I left speech alone. During QA Claude
   added the separate fade in eb3d585a. Later captures show opacity 0 at 0.14 and 0.08 and 1 at wide.
   Chatter sprites compress to tiny marks and projected name tags are unreadable. The fade hides speech at city scale.
2. [Revised avenue](city109/03-avenue.png) has lower foreground shops and a clearer park and bus route.
   The labeled copy adds only screenshot callouts. The underlying frame had 55 people in the lobby renderer.
   No exposed hexagon or hanging skyline. The dark ends of the retained facades and the bright-to-flat
   street boundaries still need attention in a styled pass.
3. [Blizzard at 0.14](city109/04-blizzard.png) shows fog bands over the whole view and a conspicuous clear
   cutout at the lobby. The falling snow still has a small, visibly bounded footprint around the theater.
   The flake volume spans 30 × 26 units and the ordinary storm haze covers only a 30 × 7 strip.
   No separate outer weather border appeared. The post pass's distance haze fades out as camera Y rises
   from 28 to 40, so it cannot hide the grid perimeter at either tested City zoom.
4. Both zooms fill all four corners without visible clipping or exposed edges. At 0.08 the renderer reported
   56 people. Switching off restored the wide GLB and normal bubbles with 54 people. No script exceptions.
   External film data failed at `/dd/data.json` (502) and `/ext/img` returned 404 after a logo timeout.
   `node --check shared/three-city.js`, all five classic inline scripts and the seven PNG dimensions passed.

Await owner layout approval before a styled draft. Claude handles review and any commit.

## Round 2 · districts and quiet cinema street · 20 Dec 2026

The owner moved the main avenue away from the theater. In `shared/three-city.js` the two bus-stop street
extensions now use the same unmarked asphalt and 2.5-unit opening as the side streets beyond the intersections.
The wet tracks fade into that color over 4.55 units at each GLB end. The only dashed center line is on the
4.8-unit avenue at Z −38.25, two blocks behind the lobby. The original bus stop and traffic remain in place.

I took the Opus review points about sightlines, the three joins, seeded lots and the pixel check. I kept
the long blue row across from the cinema at its previous height and lowered nearby apartment buildings.
I split the slab behind the lobby into stepped shops, broke up the rear strip and matched the east service
roofs to their neighbors. The real shop windows still show. Only the residential blocks get extra street
space around them. The lobby art, camera, speech and one-line hook are unchanged from 1685f0e9.

- Downtown uses the projected horizontal position (X − Z) and depth (X + Z). Violet towers occupy merged
  lots beyond the new avenue with a plaza at the near end. Broad bases, narrow shafts, stepped shoulders
  and different crowns rise toward the upper right. The base and setback pattern follows
  [Toronto's tall-building guidelines](https://www.toronto.ca/city-government/planning-development/official-plan-guidelines/design-guidelines/tall-buildings/).
  The plaza draws on [New York's Seagram Building](https://www.architecturaldigest.com/gallery/what-makes-nycs-skyline-so-iconic).
- Toward the bottom, apartment courts give way to attached gables, then detached homes with paths,
  yards and trees. See the [Philadelphia Rowhouse Manual](https://www.phila.gov/documents/philadelphia-rowhouse-manual-a-practical-guide-for-homeowners/)
  and [Drexel's aerial housing reference](https://drexel.edu/news/archive/2023/May/machine-learning-urban-planning-energy-use).
  The owner's wording went to Google Images first. Direct access failed, so image search and the planning
  references supplied the examples.
- [First pass](city109/08-districts.png) and [its far view](city109/08-districts-far.png) exposed repeated
  lot widths and obscured trees. [Final unlabelled frame](city109/09-districts.png) varies the setbacks,
  lot widths, tree sizes and yard colors. Both final camera distances filled the frame with 55 people
  reported by the lobby renderer. No new traffic, lights, snow or window treatment. The material contrast
  between the real frontage and plain boxes remains visible.
- Three instanced meshes share one unlit material. The 3,759 boxes, 757 gables and 650 trees total
  **5,166 instances and 69,150 triangles** in three draws per visible lobby color pass. All transforms
  had positive volume. No speed tests. The original wide view submits none of the three.

### Wide pixel check

[Comparison](city109/11-wide-pixel-diff.png) · [reference](city109/qa97/wide-reference.png) ·
[mounted](city109/qa97/wide-mounted.png) · [restored](city109/qa97/wide-restored.png) ·
[difference mask](city109/qa97/wide-delta.png) · [counts](city109/qa97/wide-result.json).

I discarded an intercepted HTML test that blocked local chat and a nested test page that timed out.
The retained QA harness (`city109/qa97/wide5.cjs`) loaded the real page without the flag. In muted headless
Edge, a temporary in-memory callback at the end of the crowd draw held the timestamp and real actors fixed.
I captured the reference twice, added the query in the same document, called the real mount function and
redrew. I also switched the geometry to City and back at the fixed camera to check index restoration.
The separate real slider run checked the camera's return. The pixel test covers the 1920×1080 WebGL
canvas including people and snow. DOM overlays such as chat bubbles are outside that canvas.

With 56 people and 132 received messages, **97 of 2,073,600 pixels changed after mounting and 94 after
restoring**, by at most one 8-bit channel level. A repeat with no flag changed 106 RGB pixels. Variation was
already present before the crowd pass. All 432 ordered room submissions matched in each comparison,
including geometry, index references, draw ranges, materials, transforms and projection. The wide shot
looks unchanged within repeat-render variation. Exact byte equality was not achieved.

The retained district and wide checks logged no browser errors. `node --check shared/three-city.js` and
`git diff --check` passed. Muted Edge and both scratch services on 18783/18784 stopped. Local only for
Claude's review and the owner's layout decision.

## Round 3 · One neighborhood in the lower left

[Unlabeled 0.14](city109/12-neighborhood.png) · [Labeled 0.14](city109/13-neighborhood-labelled.png) ·
[0.08](city109/12-neighborhood-far.png). The owner clarified that the housing should occupy part of
the foreground. The lower center and right now continue the middle district's shops, parking, parks
and mid-rises. The tall buildings stay to the sides. The center below the lobby stays at three floors
or less. The existing camera, quiet bus-stop street, main avenue and lobby frontage are unchanged.

- In `shared/three-city.js`, the neighborhood has a seeded, irregular boundary. The 16 rolled blocks
  include eight detached, two row, three mixed, one walk-up and two parks. Five have a corner shop.
  The placement check found no adjacent repeats of a non-house type, even diagonally. Two builds
  produced identical transforms and colors.
- I took all six review points. The school and field sit below the lobby, the steeple and walk-ups
  to the left, and the grocery and gas station in the mixed city to the right. One U-shaped apartment
  court spans two parcels and replaces their dividing street. A second grid break wasn't needed.
  Ranch houses, duplexes, garages, rotated corner gables, variable setbacks, yards and trees share
  the original three meshes. The labels live on the still only.
- Layout references include the [USGS school aerial](https://www.usgs.gov/media/images/aerial-view-inspire-elementary-school),
  [Chicago courtyard housing](https://npgallery.nps.gov/GetAsset/d77d5810-f34c-4aa7-afce-fd6bb94a9ed3#page=101),
  [Philadelphia neighborhood shopping centers](https://www.phila.gov/media/20201021073950/PCPC.ShoppingCenters_Final.pdf#page=32)
  and [Maryland's fuel canopy and store plan](https://mdta.maryland.gov/sites/default/files/Files/MD_I-95_Travel_Plazas/Lease_and_Concession_Agreement_2012%20Part3.pdf#page=26).
- Compared the two generators with the old foreground omitted in both. All 2,032 retained instance
  transforms and colors matched `604eddea` exactly. The complete layout has 3,886 boxes, 134 gables and
  195 trees, or **4,215 instances and 53,286 triangles in three draws** per visible lobby color pass.
  All transforms had positive volume. Muted Edge showed 56 people from real chat at both zooms,
  covered every edge and returned to wide with the blockout hidden. No console errors in that run.

### Round 3 wide check

[Comparison](city109/14-wide-pixel-diff.png) · [reference](city109/qa97/r3/wide-reference.png) ·
[mounted](city109/qa97/r3/wide-mounted.png) · [restored](city109/qa97/r3/wide-restored.png) ·
[mask](city109/qa97/r3/wide-delta.png) · [counts](city109/qa97/r3/wide-result.json).

The first attempt rejected its reference. The retry waited for wide and captured at zoom 1 using
the Round 2 same-frame WebGL method above. With 57 people and 206 messages, all 452 ordered room
submissions matched. Of 2,073,600 pixels, 98 changed on mount and 85 after returning, with a maximum
channel change of 1/255. A second baseline draw changed 66 RGB pixels. No visible difference, though
the frames differ at the byte level. The retained run logged no browser errors. Syntax and diff checks
passed. QA processes stopped. This is a local layout draft for review, with no speed tests or commits.

## Round 4 · Five Christmas nights

[Numbered comparison](city109/25-drafts-sheet.png) · [Approved source](city109/12-neighborhood.png) ·
[Wide lighting reference](city109/cam/01-wide.png) · [Built-in ImageGen prompts](city109/qa97/round4-prompts.txt).
The following are relative implementation estimates for the page. No performance tests ran.

1. [Hearthlight](city109/20-draft-1-hearthlight.png) — Amber storefronts, streetlamps and copper reflections. Shared window textures and baked light pools are cheap. Matching the spill across corners and wet roads is the main work.
2. [Blue Hour](city109/21-draft-2-blue-hour.png) — Moonlit roofs, sparse traffic and warm porches. A shared cool palette and sparse window masks make this the lightest build. Snow shadows need variety to keep neighboring roofs distinct.
3. [Avenue Noir](city109/22-draft-3-avenue-noir.png) — Dark wet roads, teal offices and traffic on the avenue. Repeated cars and window strips are cheap. Moving reflections that follow cars through intersections cost more.
4. [Snow Globe](city109/23-draft-4-snow-globe.png) — Painted miniatures, sculpted snow and multicolor eaves. Shared roof caps and strings of bulbs can repeat. Fitting snow to the differing roof outlines takes more modeling.
5. [Whiteout](city109/24-draft-5-whiteout.png) — Snow squalls and hazy towers around a clear cinema. Distance tint is cheap. Layered flakes, light cones and drifting fog add overlapping transparent draws and need careful depth handling.

Each 1920×1080 draft starts from the same unlabelled 0.14 camera still on `city/view` at 14f1d039.
I fitted the generated frames to the source and placed the original lobby back at its native coordinates
because ImageGen redrew the small sign. All 49,861 pixels in the protected lobby area match the source in
each saved PNG. I dimmed Snow Globe's surrounding buildings in a second ImageGen pass after comparing
the thumbnails. There are no chat bubbles. Streets, districts and landmarks follow the approved layout.
ImageGen interprets individual rooflines, setbacks and some edge lots, particularly along the bottom.
Keep the Round 3 geometry as the authority for the build. No page, camera, Blender or layout edits.

### Winter photo references

The two Google Images queries for “how the final version would look” and “city view zoomed out city night snow”
were inaccessible directly. Image and web searches supplied the following photo references.

- [Chicago from above](https://www.pinterest.com/pin/474777985714156551/), [Minneapolis winter skyline](https://www.minneapolis.org/sports-minneapolis/media/) and [Michael Wolf's Chicago office windows](https://kultur-online.net/inhalt/michael-wolf-life-cities) informed the skyline, patchy office light and street grid.
- [Snowy shopfronts](https://treasurevalleyholidaylighting.com/services/commercial/), [Baltimore row houses](https://www.wmar2news.com/local/miracle-on-34th-street-lights-up-hampden) and [Utah homes](https://www.highstrungchristmaslights.com/utah) informed window spill and Christmas roof lights.
- [Stonington church](https://www.etsy.com/listing/527000889/snowy-st-marys-church-photograph), [Sunnyland Elementary in snow](https://www.flickr.com/photos/bellinghamschools/53470996904) and [a school at night](https://pleincoeur.cssds.gouv.qc.ca/wp-content/uploads/sites/37/2020/01/Le-Coeur-en-bref-Janvier-2020-compress%C3%A9-1.pdf#page=17) informed the steeple and school lighting.
- [Winter gas canopy](https://www.pexels.com/photo/illuminated-gas-station-at-night-in-winter-30831681/), [night store lot](https://unsplash.com/photos/convenience-store-at-night-with-cars-parked-outside-EDDQk2FgyWU) and [supermarket snowbanks](https://www.pexels.com/photo/piles-of-snow-on-parking-lot-near-supermarket-13687786/) informed the pools of light and plowed parking areas.
- [Snowy Central Park](https://steve-ember.pixels.com/featured/on-a-snowy-night-in-central-park-no-2-steve-ember.html), [quiet side street](https://www.pexels.com/photo/serene-snowy-night-on-a-quiet-street-30577910/) and [New York traffic in snow](https://www.wsj.com/articles/nyc-and-nj-take-heat-over-response-to-snowstorm-1542399963) informed the lamps, tracks and difference in traffic between streets.

## Round 5 · Blue Hour in the page · 21 Dec 2026

[Blockout, draft and page](city109/39-compare.png) · [Merged layout](city109/30-merged-layout.png) ·
[First lights](city109/31-first-light.png) · [Winter pass](city109/32-winter.png).

Built on `city/view` at 9e79b539, including main merge 4fc07e12. The only runtime change is
`shared/three-city.js`. The QA flag still calls `mountCity(room)`. The camera, toggle, live snow,
lighting, post, flight and auditorium code are unchanged. The pictures are local to this checkout.

- Kept the approved footprints, gables, homes and districts from 14f1d039. The generator check
  matched all original transforms except three temporary boxes over the live annex. Its own snowy
  roof now shows through. A narrow strip fills the west wall join. The city cut omits two leftover
  shop walls that poked through the lower roof at 0.50.
- One material shades the building faces, roofs, trees and ground. Window masks vary by floor, use
  and orientation. Roof lips, vents, porches, chimney stacks, red tower lamps, wet wheel tracks,
  streetlamp pools, parked cars and bare branches give the blocks scale. Sixteen moving cars share
  the box batch, eight each way on the long avenue behind the lobby. The side street keeps only its
  live traffic. No extra light sources, shadow passes, post effects or texture downloads.
- The flight rig extracts a cloud shell after the hall loads. At 0.08 the camera can be outside
  that sphere. The city draw hides it, refreshes the cut after the split and restores the original
  indices and shell visibility before returning. Wide and closer shots skip both changes.

### Geometry budget

| Per visible pass | Draws | Instances | Triangles |
|---|---:|---:|---:|
| Round 3 city | 3 | 4,215 | 53,286 |
| Blue Hour city | 4 | 9,126 | 121,580 |
| Extra snow in the existing snow pass | 1 | 36,000 | 72,000 |
| Blue Hour with snow | 5 | 45,126 | 193,580 |

The four batches are 8,646 boxes, 134 gables, 195 tiered firs and 151 bare trees. Counts are
geometry submissions before clipping. Extra flake quads use a second material and reject unused
flakes in the vertex shader. Density and travel follow the live weather. All five batches stay
hidden at wide and closer. Their buffers stay resident after mounting. No performance tests ran.

### Weather integration for Claude

The surface shader shares the lobby night and Blizzard uniforms and the wind-carved snow functions.
The live haze and Blizzard veil continue to cover the frame. The local flakes have a screen-size
floor, so they would form a bright rectangle around the lobby on pullback. The city draw scales
their gain down with zoom, restoring it immediately, and extends precipitation across the rest
of the view in the same pass.

The room currently exposes only `drawSnow()` for drawing that layer. On the first active city
snow draw the module temporarily wraps `renderer.render` to find the scene containing `Snowfall`,
then restores the function in a finally block. The extra mesh shares the live weights, wind,
time and gusts. This depends on the mesh name. For integration, expose `{scene, uniforms}` from
`snowfall()` through a `room.snowLayer` property so the module can bind directly. No camera
or settings changes are needed.

### Differences from the selected draft

The page follows Round 3 where ImageGen changed lots or rooflines. The window interiors, tree
silhouettes and roof equipment are simpler and repeat more. The draft has softer spill under
the trees and more uneven snow piles. At 0.50 the wet lobby asphalt still meets the cooler
cross street at a visible seam. The page also carries moving snow across the whole city.

### Merged-branch QA

Muted headless Edge at 1920×1080 with `?everyone=1` and the real relay on 18784, server on 18783.
The final page run showed 30 people in Snow, Snowstorm and Blizzard at 0.14, 28 at 0.08, 26 at
0.50 and 25 on return to wide. The pullback samples at 0.992, 0.90, 0.75, 0.605, 0.51, 0.337
and 0.229 showed a continuous reveal without a black band. The existing speech fade is visible
at 0.50. [The 0.51 WebGL frame](city109/qa97/r5/final-z0.51.png) shows the street without the
DOM layer. No browser errors in the retained runs. The page logger filtered existing ANGLE
`f_decodeMap` warnings.

[Fresh wide check](city109/38-wide-pixel-diff.png) · [Reference](city109/qa97/r5/wide-reference.png) ·
[Mounted](city109/qa97/r5/wide-mounted.png) · [Returned](city109/qa97/r5/wide-restored.png) ·
[Mask](city109/qa97/r5/wide-delta.png) · [Counts](city109/qa97/r5/wide-result.json).

Started from the merged page without the flag. In one frame with 24 real people, held time and
actors fixed, repeated the reference draw, mounted City, drew wide, exercised 0.08, then restored
wide. All 403 ordered room submissions matched in each wide comparison. Of 2,073,600 pixels,
50 changed on mount and 54 on return. A second unmodified draw changed 54. At 4× zoom one pixel
changed on return and two on the control repeat. The largest measured channel change in either
city comparison was 1/255. No visible difference, though exact pixel equality remains unverified.
Syntax and diff checks passed. QA Edge, server and relay stopped. No commits or promotion.

## Round 5 · Independent review fixes · 21 Dec 2026

Compared [the first build](city109/33-blue-hour.png) and [draft 2](city109/21-draft-2-blue-hour.png)
at 1920×1080. Took all ten requested changes from the Opus 5.5 review on `city/view` at f29d8dd4,
over 3ed40da4. Only `shared/three-city.js` changed at runtime. The live Snowstorm flakes, city camera,
toggle and lobby remain as supplied.

- [40, brick and window pass](city109/40-brick.png) separates pale snow caps from the roads and
  sidewalks. The asphalt and sidewalk base terms are roughly half their former linear values.
  Low buildings have dark red-brown brick, while the office towers keep cool blue-gray walls.
  Snow covers the ends of roof vents. A slight blue haze darkens the upper frame.
- [41, lamps and ground snow](city109/41-lamps.png) varies amber brightness within lit floors.
  A CPU estimate of both visible facade masks selected 28,415 of 56,137 panes, up from 12,526
  (2.27×). This counts the shader's on/off threshold before occlusion, blinds, distance filtering
  and glass shading. It is an estimate of window coverage across the layout.
- Cool-white lamp heads share the existing box batch. The instanced sidewalk, park and rink
  surfaces add light at the post locations, with reflections on wet lanes. The supermarket has
  a warm glass strip. The quiet street has no new traffic. Larger snowy firs frame the church.
  The final pass staggered the bare branch forks, spread out the park lights and shaded the snow
  beneath the trees.
- Blizzard lifts the ground toward blue-white across roads, sidewalks, parking and yards. The
  pump canopy shelters a darker patch with 30% of its normal warm spill. During the pullback,
  a soft band darkens nearby roofs and paving next to the wet street. It fades away by 0.14
  and gives way to white ground in Blizzard.

### Cost and layout check

The city went from 9,126 to 10,512 instances and from 121,580 to 144,856 triangles in the same
four draws. The revised counts are 10,032 boxes, 134 gables, 195 firs and 151 bare trees. All
non-lamp boxes and gables retained their transforms. The 462 additional lamp posts each use
three boxes. No new trees, materials, texture downloads, light sources or shadow passes.
Including the unchanged snowfall batch, the city submits 46,512 instances and 216,856 triangles
in five draws before clipping. At wide and closer all five stay hidden. No speed tests ran.

### Final page checks

Muted headless Edge with real chat on 18783/18784 showed 26 people in all five saved city views.
I checked the 1920×1080 page in [Snow](city109/42-blue-hour.png), [Snowstorm](city109/43-snowstorm.png)
and [Blizzard](city109/44-blizzard.png), plus [0.08](city109/45-far.png) and [0.50](city109/46-mid-zoom.png).
The camera returned to wide with the city hidden. Seven pullback samples from 0.992 to 0.229 showed
continuous coverage. [Three-way comparison](city109/48-compare.png). The intermediate lamp pass
triggered an ANGLE/D3D compiler retry. Rewriting the lane distance calculation cleared it.
The final run logged no browser errors.

As a focus check, I compared the cinema center (x 865–1050, y 470–600) with the city outside
the central block (x 700–1200, y 375–700). On an 8-bit luma scale the cinema peaked at 254 in
all three settings. The surrounding peaks were 229, 229 and 218 respectively. The 99.9th percentiles
were 221 vs 194 in Snow, 223 vs 197 in Snowstorm and 236 vs 193 in Blizzard.

The revised page still has more regular roofs, warmer window rows and simpler tree crowns than
the draft. At 0.50 the wet lobby street still changes surface at its ends, with less of a brightness
step. The full Blizzard veil subdues the remaining gas-station spill. The 30% setting applies to
the lighting before weather compositing.

[Wide proof](city109/47-wide-pixel-diff.png) · [Raw counts](city109/qa97/fix/wide-result.json) ·
[Layout and window check](city109/qa97/fix/layout.cjs). A fresh no-flag frame from f29d8dd4 with
24 people supplied the baseline. Repeated it with time and actors held fixed, mounted the city,
drew wide, visited 0.08 and restored wide. All 449 ordered room submissions matched. There were
52 differing pixels on mount and 43 on return, compared with 67 on an unmodified repeat. At 4×
one pixel changed on return and three on repeat. The largest channel change was 1/255. This is
within repeat variation, though exact byte equality remains unverified. Syntax and diff checks
passed. Test processes stopped. No commits or deployment. Ready for independent recheck.

## Round 5 · Polish · 21 Dec 2026

On `city/view` at 789a5923, over the passed build 18362b3c. The three requested refinements
are confined to `shared/three-city.js`. The [geometry check](city109/qa97/polish/geometry.cjs)
compared all 10,512 instance transforms and finish attributes with 18362b3c. They matched.

### Blizzard diagnosis for Claude

I captured the same 0.14 frame [before](city109/qa97/polish/control-pre.png) and
[after](city109/qa97/polish/control-post.png) the live Blizzard air draw on the approved build.
The diagonal first appears in the second capture. The exterior shader in `shared/three-snow.js`
projects surfaces onto the ground along the camera sightline. Its `north` mask darkens the sky
bounce behind the neon sign, while `farRoof` increases fog density toward the rear. Both ramps
continue across the eastern blocks beyond the lobby. The effect follows that projection across
the street, trees and roofs.

I left the live shader intact. Two depth-tested quads in the existing city snowfall draw return
scattered light over the exposed blocks. Buildings occlude the stronger low bank. The weaker high
bank covers the roofs and fades out over the set. Both disappear outside Blizzard. The original
36,000 flake seeds are preserved. Total city cost is still five draws with snow, now 46,514
instances and 216,860 submitted triangles. The snow base on city roads, sidewalks, yards and lots
is 10% brighter in linear light during Blizzard. If the live tint ever changes, revisit the
matching projection ramps in `extendSnow`. A future shared solution could limit the sign tint
to the neighborhood of the sign when the City camera is active and retire the two quads together.

### Caps and far windows

Lifted the red and green components of the blue roof light slightly more than blue to make
the snow paler. The multiplier applies to upward roof and cap faces only. Window and supermarket
glass emission ease from 100% at 0.10 to 82% at 0.08, leaving normal City zoom unchanged.
The approved lamp spacing, brickwork, layout, camera and live room files are unchanged.

### Polish checks

Muted headless Edge at 1920×1080 with real chat on 18783/18784 showed 23 people in all three
0.14 captures, 22 at 0.08 and 21 at 0.50 and on return to wide. The city hid again at wide.
[Comparison](city109/55-compare.png) · [Snow](city109/50-blue-hour.png) ·
[Snowstorm](city109/51-snowstorm.png) · [Blizzard](city109/52-blizzard.png) ·
[Far](city109/53-far.png) · [Mid](city109/qa97/polish/mid.png).

- Sampled 9×7 patches around 214 projected roof centers in 42 and 50. Mean 8-bit luma
  rose from 85.0 to 92.4 (+8.7%). The mean blue-minus-red difference fell from 56.5 to 53.5.
- Compared four adjacent strips across the diagonal using the same light ground pixels from the
  pre-veil capture as a mask. In order from rear to front, median 8-bit luma was 173/171/172/172
  before the air draw and 78/83/129/137 after. In the complete page with falling snow,
  [44](city109/44-blizzard.png) measured 79/86/130/138 and [52](city109/52-blizzard.png)
  measured 131/131/134/140. The abrupt step across the middle two strips fell from 44 to 3.
  Some gradual atmospheric falloff remains toward the skyline.

[Wide proof](city109/54-wide-pixel-diff.png) · [Raw counts](city109/qa97/polish/wide-result.json).
Fresh no-flag baseline with 21 real chatters. The same-frame test matched all 407 ordered room
submissions. Of 2,073,600 pixels, 106 changed on mount and 96 on return from 0.08. The largest
channel change was 1/255. An unmodified repeat varied at 107 pixels. Wide remained within that
variation, though exact equality was not established. The 4× check matched exactly. No browser
errors. Syntax and diff checks passed. QA Edge, relay and server stopped. Local only, no commits,
performance tests or deployment.

## Round 6 — Blue Hour street life — 21 Dec 2026

[Draft 2, Round 5 and Round 6](city109/68-compare.png) · [Avenue at one-second intervals](city109/69-traffic.png)

[Window pass](city109/60-windows.png) · [First traffic pass](city109/61-traffic.png) ·
[Snow](city109/62-city.png) · [Snowstorm](city109/63-snowstorm.png) · [Blizzard](city109/64-blizzard.png) ·
[0.08](city109/65-far.png) · [0.50](city109/66-mid.png) · [Wide proof](city109/67-wide-pixel-diff.png)

### References

The exact Google Images query was unavailable and the image search was rate limited.
I searched for each component and inspected the reference photos before building.
No external assets ship with the page.

- [Curtains in brick apartments](https://www.pexels.com/photo/cozy-apartment-windows-at-night-in-urban-setting-28776213/)
  and [uneven room lighting](https://www.pexels.com/photo/illuminated-apartments-in-residential-building-at-night-6178102/)
  informed the drawn blinds, interior variety and scattered dark windows.
- [Winter Manhattan](https://www.pexels.com/photo/snowy-night-in-manhattan-urban-winter-scene-30640275/),
  [overhead light pools](https://www.pexels.com/photo/aerial-night-view-of-urban-street-intersection-37481991/)
  and [snowy curb parking](https://www.pexels.com/photo/cars-parked-beside-a-snow-covered-road-during-night-time-11161956/)
  informed the poles, projecting arms and slushy reflections.
- [New York traffic from above](https://www.pexels.com/photo/traffic-on-avenue-in-new-york-city-usa-19712201/),
  [plow blade and beacon](https://www.pexels.com/photo/snowplow-clearing-snow-from-urban-street-29210013/)
  and [truck in snow](https://www.pexels.com/photo/truck-on-a-street-in-winter-19781481/) informed the
  lane spacing, bus roof and vehicle silhouettes.

### Implementation

Only `shared/three-city.js` changed at runtime. Checked on `city/view` at `42bad6f1`, including
Claude's first-toggle loader. No wiring changes needed. The city reads the loaded LivingWindows
atlas (warm room and curtain cells 0 and 6) and uses the lobby's linear lamp and amber colors.
Blinds, slow curtain motion, staggered two-second room changes, holiday bulbs, shop signs and
tower beacons share the district shader. Arms extend over the curb and soft halos surround the
lit heads. Light pools are shaded into sidewalks and wet streets. No light objects or shadows.

One additional instanced mesh carries signal heads, crosswalks, vehicle parts and road glows,
72 small anonymous pedestrians and smoke from 44 chimneys. Motion runs in the vertex shader.
The 144-second loop has 100 vehicle passes across four two-way roads, including buses, delivery
trucks and orange plows. Cars brake, wait and accelerate at the avenue signal. The quiet lobby
street gets no added through traffic. There are 16 curb cars and 141 parked in lots.
The traffic strip samples the page clock at 58.5421, 59.5440 and 60.5489 seconds.

| City geometry | Round 5 polish 3ada617b | Round 6 |
| --- | ---: | ---: |
| District draws | 4 | 5 |
| District instances | 10,512 | 13,926 |
| District triangles | 144,856 | 185,824 |
| Draws including city snow | 5 | 6 |
| Instances including city snow | 46,514 | 49,928 |
| Triangles including city snow | 216,860 | 257,828 |
| City draws at wide | 0 | 0 |

Counts are from geometry, including the unchanged single draw of 36,002 snow quads.
The extra 3,414 instances comprise 852 arms and 2,562 street details. Checked positive
determinants, preserved lot and building placement, tree and gable matrices and style seeds.
Sampling vehicle footprints at 1/30-second intervals over the loop caught a side-street
conflict. Moving the 34.25 street's second crossing 1.1 seconds earlier cleared all sampled
overlaps. [Local geometry check](city109/qa97/r6/geometry.cjs).

The page keeps the approved lots, more regular roof shapes and warmer lamps than draft 2.
Small walkers, smoke and blind slats are subtle at 0.14, especially in Blizzard. The lobby is
still the brightest landmark. The first-toggle check began with the city unloaded, used real
chat on 18783/18784 in muted headless Edge and reached all three snowfall presets at 0.14.
Inspected the pull-out at 0.992, 0.889, 0.752, 0.603, 0.500, 0.337 and 0.227. No black band
or visible jump in the sampled frames. City hidden again on return to 1.

[Wide results](city109/qa97/r6/wide-result.json) from a fresh page with 22 real chatters.
All 406 ordered room draws matched. Of 2,073,600 pixels at wide, 69 changed on mount and
67 on return from 0.08, by at most 1/255 per channel. An unchanged repeat varied at 62 pixels.
Wide looks unchanged, though exact pixel equality was not established. At 4× the return
matched exactly and the control repeat differed at one pixel. No console or page errors.
Syntax and diff checks passed. QA Edge, relay and server stopped. No performance tests,
commits or deployment.

## Round 6 — polish — 21 Dec 2026

[Snow at 0.14](city109/70-snow.png) · [Snow at 0.08](city109/71-far.png) ·
[Wide proof](city109/72-wide-pixel-diff.png)

Applied all three review points to `shared/three-city.js` on `city/view` at `12e5c843`
over `9d2799b7`. Claude's first-toggle loader in `cinema-3d.html` is unchanged.

- At 0.14, shops, apartments and houses with up to four window rows have a stable mix
  of occupied and dark panes. The selection uses the building seed, wall and pane coordinates,
  so it holds through camera motion. The existing slow changes continue in the remaining
  rooms. A CPU check of the mask on the two camera-facing walls selected 5,823 of 22,964
  eligible cells (25.4%) to stay dark. The others vary by ±15% with a mean multiplier of
  1.002. These are mask counts before occlusion and existing room schedules.
- Below 0.10 the lamp halo opacity and lit head intensity ease to half and window glow
  falls to 0.656 of the regular level, 20% below the previous 0.82. The soft halo falloff
  stays in place. Street pools, lamps and traffic keep their original settings at 0.14.
- The same curve fades moving vehicles and their reflections. Parked cars in the opaque
  batch lose projected area around their bases. The first check caught a residual value
  as the camera approached its target. The fade now finishes at 0.0805, when the displayed
  zoom rounds to 0.080. No camera edits or extra draws.

[Geometry and mask check](city109/qa97/r6polish/check.cjs) matched all instance matrices
and geometry attributes to `9d2799b7`. City totals including snowfall remain 6 draws,
49,928 instances and 257,828 triangles, with zero city draws at wide.

Real chat on 18783/18784 in muted headless Edge. The first-toggle run had 22 people at
0.14 and 23 at 0.08. Across 132 samples the fade decreased from 1 to 0 without reversing.
The city was hidden on return to wide. [Same-frame comparison](city109/qa97/r6polish/wide-result.json)
on a fresh page with 24 people matched all 449 ordered room draws. At 1920×1080, 50 pixels
changed on mount and 67 on return from 0.08. An unchanged repeat varied at 51 pixels.
At 4× both the repeat and return differed by three pixels. Peak difference was 1/255 per
channel, so exact pixel equality was not established. No browser errors. Syntax and diff checks
passed. QA browser, server and relay stopped. No performance tests, commits or deployment.

## Round 7 — skyline and signs — 21 Dec 2026

[Round 6 and Round 7](city109/89-compare.png) · [Snow 0.14](city109/82-snow.png) ·
[Towers at native size](city109/83-towers.png) · [0.08](city109/84-far.png) ·
[0.50](city109/85-mid.png) · [Snowstorm](city109/86-snowstorm.png) ·
[Blizzard](city109/87-blizzard.png) · [Wide proof](city109/88-wide-pixel-diff.png)

### Photo references

I tried the [owner's wording in Google Images](https://www.google.com/search?tbm=isch&q=more%20variety%20to%20the%20high%20rises%20on%20the%20top%20right%2C%20more%20street%20signs%2C%20more%20advert%20boards%2C%20all%20of%20this%20with%20the%20idea%20of%20it%20not%20looking%20to%20monotonous). The search page was
inaccessible and image search was rate limited. I used separate web searches and inspected
the photos below before building. All art in the page is local.

- [Midtown from above](https://www.pexels.com/photo/aerial-view-of-new-york-city-skyscrapers-at-night-29349609/)
  and [the Empire State Building at twilight](https://www.pexels.com/photo/empire-state-building-towering-over-skyscrapers-in-new-york-city-usa-4451511/)
  for dark and occupied floors, glowing setbacks and spires.
  [Rooftop tank](https://www.pexels.com/photo/new-york-rooftop-water-tower-in-black-and-white-29367056/)
  for the frame and tank proportions.
- [Street blades and one-way arrows](https://www.pexels.com/photo/street-names-boards-and-traffic-lights-20323932/),
  [stop sign](https://www.pexels.com/photo/a-stop-sign-in-the-street-13942479/),
  [shop neon](https://www.pexels.com/photo/window-of-shop-with-glowing-neon-signboards-6188078/)
  and [Chinatown shop fascias](https://www.pexels.com/photo/night-view-of-chinatown-street-in-new-york-city-30213798/)
  for scale, stacked signs, contrast and colors.
- [Rooftop billboard frames](https://billboardinsider.com/andy-goodman-on-rooftop-billboards/),
  [wall panels](https://www.pexels.com/photo/billboards-on-building-in-city-downtown-11252987/),
  [nighttime digital screens](https://www.pexels.com/photo/digital-billboards-on-buildings-and-traffic-on-the-street-at-night-in-new-york-city-ny-usa-24589196/)
  and [New York shelter panels](https://www.jcdecauxna.com/nyc-bus-shelter-advertising)
  for mounting, placement and illumination.

### Changes

Only runtime edit in `shared/three-city.js`, on `city/view` at `2b28a609`. Kept the
`mountCity(room)` entry point and Claude's page-load and shader warm-up path from `6a84e975`.

- [80](city109/80-skyline.png) replaces the repeated glass towers on the original 72 podiums.
  Seven profiles vary the width, depth, height, setbacks, materials and office grids of adjacent
  sites. Look for the pyramidal lantern, stepped crown, thin radio mast, water tank, glowing edge
  bands and the wide dark slab. Some offices go dark or light up across a floor. The street-level
  lobbies stay warm. Snow coverage, glazing bars, skylights and masonry piers vary the lower roofs
  and façades without changing their window schedules.
- [81](city109/81-signs.png) is the first sign pass. Sharpened the lettering afterwards, varied
  the artwork, and corrected the choice of intersection signs, which initially favored stop signs.
  There are 296 street-name blades, 239 traffic and parking panels, 79 projecting shop signs,
  72 lit shop fascias, 47 roof and wall ads and four shelter ads across the district. The largest
  two boards are by the avenue. At 0.14 the street signs read mainly by silhouette and color.
  At 0.5 the nearby blades have legible names. Small lettering disappears at the far stop.
- One local 1024×768 sRGB canvas atlas with mipmaps, approximately 4 MiB of GPU texture storage.
  It is drawn once with 48 tiles, including cinema lettering and original illustrations. The lobby's
  rotating poster feed can include cast portraits and real branding, so the city ads use fictional
  artwork. No new asset requests, lights, shadow maps or per-frame canvas updates.

| City geometry | Round 6 polish e49bb41b | Round 7 |
| --- | ---: | ---: |
| District draws | 5 | 6 |
| District instances | 13,926 | 15,486 |
| District triangles | 185,824 | 204,544 |
| Draws including city snow | 6 | 7 |
| Instances including city snow | 49,928 | 51,488 |
| Triangles including city snow | 257,828 | 276,548 |
| City draws at wide | 0 | 0 |

[Geometry check](city109/qa97/r7/check.cjs) counted 823 extra block details and 737 sign
instances. Positive determinants, original parcel positions, and matching matrices and attributes
for gables, trees and street life. Vehicle movements and the cinema's quiet side street are unchanged.

### Checks

Muted headless Edge with real chat on 18783/18784. On the normal URL the city was already built
and hidden at wide. It showed on toggle and was hidden again after the return. The three
snow settings at 0.14 had 26–29 people. Also checked 0.08 and 0.5. Inspected frames at
0.994, 0.898, 0.757, 0.604, 0.499, 0.336 and 0.229 through the pull-out. No visible jump
or black band in the samples. No timing or load tests.

[Wide data](city109/qa97/r7/wide-result.json) from a separate same-frame check with 28
people. Used `citypre=0` to capture a baseline before mounting, called `mountCity(room)`
on that frame, checked wide again, visited 0.08 and restored wide. All 432 ordered room
draws matched. Of 2,073,600 pixels, 67 changed after mount and 71 after return, versus
70 on an unchanged repeat. The peak difference was 1/255 per channel, so wide was visually
unchanged but exact equality was not established. Both 4× comparisons were pixel-identical.
No browser errors. Syntax and diff checks passed. QA Edge, relay and server stopped. No
commits or deployment.

## Round 7 — polish — 21 Dec 2026

[Snow at 0.14](city109/90-snow.png) · [Towers at native size](city109/91-towers.png) ·
[0.08](city109/92-far.png) · [Blizzard](city109/93-blizzard.png) ·
[Wide proof](city109/94-wide-pixel-diff.png)

Applied all six review points in `shared/three-city.js` on `city/view` at `6ded04a2` over
`6649ea0e`. No changes to the page, its loader or the lobby materials.

1. Reduced emission and saturation of ad faces and shop neon by 25% in linear light.
   Using the same screen regions in 82 and 90, 99th-percentile 8-bit luma fell from 192 to
   173 on the Dink Donk billboard and from 193 to 179 on the sound board. The cinema neon
   measured 221 in 90. These are rendered samples after grading, with different snow frames.
2. Signs share the building shader's night level, storm tint and distance falloff. Blizzard
   also lowers ink contrast and emissive output under the existing room veil. In 93 the
   corresponding two boards measured 161 and 144, with the cinema neon at 191.
3. Kept 4× anisotropy and made trilinear mip filtering explicit. Below 0.10 the LOD bias
   eases toward softer mip levels and text fades into its backing by the 0.08 stop.
4. Varied the height and snowy roof tint of 48 rowhouses. Each run of 12 has two small
   passages. The breaks are offset on opposite sides of the block. The [geometry check](city109/qa97/p7/check.cjs)
   found no overlapping adjacent gables. Counts including snow remain 7 city draws, 51,488
   instances and 276,548 triangles. Zero city draws at wide.
5. The suggested replacement [Comet Sound](https://www.cometsound.com/) is an audio
   company. Used **Dinkwave Sound** instead. A web check found no matching audio brand
   for that phrase. The check only covered public search results. Checked the other ad
   names and replaced commercial-looking labels with plain offers or descriptions.
   Matches included [Sun Up](https://malaysiabusinessgroup.com/products/beverages/item/sun-up-rtd-fruit-drink),
   [Midway Lanes](https://www.midwaylaneswi.com/), [Aurora Nights](https://auroranights.com/),
   [Ember Coffee](https://embercoffee.co/pages/about-us) and [Moon Radio](https://tunein.com/radio/Moon-Radio-s318942/).
   Kept the cinema's Dink Donk identity.
6. `mountCity` initializes the sign texture immediately. The lobby connects LivingWindows
   after the default city preload, so the city also watches for that mesh and initializes
   its shared atlas once the image is ready, including while wide. If already loaded, the
   atlas is initialized during mount. Verified both textures (1024×768 sign sheet and
   480×480 panes) had GPU handles matching their current versions at wide before the first
   toggle. The same two handles were reused at 0.14. No performance tests. The effect on
   the 66 ms first frame remains unmeasured.

Real chat on 18783/18784 in muted headless Edge. Checked the default preload path, all three
snow settings at 0.14, 0.08, 0.5 and return to wide. [Same-frame data](city109/qa97/p7/wide-result.json)
from a separate late mount with 24 people matched all 432 ordered room draws. At 1920×1080
there were 98 changed pixels on mount and 74 after return from 0.08, compared with 101 on
an unchanged repeat. At 4× both the repeat and return differed by two pixels. The largest
channel change was 1/255. Exact pixel equality was not established. No browser errors.
Syntax and diff checks passed. QA Edge, relay and server stopped. No commits or deployment.

## Round 8 – depth at city scale and a closed cinema – 21 Dec 2026

Started with [the owner's wording on Google Images](https://www.google.com/search?tbm=isch&q=the%20city%20still%20looks%20kinda%20blocky%20and%20low%20poly%2C%20research%20ways%20to%20make%20it%20look%20better%20without%20increasing%20the%20polygon%20count%20that%20much%2C%20also%20on%20this%20view%20the%20ceiling%20of%20the%20whole%20dinkdonk%20cinema%20needs%20to%20be%20covered%20so%20i'ts%20not%20a%20single%20cutout%20that%20stands%20out%20so%20much). The search page wasn't accessible here.
I inspected the winter photos linked below and checked the rendering references before editing.
Costs in this table describe the choices for this page.

| Reference | What reads at 0.14 and what it costs |
| --- | --- |
| [New York rooftops](https://www.pexels.com/photo/tall-multistage-buildings-in-dwelling-district-7078851/) | Group machinery and give parapets a light upper edge. Each projecting ledge or condenser costs one 12-triangle box. |
| [Winter skyline](https://www.pexels.com/photo/aerial-view-of-manhattan-skyline-in-winter-36293193/) | Distance compresses contrast. Kept the shared blue aerial perspective for roofs and signs without a second fog pass. |
| [Three.js city example](https://github.com/mrdoob/three.js/blob/dev/examples/webgpu_generator_city.html) and [procedural city on GitHub](https://github.com/jeromeetienne/threex.proceduralcity) | Reuse the building material and repeated window grid. Bay and floor masks add shader math without another texture or draw. |
| [The Neighbourhood, 80 Level](https://80.lv/articles/the-neighbourhood-planning-the-texturing-stage-for-a-modular-scene) | Repeated trim and tint variation separate modular walls. Use the existing floor seed for courses, sills and lintels at no geometry cost. |
| [Townscaper interview](https://www.gamedeveloper.com/game-platforms/how-townscaper-works-a-story-four-games-in-the-making) | Emphasize readable outlines at a distance. Spend triangles on projecting cornices and occasional awnings, filter narrow painted details to pixel width. |
| [Bevel shading](https://docs.blender.org/manual/en/4.5/render/shader_nodes/input/bevel.html) | A narrow cool edge suggests a rounded corner under this fixed light. One distance mask avoids extra vertices and normal sampling. |
| [GPU Gems on ambient occlusion](https://developer.nvidia.com/gpugems/gpugems/part-iii-materials/chapter-17-ambient-occlusion) | Approximate blocked light with wall gradients and feathered contact quads for equipment and footprints. Two triangles per stamp, one blended draw, no shadow buffer. |
| [Three.js normal map example](https://threejs.org/examples/webgl_materials_normalmap.html) and [bump maps](https://threejs.org/docs/pages/MeshStandardMaterial.html) | A relief texture would add sampling and lighting work for brick courses mostly below a pixel. Kept analytic shading and existing close-range brick detail. |
| [Interior mapping on the Three.js forum](https://discourse.threejs.org/t/interior-mapping-shader/38415) | Virtual rooms could add depth in close-up. At city scale the extra ray math and texture samples would compete with the approved animated room atlas, so kept that atlas. |

### Build and checks

[First district pass](city109/100-blocks.png) · [Snow 0.14](city109/101-snow.png) ·
[Block crops](city109/102-blocks.png) · [Cinema crop](city109/103-cinema.png) ·
[Roof 0.35](city109/104-roof035.png) · [Open lobby 0.5](city109/105-mid.png) ·
[Far 0.08](city109/106-far.png) · [Blizzard](city109/107-blizzard.png) ·
[Wide check](city109/108-wide-pixel-diff.png) · [Round 7 and 8](city109/109-compare.png).

Only `shared/three-city.js` changed at runtime. The district adds 925 projecting cornices,
141 awnings and 226 twin-fan units in the existing block batch. A height index keeps new
units clear of penthouses and vents. A separate batch of 5,551 soft contact quads anchors
buildings and equipment. Checked the first six batches against `13f37669` in Node.
All original instance matrices and finish seeds matched. No extra image assets.

The roof fills the cutaway up to the two signs and the front glass. Its 17 parts draw
together. The existing marquee projects past the lit fascia. A warm lantern, paired HVAC
boxes, three vents, a hatch, conduits, parapets and wind-carved snow sit above it.
The leading edge travels along the walls from 0.50 to 0.35. Fittings rise level once
the deck covers their footprint. The 0.5 stop hides the mesh within the camera's rounding
tolerance. No changes needed in the page, the GLB or the loader.

| City submissions at 0.14 | Draws | Instances | Triangles |
| --- | ---: | ---: | ---: |
| Round 7 district | 6 | 15,486 | 204,544 |
| Round 8 district including roof | 8 | 22,346 | 231,354 |
| Round 7 with city snow | 7 | 51,488 | 276,548 |
| Round 8 with city snow | 9 | 58,348 | 303,358 |

The increase is 26,810 triangles (+13.1% district, +9.7% including snow) and two draws.
Zero city submissions at wide. No performance pass during visual iteration. GPU time
against the 12.8 ms wide reference and preload time remain unmeasured.

Real chat and muted headless Edge on 18783/18784. The final default preload run had 28
people at 0.14, both atlases ready and reused, and no console or request errors. Checked
Snow, [Snowstorm](city109/qa97/r8/storm.png), Blizzard, 0.08, the roof at 0.35,
[the slide at 0.43](city109/qa97/r8/slide.png), 0.5 and return to wide. Fixed the first
preview's GLSL reserved name, the open gap over the doors and a sloping fan deck during
the slide. Confirmed the roof mesh is hidden at 0.5 and at wide.

[Same-frame late mount and return from 0.08](city109/qa97/r8/wide-result.json) matched
all 423 ordered room draws with 28 people. Of 2,073,600 pixels, 72 changed on mount and
100 on return, compared with 78 on an unchanged repeat. Peak channel difference was 1/255.
At 4× both the repeat and return differed by one pixel at 1/255. Exact pixel equality was
not established. Syntax and diff checks passed. QA processes stopped and relay scratch
removed. No commits or deployment.

## Round 8 fix – 21 Dec 2026

[Street study](city109/110-streets.png) · [Snow 0.14](city109/111-snow.png) ·
[Cinema 0.35](city109/112-cinema.png) · [Pull-out strip](city109/113-pull-out.png) ·
[Blocks at native size](city109/114-blocks.png) · [Blizzard](city109/115-blizzard.png) ·
[Wide check](city109/116-wide-pixel-diff.png).

Took all five review points in `shared/three-city.js` on top of `a7b35952`.

- At 1920×1080 and 0.14 a bay spans about 12 pixels. Paired light sills, frames and
  floor bands with dark reveals, alternating two- and three-bay piers with shaded
  returns. Strengthened the ambient shadow up from the base, shaded vertical corners,
  sharpened the snow lip against its gutter, added shadows under raised roof sections
  and varied the wall and roof tone together by up to 8%. The three crops use the
  same 664×417 pixels of frames 90, 101 and 111 without rescaling.
- Covered the rear wing with a snow deck, coping and three twin-fan units. The first
  cap was below the winter model's snow in places. Set the deck just above the 3.54
  high drifts and trimmed the remaining strip over the parking lot in the city index.
  The original sign, sleigh, spotlights and marquee stay in place.
- Replaced the luminous slats with red-brown brick, two rows of windows using the
  shared living-room atlas and a warm street band. The darker main roof carries a
  projection booth with twin ports and a vented return beside the skylight.
  In matching 0.35 regions of 104 and 112, mean linearized screenshot luminance fell
  about 33% on the side wall and 20% on exposed snow. The marquee sample changed by
  less than 2%. These are display samples with moving snow, not material measurements.
- The whole assembly now cross-fades from transparent at 0.48 to opaque at 0.38.
  Front fittings write depth before the decks. During the first 14% of opacity,
  a fine screen-space pattern eases in depth coverage for the later crowd pass.
  The pattern is visible at pixel scale in [early samples](city109/qa97/f8/early.png).
  Checked a normal pull-out and a QA pass that held each requested zoom for a frame,
  including 0.478 and 0.474. No sudden roof switch in the samples. Checked the return
  through 0.43 and the fully open 0.5 stop. No page or GLB edits.

| City submissions at 0.14 | Draws | Instances | Triangles |
| --- | ---: | ---: | ---: |
| Round 8 district | 8 | 22,346 | 231,354 |
| Fixed district | 8 | 22,788 | 232,348 |
| Round 8 with city snow | 9 | 58,348 | 303,358 |
| Fixed with city snow | 9 | 58,790 | 304,352 |

Added 431 contact quads and 11 box instances, 994 triangles and no draws over round 8.
The total district increase from round 7 is 13.6% and two draws. The reported 10.5 ms
GPU time was Claude's measurement of `a7b35952`. The fix has not been timed.

Muted headless Edge, real chat on 18783/18784, 16 people in the 0.14 Snow frame.
Checked both atlas handles at preload and after the toggle, all three snow settings,
0.08 and return to wide. No console or request errors. [Same-frame comparison](city109/qa97/f8/wide-result.json)
matched all 449 room draws. At 1920×1080, 51 pixels differed on mount, 82 on return
from 0.08 and 70 in an unchanged repeat. At 4× the repeat matched and two pixels
differed after return. Largest channel delta was 1/255. Exact pixel parity remains
unproven. Syntax, instance and diff checks passed. QA stopped and relay scratch removed.
No commits or deployment.

## Round 8 polish – 21 Dec 2026

[Snow 0.14](city109/120-snow.png) · [Cinema 0.35](city109/121-cinema.png) ·
[Pull-out strip](city109/122-pull-out.png) · [Wide check](city109/123-wide-pixel-diff.png).

Took all three re-review points in `shared/three-city.js` over `8f62ee2e`.

1. The shell draws first and fades in from 0.42 to 0.40. The skylight, HVAC, booth,
   parapets, equipment shadows and skylight spill follow from 0.40 to 0.39 against opaque
   snow. The lobby is fully open at 0.43. Checked [intermediate frames](city109/qa97/p8/in-between.png)
   with one frame held at each sample zoom and [the return](city109/qa97/p8/return.png)
   at the normal camera easing. No floating equipment over the interior.
2. Raised the cinema parapet lights and horizontal street band by 20% in the shader.
   Kept the surrounding windows and marquee brightness settings unchanged.
3. [Mid-rise detail](city109/qa97/p8/blocks.png) uses a thin dark ledge every two floors
   on 264 buildings and every three on 148. The 925 existing parapets use five exposed
   heights from 0.11 to 0.31. Their top edges, roof fixtures, signs and building footprints
   stay in place. Verified transforms and seed values against the committed version.

Counts held at 8 district draws, 22,788 instances and 232,348 triangles, or 9 draws,
58,790 instances and 304,352 triangles with city snow. The 10.56 ms GPU result was
Claude's measurement before polish. No new performance run.

Real chat in muted headless Edge on 18783/18784, 19 people in Snow at 0.14.
Checked the preloaded textures, all three snow settings, 0.08, the pull-out and
return to wide. No console or request errors. [Same-frame comparison](city109/qa97/p8/wide-result.json)
matched all 423 ordered room draws with 17 people. Of 2,073,600 wide pixels, 61
changed on mount, 96 after returning from 0.08 and 65 on an unchanged repeat.
The peak channel difference was 1/255. Both 4× comparisons were pixel-identical.
Syntax and diff checks passed. QA stopped, relay scratch removed. No commits or deployment.

## Round 9 — 21 Dec 2026

The [owner's screenshot](city109/owner/r8-street-mismatch.webp) showed the theater's
dark wet road ending in smooth pavement. Changed only the city renderer over
`83609dec`. The lobby, GLB, traffic schedules and approved layout stay as shipped.

- [First pass](city109/130-first.png) · [Snow at 0.35](city109/131-street.png) ·
  [Before and after](city109/132-compare.png) · [Open lobby at 0.5](city109/133-mid.png) ·
  [Districts at 0.14](city109/134-snow.png) · [Blizzard](city109/135-blizzard.png) ·
  [Wide comparison](city109/136-wide-pixel-diff.png).
- Measured the set road at x = −12 to 23, z = 10.6 to 13.5, y = 0.01332.
  Matched the world coordinates, grit, wet channels and broken slush from
  `street()` and `FINISH_asphalt` in `shared/three-lights.js`. The city uses
  shader detail for the salt and packed Blizzard ruts. Its reflections use local
  lamps and festoons instead of duplicating the lobby's moving car lights.
  The two track directions overlap at the junctions. The east crossing is wider.
  Wet lanes and tiled paving blend back to Blue Hour over 32 units beyond the
  nearest intersections, roughly one to one and a half blocks.
- The last sculpted snow piles end near x = −10.36 and 20.75. Overlapping
  tapered pieces start there, follow both curbs, turn at the sidewalk corners
  and shrink with distance. Reused three existing posts for the string lights.
  Reduced the first pass from 1,705 to 894 bank pieces. The close check also
  prompted a softer transition in grit and lamp spill at both joins.
- Removed 70 overlapping road strips. The final change adds 954 instances
  and 11,398 triangles net. The eight district draws now submit 23,742 instances
  and 243,746 triangles with the roof, or nine draws, 59,744 instances and
  315,750 triangles including city snow. No added draw calls, textures or passes.
  Extra shader work is local to the road network, paving and curb details.
  No GPU timing run. The older 10.56 ms result predates this change.
- Compared generated transforms and finishes to `83609dec`. All 12,919
  original non-road block instances matched, as did the original trees, gables,
  signs, roof parts, contacts and street life. No new vehicles or walkers.

Muted headless Edge on 18783/18784 with real chat, 22 people at 0.35 in Snow.
Checked all three Snowfall settings at 0.35, 0.5 and 0.14, plus 0.08 and the
return to wide. Both preloaded textures stayed resident. No console or request errors.
The [same-frame check](city109/qa97/r9/wide-result.json) with 25 people found
66 changed pixels on mount and 57 after returning from 0.08 out of 2,073,600,
versus 52 on an unchanged repeat. All 452 ordered room draws matched. Peak wide difference 1/255. At 4× the repeat matched exactly and two pixels changed by 1/255 on return.
Syntax and diff checks passed. QA stopped, relay scratch removed. No commits or deployment.

## Round 9 polish — 21 Dec 2026

[Owner framing at 0.35](city109/140-street.png) · [Snow at 0.14](city109/141-snow.png) ·
[Wide comparison](city109/142-wide-pixel-diff.png)

Took all three review points and the optional bank color adjustment in
`shared/three-city.js` over `dbebcc90`. The lobby and its materials are unchanged.

- From 0.20 down to 0.14 the wet lanes lose their grain, salt and narrow ruts.
  A broad sky reflection picks up the lobby road at each end. Lamp pools stay
  visible. The 0.14 shader skips the detailed lane calculation and still
  replaces wet pavement with snow in Blizzard. Bank crests flatten slightly,
  the noise on banks and sidewalks fades out and curb bulbs reach 40% emission.
- All 105 physical bulbs were already confined to the lobby street and its
  one-block extensions. The shared road shader repeated their reflections on
  every lane. The reflections now follow only the lit street.
- Bank width, height and wetness taper together on the last third of each
  outer approach. Their blend finishes at the near curb of the next junction.
  The farther banks have creamier tops, with the original color at the theater.
- The [geometry check](city109/qa97/p9/check.cjs) found 779 bank pieces, down
  from 894. All other instance transforms and finish seeds matched. This saves
  1,380 triangles with no new draws or textures. The district with the roof
  uses 8 draws, 23,627 instances and 242,366 triangles, or 9 draws, 59,629
  instances and 314,370 triangles including snow. Claude measured 10.9 ms GPU
  per frame on the previous commit. No new performance test.

Muted headless Edge with real chat on 18783/18784. Checked the camera at
0.08, 0.14, 0.16, 0.17, 0.18, 0.20, 0.35 and 0.5, all three snow settings at
0.14, 0.35 and 0.5, and the return to wide. After softening the sky reflection,
rechecked all three presets at 0.14 and Snow at 0.17, 0.20 and 0.35.
No console or request errors. [Same-frame comparison](city109/qa97/p9/wide-result.json)
with 35 people matched all 452 ordered room draws. At 1920×1080, 85 pixels
changed on mount, 91 on return from 0.08 and 73 on the unchanged repeat.
At 4× the repeat matched exactly and two pixels changed on return. The largest
channel difference was 1/255. Syntax and diff checks passed. QA stopped and
relay scratch removed. No commits or deployment.

## Round 10 — 21 Dec 2026

### Motion references

Started with the owner's wording in Google Images. Direct access was unavailable
and image search was rate limited. I inspected the publisher screenshots and
decoded frames from the Steam trailers locally. No reference media goes into the page.

- [SimCity 4 Deluxe](https://store.steampowered.com/app/24780/SimCity_4_Deluxe_Edition/)
  shows a night fairground with a single aircraft against the city, small groups
  near lit destinations and quieter gaps between them. The
  [Rush Hour gallery](https://www.mobygames.com/game/10518/simcity-4-rush-hour/screenshots/),
  [vehicle guide](https://strategywiki.org/wiki/SimCity_4%3A_Rush_Hour/U-Drive-It)
  and [traffic notes](https://www.sc4nam.com/docs/feature-guides/automata-plugins/)
  informed the mix of passenger and service vehicles. Put short groups on the
  avenue with pauses for the light. Leave the theater street to the lobby.
- [EA's SimCity gallery](https://www.ea.com/games/simcity/simcity) and
  [Ocean Quigley's day/night capture](https://www.youtube.com/watch?v=EfC4JOuUkI8)
  were references for silhouettes, traffic scale and distribution. The
  [After Dark screenshots and release trailer](https://store.steampowered.com/app/369150/Cities_Skylines__After_Dark/)
  show light pools, contrasting vehicle roofs, isolated taxis and small figures
  around stops at night. Use lit bus windows, yellow taxi markers, white forward
  light and short red returns to distinguish direction at stream size.
- [Rush Hour helicopter dispatch](https://sim.mastrosim.one/SimCity_4_Rush_Hour_Prima_Official_eGuide_edit-v2.pdf#page=467),
  [airport showcase](https://www.youtube.com/watch?v=YMk14r_rD_s) and
  [IGN's UFO gameplay](https://www.youtube.com/watch?v=jDHdgFK0zhE) informed
  the searchlight sweep and the approach, pause and departure. Our original
  teal glass and spun metal saucer visits the east park without affecting the town.
  The aircraft, vehicles, lamps and effects are procedural geometry and shading.

### Build and checks

[Street pass](city109/150-traffic.png) · [Sky pass](city109/151-sky.png) ·
[Snow at 0.14](city109/152-snow.png) · [Avenue at 0.35](city109/153-avenue.png) ·
[Forced saucer](city109/154-saucer.png) · [Blizzard](city109/155-blizzard.png) ·
[Wide comparison](city109/156-wide-pixel-diff.png) · [Plane crossing](city109/157-plane.png) ·
[Round 9 and Round 10](city109/158-compare.png)

- Only `shared/three-city.js` changed at runtime. The existing street batch now
  runs 154 vehicle trips over 144 seconds. Sedans and wagons have sloping glass,
  contrasting roofs, wheel hubs, paired lights and short reflected beams.
  Added yellow taxi markers, longer lit buses, box trucks, alternating patrol
  lights and a plow beacon. A [body overlap check](city109/qa97/r10/grid.cjs)
  sampled all 4,320 steps of the loop at 30 Hz and found no overlaps between
  moving city vehicle bodies. This excludes the separate lobby traffic.
- 122 city figures include 24 umbrellas and five skaters at the school rink.
  More people walk by the shops, church and park. There are 89 drifting steam
  sources, brighter tower beacons and nine projecting signs that briefly dim.
  No construction parcel was available for a crane without changing the layout.
- One more instanced draw handles three jets on different headings and schedules,
  navigation lamps, strobes, an occasional helicopter with a moving pool of light
  and the visitor. Jets use a compressed depth range above the buildings in the
  orthographic view. Snow still draws over them. Air traffic fades between 0.225
  and 0.32. The [plane strip](city109/157-plane.png) uses the same native crop
  of three actual frames at 7.815, 8.822 and 9.828 seconds of City view.
- A 600–900 second random countdown runs only in City view. When due it waits
  for zoom 0.16 or wider to show the park. The saucer approaches for seven
  seconds, hovers for five with a soft beam, then accelerates east. Use
  `?everyone=1&city=1&cityz=.14&ufo=1` for repeated checks. The [clock test](city109/qa97/r10/verify.cjs)
  advanced a simulated hour, including a hidden interval, and checked the forced
  cycle and projected clearance. The forced visit also ran in the page.
- Verified that the original block, tree, gable, sign, contact and roof transforms
  matched `e7d707c7`. The street batch grew from 2,567 to 3,684 instances.
  The aircraft batch uses 147 instances of a 96-triangle shape.

| At 0.14 | Draws | Instances | Triangles |
|---|---:|---:|---:|
| Round 9 polish, district | 8 | 23,627 | 242,366 |
| Round 10, district | 9 | 24,891 | 269,882 |
| Round 9 polish, including snow | 9 | 59,629 | 314,370 |
| Round 10, including snow | 10 | 60,893 | 341,886 |

Net +1 draw, +1,264 instances and +27,516 submitted triangles, with no new
textures, shadow maps or render targets. Animation uses the existing clock and
two scalar sky uniforms. The 10.9 ms GPU figure belongs to the previous version.
The finished uncapped timing remains for Claude.

Muted headless Edge with real chat on 18783/18784. Checked 0.08, 0.14, 0.35,
0.5, all three Snowfall settings, the first pull-out and return to wide. Both
preloaded textures stayed resident. The ordinary Snow shot had 42 people.
No console or request errors. [Same-frame comparison](city109/qa97/r10/wide-result.json)
with 40 people matched all 432 ordered room draws. At 1920×1080, 84 pixels
changed on mount, 66 on return from 0.08 and 72 on the unchanged repeat.
At 4× one pixel changed on repeat and three on return. The maximum difference
was 1/255 per channel. Syntax and diff checks passed. Stopped the QA processes
and removed the relay scratch and downloaded reference media. No commits or deployment.

## Round 10 fix — 21 Dec 2026

[Snow at 0.14](city109/165-snow.png) · [Flight over the towers](city109/166-plane.png) ·
[Chimneys](city109/167-smoke.png) · [Blizzard](city109/168-blizzard.png) ·
[Wide comparison](city109/169-wide-pixel-diff.png)

Applied the four review points in `shared/three-city.js` on top of `a1b23c9b`.
The first check is in pictures 160–164. In the final pass I lowered the dim
phase of the navigation lights and leaned the edges of the individual puffs
to join them into wisps.

- Kept the three routes and scaled all three planes to 40% of their respective
  sizes. A separate instanced draw paints the jets after the buildings and low
  aircraft, before the snow. It neither tests nor writes depth. The fixed route
  headings let us draw each far wing before the fuselage and the near wing
  afterward. Blue haze and lower saturation leave the blinking red and green
  tips and white tail strobe distinct.
- Smoke and street steam rise 1.94 units per source scale and drift to screen
  right, farther in storm winds. The peak alpha coefficient fell from 0.37 to
  0.18 with a soft exponential falloff.
- Snowstorm takes the planes and helicopter to 38% opacity. Blizzard hides both,
  including the searchlight. The saucer keeps its own timing and beam. The
  helicopter cone fades toward its edges and peaks below 6% opacity. The ground
  pool keeps its 63% center and the street still occludes the beam.

| At 0.14 including city snowfall | Draws | Instances | Triangles |
|---|---:|---:|---:|
| Round 10 before review | 10 | 60,893 | 341,886 |
| With both aircraft batches | 11 | 60,893 | 341,886 |
| Jets only, between low passes | 10 | 60,842 | 336,990 |
| Blizzard without a visit | 9 | 60,746 | 327,774 |

With both batches the district alone goes from 9 to 10 draws with unchanged
24,891 instances and 269,882 triangles. Both materials share shader code and
uniforms. No new textures or render targets. Claude's 11.0 ms GPU/frame
measurement applies to the pre-fix version. No timing run here.

The [local checks](city109/qa97/f10/verify.cjs) compared all street motion,
paint and non-aircraft transforms with Round 10. They also checked depth flags,
render order, the shared clock, a simulated hour of visits, hidden time and
visibility with and without a visit at Blizzard weights 0, 0.5 and 1.

Muted headless Edge used real chat on 18783/18784. The [Snow frame](city109/165-snow.png)
had 30 people. The strip uses native crops from 8.750, 9.764 and 10.771 seconds
of City view, about one second apart. Both atlases were resident before the
first toggle and reused on pull-out. Checked Snow, [Snowstorm](city109/qa97/f10/storm.png)
and Blizzard, including a first-pass Blizzard check while the helicopter was
still scheduled to be in view. The camera check covered 0.08, 0.14, 0.35,
0.5 and return to wide.

[Same-frame results](city109/qa97/f10/wide-result.json) with 32 people matched
all 432 ordered room draws. At 1920×1080, 92 pixels changed on mount, 95 after
returning from 0.08 and 90 on an unchanged repeat. Peak channel change was
1/255. At 4× the repeat differed by two pixels and the return matched exactly.
No console or request errors. Syntax and diff checks passed. Stopped the test
processes and removed the relay scratch. No commits or deployment.
