# three.js world: lobby parity checklist (Christmas lobby, P0, 16 Dec 2026)

What the 3D lobby must reproduce before the owner compares it with the live lobby. Source: the inventory in
`roxy3d/research_notes/Threejs port of both rooms/cinema_inventory.md` (section 1, with file:line anchors) and the
owner's decisions in `roxy3d/reports/Threejs port of both rooms.md` ("Decisions taken"). Scope: the **Christmas**
lobby (`out10x9` packs, `?xmas=1` default), the live page as of main ca3507ec.

How to read the columns:
- **Today**: how the live GL lobby (`shared/gl-lobby2.js`) draws it. Plate = pre-rendered Cycles picture or video.
  Page = drawn by page code (GL sprite, canvas or HTML).
- **Room view**: at the fixed lobby camera and director zooms (decision 1: the approved plate stays the picture,
  projected onto the geometry; page-drawn things stay page-drawn, placed in the 3D world).
- **In motion**: during the fly route and the live T1/T2/T3 moves (baked textures on geometry, or hidden).
- **Gate**: P2 = look match, P3 = life match. "Same" means a reviewer at stream size cannot tell it apart.

## A. Picture and room

| # | Item | Today | Room view | In motion | Gate |
|---|---|---|---|---|---|
| A1 | Base plate (`base`, `bg`, `lit_bg`, `full`, 1x/@2x) | Plate | Projected plate, same pixels at zoom 1 and sharp at 2x zooms | Baked geometry | P2 |
| A2 | Light loop (48 phases, 6 s, plus-lighter) | Plate video | Option (a) compressed phase array or (b) DOM plate + loop under a transparent canvas (report, light loop) | Baked or omitted, decided in P1 | P2 |
| A3 | Occluders and depth slices (41 occluders) | Plate + baked depth | Depth from `out10x9depth` at the room camera (no visible change) | Real depth | P2 |
| A4 | Front glass and canopy (36 placements), fade to 25% when zoomed (`mqfade`) | Page atlas sprites, hand-sorted | Same sprites, hand-sorted draw order, same fade and panel switch | Glass geometry, sorted | P2 |
| A5 | Front door leaves (two hinged SVGs, proximity) | Page | Same motion in world space | Same | P3 |
| A6 | Doors: screens, `wc`, stalls (16-frame sheets, `playDoor`) | Page sheets | Same sheets | Same or geometry | P3 |
| A7 | Snow, icicles, winter weather (`weather: snow`, `WINTER`; rain effects off) | Page actors | Same actors in world space | Live particles in the street | P3 |
| A8 | Searchlights (start at the rendered lamps) | Page | Same | Same, in world space | P3 |
| A9 | Chatter lighting (nine looks from `light.png` / `light_floor.png`, wet reflections) | Page (colour matrices) | Same lookup at the room camera | Same lookup by world position | P2 |
| A10 | 13 cinema looks, per-room strength, 30 s look director | Page (SVG filter graph) | One uniform-driven final pass, same 13 looks, no recompiles on switch | Same pass | P2 |
| A11 | Loading reveal (job 40), no paint-in on a fresh load | Page | Same: nothing shows until the world is warmed | Same | P3 |

## B. Props and signs

| # | Item | Today | Room view | In motion | Gate |
|---|---|---|---|---|---|
| B1 | Street marquee: 24 slices + seam, 30 chase sheets, two text lines (40 chars, 19 bands), house status, one-liners (`MQ_LINES` Christmas), panel lines | Plate + page | Same sheets and text | Marquee geometry, chase as emissive | P3 |
| B2 | Jukebox tubes, TV glow (`out10tps` light images), dancers at the jukebox's four spots | Plate + page | Same | Same | P3 |
| B3 | TV picture: BREAKING NEWS, combo, every fifth minute; Christmas Yule log (`tv_yule`) | Page HTML on `screen_quad` | Same, as a texture on the TV face | Same | P3 |
| B4 | Claw machine: four chase images, ~1/14 plays, ~1/9 wins a Buddy plush | Plate + page | Same | Same | P3 |
| B5 | Dear Leader poster (`leader_body`) | Plate | Same | Baked | P2 |
| B6 | Poll screen: 2.6 s unroll (16 poses, 4 bands), lit layers, projector beam, live poll picture (`/dd/draft.json`), watch spots, poll zoom (cap 10, `pollzoomx`) | Plate + page | Same sheets; poll picture as a texture or the HTML underlay as today | Screen geometry | P3 |
| B7 | LED door signs (5x7 dot font, scrolling), film posters from dinkdonk.mov, poster bulb chase, restroom vacant/occupied | Page | Same | Same | P3 |
| B8 | Prop loops: popcorn, menu boards, soda logo, TICKETS letter, arcade screens | Plate loops | Same loops | Same or static | P3 |
| B9 | Slop menu text and Christmas holiday menus (22 placements); register B closed for winter | Page atlas | Same | Same | P3 |

## C. Life and people

| # | Item | Today | Room view | In motion | Gate |
|---|---|---|---|---|---|
| C1 | Walkers from real chat (`?everyone=1`): routes (`guest-routes.js`), `frontV` glass rule, statuses, 50 px emotes (max 74 wide) | Page (GL instanced, `gl-lobby-emotes.js`, job 42 frame timing) | Same logic in stage pixels; drawn at full output resolution | Upright cards with real depth | P3 |
| C2 | Speech bubbles (screen space, 8 default, 5.5 s, three modes, six styles) and floor names | Page HTML | Same HTML over the canvas | Same | P3 |
| C3 | Staff: cashiers x2, clerks x3, usher, Santa caps | Page | Same | Same | P3 |
| C4 | Jannies (cpMOP with mod names, 4 mop spots, 600 s clock-off), the cat cycle | Page | Same | Same | P3 |
| C5 | Golden WEOW (bus, aura), Aristortle, the gnome, the canvasser | Page | Same | Same | P3 |
| C6 | Vehicles: sedans, taxi, bus, police; brake/indicator variants; riders board and alight; BONK jaywalkers | Plate sheets + page | Same sheets | Same, on the street geometry | P3 |
| C7 | Neighborhood life: steam, apartment windows (wall clock), TV flicker window, neon dips, pigeons, dog, snarkers, newspaper, footprints | Page | Same (rain-only items stay off in winter, as today) | Same | P3 |
| C8 | Christmas actors: tree with toy train, roof Santa and reindeer, snowman with car gag, falling icicles, nutcrackers, snowball fight | Page actors | Same | Same | P3 |

## D. Director, events, panel

| # | Item | Today | Room view | In motion | Gate |
|---|---|---|---|---|---|
| D1 | Director: wide (1-1.6), follow every 150 s (zoom 1.2-3), springs, F/R/W/D keys, peek spots, restroom gag follow | Page camera transform | Same springs and limits on the 3D camera (orthographic, view offset) | n/a | P3 |
| D2 | Events: black-hole, mirrorball, infinity-foyer, glyph-cascade, yee-vs-pepe (snowball fight), restroom-gag, quickdraw, aristortle, marquee-photo; run rules; Run event with Auto off | Page (SVG actors, HTML performers) | Same actors placed in world space; full event videos, second reviewer at stream size (AGENTS) | Events wait during moves | P3 |
| D3 | Reeducate (Yee wearer bursts into Pepe, PEPE WINS) | Page | Same | n/a | P3 |
| D4 | Panel commands: runEvent, follow, random, next, wide, pollscreen, pollzoom, director, every, zoom, peek, gag, fly, reeducate, remove, add, say, reset, settings | Page | Same commands, one page for both rooms | n/a | P3 |
| D5 | `/ctl/state` every 1.5 s, room cards (Auto event switch, Run event, filter director per room) | Page | One page reports both rooms the way the panel expects | n/a | P3 |
| D6 | 30 fps cap (`shared/fps-cap.js`), 60, uncapped `?fps=0` | Page | Same | Same | P1 |
| D7 | Fallback: `?glroom=0` HTML, automatic fallback on WebGL failure | Page | 3D page falls back to the current lobby on WebGL2 failure or context loss | Same | P1 |

## E. Not in the lobby scope (P5/P6)

Auditorium (seats, lights down/up, film key, `{glow}`, jannies, events), the fly route (decision 4), T1/T2/T3 as live
moves (decision 6), the one-scene OBS setup (decision 5). They get their own checklist at P5.

## Open before P1

- Which A2 option is cheapest (unknown until P1 measures it).
- Astra job 43 confirms which sources made `out10x9` and whether they line up with the live plates.
