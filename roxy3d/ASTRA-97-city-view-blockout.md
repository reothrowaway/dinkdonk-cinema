# Astra job 97: City view, step 1 = labelled box blockout (queue 109, 20 Dec 2026)

Read `AGENTS.md`, the end of `roxy3d/PROGRESS.md` and **queue item 109** in `roxy3d/QUEUE-owner.md` (the owner's exact
words are there). Worktree `../standby-city`, branch `city/view`. **No commits**: Claude reviews, commits and ships.

## What the owner wants

A **City view** toggle on the control panel's Lobby card. The lobby camera pulls back so that much more of the city
shows. The lobby stays in the middle at about **5% of the screen**, and the view stays like that until the toggle goes
off. The owner approved this sketch: `roxy3d/city109/ref/03-city-view.png` (storyboard in the same folder). The sketch
is Claude's placeholder drawing. It shows the scale and the idea: city blocks, streets, traffic and lit windows all
around, the real lobby small in the middle. It is **not** a design.

## Already done (Claude, this branch: do not change it)

The camera and the switch are in `cinema-3d.html` and `shared/settings.js`. Use `?city=1` to start in City view.
`?cityz=` sets the zoom (default 1/3.6 of the wide shot's view height, ortho scale about 81.5 instead of 22.6).
`window.__cityView()` reads the zoom back. Follows pause while it is on. Claude's own camera check is in
`roxy3d/city109/cam/` (01 wide, 03 City view today).

## Your job: the blockout only

Layout changes start as a quick **labelled box blockout** (AGENTS.md rule 6). Styled work comes only after the owner
approves the layout, so this job makes **plain boxes, no materials or lighting work**.

1. **Research first** (art pipeline). Run a Google Images search of the owner's words ("zoom out so more of the city is
   visible", plus "downtown movie theater at night aerial", "isometric city block night snow"). Look at how a real
   US downtown is laid out around a big cinema: block size, street widths, avenues, parking, a plaza or park, low
   versus tall buildings, rooftops. Link the sources in the notes.
2. **Build the blockout in the page**, from the real City view camera (`?city=1`), not in a separate Blender scene. The
   final city has to live in the three.js page and be cheap enough to fill the whole screen. Put it in a new module
   `shared/three-city.js`, loaded only with `?cityblock=1`, with a minimal hook where the lobby scene is put together.
   Use instanced or merged boxes and few draw calls. The blockout:
   - Grid of blocks around the lobby out to every edge of the City view frame (and a margin for 16:9 crops), with
     streets between them. The street in front of the lobby (bus stop, traffic lanes) must **continue** into the city
     grid with no seam. Where the lobby GLB's thin distant skyline strip and its edges show, hide or replace it.
   - Plain flat-coloured boxes by kind: low shops, mid-rise, a few towers far from the lobby, parking lots, a small
     plaza or park, the main avenue. Keep the buildings near the lobby low so it stays readable in the middle.
   - **Labels** on the screenshot (an overlay or a labelled copy is fine): street names or kinds, block kinds and
     "LOBBY", so the owner can judge the layout.
   - Leave out windows, traffic, snow and lights for now, apart from what is already there. Don't touch the lobby's
     own art.
3. Note (report only, don't fix) what else looks wrong at City view: the snow layers, Blizzard and fog, the weather
   frame, chatter sprites, name tags and bubbles (the queue says chat must stay readable), clipping at the far edges.

## Deliverables

Save **numbered progress pictures** as you go in `roxy3d/city109/` (the owner wants to see the progress). Each is a
1920x1080 still from the City view camera with real chat:
- `01-today.png`: City view as it is now, without the blockout
- `02-...`, `03-...`: any in-between steps worth showing
- `NN-blockout-labelled.png`: the final labelled blockout (the image the owner approves)
- `NN-blockout-wide.png`: the normal wide shot with the blockout on, to show the lobby view did not change

Notes in `roxy3d/NOTES-97-city-view.md` (research links, the layout and why, files changed, switches, draw calls and
triangles added, the report from step 3, open points). Add a PROGRESS entry. Run `node --check` on every changed
`.js` file.

## Rules

- Ports 18783-18789 (Astra job 96 is on 18781-18782 at the same time). The owner's 18770/18765 are down (his choice; don't start them). For real chat, run a scratch
  copy of the package relay: `../dist/pkg-trim/DinkDonk-Cinema/chat-relay/server.js` with `DGG_OBS_PORT=<your port>`,
  and the test server with `STANDBY_PORT=<port> DGG_RELAY=127.0.0.1:<relay port>`. Use `?everyone=1` and never
  `?demo=1`.
- One muted headless Edge at a time (`--mute-audio`). The owner's PC lags. Run short checks only, no speed tests
  (measure the finished version). Stop your processes by PID when you're done. Claude's test processes are stopped.
- Write only inside this worktree: `roxy3d/`, `shared/three-city.js` and the one-line load hook. Don't edit
  `cinema-3d.html` camera code or `shared/settings.js`.
- Stop at a clean point at 90% Codex weekly usage.

End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.

## Correction (owner, 20 Dec 2026, after Claude's first camera check)

At zoom 0.28 the owner said the lobby "looks way too big, like it takes one whole block". Claude changed the camera
(commit 70321000, don't edit those lines):
- City view now pulls out to **0.14** by default. The Lobby card has a new slider, **City view zoom**, from 0.08 to 0.5
  (settings key `cityz`, also `?cityz=`).
- In City view the camera backs off along its own axis, so the near streets are no longer cut off and the far plane
  reaches further. Claude's check at 0.14 is in `roxy3d/city109/cam2/03-city-view.png`. The hexagon shape behind
  the lobby there is the old backdrop: hide or cover it.
- **Scale**: the lobby is **one building inside a city block**, not a block of its own. Size the blocks and streets
  like a real downtown around a cinema of this size (research it), with the GLB's own neighbours (video rental, café,
  the buildings across the street) as part of the lobby's block.
- The blockout must fill the frame at 0.14 and still at the slider's furthest 0.08 (fading into fog or haze at the far
  edge is fine). Take every progress picture at **0.14**, plus one at 0.08.
- Also report: at 0.14 the full-size chat bubbles cover the whole lobby. Note it, don't change it.

## Round 2: districts (owner, 20 Dec 2026, after seeing 06-blockout-labelled.png)

Owner: "to make it less plain, the city ... should have some diverse buildings, like the top right should be like half
of downtown with tall buildings and such, maybe the bottom more residential, and the rest just like astra was planning
it to be so that should stay the same."

Still a plain-box blockout (flat colours by kind, labels). Change only this:

1. **Downtown, top right of the frame** (about half of the frame's top-right quarter at 0.14). Group the violet towers
   here instead of scattering them, and raise the heights gradually toward the top-right corner along the screen
   diagonal through the lobby, so it reads at 0.14 and at 0.08. Start about one block behind the cross street. Use
   merged half-block or whole-block lots, a wide low base with a tower on it, and one small plaza.
2. **Residential, the bottom of the frame**, below the avenue's lower band. Mid-rise apartments along the avenue, then
   row houses, then detached houses with yards toward the bottom edge (small footprints, 1-2 floors). You may add one
   instanced pitched-roof shape and one instanced tree shape. Streets may be a little wider here so the district still
   reads at 0.08.
3. **Everything else stays as you planned it**, the lobby's block and the avenue included.
4. **Independent review (Opus 5.5), points taken:**
   - Keep the lobby readable: nothing taller than the low shops within about 1.5 blocks in front of or beside the lobby
     on screen (camera side, below and left/right of it). Tall buildings only behind it. The long blue row left of the
     pocket park is already the tallest thing in front; don't raise it.
   - Fix the seams around the lobby: the pale raised rear-shell slab behind the lobby (reads as an empty platform), the
     hard ends of the wet street left and right of the bus stop, and the navy service boxes at the lower right that
     don't match.
   - Break the sameness with per-district seeded rules (lot size, height range, colour set, fill), not hand placement.
     Stay cheap: about 5-7k instances, at most three instanced meshes.
   - Prove the wide shot is unchanged with a pixel diff against a capture without `cityblock=1`, not by eye.
   - Not taken: wider streets everywhere (the owner wants the rest to stay as planned); only residential gets wider
     streets.

Deliverables: next numbered pictures in `roxy3d/city109/` (08 onward): the labelled blockout at 0.14 with the new
district labels (DOWNTOWN, RESIDENTIAL), one at 0.08, and the wide pixel-diff result. Update the notes and PROGRESS. No
commits. End with the STATUS line.

### Round 2 correction: the lobby's street (owner, 20 Dec 2026)

Owner: "the lobby street is not a main Ave or something like that, the city can have that but this street is a simple
not so transited one."

- The lobby's street (bus stop, the GLB's road) continues into the grid as an **ordinary quiet side street**: the same
  width and look as the other side streets, no centre line or avenue treatment. Remove the MAIN AVENUE label from it.
- The city still gets a **main avenue**, but somewhere else: a block or more away from the lobby, for example between
  the lobby's area and downtown, or along the residential edge. Wider, with a centre line, labelled MAIN AVENUE.
- Residential stays below the lobby's area at the bottom of the frame (it was "below the avenue's lower band"; read it as
  "toward the bottom of the frame"). The rest of Round 2 is unchanged.

## Round 3: the bottom half (owner, 20 Dec 2026, after 10-districts-labelled.png)

Owner: "Approved except for the bottom half, it's too monotonous, have some variation some buildings, variety instead
of just houses." Everything above the bottom half (downtown, the lobby's area, the quiet lobby street, the main avenue,
the low shops) is **approved: don't change it**. Still a plain-box blockout with labels.

Independent review (Opus 5.5), all points taken:
1. `homes()` picks the type by distance band and every block is 28x22, so the picture shows straight bands and the
   same block repeated at 0.08. Pick each block's type with a **seeded roll** instead, roughly: 40% detached houses,
   15% row houses, 12% mixed (corner store plus houses), 10% three-floor walk-up apartments, 8% park or ballfield,
   15% special buildings (point 3). Jitter any band edges by about a block; no two equal non-house blocks touching.
2. **Corner stores**: on about one block in three, the end lot at a crossing is a flat 1-2 floor shop box flush with
   the sidewalk (bodega, laundromat, diner), in the shop colours.
3. **Special buildings**, once or twice each: a school (low L-shape plus a pale playing field), a church (long gable
   plus a thin steeple box), a grocery store with its parking lot, a gas station canopy, and garden apartments (a U
   around a parking court on a double block).
4. **Variety inside blocks**: mix wide low ranch houses, duplexes and detached garages; turn the corner houses' gables
   90 degrees (instance matrix, no extra draws); vary setbacks, tree density and yard colour per block.
5. **Heights and the camera**: nothing above three floors directly below the lobby on screen; put the steeple and the
   walk-ups toward the left and right edges.
6. **Break the grid**: merge two blocks into one superblock somewhere (drop the street between them), and/or run one
   strip through the area (a rail line or a creek with a little green), so 0.08 doesn't read as a plain grid.

Stay cheap: at most one or two extra instanced meshes. Deliverables: the next numbered pictures in `roxy3d/city109/`
(12 onward): the labelled blockout at 0.14 with the new labels, one at 0.08, and the wide pixel-diff check again.
Update the notes and PROGRESS. No commits. End with the STATUS line.

### Round 3 correction: residential is one area, not the whole bottom half (owner, 20 Dec 2026)

Owner: "I didn't mean that literally the bottom half of the screen needs to be residential, more just that somewhere
over that general area."

- The residential neighbourhood is **one area somewhere toward the bottom of the frame** (for example a few blocks
  toward one bottom corner), not a band across the whole bottom.
- The rest of the bottom half becomes the **ordinary mixed city you planned for the middle** (low shops, mid-rise,
  parking, small parks), so the residential area sits inside the city rather than replacing it.
- Inside the residential area, all the Round 3 variety still applies (seeded block types, corner stores, the special
  buildings, mixed house kinds, a broken grid). Special buildings such as the school, church, grocery and gas station
  can sit at its edges or in the mixed blocks around it. Nothing above three floors directly below the lobby on screen.

## Round 4: five ImageGen drafts of the final look (owner, 20 Dec 2026)

Owner: "Layout approved, now astra should make 5 image gen drafts of how the final version would look and I pick one."
The approved layout is Round 3 (`roxy3d/city109/13-neighborhood-labelled.png`, commit 14f1d039). Don't change it.

1. **Research first** (art pipeline): photos of every part of the city at night in winter. Downtown towers with lit
   office windows, low shop streets with storefront light, row houses and detached houses with Christmas lights,
   church, school, gas station canopy, grocery lot, parks under snow, traffic and street lamps on a quiet side street
   and on a main avenue, plus aerial night shots of a snowy US city. Start with a Google Images search of the owner's
   words ("how the final version would look", "city view zoomed out city night snow"). Link the sources in the notes.
2. **Five ImageGen drafts**, each a full 1920x1080 frame from the City view camera at 0.14, built on the approved
   layout. Use the unlabelled blockout still at 0.14 (and the real lobby in its middle) as the structure, so every
   block, street, district and the lobby sit where they are in the blockout. The real lobby render stays the lobby:
   same size and place, unchanged.
3. Match the lobby's own look so the city belongs with it: the moody Christmas night, snow on roofs and banks, warm
   window light, the street lamps and the wet street of today's wide shot (`roxy3d/city109/cam/01-wide.png`).
4. Make the five **clearly different directions** a viewer can choose between, for example:
   lighting mood (warmer vs. colder night), how much light the city gives off, how strong the snow is, how much the
   downtown glows, how busy the traffic is, and how stylised it is versus realistic. Give each a short name.
5. The city must stay calmer than the lobby, so the lobby is still the first thing the eye finds; no chat bubbles.

Deliverables in `roxy3d/city109/`: `20-draft-1-<name>.png` to `24-draft-5-<name>.png`, and one labelled contact sheet
`25-drafts-sheet.png` (all five, numbered and named, plus the blockout for reference). In the notes, one line per
draft: what it shows and what building it in the page would cost (what stays cheap, what is hard). No Blender, page or
code work in this round. Update PROGRESS. No commits. End with the STATUS line.

## Round 5: build draft 2 "Blue Hour" in the page (owner, 21 Dec 2026)

Owner: "I like 2". The target is `roxy3d/city109/21-draft-2-blue-hour.png`: moonlit blue snow on the roofs, sparse
traffic, warm porches and windows against a cold night. The layout stays the approved Round 3 blockout (commit
14f1d039); where the ImageGen draft changed rooftops or edge lots, follow the blockout, not the draft.

1. **Build it in `shared/three-city.js`** on the Round 3 instances. Keep it cheap: instanced meshes, one or two shared
   materials or atlases (window masks, snow on roofs, warm porch and storefront light), no real lights per building,
   no shadows from the city, no post effects. Light pools on streets and yards may be baked into textures or drawn as
   a few instanced decals. A handful of moving cars on the avenues is fine if it stays one instanced mesh; the
   lobby's quiet side street stays quiet.
2. **Same look as the lobby**: match its night colours, snow and street-lamp warmth so the lobby sits in the city
   instead of on top of it. The city stays calmer and darker than the lobby; the lobby is still the first thing the
   eye finds at 0.14.
3. **Must stay the same**: the lobby and its wide shot (z = 1) pixel for pixel; the zoom-in shots; the City view
   camera, toggle and zoom code in `cinema-3d.html` and `shared/three-model.js` (that wiring is Claude's; tell me in
   the notes if you need a change there). Keep `mountCity(room)` as the entry point so I can load it on the first
   City view toggle. Keep the `?cityblock=1` hook for now.
4. **Zooming out**: the city must come in cleanly while the camera pulls back from 1 to 0.14 (no pop, flicker or
   black band). Check a frame around 0.5 as well.
5. Real chat only (`?everyone=1`), your ports 18783-18789, muted headless browsers, stop your processes afterwards.
   No perf measurements yet (the owner measures the finished version); just don't add anything heavy.

Deliverables in `roxy3d/city109/`, numbered from 30 as you go (progress pictures): the page at City view 0.14, one at
0.08, one mid-zoom near 0.5, the wide pixel-diff check, and `3x-compare.png` with three labelled images side by side:
**1. Round 3 blockout**, **2. ImageGen draft 2 Blue Hour**, **3. the page render**. Update the notes (what was built,
draw calls and instance counts before and after, what still differs from the draft) and PROGRESS. No commits. End
with the STATUS line.

### Round 5 correction: build on what is live now (owner, 21 Dec 2026)

Owner: "be mindful of the changes the other sessions made and are already live". Claude merged main into
`city/view` (commit 4fc07e12) before you started building. The branch now has the live lobby as it is today:
- weather and snow: the Blizzard "Wind-carved" look (Astra jobs 98-99, queue 119), and Snowfall cut to Snow,
  Snowstorm and Blizzard (queue 120); `shared/three-snow.js`, `three-winter.js`, `three-materials.js`, `three-post.js`,
  `three-lights.js`;
- the auditorium wall shimmer fix (job 96, queue 118).

So: take every wide-shot pixel-diff baseline again from this merged branch (an older baseline doesn't count). Match
the city's snow and night colours to the live lobby in each of the three Snowfall settings, so the city looks right
in Snow, Snowstorm and Blizzard, and the lobby's falling snow and post effects still cover the city at 0.14 the way
they cover the lobby. Don't change those live files; if the city needs a hook in them, write it in the notes and I'll
add it. Read their notes (`NOTES-98-*`, `NOTES-99-*`) and the newest PROGRESS entries first.

### Round 5 fix: independent review (Opus 5.5, 21 Dec 2026), verdict FIX

Compare `33-blue-hour.png` with `21-draft-2-blue-hour.png` at full stream size. Take these points, all in
`shared/three-city.js` and cheap:
1. **Streets separate the blocks**: darken streets and sidewalks about 40%; lift the roof caps toward a paler, less
   saturated snow blue-white, so the grid reads as in the draft.
2. **Brick walls**: low-rise and mid-rise walls warm red-brown at low value; towers stay blue-grey.
3. **Windows**: 2-3x more lit windows, aligned in floor rows (towers too, so 0.08 isn't window noise), warmer amber.
4. **Roof vents**: no black polka dots; snow-capped tops or half as many.
5. **Street lamps**: cool-white lamp heads with small additive light pools on the snow at lamp spacing along the
   streets, instanced, no real lights. The lobby's quiet street stays quiet.
6. **Ground snow**: yards, parks and sidewalk edges whiter than the roads; lamp pools on the park and rink paths.
7. **Trees**: larger bare trees in parks and along some streets, snowy conifers near the church, as long as it stays
   instanced (moderate, keep the count reasonable).
8. **Supermarket**: a warm lit glass strip; a slight darker haze toward the top of the frame.
9. **Blizzard**: raise the city ground's snow whiteness in Blizzard so the lobby's white lot doesn't sit as a hard
   seam on blue ground; keep about 30% of the gas station glow.
10. **Next to the lobby** (mid-zoom 0.5): darken city ground and roofs in a ring around the lobby so its dark rear
    roofs and wet asphalt don't meet a brighter city at a seam.

Keep what the review liked: the city calmer and dimmer than the lobby (after points 1-3 its peak brightness still
stays below the lobby's), the approved layout, the church and gas station as landmarks, the clean grid at 0.14.
Not taken: the Snowstorm flake size, because that is the live lobby snow (`three-snow.js`), not the city.

Same deliverables as Round 5, numbered from 40 (Snow, Snowstorm, Blizzard at 0.14, 0.08, 0.5, wide pixel-diff,
`4x-compare.png` blockout | draft | page). Update notes and PROGRESS. No commits. End with the STATUS line.

### Round 5 polish: re-review PASS, three small points (21 Dec 2026)

The re-review passed `42-blue-hour.png`. Fix these before the owner sees the final:
1. **Blizzard dark band** (`44-blizzard.png`): a dark diagonal band runs from the lobby to the right edge (about
   x 1100-1900, y 450-800). Find its source (lobby shadow or light reaching the city ground, the fog, or the veil's
   extent) and remove it on the city side; then lift the city ground snow in Blizzard about 10% so the lobby lot's
   edge blends in. If the cause is in a live file, write it in the notes instead of changing it.
2. **Roof caps**: about 8-10% lighter and a touch less saturated (pale blue-white); walls and streets unchanged.
3. **Far zoom**: scale the city window glow down about 15-20% as zoom drops below about 0.1, so the lobby stays the
   standout at 0.08.

Pictures from 50: Snow, Snowstorm, Blizzard at 0.14, 0.08, the wide pixel-diff, `5x-compare.png`. Notes and PROGRESS.
No commits. End with the STATUS line.

## Round 6: lobby-matched windows, street lights, vehicles, more life (owner, 21 Dec 2026)

Owner on `50-55`: "approved but the ligting coming from the windows need to match the lighting of the windows from the
lobby scene, also, need street lights, Also vehicles! more life to the city!" The Blue Hour look and the layout are
approved; keep them. Research first (photos of the parts: lit apartment windows at night in winter, US street lights
from above, traffic and parked cars in snow from above), then build in `shared/three-city.js`.

1. **Windows like the lobby's.** Study how the lobby's own building windows are lit: the living-windows atlas
   (`shared/three-windows.js`, `roxy3d/three/p93a/panes.png`) and the warm light colours in `shared/three-lights.js`
   (around `vec3(1.,.51,.19)` / `vec3(1.,.54,.21)`). Make the city windows read as the same kind of light at 0.14:
   same warm colour and brightness range, curtains/blinds and room variety where it shows, some windows changing
   slowly like the lobby's living windows if it stays cheap (reuse that atlas or sample it, one shared material).
   The lobby still stays the brightest spot.
2. **Street lights you can see.** Real-looking lamp posts with lit heads and light pools along the streets, in the
   same warm colour as the lobby's street lamps (today's city lamps are cool blue; match the lobby instead). Instanced,
   no real lights. Traffic lights at the bigger crossings are welcome.
3. **Vehicles.** Moving traffic on the avenues and some side streets (cars, a bus or two, a snowplow, a delivery truck),
   headlights and red tail lights with short glows on the wet/snowy road, stopping at crossings now and then; parked
   cars along curbs and in the lots (grocery, apartments). The lobby's quiet side street gets at most an occasional car.
   One or two instanced meshes, moved in the vertex shader or with one instance-matrix update per frame.
4. **More life**: small walking people on sidewalks near shops and the church, chimney smoke from some houses, blinking
   red aircraft lights on the tallest towers, Christmas lights on some houses and shops, a few lit shop signs. Pick what
   reads at 0.14; skip what doesn't. Everything instanced and cheap; no new draw call per object.
5. Same rules as Round 5: lobby and wide shot unchanged (pixel-diff on this branch), all three Snowfall settings look
   right, clean pull-out from 1 to 0.14, no changes to live files (`three-snow.js`, `three-winter.js`, `three-lights.js`,
   `three-windows.js`, `cinema-3d.html`, `three-model.js`; Claude is wiring `cinema-3d.html` now), `mountCity(room)` stays
   the entry point. Real chat, ports 18783-18789, muted headless browsers. No perf tests, but note draw calls and
   instance counts before and after.

Pictures from 60 as you go (progress), then the final set: Snow, Snowstorm, Blizzard at 0.14, one at 0.08, a mid-zoom
near 0.5, the wide pixel-diff, and `6x-compare.png` (draft 2 | round 5 page `50-blue-hour.png` | round 6 page).
Because traffic moves, also save one 3-frame strip (`6x-traffic.png`, frames 1 second apart, cropped on an avenue).
Notes and PROGRESS. No commits. End with the STATUS line.

### Round 6 polish: review PASS, three small points (21 Dec 2026)

The review passed round 6 on all four owner asks. Do these three, in `shared/three-city.js`, nothing else:
1. **Far zoom**: below about zoom 0.1, fade the lamp sprites to about 50% and the window glow about 20% more, so the
   lobby stays the standout at 0.08. Nothing changes at 0.14.
2. **Shimmer**: at 0.08 lamp dots and cars are 1-2 px and will shimmer while zooming; give lamp sprites a minimum
   on-screen size with a soft falloff (or fade them below 0.1) and fade cars out below about 0.1.
3. **Window mix at 0.14**: turn off about 25% of the low-rise panes and vary brightness a little, to match the lobby's
   mix of lit and dark windows.

Pictures from 70: Snow at 0.14, 0.08, the wide pixel-diff. Notes and PROGRESS. No commits. End with the STATUS line.

## Round 7: tower variety, street signs, advert boards (owner, 21 Dec 2026)

Owner on `70-71`: "more variety to the high rises on the top right, more street signs, more advert boards, all of this
with the idea of it not looking to monotonous". Everything else is approved (layout, Blue Hour, round 6 windows,
lamps, traffic, life); keep it. Research first: Google Images of the owner's words, plus photos of US downtown
skylines at night from above (setbacks, crowns, lit tops), street name and traffic signs at crossings, rooftop and
wall billboards, blade signs and neon on shop streets. Link them in the notes. Build in `shared/three-city.js`.

1. **Towers, top right**: no two neighbours alike. Mix silhouettes (stepped setbacks, a slim tall one, a wide slab,
   a crown or pyramid top, a lit top band, a spire or antenna mast with the red light, a water tower or helipad on a
   lower one), cladding (glass curtain wall with even office grids, stone/brick with punched windows, darker banded
   ones), heights and footprints, and window patterns (some floors all dark, some fully lit offices, lit lobbies at
   street level). Vary roof snow and rooftop equipment per tower.
2. **Street signs**: green street-name signs and stop/traffic signs at crossings, one-way and parking signs along the
   streets, blade signs and small neon on shop fronts (warm and a few coloured: teal, pink, red). Enough to read as
   "signs everywhere" at 0.14 and hold up at 0.5.
3. **Advert boards**: rooftop billboards (lit from below) on mid-rises, painted or lit wall ads on brick sides, a
   bigger lit/digital board or two near the avenue and downtown, ads in bus shelters. Content from one shared atlas:
   reuse the lobby's own poster and billboard art where it fits, otherwise invented harmless ads (no real brands, no
   real people). DGG winks are welcome only if researched and less than a year old (AGENTS.md design rules).
4. **Not monotonous**: also break up any repeated block, roof or window pattern you see across the frame.
5. Same rules as before: cheap (instanced, one or two atlases, at most a couple more draw calls), the lobby stays the
   first thing the eye finds, lobby and wide shot unchanged (pixel-diff), all three Snowfall settings, clean
   pull-out, no live-file changes, `mountCity(room)` stays the entry point (Claude now builds the city at page load
   and warms its shaders, `cinema-3d.html` 6a84e975; keep the build fast). Real chat, ports 18783-18789, muted
   headless browsers. Note draw calls and instance counts before and after.

Pictures from 80 as you go, then: Snow at 0.14, a close crop of the towers at 0.14, 0.08, 0.5, Snowstorm, Blizzard,
the wide pixel-diff, and `8x-compare.png` (round 6 `70-snow.png` | round 7). Notes and PROGRESS. No commits. End with
the STATUS line.

### Round 7 polish: review PASS, five small points (21 Dec 2026)

The review passed round 7 (towers varied, signs and ads plentiful). Do these in `shared/three-city.js`:
1. **Billboards compete with the lobby**: cut billboard and neon emissive and saturation about 25% (the blue-white
   DINK DONK board top centre and ORBIT are the worst), so nothing in the city is brighter than the lobby's neon.
2. **Blizzard**: apply the same fog/veil factor the buildings get to the sign and billboard material; today they stay
   crisp and saturated while the city washes out.
3. **Shimmer**: mipmaps with anisotropy on the sign atlas, and fade text boards and blade signs below zoom 0.1.
4. **Rowhouses** (bottom left): vary roof colour and height a little and leave a few small gaps between rows.
5. **Rename "ORBIT SOUND"** (Orbit is a real gum brand) to an invented name, for example "COMET SOUND"; check the other
   ad names against real brands too.

Pictures from 90: Snow at 0.14, the tower crop, 0.08, Blizzard, the wide pixel-diff. Notes and PROGRESS. No commits.
End with the STATUS line.
6. **Switch-on frame**: Claude's uncapped test of round 7 (City view held 10.15 ms GPU/frame, fine) shows the first
   frame out at 66 ms worst (round 6: 57 ms), most likely the sign atlas uploading on first use. Upload the city's
   textures inside `mountCity` (`room.renderer.initTexture(tex)` for each atlas) so the first visible frame doesn't.

## Round 8: less blocky city, roof over the cinema (owner, 21 Dec 2026)

Owner on `90-94`: "the city still looks kinda blocky and low poly, research ways to make it look better without
increasing the polygon count that much, also on this view the ceiling of the whole dinkdonk cinema needs to be covered
so i'ts not a single cutout that stands out so much". Everything else stays approved (layout, Blue Hour, windows,
lamps, traffic, towers, signs, billboards).

### A. Research first, then build the best cheap techniques

Search online (and GitHub, three.js forum/examples, game-art write-ups) for ways to make low-poly, instanced city
buildings read as detailed from a high isometric camera without many more triangles. Start with a Google Images search
of the owner's words. Candidates to judge, not a fixed list: facade detail in the shader or an atlas (window frames,
sills, lintels, cornice and floor bands, brick courses, storefront awnings); normal or bump detail from the atlas;
interior mapping (fake rooms behind the windows); edge/bevel highlights and rounded-edge shading on box corners in the
shader; baked or analytic ambient occlusion (darker wall bases, roof-edge parapets, corners, ground contact shadows
around footprints); roof clutter as instanced decals (vents, skylights, AC units, roof hatches, snow drifts against
parapets) instead of geometry; parapets and cornices as a few extra triangles per box; height fog / aerial perspective
toward the top of the frame; subtle colour variation per facade and per floor; and how city builders and isometric
games (for example SimCity-style or Townscaper-like renders) get the "detailed" read cheaply. Link the sources in the
notes, with one line each on cost and what it would add here, then build the ones that give the most at 0.14 for the
least cost. Budget: at most about +30% city triangles and a couple of extra draw calls; GPU time in City view should
stay well under the wide shot's 12.8 ms (today 10.1 ms).

### B. Roof over the cinema in City view

The lobby building is a cutaway: from far out its open interior reads as one bright cut-out in the middle of the city.
In City view it gets a **roof**, so it reads as a building like its neighbours:
- Cover the whole cinema building (the cutaway part), shaped to its walls: a snowy flat roof matching the
  neighbouring roofs, with roof clutter (HVAC units, vents, a hatch), parapet edges and soft snow, in the Blue Hour look.
- Keep what makes it the cinema from above: the DINK DONK marquee and sign stay visible and lit, the street front
  with its lights stays, and it should still be the first thing the eye finds (the sign and warm street glow do that
  job now, not the open interior). Some warm light leaking from a skylight or roof edge is welcome.
- It appears only while the camera is out: fade or slide it in during the pull-out (fully on by about zoom 0.35, gone
  above about 0.6 so mid-zoom shots still look inside). The wide shot and every zoom-in stay pixel-identical.
- Build it on the city side (`shared/three-city.js`, its own mesh); don't edit the lobby GLB or live files. If it
  needs a hook in them, write it in the notes for Claude.

### Rules (as before)

Instanced and cheap, lobby and wide shot unchanged (pixel-diff), all three Snowfall settings, clean pull-out and
return, `mountCity(room)` stays the entry point and the city is built at page load (keep it fast). Real chat, ports
18783-18789, muted headless browsers. Note triangles, draw calls and instances before and after.

Pictures from 100 as you go, then: Snow at 0.14, a close crop of a few blocks at 0.14 (before/after), the cinema with
its roof at 0.14 and at 0.35, mid-zoom 0.5, 0.08, Blizzard, the wide pixel-diff, and `10x-compare.png` (round 7
`90-snow.png` | round 8). Notes (with the research table) and PROGRESS. No commits. End with the STATUS line.

### Round 8 fix: review FIX (21 Dec 2026)

Review of `101-109`: the roof removes the single cut-out and its edges are clean, but:
1. **Cap the dark rear block** behind and right of the cinema (the lobby GLB's near-black rear roofs between the
   DINK DONK sign and the parking lot; obvious in `104`, visible in `101`): whenever the roof shows, cover it with the
   city roof material (same snow blue, parapet edge, two or three HVAC units), so nothing near-black stays around the
   cinema. City side only, like the roof.
2. **Facade like the lobby, not a light box**: the uniform gold vertical-slat walls read as a lantern or warehouse.
   Use the lobby's red-brown brick tone with rows of the living-window panes and a warm lit band at street level; cut
   the facade emissive about 30%; keep the peak brightness at the marquee and entrance, so it reads as a cinema with a
   lit lobby.
3. **One cinema cue on the roof** (a projection-booth box, or a small rooftop DINK DONK letter or sign by the
   skylight); roof value matched to the neighbours, slightly darker than now.
4. **Cross-fade, don't switch**: fade the roof over about zoom 0.38-0.48 and check for any pop during the pull-out.
5. **Still blocky at stream size (the owner's main point)**: close up it improved, at 0.14 the buildings still read
   as plain boxes with flat walls. Push the cheap shader tricks until they show at 0.14: a ground-contact darkening
   gradient up each wall (fake AO), a thin light rim on roof edges and parapets, darker vertical corner edges, ±8% tone
   variation per building (walls and roofs), and stronger value contrast in the facade detail (floor bands, window
   frames, cornices) so it reads at 1920x1080. Stay inside the round 8 budget.

Pictures from 110: Snow at 0.14, the cinema at 0.35, a pull-out strip (0.6, 0.48, 0.43, 0.38), the blocks crop
(round 7 | round 8 | now), Blizzard, the wide pixel-diff. Notes and PROGRESS. No commits. End with the STATUS line.

### Round 8 polish: re-review PASS, three small points (21 Dec 2026)

1. **Cross-fade looks like an x-ray at 0.43**: the ghosted skylight and HVAC units float over the red interior.
   Narrow the fade to about 0.42-0.39 so it lasts a few frames, fade the rooftop props out before the slab, or use a
   dithered dissolve instead of alpha blending. Check the pull-out strip again.
2. **Lobby prominence at 0.14**: with the interior hidden it is found by the sign and street front only. Raise the
   roof parapet string lights and the facade street band about 20%, or dim city windows about 10% in a one-block ring
   around the cinema, so it stays the hero.
3. **More de-blocking (cheap)**: a thin dark floor line or ledge every two or three floors on the mid-rises, and
   parapet height varied per building, as shader or instance attributes only.

Pictures from 120: Snow at 0.14, the cinema at 0.35, the pull-out strip (0.48, 0.42, 0.40, 0.38), the wide
pixel-diff. Notes and PROGRESS. No commits. End with the STATUS line.

## Round 9: the lobby street continues into the city (owner, 21 Dec 2026)

Owner, with a screenshot of the roofed cinema at about 0.35 (`roxy3d/city109/owner/r8-street-mismatch.webp`): "the
street from the lobby does not match the rest, the rest should accomodate so it matches what the lobby has, atleast
that nearby section of street". The lobby's street (dark wet asphalt with slush tracks and grit, plowed snow banks
along both curbs, the sidewalks with their string lights and lamps) stops at the lobby block's edges, and the city
streets around it are a plain, smooth, different-coloured surface, so the lobby's street reads as a pasted strip.

1. **The city adapts, not the lobby.** Continue the lobby street's look along the same street past both ends of the
   lobby block, and on the cross streets and the street segments right around the lobby block: same asphalt colour and
   wetness, slush tracks and grit, plowed snow banks at the curbs, the same sidewalk, curb and lamp style. Match it so
   no seam shows where the lobby's street ends (colour, value, width, curb line, bank shape).
2. **Blend outward.** Over the next block or two the look eases into the city's own street look, so further out
   nothing changes and the whole city doesn't need the detailed treatment. The approved layout, the quiet lobby street
   (no extra traffic) and everything else stay.
3. **How**: study the lobby street shader (`shared/three-lights.js`, `street()` and `FINISH_asphalt` around lines
   309-420) and reuse its idea or code inside `shared/three-city.js` for the nearby city road pieces (copy, don't
   import-edit the live file). Snow banks can be a few cheap instanced pieces or shading. Stay cheap; note triangles,
   draw calls and GPU-relevant changes.
4. Check at 0.35 (the owner's framing), 0.5, 0.14, and in all three Snowfall settings; lobby and wide shot unchanged
   (pixel-diff); real chat, ports 18783-18789, muted headless browsers.

Pictures from 130: the owner's framing at 0.35 before | after, 0.5, 0.14, Blizzard, the wide pixel-diff. Notes and
PROGRESS. No commits. End with the STATUS line.

### Round 9 polish: review PASS, small points (21 Dec 2026)

The review passed round 9: no visible seam at 0.35 and 0.5, Blizzard clean. Do these in `shared/three-city.js`:
1. **Shimmer at 0.14**: the slush/bank texture and curb string lights read as a speckled, glittery frame around the
   block and will crawl while zooming. Below about zoom 0.2, fade the slush detail to plain wet asphalt and the
   string lights to about 40%.
2. **String lights**: keep them on the lobby street and its one-block extension only; remove them from the cross
   streets (or halve them there).
3. **Ends**: taper banks and wetness over the last third of each treated block, not at the crossing, so no end reads
   as a hard line at 0.14.
4. Optional: match the far cross-street banks to the lobby's cream-white (some read muddier brown).

Pictures from 140: 0.35 (the owner's framing), 0.14, the wide pixel-diff. Notes and PROGRESS. No commits. End with
the STATUS line.

## Round 10: more lively, SimCity as the reference, planes, a flying saucer, better cars (owner, 21 Dec 2026)

Owner on `140-141`: "damn i really like it, one more additional pass for it to be more lively, get sims city as a
reference, when you zoom out you also see like planes going in the sky, as an easter egg you can also add a flying
saucer, the same one as in sim city 4 would be nice. Also the way cars look and stuff". Everything approved so far
stays (layout, look, towers, signs, roof, streets).

**Reference, not copies.** Research SimCity 4 (and SimCity 2013 / Cities: Skylines) screenshots and videos of night
cities: how much moves at once, how the cars read at that zoom (body shapes, two-tone roofs, windshields, bright
headlights and tail lights, buses, taxis, trucks, police and fire cars), planes and helicopters over the city, and the
famous UFO easter egg (a classic saucer that drifts over the city). Link the sources in the notes. **Build our own
designs in that spirit**: this repo is public, so no game assets, textures or exact copies of SimCity's models; the
saucer is our own classic 1950s-style flying saucer (dome, rim lights, a soft beam), not a replica of the SC4 one.

1. **Planes in the sky** when zoomed out: a few airliners crossing high above the city at different headings and
   speeds, with blinking red/green nav lights and a white strobe, maybe a faint contrail; a helicopter now and then
   with a searchlight sweeping a street. Above the buildings, behind the snow; cheap (one instanced mesh or sprites).
2. **Cars that read like SimCity's**: rebuild the car instances so their shape reads at 0.14-0.35: a body with a
   darker cabin/windshield, a few colours, taxis yellow with a roof light, buses longer with lit windows, box trucks,
   a police car with red/blue flashing now and then, the snowplow with an orange beacon; bright headlights and red
   tail lights with short glows on the wet road. More of them on the avenues, a few more on side streets; the lobby's
   quiet street still at most an occasional car.
3. **More life**: more visible pedestrians on the shop streets and around the church and park (small but readable
   dots/figures, a few with umbrellas in snow), smoke and steam from chimneys and street vents, blinking aircraft
   lights on the towers, a crane or two with a red light on a construction lot if it fits the layout, flickering
   neon on a few signs, people skating on the rink if there is one.
4. **Flying saucer easter egg**: rare (about once every 10-15 minutes of City view, random), it drifts in, hovers over
   a park or the church for a few seconds with its beam on, then zips off. Add `?ufo=1` to force it for checks.
   It must not cover the lobby.
5. Same rules: cheap (instanced, few draw calls; GPU in City view stays well under the wide shot's ~12.5 ms; today
   ~10.9), lobby and wide shot unchanged (pixel-diff), three Snowfall settings, clean pull-out. Real chat, ports
   18783-18789, muted headless browsers. Note triangles, draw calls and instances before and after.

Pictures from 150 as you go, then: Snow at 0.14, a crop of an avenue with the new cars at 0.35, a 3-frame strip
(1 s apart) of a plane crossing, the saucer frame (`?ufo=1`), Blizzard, the wide pixel-diff, and `15x-compare.png`
(round 9 `141-snow.png` | round 10). Notes and PROGRESS. No commits. End with the STATUS line.

### Round 10 fix: review FIX (21 Dec 2026)

Review of `150-158`: more lively, cars read well and are our own design, the saucer is charming and not a copy. Fix:
1. **Airliner reads as a toy among the towers** (about 170 px long, as big as a mid-rise, overlapping the tower
   block). In an ortho camera only size and clean overlap say "high up": scale planes to about 40%, draw them after
   everything with no depth test against buildings (no intersections), blinking red/green nav lights and a white
   strobe, a slight haze/desaturation. Optionally one more, even smaller plane on a long diagonal across the frame.
2. **Chimney smoke reads as vertical white smears** (152, left half): shorter wisps, about 50% lower alpha, softer,
   leaning with the snow wind.
3. **Blizzard**: hide the airliners and the helicopter (a plane in a whiteout looks like a glitch); in Snowstorm
   fade them.
4. **Helicopter searchlight**: soften the cone's hard edge and keep only the ground pool bright, so it isn't a white
   wedge at 0.14.

Pictures from 160: Snow at 0.14, the plane strip (3 frames 1 s apart), a smoke crop, Blizzard, the wide pixel-diff.
Notes and PROGRESS. No commits. End with the STATUS line.
