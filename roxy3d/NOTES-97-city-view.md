# City view layout · 20 Dec 2026 · queue 109

**For layout approval** — [0.14 labeled view](city109/06-blockout-labelled.png) ·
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
