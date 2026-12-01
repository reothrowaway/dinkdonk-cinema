# Job 10 · Porting the moody lobby to one WebGL renderer

1 Dec 2026. Source inventory for the shared renderer and lobby owners. All line numbers refer to `98195a25` on `experimental/webgl-lobby`. Its parent `6b48b745` has the same runtime. Counts below come from the constructors, manifest entries, PNG headers and default peak filter. They describe a successfully loaded layout 3. Crowd, cue and decoder state determine how many objects are visible at any instant.

**Use a stable, back-to-front list of textured quads for the room.** The art already contains the expensive visibility solution in its cropped, transparent depth slices. The ordinary lobby needs straight and additive sprites, local clipping, a shared camera and a few render targets. The two places where a single flattened image would break the picture are people passing through the depth stack and the final look affecting screen-space speech. The biggest named texture allocation in the proposed working set is the marquee, about **247 MiB** at 2x.

[Layer order](#what-goes-on-screen) / [Depth](#depth-contract-for-the-shared-renderer) / [Camera and text](#camera-density-and-text) / [Emotes](#emote-fidelity) / [Effects](#blending-weather-and-looks) / [Runtime and QA](#runtime-contracts-and-qa-switches) / [Memory](#gpu-memory-at-2x) / [Equivalence](#equivalence-run-for-phase-2) / [Exact asset sizes](#source-dimensions-and-layer-register)

## What goes on screen

Read the following tables in order. Within the world, rows describe *families*: merge their entries by actual numeric z, then by original insertion order at equal z. A vehicle lamp can be below a wall while another part of that vehicle is above it. The positioned `#world` has **no z-index**. Its children participate in the camera stack alongside the camera's direct children. The transformed `#cam` is itself one stacking context. Moving the world into an isolated container would change blending and order. The stage and containers are at `lobby.html:29–43,184–201,267–277,342–346,412–432`. The dimension register at the end gives exact source sizes, including entire sheets.

| Backdrop and low layers | Current paint, counts and driver | Draw in GL |
|---|---|---|
| Stage and plate | Opaque stage color. One full-stage `#bgimg` and a visible native-density 2D cache on successful decode. `base.png` goes with the light loop. Movie failure selects `lit_bg_dry`, then `lit_bg` or `full` as available. An optional screen-blended glow at z 1 belongs to other manifests. The still is 1920×1080 / 3840×2160. `lobby.html:342–346,7135–7188`, `shared/core.js:52–83`. | Sample the selected plate in stage UV. Keep the old image usable through decode, density change and context restoration. The dry patch and wall tops reuse plate textures. |
| Item-pack base repairs | Default bridge-off replaces the board in the backdrop with one matching pavement crop and hides its three occluder images. Haze is one additive crop. Both insert before world at z 0. Bridge-on keeps board art and adds a DOM dot-message panel and two beacons on the far sidewalk, updating on a 250 ms timer. `shared/lobby-items.js:39–48,81–103,113–122`, `lobby.html:3863–3901,6903–6907,7246–7249`. | Plate-space quads in insertion order. Select repair by current plate basename. Render the optional sign at the board's depth. |
| Background motion and dry pavement | One muted VP9 `light_loop.webm` or `light_loop_2x.webm`, 144 frames at 24 fps over 6 s, additive z 2. The corresponding base and loop are complementary. One clipped base image/cache above it at the **same z** removes rain rings under the street canopy. Mask is a projected footprint with 16 px padding and a 5 px Gaussian feather. `lobby.html:7005–7029,7097–7133,7143–7186`. | One video texture and one precomputed coverage mask over a second sample of the same base. Decode on the media clock. Preserve first-frame, stall and lit-still fallback behavior. |
| Sky, sidewalk and neighborhood | Four z 3 containers. Earlier fallback makes a 16-building SVG skyline, beacon, haze, two beams and lenses, purple pavement gradient and four reflected streaks. `skyfx` and `wetfx` use screen blend. In this pack skyline, beacon, sidewalk and lens drawings are baked/hidden. Life has six window patches with 1.8 s fades, two stepped neon dips, snarkers/glint, dog when a bus passes and a TV window. A 1 s wall-clock tick synchronizes windows, dips and ducking. Pink dip also dims entrance-neon pieces. Five phased steam sprites replace five triples of CSS puffs. `lobby.html:191–239,433–537,4620–4640,4665–4713,6866–6887,6895–6978`. | Use source-over state patches and match their host blend. Derive opacity from the existing clock. Steam uses one shared 48-frame sheet, five positions/scales/phases. Keep old procedural art for missing packs. |
| Rendered street replacements | One haze, two searchlights with **two adjacent cells per beam** (one beam at z 3, the other at 3200), one stepped TV-flicker cell in life, four pigeon hosts with perched/flight poses on a shared sheet. Independent rAF blends cosine sweep poses, reads each bird's WAAPI flight time and samples TV phase. All 30 item entries decode before installation. Some are alternative images. `shared/lobby-items.js:14–79,99–153`, `roxy3d/out10titems/manifest.json:7,441`. | Sample the same cell pairs and weights at their respective depths. Preserve the two original blend operations, the beam phase offset, bus-triggered flight and fallback CSS until ready. |

| Interleaved room and street | Current paint, counts and driver | Draw in GL |
|---|---|---|
| Building, furniture, front glass | 41 parent occluders, 110 child slices, **151 image placements** before add-on packs. The page traverses `occluders`, including whole parents, rather than drawing the manifest's parallel `render_layers` list again. Includes partitions, box office, snack counter, podium, benches, standees, plant, lamp, bus shelter, glass, posts/header, paste wall, neon, restroom walls/fixtures/stalls, queue, corridor furniture, bridge, claw and jukebox. Fourteen additional clipped wall-top wrappers each hold an image and a 2D cache. See `roxy3d/out10t/manifest.json:12,9832,14674`, `lobby.html:7189–7252`. | Position native crops at logical x/y/w/h. Use the same scalar z and local alpha, whole underlay at minimum slice z and the wall-top exceptions below. Keep glass translucent. |
| Street marquee, bulbs and lettering | `out10tm` supplies 24 canopy slices and one whole seam underlay. No separate static shadow/light pack on the moody background. Its 30 chase sheets run 48 cells in 2 s at 24 fps. With the shipped peak table, 26 pass the default threshold, including ground receivers at z 5. Two text lines on a 640×116 DOM face are duplicated and horizontally clipped into **19 bands** along the street quad. Film/ratings, operator override, last 12 s of minute one-liners and auditorium status at seconds 20–35 feed them. Long titles shrink after fonts load. Zoom fades body, text and associated chase pieces independently of ground illumination. `lobby.html:596–653,6250–6311,6701–6789,6979–7050,7077–7095`, `roxy3d/out10tm/marquee.json:164,177,611,1462`. | Sorted canopy/body and light quads. Rasterize the two measured lines once per change at sufficient density and split their UV at the existing band boundaries. Preserve the event's temporary text on these bands. |
| Dear Leader, film and corridor posters | One `leader_body` (59×112 / 118×224) at z 1675, above the 1674 wall slice. Light and shadow baked. DOM portrait with emote, plate and lamp is the fallback. Three runtime film posters with fallback lettering/images fit the manifest wall matrices at z 500. Two earlier corridor DOM posters are J6 and Dogtober. Dogtober is baked, J6 gets an item-pack image with surviving timed sticker divs. Leader remarks use chatter speech. `lobby.html:1055–1086,1250–1319,3902–3985,5501–5511,6796–6821,6895–6901,7347–7360`, `shared/lobby-items.js:85–89,113–118`, `roxy3d/out10tl/leader.json:50`. | Source-over art, poster/placeholder surface per film, glyphs/stickers on their own wall face. Cache poster versions and dimensions, update when room films or winner change. |
| Door signage, practical lights and food counters | Three additive 2D LED canvases, z 901, two rows of 5×7 glyph patterns, six backing pixels per dot. JS scrolls long text in 75 ms steps and pulses sign/door cues. Two WC indicator images toggle with occupancy. Default base pack lists 14 prop loops: seven popcorn/menu/logo/letter animations, three pairs of idle/chase poster bulbs, one wet snack sheet. All 14 survive default peak gating. `loopcv=2` translates a prepainted sheet behind a crop, mode 1 blits a cell, mode 0 changes CSS background-position. Poster chases respond to cues and a random 20–45 s clock. With five steam placements and 26 marquee loops, **45 loop hosts** (normally a child canvas apiece). `lobby.html:1130–1250,5336–5353,7293–7331,7471–7559`, `roxy3d/out10t/manifest.json:16167`. | Dirty LED surfaces or instanced dots using the existing dot bitmap and scroll quantization. Select UV per cell, native source-over or additive blend. Share the steam texture. Keep covered fragments in the same depth order. |
| Claw, jukebox and news TV | Claw body in base pack, four additive chase images at z 3021. Idle/play/win step at 420/110/140 ms. Jukebox is a base occluder, TV is in partition_right. `out10tps` adds five light images: TV at 2042, pink/teal at 2558 and their front pieces at 2745. Up to four dance slots drive a 250 ms tube beat and floating notes. Mapped TV DOM face switches to BREAKING NEWS and a flipping picture. Five-minute slots and forced cues drive it, and glow steps at 180/250 ms. `lobby.html:4437–4583,6823–6857,6867–6881`, `roxy3d/out10tps/props.json:53,363`. | Per-piece additive tint/opacity plus a texture for the live TV face at its own z. Keep routing, win, dance, and news logic in JS. |
| Smaller lobby items | Two fallback WebPs (payphone 456×640, gumball 398×640) are replaced with pack quads at 1792/2343. Two slop menus (five soda and six nachos slice placements) use normal/alternate images, switch every 20 s and clip separately to supporting partition slices at slice z+1. One wandering gnome uses one of seven rendered bodies plus its separate live emote. A cloche, Buddy prize, clipboard, wet-floor sign, tickets, cups, tub and hats appear only as routes/cues require. `lobby.html:105–137,1639–1688,3955–4069,4388–4482,7268–7286`, `shared/lobby-items.js:39–59,81–98`. | Decoded crop sprites, held relative to actor anchors, and one depth entry per clipped board section. Keep gnome's emote over its body. Item-pack install is atomic and density changes reject stale completions. |
| Street traffic and water | Manifest has two directions each for bus, taxi, sedan A/B. Bus uses three body slices, cars two. Per vehicle there are body images, optional matching roof-rain sheets, light/indicator variants, optional wheel spray and wake. Open bus replaces the body set. Lamps/road spill and wake lie low, spray at top slice+1. Police variant adds five roof/road/lens pieces. Buses collect/release riders, cars can hit jaywalkers, water reacts to speed, siren combos and headlights affect rain. `lobby.html:2312–2379,2406–2535,2552–2695,7361–7390`. | Sort each slice by its longitudinal offset. Position all pieces from the shared anchor. Install complete density/door variants together, phase roof water and indicator independently, pass up to four headlights to weather. |
| Pavement, street life and doorways | Walking can add a 480 ms splash at foot z−1 and up to 30 drying prints at z−2. A passing vehicle can trigger a puddle sheet (ten CSS drops on fallback). A bus startles pigeons and the window dog. Gusts invert umbrellas and blow a newspaper across the street. Two hinged front leaves each have one SVG and five paths; their vertices and z change with proximity. Three screen doors, WC and four stall doors use position-anchored sheet shots. The general shot pool caps at 16, with a tighter admission check for ordinary one-shots. `lobby.html:1404–1434,2700–2785,2850–3008,4585–4713,5501–5528`. | Timed decal/sprite instances plus two small dynamic door meshes. Preserve rounded sheet frame, doorway hold/rewind, clips and cue-driven effects even when their objects overlap a walker. |
| People, staff and NPCs | Each figure has a zero-size `.w` root, shadow, ground wrapper, body, name, emote wrapper and sprite or text (typically seven elements before accessories). Six counter/usher staff positions in layout 3. Local admission has soft/hard thresholds 40/55, with separate moderation/staff and shared-room handling. Independent cat sheet NPC, optional 3D janitor, cpMOP/MOPPING penguin, mod jannies, Aristortle and temporary paired performers add state-dependent actors. 2D road reflections mirror the body including held objects via CSS. Ground shadows shrink on hops. Idle, gait, walking, shared combos, rides, queues, ambient trips and event poses drive transforms/visibility. `lobby.html:35–103,689–727,1441–1489,1543–1620,2044–2102,2211–2268,3009–3295,3371–3498,4072–4230,4716–4788`. | One sorted group per actor with local ordered draws for shadow, aura, body/emote, carried item, umbrella, cap, stub and name. Composite group opacity once where overlaps would otherwise brighten. Reflect about the fixed pavement contact, including foot inset and gradient fade. Each actor keeps identity and movement state independently of its texture. |
| Poll, projector and next showing | `out10tpoll` has 14 DOM background layers. Four 4×4 motion sheets use 16 poses, then four lit holds at 1107/1202/1297/1392. Three beam segments at 1094/1170/1243 and lens/pilot/vents at 1277/1259/1283 use additive blend. A 2.6 s reversible rAF roll maps progress to pose. Hold/lamp enables four additive clipped picture panes. Each contains three mirrored DOM subtrees (poll, suggestion strip, film effect) under a mapping to the same quad. Poll data and screen state come from the draft, with cards, posters, clocks, scrolling, winner and effects. Original CSS cloth/case and SVG projector survive load failure. Separate 360×160 next-showing board lies behind cloth. Standee visibility and bubble keep-out change as it opens. `lobby.html:7572–7585,7586–7820,7845–8169`, `shared/poll-screen.js:7–32,37–101,103–135`, `roxy3d/out10tpoll/manifest.json:35,158`. | One content surface in logical poll coordinates (1200 px wide), mapped onto four clip polygons, with four depth entries and the hardware layers. Reproduce dynamic text/cards/poster loading, animations and the film overlay once. Keep current hardware available until all new resources validate. |

| Foreground and display | Current paint, counts and driver | Draw in GL or retain HTML |
|---|---|---|
| Event actors and props | Usually zero, one directed show at a time. World-space SVG groups for Mirrorball (faceted ball, shafts, dance floor), Black Hole (vortex, tickets, flap), Infinity Foyer (door aperture, nested scene and likenesses), Glyph Cascade (glyphs/guest likenesses) and Marquee Photo (cast and marquee face). Native shows add a two-actor fight cloud, emoji bits, restroom hearts, Quickdraw words/marks and a crossing turtle. Re-education separately adds flash, beam, rings, ash, sparks, wave, wash, win text and stage jolt. Some parts have actor depth, others append to foreground `#fx`. CSS, WAAPI, JS phase/pose and independent timers all contribute. `concepts/cinema-mods/lobby-events.js:16–127,257–311,378–449`, `concepts/cinema-mods/incidents/paper-stage.js:5–100`, `concepts/cinema-mods/incidents/sidewalk.js:158–194`, `concepts/cinema-mods/incidents/marquee-photo.js:1–106`, `lobby.html:4074–4418,5680–5771,5806–6005,6071–6250`. | Map each cue to draw commands at its own parent/z, including cloned emotes, geometry, particles, text and camera shake. Keep the existing director, route guards, animation time and cleanup. Cache fixed SVG shapes as high-density textures or triangulate moving paths. |
| Weather frame | No separate decorative border image. The draft's composited weather frame corresponds to moving weather in the runtime. Mist (`#mist`, optional, z 69990) is one additive 1920×1080 GL pass over catch, rim, light, height. Fallback `#rain` at 70000 is one 960×540 2D canvas scaled to the stage, 520 streaks (90 near), building cutout. Baked `rain_fg.webm` at 70001 is 1920×1080 only, 144 frames/24 fps. Normally invisible as a video surface, it supplies the foreground sampler of additive `#rain2` at 70002. Extra rain uses three prepared maps, a video sampler, four headlamp uniforms and one full-screen triangle. Current weather passes have fixed logical backing. `lobby.html:272–274,346,3744–3788,4795–4969,4972–4989,5041–5174,5191–5335,6653–6674,7153–7186`; draft terminology in `docs/art-pipeline.md:214`. | Keep one GL context and the same logical weather UV/footprint. Reuse an offscreen weather texture between media steps. Combine foreground video exactly once. Preserve all fallback combinations when either video, maps or GL fail. |
| Foreground signs and cues | `#hang` at 80000 contains flat-mode hanging menu, signs and WC indicator, superseded by pack art. `#fx` at 85000 draws short-lived float labels, DINK/DONK, arrows, music, hearts, thrown/torn tickets, vote/win and show captions. They follow the camera. Some individual cues use different world parents (fight cloud, door glow). Count depends on simultaneous cues. `lobby.html:275–276,1087–1130,1623–1667,2044–2071,2312–2379,4280–4354,5336–5353,5742–5753,5843–5942,6133–6205`. | Use world or camera-foreground draws according to the original parent. Pre-rasterize text/emoji with the same fonts, reuse white glyph masks for color changes. Preserve event action rectangles used by speech. |
| Fly-through | Stage child video at 899, GL playback canvas at 900, optional debug HUD at 901. Their z values are **outside** the camera context. Flight explicitly hides speech and keeps the advancing lobby underneath. `shared/transition.js:153–199,1049–1067,1193–1237,1269–1302`. | One renderer can temporarily draw the flight instead of the room using the existing packed color/depth movie. Keep the video decoder, player clocks, data API and operator HUD. Retain the current overlay player during migration until held flight frames agree. |
| Screen-space speech | `#bubbles` at 86000 is a stage sibling of the camera. Default 8 active, configurable 2–14, plus outgoing 280 ms fades. One bubble has root, speaker, message, variable token children and an optional rainbow name. One tether SVG shared by the room, one group per tether. Six visual styles, three placement modes. `lobby.html:277–288,348–408,1327–1384,1704–1756,3500–3741`. | **Keep HTML/SVG** for this small layer. Preserve DGG's inline animated emotes, native font metrics, emoji, text wrapping/ellipsis and measured tail positions. Keep it inside the final graded stage. |
| Cinema look, house information and operator UI | One SVG filter graph applied to the entire stage; filter contents depend on preset. House information in this lobby is *marquee line 2*. The distinct House Notice card is loaded by the auditorium and panel (`auditorium.html:402–403`, `control.html:18–19`), with zero such card nodes in the lobby's script list (`lobby.html:540–548,8260–8261`). The optional rain tuner is body-level. The filter menu is a native dialog in a shadow root outside the stage. `lobby.html:612–649,5000–5012`, `shared/page-look.js:14–17,119–141`, `shared/scene-filter-menu.js:9–30,68–89`. | Preserve house status as graded, occludable board text. Keep operator controls HTML, outside the picture. Initially keep the stage SVG as the final effect on both the GL canvas and retained speech. |

## Depth contract for the shared renderer

* Coordinates are logical stage pixels, origin (900,350). Project `(u,v,zpx)` to `(900+60(u−v), 350+30(u+v)−zpx)`. Ordinary floor depth is `1000+round(100(u+v))`; draw smaller first. Hop height and staff counter step change pixels independently of floor depth. Walkers use `frontV`: outside the glass span use raw v, within u=2.9–13.1 a walker just outside (9.05≤v<10) uses 10, an inside walker uses min(v,16.85−v). Event override then doorway override then ordinary depth has priority. `lobby.html:655–662,1592–1617,3366–3371,3413–3447`.
* Pack records carry logical rect, footprint, height, parent/slice z, and in places polygon or tile metadata. Cycles world-position masks were cut offline into straight-alpha PNGs. For sliced parents the whole image sits at the lowest slice z to fill antialias seams. Wall-top polygons for partition_left, restroom_side_wall and restroom_closet_wall sample the lit plate at the slice depth and grow by 1.5 px. One 159×99 side-wall slice has an extra polygon trim. A stable tie-breaker must reproduce each top preceding its face, receiver after its owner, and younger actor at equal depth. `roxy3d/out10t/manifest.json:12,9832,14674`, `lobby.html:6761–6774,7189–7251`.
* Door traversal uses the projected opening polygon, relative to the standing walker's origin. Behind its threshold a shut door hides the entire group; while open it clips the group and can darken the body and hide its shadow. Front glass leaves use the current hinge angle and variable z. Bus body z is `depth(u+slice.du,lane)`, roof rain follows the same z after that slice. The glow/wake, hand props, poll's four polygon clips, marquee's quarter-tile bands, and menus clipped at partition slices must remain interleavable. `lobby.html:2668–2695,2768–2785,2859–2887,2899–2949,3992–4014,6979–7003`, `shared/poll-screen.js:62–96`.
* A whole-room per-pixel camera depth texture is unnecessary for parity and would lose multiple translucent contributors if used as a single cutoff. `height.png` describes rain-catching surface height; `light_floor.png` contains lighting and floor coverage. Neither encodes the complete room's camera depth. The fly movie **does** contain depth tiles for its moving camera. Keep that separate depth test for flight cards. Use local polygon coverage (stencil or a mask texture), alpha compositing, and stable ordering for the ordinary room. `lobby.html:3824–3858,5041–5095`, `shared/transition.js:1–16,78–102`.

## Camera, density and text

`SB.mountStage` fits or covers a fixed 1920×1080 stage, centers it, and publishes scale and the actually visible rectangle. Wide defaults to (960,540), x=1040 with cover. Follow, next arrival, room peek, poll and event shots choose targets; critically damped pan/zoom and clamping limit the view. The camera writes translate(960−x·z,540−y·z) rounded to hundredths and scale(z) rounded to four decimals. `toScreen` uses the unrounded state. Wide zoom 1–1.6, normal follow 1.2–3 (default 1.85), poll fit up to 10. From wide+0.08 over 0.45 zoom, canopy, front glass and their named children fade, alpha quantized to 1/50, normally to 0.25. The two hinged front doors retain more opacity, 0.5 + 0.5 times the canopy alpha (`lobby.html:185–189`). Preserve per-layer opacity where overlapping faded pieces accumulate. `shared/core.js:86–102`, `lobby.html:767–778,6011–6056,6249–6312,8154–8169`.

Effective art density is min(maxres/1080 if specified, stageScale × devicePixelRatio × (initial director enabled ? configured URL zoom : 1)). Strictly **greater than 1.3** selects 2x. This is reserved headroom, independent of intermediate pan frames and of subsequent panel zoom. The initial video calculation uses window fit before mount. On resize, plates, loops, item and poll packs, cars, NPCs, held umbrellas and active shots have separate refresh paths. Item selection can also multiply by accessory scale. Images fall back to 1x on missing files. Wet sheets default to 1x even when the rest is 2x; the moody manifest has only `wet_snack`. Preserve these choices and fixed-size exceptions such as LED backing, weather and the 1080p foreground movie. `lobby.html:767–778,1156–1195,1670–1688,2406–2427,2703–2721,7159–7175,7547–7569,8173–8192`.

Render the visible viewport at backing-store device pixels, transforming world vertices directly into that viewport; avoid zooming an already-flattened 1080p canvas. Keep logical UV and camera rounding separate from texture resolution. Reuse 2x sources throughout a move. Text surfaces need enough texels for the largest supported projected size, especially the poll close-up. Repaint on density or font change. For floor names use cached browser-shaped glyphs, Roboto 500 14 px, the dark pill, shadow, flair colors and a 3 s gradient through the rainbow glyph mask. Their priority (followed, janny/always-visible, then recent), overlap suppression, .4 s opacity transition and actor z make them **world sprites**. For in-world film text, use Canvas2D composition with explicit wrapping and font readiness, cache by content/font/density, then draw textures through the correct wall matrices and clips. Poster URLs can come from the film service; verify CORS/same-origin proxy behavior before upload. Existing HTML images may display even when GL upload would be forbidden. `lobby.html:24–30,43–59,3371–3498,6981–7050,7581–7699,7909–8016,8106–8125`.

Speech is in stage pixels at every zoom. Project the standing head anchor, reserve the actual cover crop, and run layout after name/bubble measurement. Static (default) pins to the speaker, clamps and can route around an event. Stack orders and displaces boxes with a spring to avoid overlaps and keep-outs. Leash constrains distance (default 170 px), can collapse an older bubble to a chip, and draws a tether. A hidden or blocked line holds its lifetime; the normal visible duration is 5.5 s. Preserve the 24 px inline emotes, 64-character rendering budget, queue, tail and fade. A single CSS filter on the stage keeps speech subject to lens distortion, echo and halos with the room. A GL-only look before HTML speech would miss those pixels. A fully GL final look requires reproducing the entire speech surface first; a second application of the filter to each sibling would give the wrong blur and displacement near their edges. `lobby.html:1327–1384,1704–1756,3500–3741,6599–6608`, `shared/core.js:352–374`.

## Emote fidelity

Today `shared/core.js:135–221,266–374,392–428` loads the DGG catalogue, emote CSS, image URLs and flair/facing data, measures a real styled sprite, and builds a scaled wrapper around the live emote. Text decoration and inline chat tokens use the browser's CSS cascade. Local cpMOP/MOPPING is an animated 144×128, 15-frame WebP. Cinema chooses the wearable emote (including defaults and exclusions); the lobby fits it in 50 px height and 74 px width, centers on the feet, sets flip/rare-sheet overrides and retries slow or failed backgrounds. Gait, attachment positioning, emote swaps and sunny/rainy street looks are additional actor state. `shared/cinema.js:34–105,135–181`, `lobby.html:1441–1570,1670–1688,3371–3481`.

Reuse the fly sampler's **asset resolution and CSS probe**, with a fidelity check at lobby zoom. The same-origin image proxy maps versioned CDN URLs. A hidden iframe copies stylesheets and the page body sibling shells; it samples only after styles are ready, otherwise the page probe runs. WAAPI sampling pauses the animations, sets their times, reads background position/size, transform/origin, opacity and frame duration. GIF and local animated WebP have decoded-frame paths. The atlas packs padded cells and UV/duration records, reuses distinct emotes, builds in slices and supplies separate name labels. `shared/transition.js:313–385,386–475,477–540,542–675,1049–1087`. The current flight limit is 24 sampled frames per asset (16 samples for a smooth cycle by default), fewer on atlas overflow; finite animations can be represented by their end state. Its opacity expression at line 450 also maps exact zero to one. The probe does not capture arbitrary animated CSS properties, pseudo-element output or a particular wearer's in-progress animation. A successful iframe-versus-page probe comparison only compares those sampled fields.

For ordinary walkers, reuse identical assets across people but keep animation phase, rare pose, flip, transient costume and opacity per wearer. Compare native sheet sampling and actual alpha silhouettes to the original CSS, including moving offsets, transparent tails, REE, square exclusions, rare/gold cells, animated WebP and late loads. Retain source pixels or higher-density atlas pages for zooms where the fly cell would enlarge visibly. Use variable sheet/frame durations and bounded uploads, with explicit missing/overflow telemetry. `DD_FLY_PROBECHECK` should report nonzero compared samples and no differences. Also test actual pixels from the live sprite and the GL quad. Past matched probe samples and held fly frames are scoped to that player. `roxy3d/PROGRESS.md:4182,4265–4276,4286–4288`.

## Blending, weather and looks

The PNG contract is straight (unassociated) alpha. Choose one conversion point. With premultiplied samples, source-over RGB is `S + D(1−Sa)`; additive on the opaque room is clamped `D + S`. Match filtered edge texels and sRGB display arithmetic. CSS screen blend is distinct from additive; preserve screen on the sky/wet hosts and in the grading graph. CSS opacity on a stacking context applies to the combined child result. Use a temporary local surface only for groups whose children overlap and fade together. The existing `additive()` preprocesses lights in an offscreen GL context, emitting color×alpha with zero alpha so normal source-over adds their light; its bitmaprenderer/2D and CSS alternatives matter when taking reference shots. A direct GL add can use the original straight PNG once. `roxy3d/out10t/manifest.json:9768`, `lobby.html:184–194,7406–7467,7507–7546`.

Actor light is selected four times per second at the projected feet. Outdoor `light.png` is blurred into a 480×270 lookup, with special marquee and entrance regions. Indoors `light_floor.png` is blurred at the same grid and classified using alpha, RGB and luma thresholds. The current SVG filters implement channel gains/lifts on the emote, with staff/janny exclusions and rare-glow overrides. Keep the classification result and phase per walker; continuous per-pixel lighting would change its look. Wet reflection uses a live mirrored ground/body, aligned by an alpha-derived foot inset, clipped with a gradient and suppressed on rides, under the canopy and for low alpha. `lobby.html:79–100,3791–3862,4716–4788`.

Mist uses catch/rim/lamp/height to illuminate animated spray, crowns and edge plumes. Four selectable styles and gain, default off. Extra rain defaults to a weather mixture of light, steady, downpour, curtains and deluge. Fine/near streaks, curtains, crowns and fall speed have independent weights. Hold 40–120 s, fade over 12–20 s, four fixed alternatives. Setup prepares a red/green mask for extra/baked rain, moves splash catch from sheltered ground to canopy roof and removes both rains in the low side strip using the height threshold. Air lighting fills holes from blurred coverage-normalized lamps. Carry over the exact shader, linear/clamped samplers, original 1080p pixel coordinates and wrapping clocks. Extra rain usually redraws on a new 24 fps baked frame; after a 120 ms stall it resumes clock steps. Mist and foreground use additive color/alpha. `lobby.html:4795–4969,4982–5046,5047–5152,5160–5233,5234–5333,6653–6674`.

The looks are Off or IDs 0–12 in this order: After-hours mall, Pearl diffusion, Chrome & cyan, Pink halation, Miami dusk, Anamorphic neon, Star-filter glass, Curved CRT, VHS rental, Milk-glass pastels, Ultraviolet arcade, 35 mm midnight, Neon rain. Preserve the director's seeded per-room order/offset, server-time anchoring, default 30 s boundary, manual selection and strength. SVG uses **sRGB** saturation, sampled 33-point channel curves, highlight extraction, colored blur and screen blend; #5 has anisotropic blur, #6 diagonal 5×5 convolution, #7/#12 lens displacement, #8 offset/weighted VHS echo, #7/#11 vignette and #7/#8/#11 scanlines or grain. Final strength mixes result with source. Preset changes replace the graph at a boundary; there is no timed look-to-look dissolve in this code. The PNG inputs are lens 256×144, falloff 160×90, grain 96×96 and scanlines 5×5 with no 2x versions. The auditorium alone takes the keyed-aperture branch. If speech later moves into GL, port this graph to ping-pong passes after the full stage composite, matching kernel units, edge sampling, LUT interpolation and alpha. `shared/obs-look-director.js:8–50`, `shared/page-look.js:14–46,49–140`.

## Runtime contracts and QA switches

* **Keep room state and transport outside the renderer.** Real DGG WebSocket messages, tokenization, flairs, walk-ins, purge/combo, room SSE and authoritative snapshots feed the same JS simulation. With `everyone=1` the nick-mention filter is open. The server distinguishes page, stable screen id, OBS and capabilities; on room failure Cinema can fall back to real local walk-ins. Routes, crowd throttles and animation clocks still decide what is visible. The panel link is a separate SSE `/ctl/events?page=lobby&id=…`; status goes to `/ctl/state` every 1.5 s, single in-flight (3.5 s timeout). Preserve roster nick/emote/status, director, timed cue, actual and URL settings. `shared/core.js:599–644,671–722`, `shared/cinema.js:40–42,152–245`, `lobby.html:1397–1402,2102–2268,6325–6422,6461–6592`.
* **Panel and data.** Handle follow/random/next/wide, director/every/zoom, pollscreen/pollzoom, peek/gag/fly, settings, runEvent with request ID, add/say/remove, reeducate and room-targeted reset. Dispatch shared-room events through their existing path to avoid double application. Poll build/open/result and suggestions change on their own network clocks, as do the cinema's film list and house/seat status. Preserve source, timer, decoded poster and countdown updates even if content is cached. `lobby.html:612–649,1250–1319,6340–6422,6530–6592,7881–7909,8003–8153`, `control.html:677–715,800–817`.
* **Events.** All nine lobby entries in `concepts/cinema-mods/events.html:17–28` can run automatically or by name. Their IDs are `marquee-photo`, `black-hole`, `mirrorball`, `infinity-foyer`, `glyph-cascade`, `yee-vs-pepe`, `restroom-gag`, `quickdraw`, `aristortle`. Named preview normally runs once; `events=1` also enables rotation there. A panel request works with Auto off but still needs eligible guests, room phase, routes, visibility and director availability. Native pair casting, temporary doubles and costume restoration matter. Mirrorball/Black Hole have their own schedule and the smaller stories have a shuffled rotation. Preserve world position, event pose/depth, concealment, projected action rectangle, marquee letter bands, actor emote access and cleanup for pending or interrupted shows. Infinity Foyer, Black Hole cries and poster remarks use incoming chatter speech. Port the specific selected incident exports; the modules contain unreleased alternatives. `concepts/cinema-mods/lobby-events.js:184–311,339–449`, `concepts/cinema-mods/incidents/sidewalk.js:158`, `lobby.html:1734–1750,4130–4387,5960–6005,8220–8256`.
* **Flight and bridge.** `DD_FLY.figures()` exports stable id, nick, tile coordinates, stand height, staff/ride/status, alpha, color/rainbow, emote name, measured size and flip. `live()` updates id→position/lift/ride/alpha/flip for part A, `wide()` interrupts events and clears the shot, `camera()` exposes the target. Preserve these values from model state even after removing `.em` and `.nm`. The player reads both room rosters (age/seats), auditorium layout, flight metadata, packed video and screen content. It attaches to `#stage`, uses its bounds/DPR, hides/restores `#bubbles`, keeps faces and names in its own atlases, and aligns/cuts at the authored frame. Local panel cuts warm the destination source off-canvas first (five seconds); the flight warms cinema and calls `/cut-to-cinema`, reverse cut uses `/warm-lobby`, `/cut-to-lobby`. The hosted shim handles keyed data, relay and bridge routing; package and hosted builds already share the art selection. `lobby.html:8196–8219`, `shared/transition.js:153–230,697–718,1127–1194,1196–1302`, `obs-bridge.js:5–8,267–277,485–489`, `control.html:677–715`, `web/shim.js:1–35`, `package/art.js:3–43`, `web/build.js:60–83`.
* **Off program.** OBS keeps the two sources loaded. Hidden rAF can stop while the 40 ms watchdog still calls the same frame when the last update is over 150 ms old (dt clamped to 0.1 s). Independent intervals, SSE, image decode, videos, the item rAF and poll rAF have different lifetimes. Hidden vehicle swaps skip waiting for decode, marquee house polling and video-stall nudges check visibility; idle flight prep skips hidden documents. Events suspend on visibilitychange, OBS source inactive/hidden, or unload. Keep the simulation and data current under the flight; a visibility-aware renderer can suppress redundant draws, but must budget texture preparation and redraw a complete frame before a cut. Recheck direct first-show separately from panel prewarm. Prior timings and their scope are in `roxy3d/PROGRESS.md:4178–4184,4258–4276`. Source in `lobby.html:639–649,2452,6594–6610,6677–6686,7123–7133`, `shared/page-look.js:121–141`, `shared/transition.js:1326–1334`, `concepts/cinema-mods/lobby-events.js:193–215,248–254`.
* **Flat fallback.** With missing/invalid main manifest or `art=flat`, draw sky/street/building into `#bg` and per-depth prop canvases with the existing iso geometry and density. Five initial poster/sign positions, flat hanging signs, procedural rain and fallback CSS figures still work. With valid layout 3, two old signs/posters are removed, the three surviving title boxes are superseded by LEDs and the poll starts. Optional pack failure is independent. A first GL port can retain the legacy path for context/resource failures and QA baseline. `lobby.html:778–1055,1056–1130,5501–5511,7052–7070,8173–8192`.

### Switch and hook index

These are the names read by the lobby and the scripts it loads at this revision. URL choices initialize a page; persisted panel settings can override the corresponding values after connection. In the baseline log both `urlSettings` and effective settings. Flags that select implementation details still need a defined baseline/QA meaning after porting.

| Area | URL keys and behavior | Source |
|---|---|---|
| Room and shared core | `everyone=1` real walk-ins, `tag` audience mention, `room=0` local decision path, `relay` socket host:port, `ctl=0` control link, `live=1` reload watcher. Shared core also parses `f, chat, chatbar, chatcrop, title, sub, until, cmds`; several configure shared widgets other pages mount. `green` is a shared color option. `demo` is the synthetic mode, excluded from QA. | `lobby.html:540–548,6571`; `shared/core.js:19–31,708,766–780`; `shared/cinema.js:40–43,156–187,265`; `shared/live.js:7–21` |
| Framing and rendering | `fit=cover, fitx, widezoom, zoom, director` (0 disables or numeric follow interval), `maxres` art-density cap, `art=flat, artdir, layout`, `wcontain=0` CSS layout containment rollback. The look pack is fixed to moody. | `lobby.html:562–591,767–778,6011,6249–6251,7055,8173–8192` |
| Marquee, poster and prop art | `marquee, marquee1, marquee2` (custom lines, dash blanks), `mqlines, mqhouse, mqfade, mqdry, mqbody, mqmerge, mqfold` (last two are earlier pack paths bypassed by baked art), `leader, leaderart, posters, props, propsdir, slop, gnome, bridge` (bridge street board opt-in). | `lobby.html:596–653,1391,3869–4022,6250,6701–6828,7176` |
| Raster comparisons | `loop, loop2x, wet2x, loopmin, loopcv` (0 CSS/1 cell canvas/2 sheet canvas), `addgl, ledbmp, walltops` (0 off or debug magenta), `pollscreen, pollzoomx`. | `lobby.html:768,1171,1277,7077–7095,7149–7199,7413,7470,7547–7559,8129–8169` |
| Weather and light | `sky, wet, life, lifetest, snark, street2`, `mistdir, mist, mistgain`, `morerain, moreraingain, weather, rainfps, rainspeed, raintune, beams`, `light, refl`. Rainfps 0 draws every display tick, morerain 0 disables extra rain, mist defaults off. | `lobby.html:443–490,514,591,3787–3802,4593,4991–5029,5216` |
| Actors, show and speech | `crowd, quit, janitor, janidle, gaits, gold, goldtest, goldbus, clawtest, dancetest, chatfx, lobbylife, fight, event, events`. Speech `bubstyle=0..5, bubmode=static/leash/stack, bubbles, leash, bubdebug`. `filtercontrols=1` opens operator menu (also Shift+F). | `lobby.html:1331–1345,1391–1456,1704,1966,2209,2307,2552,3124,3190,3700,4072,5782,8220–8256`; `shared/scene-filter-menu.js:75–89` |
| Fly playback | `fly` seconds to play/repeat, `flyhold, flylive, flytol, flyghost, flyscreen, flyscreentol, flyalign, flyhud`, `flybridge, flycut, flycutdry`. Implementation A/Bs `cpuFrames, asyncShaders, primeBuffer, sliceAtlas, earlyPrep, emoteprobe`. The QA page loads transition-qa and also accepts `flydir` to select the flight assets. | `shared/transition.js:26–53,386,697–699,1127,1194–1237,1269–1335`; `lobby-qa.html:8260`, `shared/transition-qa.js:26–35` |
| Hosted entry point | Injected shim supplies `DD_WEB`, scopes requests by `k` and handles the hosted relay, bridge and operator connection. Preserve query/hash handling for `relay, obs, obsport, obsscene, obsfilm, obsfull`; keep actual connection values outside captures and reports. | `web/server.js:60–61`, `web/shim.js:16–35,50–52,399–411` |

`window.DD_ROOM_PAGE='lobby'`, `DD_ROOM_CAPS='peek,vote,timedstall'`; `DD_FLY.{figures,live,wide,camera}` is the room-side interface. Player globals are `DD_FLY_PLAY` (start/cut options), `DD_FLY_VIDEO` (media element), `DD_FLY_GHOST` (override), `DD_FLY_PROBECHECK` (iframe comparison), `DD_FLY_ANIMATED` (multi-frame entries), `DD_FLY_CARDS` (card state/drawability), `DD_FLY_SEEK` (frame), `DD_FLY_SCREEN` (screen state/QA). Keep the original creation times and return shapes. Other operator/test interfaces are `cinemaEvents.play/stop/status`, `__chatfx`, `__doors.screen/stall/look/front/walker`, `__bubStats`, `__leader`, `__lobbyLife`, `__props`, `__street2`, `__fight` and `__additive`, plus `SB`, `Cinema` and `CinemaPageLook.update`. Keep F/R/W/Escape/D controls and T for flight. Replace QA inquiries into DOM nodes with equivalent renderer-state readouts as part of the future port. `lobby.html:540–541,2392,2970–2990,3699–3720,3949,4415–4418,4583,4714,5943–5958,6314–6322,7450,8202–8219,8255`, `shared/transition.js:190,1027,1302–1335`.

## GPU memory at 2x

Approximate *allocation* in MiB (2²⁰ bytes). PNG IHDR width × height × 4, once per unique selected file, RGBA8, one level, no compression or mipmaps. Sheets cost the full grid even when the visible cell is small. The selected set assumes successful full packs, default peak threshold 9, shared steam, 2x art with the existing wet exception, one density resident, and the wall-top lit plate. Inclusion in the table is a budgeting choice, not proof Chromium uploads a hidden element.

| Named allocation | Unique textures | MiB |
|---|---:|---:|
| Base and lit dry plate (dry mask and wall tops reuse them) | 2 | 63.28 |
| Main occluder parents and slices | 151 | 42.36 |
| All base-pack street state patches and four claw light pieces | 17 | 3.36 |
| Main prop sheets plus shared steam | 15 | 75.67 |
| Whole marquee, 24 slices and 26 selected chase sheets | 51 | 246.57 |
| Leader and prop light add-ons | 6 | 1.81 |
| All poll hardware/poses | 14 | 75.43 |
| Complete lobby item pack as currently decoded | 30 | 67.08 |
| **Named art subtotal** | **286** | **575.55** |

A concrete planning scenario adds **39.55 MiB** for one 4K base-loop frame and one 1080p foreground frame, **23.73 MiB** for the three 1080p rain maps budgeted as RGBA8, **80 MiB** for a 4096² emote atlas and 2048² label atlas sized like the fly player, and **63.28 MiB** for two 4K RGBA intermediate targets. The subtotal with these additions is **about 782 MiB before** the final display buffer, vehicle and NPC variants, transient show/poster/poll-content textures, optional mist, compositor surfaces, video decoder pools and allocation padding. Each additional 4K color target costs 31.64 MiB (1080p is 7.91 MiB). A cached native weather output adds 7.91 MiB. A separate simultaneously warmed fly atlas pair can add another 80 MiB at level zero. The current fly player generates a full mip chain for the 4096² emote atlas (about 21.33 MiB extra for that atlas alone, `shared/transition.js:623–629`). Actual framebuffer size depends on output viewport/DPR. Atlas packing, double buffering during density swaps and concurrent hidden-room residency can raise peak markedly. CPU-side image decodes are separate. No GPU allocation or frame time was measured in this phase.

For scale, uploading **every** 2x PNG from each directory, including alternate plates and unused variants, would cost 756.60 MiB (out10t), 264.38 (out10tm), 1.71 (out10tps), 0.10 (out10tl), 75.43 (out10tpoll), 67.08 (out10titems), or **1165.30 MiB** before video or targets. This is an alternative inventory total. Do not add it to the selected subtotal. The largest saving available without a picture change is avoiding duplicate uploads of shared plates and sheets; next measure actual peak residency with the poll down, a bus at the door, both rooms warmed and a flight starting. Preserve input dimensions and zoom clarity under any eviction policy. Allocation sources: `lobby.html:7077–7095,7135–7252,7302–7331,7547–7569`, `shared/lobby-items.js:125–150`, `shared/poll-screen.js:103–132`, `shared/transition.js:38–48,542–545,637–639`.

**Worktree dependency for flight QA.** The expected `roxy3d/fly/transition/transition.webm` and `transition-camera.json` are absent in this checkout. `roxy3d/qa11/cinema_layout_13.json` is present. The player reads the first two from its flight directory and the packaging manifest requires them. Use a staged, complete QA asset set before a flight or full package comparison. This inventory verified the player contract from source; it did not decode an unavailable flight. See `shared/transition.js:32,177–190,1242–1250` and `package/art.js:1–100`.

## Equivalence run for phase 2

1. **Establish a repeatable reference.** Serve the pinned legacy lobby and the candidate on the authorized test setup with headless Edge and the same real relay, `?everyone=1&relay=127.0.0.1:18784`. Do not send control/bridge calls to production. Wait for fonts, emote CSS, poll/item decodes and both media streams, then for a populated room. Log source revision, browser build, viewport, DPR, scale, chosen URLs/densities, counts, effective settings, look ID, room phase and media dimensions. Use the room state/roster to check exterior, counter and jukebox occupancy. Keep a clean-start case too. An empty room cannot validate crowd occlusion.
2. **Capture one simulation twice.** Prefer a QA-only draw-backend selector in one frozen page. At the end of one simulation tick save camera, actors/ids, time/PRNG outcomes, routes, depth/tie order, event/poll phase, current light/weather uniforms, active sheet cells, name/bubble layout, media frame indices and CSS/WAAPI phases. Hold ingress/interval callbacks until both renders complete, pause media at decoded frames (confirm with video-frame callbacks), pin animated emote frames and sample CSS at recorded times. Render legacy and GL from the same state including HTML overlays. Allow paint/composite between captures without advancing simulation. With separate pages, replay that captured real state and reject mismatched state hashes. CDP virtual time or pausing JS alone does not freeze media, compositor animations, GIF/WebP or decoder state. Take a repeated legacy A/A and GL A/A before interpreting an A/B.
3. **Capture native physical pixels.** With CDP device metrics and `Page.captureScreenshot` take lossless PNGs from the actual surface. Cases: 1920×1080 at DPR 1 and 2, verify PNGs are 1920×1080 and 3840×2160; test just below/above the 1.3 **art** threshold separately (`director=0` for true 1x at DPR 1). Default director at DPR 1 normally selects 2x. Keep warm and cold wide shots, mid-move and settled follow close-ups, cover crop, poll close-up and return wide. Log subpixel camera transforms. Check output at 100% and stream size.
4. **Probe the difficult pixels.** Capture walker on each side of the glass, a slice tie and roof seam, both ends of a bus, walker entering/behind a partly open stall or screen door, reflection/umbrella, gold/animated emote, moving name, bubble chip/tether and all three speech modes. Capture canopy at full and partial transparency; poll mid-roll, fully lit with live cards, countdown and winner, then mid-retract; vehicle headlight over rain, dark neon dip and mist on/off. Include decoder fallback and context restoration. For every named event check cast, camera, legibility, return to route, and the first ordinary frame after interruption. Include restored first-visible, warmed cut, fly start/seek/end and recovered speech. Confirm panel and hosted/zip entry points select the same state and resolvable media.
5. **Validate look boundaries.** Compare Off first, then all thirteen presets on the same frozen content, including text and silhouettes at the edges. Capture immediately before a director boundary, the first painted frame of the new look, and one settled frame. Exercise manual selection with Auto off and confirm the independent auditorium setting. Check CRT displacement, halo crossing a bubble edge, VHS offset and grain tile origin. A matching central crop cannot validate a full-stage filter.
6. **Score and inspect.** Require equal dimensions and non-empty decoded frames/ROIs. Record exact-match fraction, per-channel absolute-error histogram, maximum, p99/p99.9, fraction above 2 and 4, and connected regions of disagreement. Compare global, high-motion/effect and named foreground crops separately. Save original, candidate and amplified difference. For integer-aligned opaque 1:1 plate interiors aim for **zero** differing pixels. Provisional gate for matched, ordinary frozen art: ≥99.9% of channel samples within 2/255, with no coherent displaced edge, seam, wrong depth or missing glyph. For interpolated translucent edges, text AA, video conversion and graded blur, isolated errors of a few levels are plausible; calibrate against the A/A noise floor and inspect those crops individually. Escalate a systematic shade shift, timing/geometry error or any missing actor even if aggregate passes. Do not mask an unmatched animation into a pass. These are proposed gates; there is no measured equivalence result yet.
7. **Measure performance separately after picture parity.** Use defined wide/close moves, look changes, off-program first show and panel warm cut. Report settled frames separately from moves and first visible draws at 60, 30 and uncapped. Count actual draws, uploads, GL resources and peak GPU memory with the other room loaded. Compare the same native resolution and crowd. The 29–30 Nov observations in `roxy3d/PROGRESS.md:4184–4223,4248–4293` give the prior failure signatures and explain why a successful warm run alone is insufficient.

## Source dimensions and layer register

All sizes below are physical source pixels. The two columns were read independently from the PNG headers in this checkout. A sheet size includes every cell. Each filename is relative to the indicated folder, with the printed name selecting its 1x file and the matching @2x suffix selecting its 2x file. The register includes unused or fallback art so a port can distinguish disk contents from the working set above. Manifest line numbers in the last column point to the first file in each group (or the file-list checksum entry where the manifest omits it).

For generated surfaces the three LED canvases are each 648x138 (108 columns by 23 rows, six pixels per dot). The separate next-showing board is 360x160. The poll layout is 1200x664, with 128x128 grain, 400x400 dust, tint, vignette, scratches and a moving bar. Poll picture and suggestion/card contents vary with the live data. The menu, bulbs and indicators retain the logical dimensions of their manifested cells when density changes. DGG sprites and remote film posters have no fixed pair of shipped source sizes. Read the loaded image, crop and measured CSS box for each actual asset. Sources: `lobby.html:1156–1226,7581–7585,7697–7734,7909–8016`.

### Core depth pieces

The count is the number of child slices, excluding the whole-parent placement. A single child can still have a corresponding parent. Depth span is the minimum and maximum authored child z (parent z for the single unsliced object). Source records carry the x/y/width/height of each placement.

| Parent | Child slices | Depth span | out10t/manifest.json line |
|---|---:|---|---:|
| `partition_left` | 5 | 1789 to 2157 | 14 |
| `partition_right` | 9 | 1808 to 2572 | 430 |
| `boxoffice` | 4 | 1953 to 2209 | 1162 |
| `snack` | 6 | 2041 to 2541 | 1499 |
| `podium` | 1 | 1855 | 1994 |
| `bench` | 2 | 2775 to 2845 | 2094 |
| `standee_1` | 1 | 2744 | 2273 |
| `standee_2` | 1 | 2594 | 2373 |
| `palm` | 2 | 2594 to 2646 | 2473 |
| `street_lamp` | 1 | 2544 | 2652 |
| `bus_stop` | 14 | 1802 to 2302 | 2752 |
| `glass_left` | 6 | 2245 to 2695 | 4019 |
| `glass_right` | 3 | 3000 to 3160 | 4514 |
| `entrance_post_1` | 1 | 2741 | 4772 |
| `entrance_post_2` | 1 | 2961 | 4872 |
| `entrance_header` | 3 | 2777 to 2924 | 4972 |
| `paste_wall` | 0 | 1685 | 5230 |
| `entrance_neon` | 1 | 1859 | 5285 |
| `restroom_entry_wall` | 3 | 1349 to 1542 | 5385 |
| `restroom_stall_1` | 2 | 1474 to 1529 | 5643 |
| `restroom_stall_2` | 2 | 1574 to 1629 | 5822 |
| `restroom_stall_3` | 2 | 1674 to 1729 | 6001 |
| `restroom_stall_4` | 2 | 1772 to 1828 | 6180 |
| `restroom_sinks` | 1 | 1574 | 6359 |
| `restroom_dryer` | 1 | 1373 | 6459 |
| `restroom_service` | 2 | 1957 to 2035 | 6559 |
| `front_solid_wall` | 4 | 1934 to 2161 | 6738 |
| `queue_front` | 5 | 2332 to 2668 | 7075 |
| `queue_back` | 4 | 2323 to 2587 | 7491 |
| `corridor_standee_1` | 1 | 1390 | 7828 |
| `corridor_standee_2` | 1 | 1747 | 7928 |
| `corridor_bench` | 2 | 2181 to 2252 | 8028 |
| `corridor_fountain` | 1 | 1981 | 8207 |
| `corridor_bin` | 1 | 2533 | 8307 |
| `corridor_extinguisher` | 1 | 2054 | 8407 |
| `restroom_side_wall` | 6 | 1674 to 2158 | 8507 |
| `restroom_closet_wall` | 3 | 1890 to 2082 | 9002 |
| `restroom_entry_leaf` | 1 | 1449 | 9260 |
| `bridge_board` | 2 | 2854 to 2926 | 9360 |
| `claw` | 1 | 3020 | 9539 |
| `jukebox` | 1 | 2557 | 9639 |

### roxy3d/out10t

Geometry and placement source: `roxy3d/out10t/manifest.json`. For each row the grid and cell are at 1x. Double each cell dimension at 2x. A dash denotes an image or a layout without a grid in the manifest record.

| Filename(s) | 1x W x H | 2x W x H | Sheet grid, cell, timing | First source entry |
|---|---:|---:|---|---|
| `ads/eatfresh.png` | 169x162 | 338x324 | - | `manifest.json:17681` |
| `ads/paste_wall.png` | 55x63 | 110x126 | - | `manifest.json:17770` |
| `ads/shelter.png` | 40x84 | 80x168 | - | `manifest.json:17726` |
| `ads/wcat.png` | 241x223 | 482x446 | - | `manifest.json:17636` |
| `base.png`, `bg.png`, `catch.png`, `full.png`, `height.png`, `light.png`, `light_floor.png`, `lit_bg.png`, `lit_bg_dry.png`, `rim.png` | 1920x1080 | 3840x2160 | - | `manifest.json:14677` |
| `cat/sit.png`, `cat/sleep.png` | 512x384 | 1024x768 | 8x6, 64x64 cell, 48f @ 16 fps | `manifest.json:16529` |
| `cat/stretch.png` | 512x256 | 1024x512 | 8x4, 64x64 cell, 32f @ 16 fps | `manifest.json:16617` |
| `cat/walk_minus_u.png`, `cat/walk_minus_v.png`, `cat/walk_plus_u.png`, `cat/walk_plus_v.png` | 320x128 | 640x256 | 5x2, 64x64 cell, 10f @ 12 fps | `manifest.json:16563` |
| `claw/claw_chase_0.png` | 89x163 | 178x326 | - | `manifest.json:18778` |
| `claw/claw_chase_1.png` | 90x163 | 180x326 | - | `manifest.json:18792` |
| `claw/claw_chase_2.png` | 45x33 | 90x66 | - | `manifest.json:18806` |
| `claw/claw_chase_3.png` | 68x39 | 136x78 | - | `manifest.json:18820` |
| `doors/restroom_entry.png` | 412x720 | 824x1440 | 4x4, 103x180 cell, 16f @ 18 fps | `manifest.json:18233` |
| `doors/screen_1.png`, `doors/screen_3.png` | 460x724 | 920x1448 | 4x4, 115x181 cell, 16f @ 18 fps | `manifest.json:17184` |
| `doors/screen_2.png` | 480x724 | 960x1448 | 4x4, 120x181 cell, 16f @ 18 fps | `manifest.json:17232` |
| `doors/stall_1.png`, `doors/stall_2.png`, `doors/stall_3.png`, `doors/stall_4.png` | 400x576 | 800x1152 | 4x4, 100x144 cell, 16f @ 18 fps | `manifest.json:17915` |
| `items/buddy.png` | 18x18 | 36x36 | - | `manifest.json:17378` |
| `items/cap_cashier.png`, `items/cap_usher.png` | 28x12 | 56x24 | - | `manifest.json:17343` |
| `items/clipboard.png` | 14x18 | 28x36 | - | `manifest.json:17389` |
| `items/popcorn.png` | 16x20 | 32x40 | - | `manifest.json:17299` |
| `items/soda.png` | 12x18 | 24x36 | - | `manifest.json:17310` |
| `items/stub.png` | 12x8 | 24x16 | - | `manifest.json:17321` |
| `items/ticket.png` | 18x11 | 36x22 | - | `manifest.json:17332` |
| `items/wet_print.png` | 10x6 | 20x12 | - | `manifest.json:17365` |
| `janitor/idle.png`, `janitor/sweep.png` | 768x576 | 1536x1152 | 8x6, 96x96 cell, 48f @ 16 fps | `manifest.json:16881` |
| `janitor/walk_minus_u.png`, `janitor/walk_minus_v.png`, `janitor/walk_plus_u.png`, `janitor/walk_plus_v.png` | 576x192 | 1152x384 | 6x2, 96x96 cell, 12f @ 12 fps | `manifest.json:16811` |
| `occ_bench.png` | 124x94 | 248x188 | - | `manifest.json:2107` |
| `occ_boxoffice.png` | 258x212 | 516x424 | - | `manifest.json:1175` |
| `occ_bridge_board.png` | 107x149 | 214x298 | - | `manifest.json:9373` |
| `occ_bus_stop.png` | 440x250 | 880x500 | - | `manifest.json:2765` |
| `occ_claw.png` | 107x153 | 214x306 | - | `manifest.json:9552` |
| `occ_corridor_bench.png` | 129x105 | 258x210 | - | `manifest.json:8041` |
| `occ_corridor_bin.png` | 58x72 | 116x144 | - | `manifest.json:8320` |
| `occ_corridor_extinguisher.png` | 33x55 | 66x110 | - | `manifest.json:8420` |
| `occ_corridor_fountain.png` | 66x75 | 132x150 | - | `manifest.json:8220` |
| `occ_corridor_standee_1.png` | 56x119 | 112x238 | - | `manifest.json:7841` |
| `occ_corridor_standee_2.png` | 55x118 | 110x236 | - | `manifest.json:7941` |
| `occ_entrance_header.png` | 156x96 | 312x192 | - | `manifest.json:4985` |
| `occ_entrance_neon.png` | 101x141 | 202x282 | - | `manifest.json:5298` |
| `occ_entrance_post_1.png`, `occ_entrance_post_2.png` | 28x173 | 56x346 | - | `manifest.json:4785` |
| `occ_front_solid_wall.png` | 211x272 | 422x544 | - | `manifest.json:6751` |
| `occ_glass_left.png` | 347x333 | 694x666 | - | `manifest.json:4032` |
| `occ_glass_right.png` | 167x243 | 334x486 | - | `manifest.json:4527` |
| `occ_jukebox.png` | 74x113 | 148x226 | - | `manifest.json:9652` |
| `occ_palm.png` | 100x161 | 200x322 | - | `manifest.json:2486` |
| `occ_partition_left.png` | 306x250 | 612x500 | - | `manifest.json:27` |
| `occ_partition_right.png` | 546x371 | 1092x742 | - | `manifest.json:443` |
| `occ_paste_wall.png` | 67x74 | 134x148 | - | `manifest.json:5243` |
| `occ_podium.png` | 70x86 | 140x172 | - | `manifest.json:2007` |
| `occ_queue_back.png` | 240x173 | 480x346 | - | `manifest.json:7504` |
| `occ_queue_front.png` | 282x194 | 564x388 | - | `manifest.json:7088` |
| `occ_restroom_closet_wall.png` | 195x196 | 390x392 | - | `manifest.json:9015` |
| `occ_restroom_dryer.png` | 54x60 | 108x120 | - | `manifest.json:6472` |
| `occ_restroom_entry_leaf.png` | 68x144 | 136x288 | - | `manifest.json:9273` |
| `occ_restroom_entry_wall.png` | 199x235 | 398x470 | - | `manifest.json:5398` |
| `occ_restroom_service.png` | 140x109 | 280x218 | - | `manifest.json:6572` |
| `occ_restroom_side_wall.png` | 378x199 | 756x398 | - | `manifest.json:8520` |
| `occ_restroom_sinks.png` | 106x132 | 212x264 | - | `manifest.json:6372` |
| `occ_restroom_stall_1.png`, `occ_restroom_stall_2.png`, `occ_restroom_stall_3.png` | 141x155 | 282x310 | - | `manifest.json:5656` |
| `occ_restroom_stall_4.png` | 141x173 | 282x346 | - | `manifest.json:6193` |
| `occ_snack.png` | 414x262 | 828x524 | - | `manifest.json:1512` |
| `occ_standee_1.png`, `occ_standee_2.png` | 61x128 | 122x256 | - | `manifest.json:2286` |
| `occ_street_lamp.png` | 34x215 | 68x430 | - | `manifest.json:2665` |
| `police/bar.png` | 41x27 | 82x54 | - | `manifest.json:19206` |
| `police/blue_lens.png` | 56x53 | 112x106 | - | `manifest.json:19265` |
| `police/blue_road.png` | 291x151 | 582x302 | - | `manifest.json:19250` |
| `police/red_lens.png` | 56x51 | 112x102 | - | `manifest.json:19235` |
| `police/red_road.png` | 300x173 | 600x346 | - | `manifest.json:19220` |
| `prop_loops/menu_nachos.png` | 696x912 | 1392x1824 | 6x12, 116x76 cell, 72f @ 24 fps | `manifest.json:16254` |
| `prop_loops/menu_popcorn.png` | 768x984 | 1536x1968 | 6x12, 128x82 cell, 72f @ 24 fps | `manifest.json:16212` |
| `prop_loops/menu_soda.png` | 684x888 | 1368x1776 | 6x12, 114x74 cell, 72f @ 24 fps | `manifest.json:16233` |
| `prop_loops/popcorn_1.png`, `prop_loops/popcorn_2.png` | 408x792 | 816x1584 | 6x12, 68x66 cell, 72f @ 24 fps | `manifest.json:16170` |
| `prop_loops/poster_bulbs_3_chase.png`, `prop_loops/poster_bulbs_4_chase.png`, `prop_loops/poster_bulbs_5_chase.png` | 512x1179 | 1024x2358 | 8x9, 64x131 cell, 72f @ 12 fps | `manifest.json:16353` |
| `prop_loops/poster_bulbs_3_idle.png`, `prop_loops/poster_bulbs_4_idle.png`, `prop_loops/poster_bulbs_5_idle.png` | 64x131 | 128x262 | 1x1, 64x131 cell, 1f @ 12 fps | `manifest.json:16330` |
| `prop_loops/soda_logo.png` | 276x432 | 552x864 | 6x12, 46x36 cell, 72f @ 24 fps | `manifest.json:16275` |
| `prop_loops/tickets_letter_e.png` | 84x240 | 168x480 | 6x12, 14x20 cell, 72f @ 24 fps | `manifest.json:16296` |
| `prop_loops/wet_snack.png` | 804x222 | 1608x444 | 2x1, 402x222 cell, 2f @ 2 fps | `manifest.json:16455` |
| `sheets/splash.png` | 1120x224 | 2240x448 | 7x2, 160x112 cell, 14f @ 24 fps | `manifest.json:19309` |
| `sheets/steam.png` | 512x576 | 1024x1152 | 8x6, 64x96 cell, 48f @ 12 fps | `manifest.json:19286` |
| `slices/occ_bench_00.png` | 95x58 | 190x116 | - | `manifest.json:2218` |
| `slices/occ_bench_01.png` | 68x58 | 136x116 | - | `manifest.json:2262` |
| `slices/occ_boxoffice_00.png` | 120x122 | 240x244 | - | `manifest.json:1356` |
| `slices/occ_boxoffice_01.png` | 144x121 | 288x242 | - | `manifest.json:1400` |
| `slices/occ_boxoffice_02.png` | 134x121 | 268x242 | - | `manifest.json:1444` |
| `slices/occ_boxoffice_03.png` | 112x120 | 224x240 | - | `manifest.json:1488` |
| `slices/occ_bridge_board_00.png` | 95x106 | 190x212 | - | `manifest.json:9484` |
| `slices/occ_bridge_board_01.png` | 51x105 | 102x210 | - | `manifest.json:9528` |
| `slices/occ_bus_stop_00.png` | 31x64 | 62x128 | - | `manifest.json:3436` |
| `slices/occ_bus_stop_02.png` | 16x14 | 32x28 | - | `manifest.json:3480` |
| `slices/occ_bus_stop_03.png` | 73x127 | 146x254 | - | `manifest.json:3524` |
| `slices/occ_bus_stop_04.png` | 24x111 | 48x222 | - | `manifest.json:3568` |
| `slices/occ_bus_stop_06.png` | 198x128 | 396x256 | - | `manifest.json:3612` |
| `slices/occ_bus_stop_07.png` | 75x117 | 150x234 | - | `manifest.json:3656` |
| `slices/occ_bus_stop_08.png` | 23x56 | 46x112 | - | `manifest.json:3700` |
| `slices/occ_bus_stop_09.png` | 181x135 | 362x270 | - | `manifest.json:3744` |
| `slices/occ_bus_stop_10.png` | 77x58 | 154x116 | - | `manifest.json:3788` |
| `slices/occ_bus_stop_11.png` | 21x55 | 42x110 | - | `manifest.json:3832` |
| `slices/occ_bus_stop_12.png` | 128x149 | 256x298 | - | `manifest.json:3876` |
| `slices/occ_bus_stop_13.png` | 77x61 | 154x122 | - | `manifest.json:3920` |
| `slices/occ_bus_stop_15.png` | 78x145 | 156x290 | - | `manifest.json:3964` |
| `slices/occ_bus_stop_16.png` | 57x137 | 114x274 | - | `manifest.json:4008` |
| `slices/occ_claw_00.png` | 94x140 | 188x280 | - | `manifest.json:9628` |
| `slices/occ_corridor_bench_00.png` | 99x63 | 198x126 | - | `manifest.json:8152` |
| `slices/occ_corridor_bench_01.png` | 71x62 | 142x124 | - | `manifest.json:8196` |
| `slices/occ_corridor_bin_00.png` | 34x54 | 68x108 | - | `manifest.json:8396` |
| `slices/occ_corridor_extinguisher_00.png` | 19x40 | 38x80 | - | `manifest.json:8496` |
| `slices/occ_corridor_fountain_00.png` | 53x57 | 106x114 | - | `manifest.json:8296` |
| `slices/occ_corridor_standee_1_00.png` | 40x98 | 80x196 | - | `manifest.json:7917` |
| `slices/occ_corridor_standee_2_00.png` | 41x98 | 82x196 | - | `manifest.json:8017` |
| `slices/occ_entrance_header_00.png` | 142x83 | 284x166 | - | `manifest.json:5131` |
| `slices/occ_entrance_header_01.png` | 96x58 | 192x116 | - | `manifest.json:5175` |
| `slices/occ_entrance_header_02.png` | 52x36 | 104x72 | - | `manifest.json:5219` |
| `slices/occ_entrance_neon_00.png` | 87x127 | 174x254 | - | `manifest.json:5374` |
| `slices/occ_entrance_post_1_00.png` | 16x161 | 32x322 | - | `manifest.json:4861` |
| `slices/occ_entrance_post_2_00.png` | 16x160 | 32x320 | - | `manifest.json:4961` |
| `slices/occ_front_solid_wall_00.png` | 197x191 | 394x382 | - | `manifest.json:6932` |
| `slices/occ_front_solid_wall_01.png` | 159x190 | 318x380 | - | `manifest.json:6976` |
| `slices/occ_front_solid_wall_02.png` | 104x190 | 208x380 | - | `manifest.json:7020` |
| `slices/occ_front_solid_wall_03.png` | 59x190 | 118x380 | - | `manifest.json:7064` |
| `slices/occ_glass_left_00.png` | 215x184 | 430x368 | - | `manifest.json:4283` |
| `slices/occ_glass_left_01.png` | 214x183 | 428x366 | - | `manifest.json:4327` |
| `slices/occ_glass_left_02.png` | 215x183 | 430x366 | - | `manifest.json:4371` |
| `slices/occ_glass_left_03.png` | 172x183 | 344x366 | - | `manifest.json:4415` |
| `slices/occ_glass_left_04.png` | 117x183 | 234x366 | - | `manifest.json:4459` |
| `slices/occ_glass_left_05.png` | 64x183 | 128x366 | - | `manifest.json:4503` |
| `slices/occ_glass_right_00.png` | 154x181 | 308x362 | - | `manifest.json:4673` |
| `slices/occ_glass_right_01.png` | 105x180 | 210x360 | - | `manifest.json:4717` |
| `slices/occ_glass_right_02.png` | 58x180 | 116x360 | - | `manifest.json:4761` |
| `slices/occ_jukebox_00.png` | 62x95 | 124x190 | - | `manifest.json:9728` |
| `slices/occ_palm_00.png` | 86x131 | 172x262 | - | `manifest.json:2597` |
| `slices/occ_palm_01.png` | 57x126 | 114x252 | - | `manifest.json:2641` |
| `slices/occ_partition_left_00.png`, `slices/occ_partition_left_01.png` | 159x124 | 318x248 | - | `manifest.json:243` |
| `slices/occ_partition_left_02.png` | 169x123 | 338x246 | - | `manifest.json:331` |
| `slices/occ_partition_left_03.png` | 143x124 | 286x248 | - | `manifest.json:375` |
| `slices/occ_partition_left_04.png` | 81x125 | 162x250 | - | `manifest.json:419` |
| `slices/occ_partition_right_00.png` | 164x124 | 328x248 | - | `manifest.json:799` |
| `slices/occ_partition_right_01.png` | 188x103 | 376x206 | - | `manifest.json:843` |
| `slices/occ_partition_right_02.png` | 238x168 | 476x336 | - | `manifest.json:887` |
| `slices/occ_partition_right_03.png`, `slices/occ_partition_right_04.png` | 183x103 | 366x206 | - | `manifest.json:931` |
| `slices/occ_partition_right_05.png` | 251x175 | 502x350 | - | `manifest.json:1019` |
| `slices/occ_partition_right_06.png` | 183x100 | 366x200 | - | `manifest.json:1063` |
| `slices/occ_partition_right_07.png` | 144x127 | 288x254 | - | `manifest.json:1107` |
| `slices/occ_partition_right_08.png` | 74x127 | 148x254 | - | `manifest.json:1151` |
| `slices/occ_podium_00.png` | 58x71 | 116x142 | - | `manifest.json:2083` |
| `slices/occ_queue_back_00.png` | 98x65 | 196x130 | - | `manifest.json:7685` |
| `slices/occ_queue_back_01.png` | 99x55 | 198x110 | - | `manifest.json:7729` |
| `slices/occ_queue_back_02.png` | 105x60 | 210x120 | - | `manifest.json:7773` |
| `slices/occ_queue_back_03.png` | 80x69 | 160x138 | - | `manifest.json:7817` |
| `slices/occ_queue_front_00.png` | 100x56 | 200x112 | - | `manifest.json:7304` |
| `slices/occ_queue_front_01.png` | 92x63 | 184x126 | - | `manifest.json:7348` |
| `slices/occ_queue_front_02.png` | 94x61 | 188x122 | - | `manifest.json:7392` |
| `slices/occ_queue_front_03.png` | 102x55 | 204x110 | - | `manifest.json:7436` |
| `slices/occ_queue_front_04.png` | 58x66 | 116x132 | - | `manifest.json:7480` |
| `slices/occ_restroom_closet_wall_00.png` | 155x118 | 310x236 | - | `manifest.json:9161` |
| `slices/occ_restroom_closet_wall_01.png` | 158x144 | 316x288 | - | `manifest.json:9205` |
| `slices/occ_restroom_closet_wall_02.png` | 67x124 | 134x248 | - | `manifest.json:9249` |
| `slices/occ_restroom_dryer_00.png` | 41x46 | 82x92 | - | `manifest.json:6548` |
| `slices/occ_restroom_entry_leaf_00.png` | 55x130 | 110x260 | - | `manifest.json:9349` |
| `slices/occ_restroom_entry_wall_00.png` | 187x164 | 374x328 | - | `manifest.json:5544` |
| `slices/occ_restroom_entry_wall_01.png` | 130x161 | 260x322 | - | `manifest.json:5588` |
| `slices/occ_restroom_entry_wall_02.png` | 71x161 | 142x322 | - | `manifest.json:5632` |
| `slices/occ_restroom_service_00.png` | 98x66 | 196x132 | - | `manifest.json:6683` |
| `slices/occ_restroom_service_01.png` | 107x85 | 214x170 | - | `manifest.json:6727` |
| `slices/occ_restroom_side_wall_00.png` | 182x139 | 364x278 | - | `manifest.json:8771` |
| `slices/occ_restroom_side_wall_01.png` | 159x99 | 318x198 | - | `manifest.json:8815` |
| `slices/occ_restroom_side_wall_02.png` | 160x81 | 320x162 | - | `manifest.json:8859` |
| `slices/occ_restroom_side_wall_03.png` | 158x81 | 316x162 | - | `manifest.json:8903` |
| `slices/occ_restroom_side_wall_04.png` | 121x63 | 242x126 | - | `manifest.json:8947` |
| `slices/occ_restroom_side_wall_05.png` | 74x35 | 148x70 | - | `manifest.json:8991` |
| `slices/occ_restroom_sinks_00.png` | 86x117 | 172x234 | - | `manifest.json:6448` |
| `slices/occ_restroom_stall_1_00.png`, `slices/occ_restroom_stall_2_00.png`, `slices/occ_restroom_stall_3_00.png` | 129x130 | 258x260 | - | `manifest.json:5767` |
| `slices/occ_restroom_stall_1_01.png`, `slices/occ_restroom_stall_2_01.png` | 94x124 | 188x248 | - | `manifest.json:5811` |
| `slices/occ_restroom_stall_3_01.png`, `slices/occ_restroom_stall_4_01.png` | 128x124 | 256x248 | - | `manifest.json:6169` |
| `slices/occ_restroom_stall_4_00.png` | 129x147 | 258x294 | - | `manifest.json:6304` |
| `slices/occ_snack_00.png` | 132x97 | 264x194 | - | `manifest.json:1763` |
| `slices/occ_snack_01.png` | 132x109 | 264x218 | - | `manifest.json:1807` |
| `slices/occ_snack_02.png` | 132x96 | 264x192 | - | `manifest.json:1851` |
| `slices/occ_snack_03.png` | 187x96 | 374x192 | - | `manifest.json:1895` |
| `slices/occ_snack_04.png` | 134x107 | 268x214 | - | `manifest.json:1939` |
| `slices/occ_snack_05.png` | 100x131 | 200x262 | - | `manifest.json:1983` |
| `slices/occ_standee_1_00.png`, `slices/occ_standee_2_00.png` | 48x114 | 96x228 | - | `manifest.json:2362` |
| `slices/occ_street_lamp_00.png` | 18x197 | 36x394 | - | `manifest.json:2741` |
| `sprites/wet_floor_sign.png` | 80x72 | 160x144 | - | `manifest.json:18850` |
| `street/dog_up.png` | 27x25 | 54x50 | - | `manifest.json:19138` |
| `street/door_cabge_open.png` | 128x164 | 256x328 | - | `manifest.json:19087` |
| `street/door_noodles_open.png` | 109x162 | 218x324 | - | `manifest.json:19114` |
| `street/neon_pink_off.png` | 186x310 | 372x620 | - | `manifest.json:19033` |
| `street/neon_video_off.png` | 201x326 | 402x652 | - | `manifest.json:19060` |
| `street/snarkers_glint.png` | 35x34 | 70x68 | - | `manifest.json:19175` |
| `street/snarkers_up.png` | 39x39 | 78x78 | - | `manifest.json:19157` |
| `street/window_1_dark.png` | 49x68 | 98x136 | - | `manifest.json:18878` |
| `street/window_2_dark.png` | 50x67 | 100x134 | - | `manifest.json:18904` |
| `street/window_3_dark.png`, `street/window_4_lit.png` | 61x67 | 122x134 | - | `manifest.json:18930` |
| `street/window_5_lit.png` | 49x67 | 98x134 | - | `manifest.json:18982` |
| `street/window_6_lit.png` | 55x65 | 110x130 | - | `manifest.json:19008` |
| `tyre_spray/minus_u.png`, `tyre_spray/plus_u.png` | 576x112 | 1152x224 | 6x2, 96x56 cell, 12f @ 24 fps | `manifest.json:16671` |
| `umbrella/black_fold.png`, `umbrella/blue_fold.png`, `umbrella/red_fold.png`, `umbrella/yellow_fold.png` | 528x80 | 1056x160 | 6x1, 88x80 cell, 6f @ 12 fps | `manifest.json:17010` |
| `umbrella/black_inside_out.png`, `umbrella/black_open.png`, `umbrella/blue_inside_out.png`, `umbrella/blue_open.png`, `umbrella/red_inside_out.png`, `umbrella/red_open.png`, `umbrella/yellow_inside_out.png`, `umbrella/yellow_open.png` | 88x80 | 176x160 | - | `manifest.json:17090` |
| `umbrella/black_wet.png`, `umbrella/blue_wet.png`, `umbrella/red_wet.png`, `umbrella/yellow_wet.png` | 704x480 | 1408x960 | 8x6, 88x80 cell, 48f @ 24 fps | `manifest.json:17073` |
| `vehicles/bus_minus.png`, `vehicles/bus_minus_light.png`, `vehicles/bus_minus_light_brake.png`, `vehicles/bus_minus_light_indicator.png`, `vehicles/bus_minus_light_indicator_only.png`, `vehicles/bus_minus_open.png`, `vehicles/bus_minus_open_light.png`, `vehicles/bus_minus_open_light_brake.png`, `vehicles/bus_minus_open_light_indicator.png`, `vehicles/bus_minus_open_light_indicator_only.png` | 437x291 | 874x582 | - | `manifest.json:15000` |
| `vehicles/bus_plus.png`, `vehicles/bus_plus_light.png`, `vehicles/bus_plus_light_brake.png`, `vehicles/bus_plus_light_indicator.png`, `vehicles/bus_plus_light_indicator_only.png`, `vehicles/bus_plus_open.png`, `vehicles/bus_plus_open_light.png`, `vehicles/bus_plus_open_light_brake.png`, `vehicles/bus_plus_open_light_indicator.png`, `vehicles/bus_plus_open_light_indicator_only.png` | 433x261 | 866x522 | - | `manifest.json:14709` |
| `vehicles/rain/bus_roof_minus_00.png`, `vehicles/rain/bus_roof_minus_open_00.png`, `vehicles/rain/bus_roof_plus_02.png`, `vehicles/rain/bus_roof_plus_open_02.png` | 728x288 | 1456x576 | 8x6, 91x48 cell, 48f @ 24 fps | `manifest.json:15223` |
| `vehicles/rain/bus_roof_minus_01.png`, `vehicles/rain/bus_roof_minus_open_01.png` | 824x318 | 1648x636 | 8x6, 103x53 cell, 48f @ 24 fps | `manifest.json:15235` |
| `vehicles/rain/bus_roof_minus_02.png`, `vehicles/rain/bus_roof_minus_open_02.png` | 760x300 | 1520x600 | 8x6, 95x50 cell, 48f @ 24 fps | `manifest.json:15247` |
| `vehicles/rain/bus_roof_plus_00.png`, `vehicles/rain/bus_roof_plus_open_00.png` | 768x312 | 1536x624 | 8x6, 96x52 cell, 48f @ 24 fps | `manifest.json:14962` |
| `vehicles/rain/bus_roof_plus_01.png`, `vehicles/rain/bus_roof_plus_open_01.png` | 824x324 | 1648x648 | 8x6, 103x54 cell, 48f @ 24 fps | `manifest.json:14974` |
| `vehicles/rain/bus_spray_minus.png` | 1552x438 | 3104x876 | 8x6, 194x73 cell, 48f @ 24 fps | `manifest.json:15260` |
| `vehicles/rain/bus_spray_plus.png` | 1152x450 | 2304x900 | 8x6, 144x75 cell, 48f @ 24 fps | `manifest.json:14931` |
| `vehicles/rain/bus_wake_minus.png` | 824x288 | 1648x576 | 8x6, 103x48 cell, 48f @ 24 fps | `manifest.json:15275` |
| `vehicles/rain/bus_wake_plus.png` | 400x168 | 800x336 | 8x6, 50x28 cell, 48f @ 24 fps | `manifest.json:14946` |
| `vehicles/rain/sedan_a_roof_minus_00.png` | 632x186 | 1264x372 | 8x6, 79x31 cell, 48f @ 24 fps | `manifest.json:15839` |
| `vehicles/rain/sedan_a_roof_minus_01.png` | 512x300 | 1024x600 | 8x6, 64x50 cell, 48f @ 24 fps | `manifest.json:15851` |
| `vehicles/rain/sedan_a_roof_plus_00.png` | 616x192 | 1232x384 | 8x6, 77x32 cell, 48f @ 24 fps | `manifest.json:15762` |
| `vehicles/rain/sedan_a_roof_plus_01.png` | 608x288 | 1216x576 | 8x6, 76x48 cell, 48f @ 24 fps | `manifest.json:15774` |
| `vehicles/rain/sedan_a_spray_minus.png` | 1112x300 | 2224x600 | 8x6, 139x50 cell, 48f @ 24 fps | `manifest.json:15864` |
| `vehicles/rain/sedan_a_spray_plus.png` | 768x306 | 1536x612 | 8x6, 96x51 cell, 48f @ 24 fps | `manifest.json:15731` |
| `vehicles/rain/sedan_a_wake_minus.png` | 704x252 | 1408x504 | 8x6, 88x42 cell, 48f @ 24 fps | `manifest.json:15879` |
| `vehicles/rain/sedan_a_wake_plus.png`, `vehicles/rain/sedan_b_wake_plus.png` | 328x144 | 656x288 | 8x6, 41x24 cell, 48f @ 24 fps | `manifest.json:15746` |
| `vehicles/rain/sedan_b_roof_minus_00.png` | 648x174 | 1296x348 | 8x6, 81x29 cell, 48f @ 24 fps | `manifest.json:16055` |
| `vehicles/rain/sedan_b_roof_minus_01.png` | 520x288 | 1040x576 | 8x6, 65x48 cell, 48f @ 24 fps | `manifest.json:16067` |
| `vehicles/rain/sedan_b_roof_plus_00.png` | 632x198 | 1264x396 | 8x6, 79x33 cell, 48f @ 24 fps | `manifest.json:15948` |
| `vehicles/rain/sedan_b_roof_plus_01.png` | 616x324 | 1232x648 | 8x6, 77x54 cell, 48f @ 24 fps | `manifest.json:15960` |
| `vehicles/rain/sedan_b_spray_minus.png` | 1128x306 | 2256x612 | 8x6, 141x51 cell, 48f @ 24 fps | `manifest.json:16080` |
| `vehicles/rain/sedan_b_spray_plus.png` | 776x312 | 1552x624 | 8x6, 97x52 cell, 48f @ 24 fps | `manifest.json:15973` |
| `vehicles/rain/sedan_b_wake_minus.png` | 712x246 | 1424x492 | 8x6, 89x41 cell, 48f @ 24 fps | `manifest.json:16095` |
| `vehicles/rain/taxi_roof_minus_00.png`, `vehicles/rain/taxi_roof_minus_open_00.png` | 544x198 | 1088x396 | 8x6, 68x33 cell, 48f @ 24 fps | `manifest.json:15623` |
| `vehicles/rain/taxi_roof_minus_01.png`, `vehicles/rain/taxi_roof_minus_open_01.png` | 552x300 | 1104x600 | 8x6, 69x50 cell, 48f @ 24 fps | `manifest.json:15635` |
| `vehicles/rain/taxi_roof_plus_00.png`, `vehicles/rain/taxi_roof_plus_open_00.png` | 616x204 | 1232x408 | 8x6, 77x34 cell, 48f @ 24 fps | `manifest.json:15430` |
| `vehicles/rain/taxi_roof_plus_01.png`, `vehicles/rain/taxi_roof_plus_open_01.png` | 656x294 | 1312x588 | 8x6, 82x49 cell, 48f @ 24 fps | `manifest.json:15442` |
| `vehicles/rain/taxi_spray_minus.png` | 1144x318 | 2288x636 | 8x6, 143x53 cell, 48f @ 24 fps | `manifest.json:15648` |
| `vehicles/rain/taxi_spray_plus.png` | 792x312 | 1584x624 | 8x6, 99x52 cell, 48f @ 24 fps | `manifest.json:15455` |
| `vehicles/rain/taxi_wake_minus.png` | 712x252 | 1424x504 | 8x6, 89x42 cell, 48f @ 24 fps | `manifest.json:15663` |
| `vehicles/rain/taxi_wake_plus.png` | 328x138 | 656x276 | 8x6, 41x23 cell, 48f @ 24 fps | `manifest.json:15470` |
| `vehicles/sedan_a_minus.png`, `vehicles/sedan_a_minus_light.png`, `vehicles/sedan_a_minus_light_brake.png` | 353x250 | 706x500 | - | `manifest.json:15788` |
| `vehicles/sedan_a_plus.png`, `vehicles/sedan_a_plus_light.png`, `vehicles/sedan_a_plus_light_brake.png` | 350x186 | 700x372 | - | `manifest.json:15681` |
| `vehicles/sedan_b_minus.png`, `vehicles/sedan_b_minus_light.png`, `vehicles/sedan_b_minus_light_brake.png` | 362x253 | 724x506 | - | `manifest.json:16004` |
| `vehicles/sedan_b_plus.png`, `vehicles/sedan_b_plus_light.png`, `vehicles/sedan_b_plus_light_brake.png` | 359x191 | 718x382 | - | `manifest.json:15897` |
| `vehicles/slices/bus_minus_00.png`, `vehicles/slices/bus_minus_open_00.png` | 117x119 | 234x238 | - | `manifest.json:15152` |
| `vehicles/slices/bus_minus_01.png`, `vehicles/slices/bus_minus_open_01.png` | 115x123 | 230x246 | - | `manifest.json:15165` |
| `vehicles/slices/bus_minus_02.png`, `vehicles/slices/bus_minus_open_02.png` | 126x125 | 252x250 | - | `manifest.json:15178` |
| `vehicles/slices/bus_plus_00.png`, `vehicles/slices/bus_plus_open_00.png` | 118x122 | 236x244 | - | `manifest.json:14861` |
| `vehicles/slices/bus_plus_01.png`, `vehicles/slices/bus_plus_open_01.png` | 115x124 | 230x248 | - | `manifest.json:14874` |
| `vehicles/slices/bus_plus_02.png`, `vehicles/slices/bus_plus_open_02.png` | 125x123 | 250x246 | - | `manifest.json:14887` |
| `vehicles/slices/sedan_a_minus_00.png` | 124x72 | 248x144 | - | `manifest.json:15809` |
| `vehicles/slices/sedan_a_minus_01.png`, `vehicles/slices/sedan_a_plus_01.png` | 110x85 | 220x170 | - | `manifest.json:15822` |
| `vehicles/slices/sedan_a_plus_00.png` | 132x79 | 264x158 | - | `manifest.json:15702` |
| `vehicles/slices/sedan_b_minus_00.png` | 126x75 | 252x150 | - | `manifest.json:16025` |
| `vehicles/slices/sedan_b_minus_01.png`, `vehicles/slices/sedan_b_plus_01.png` | 113x84 | 226x168 | - | `manifest.json:16038` |
| `vehicles/slices/sedan_b_plus_00.png` | 134x79 | 268x158 | - | `manifest.json:15918` |
| `vehicles/slices/taxi_minus_00.png`, `vehicles/slices/taxi_minus_open_00.png` | 128x74 | 256x148 | - | `manifest.json:15589` |
| `vehicles/slices/taxi_minus_01.png`, `vehicles/slices/taxi_minus_open_01.png`, `vehicles/slices/taxi_plus_01.png`, `vehicles/slices/taxi_plus_open_01.png` | 115x95 | 230x190 | - | `manifest.json:15602` |
| `vehicles/slices/taxi_plus_00.png`, `vehicles/slices/taxi_plus_open_00.png` | 136x74 | 272x148 | - | `manifest.json:15396` |
| `vehicles/taxi_minus.png`, `vehicles/taxi_minus_light.png`, `vehicles/taxi_minus_light_brake.png`, `vehicles/taxi_minus_light_indicator.png`, `vehicles/taxi_minus_light_indicator_only.png`, `vehicles/taxi_minus_open.png`, `vehicles/taxi_minus_open_light.png`, `vehicles/taxi_minus_open_light_brake.png`, `vehicles/taxi_minus_open_light_indicator.png`, `vehicles/taxi_minus_open_light_indicator_only.png` | 357x256 | 714x512 | - | `manifest.json:15486` |
| `vehicles/taxi_plus.png`, `vehicles/taxi_plus_light.png`, `vehicles/taxi_plus_light_brake.png`, `vehicles/taxi_plus_light_indicator.png`, `vehicles/taxi_plus_light_indicator_only.png`, `vehicles/taxi_plus_open.png`, `vehicles/taxi_plus_open_light.png`, `vehicles/taxi_plus_open_light_brake.png`, `vehicles/taxi_plus_open_light_indicator.png`, `vehicles/taxi_plus_open_light_indicator_only.png` | 354x185 | 708x370 | - | `manifest.json:15293` |
| `wc_occupied.png`, `wc_vacant.png` | 35x26 | 70x52 | - | `manifest.json:17589` |

### roxy3d/out10tm

Geometry and placement source: `roxy3d/out10tm/marquee.json`. For each row the grid and cell are at 1x. Double each cell dimension at 2x. A dash denotes an image or a layout without a grid in the manifest record.

| Filename(s) | 1x W x H | 2x W x H | Sheet grid, cell, timing | First source entry |
|---|---:|---:|---|---|
| `body.png` | 354x253 | 708x506 | - | `marquee.json:1465` |
| `prop_loops/marquee_chase_body_2638.png` | 248x84 | 496x168 | 8x6, 31x14 cell, 48f @ 24 fps | `marquee.json:614` |
| `prop_loops/marquee_chase_body_2663.png` | 480x462 | 960x924 | 8x6, 60x77 cell, 48f @ 24 fps | `marquee.json:643` |
| `prop_loops/marquee_chase_body_2688.png` | 744x474 | 1488x948 | 8x6, 93x79 cell, 48f @ 24 fps | `marquee.json:672` |
| `prop_loops/marquee_chase_body_2713.png` | 1008x480 | 2016x960 | 8x6, 126x80 cell, 48f @ 24 fps | `marquee.json:701` |
| `prop_loops/marquee_chase_body_2738.png` | 1192x522 | 2384x1044 | 8x6, 149x87 cell, 48f @ 24 fps | `marquee.json:730` |
| `prop_loops/marquee_chase_body_2763.png`, `prop_loops/marquee_chase_body_2988.png` | 1296x516 | 2592x1032 | 8x6, 162x86 cell, 48f @ 24 fps | `marquee.json:759` |
| `prop_loops/marquee_chase_body_2788.png` | 1256x516 | 2512x1032 | 8x6, 157x86 cell, 48f @ 24 fps | `marquee.json:788` |
| `prop_loops/marquee_chase_body_2813.png` | 1256x522 | 2512x1044 | 8x6, 157x87 cell, 48f @ 24 fps | `marquee.json:817` |
| `prop_loops/marquee_chase_body_2838.png` | 1272x516 | 2544x1032 | 8x6, 159x86 cell, 48f @ 24 fps | `marquee.json:846` |
| `prop_loops/marquee_chase_body_2863.png` | 1288x522 | 2576x1044 | 8x6, 161x87 cell, 48f @ 24 fps | `marquee.json:875` |
| `prop_loops/marquee_chase_body_2888.png`, `prop_loops/marquee_chase_body_2913.png` | 1240x516 | 2480x1032 | 8x6, 155x86 cell, 48f @ 24 fps | `marquee.json:904` |
| `prop_loops/marquee_chase_body_2938.png` | 1288x516 | 2576x1032 | 8x6, 161x86 cell, 48f @ 24 fps | `marquee.json:962` |
| `prop_loops/marquee_chase_body_2963.png` | 1264x516 | 2528x1032 | 8x6, 158x86 cell, 48f @ 24 fps | `marquee.json:991` |
| `prop_loops/marquee_chase_body_3013.png` | 1248x516 | 2496x1032 | 8x6, 156x86 cell, 48f @ 24 fps | `marquee.json:1049` |
| `prop_loops/marquee_chase_body_3038.png` | 1304x516 | 2608x1032 | 8x6, 163x86 cell, 48f @ 24 fps | `marquee.json:1078` |
| `prop_loops/marquee_chase_body_3063.png` | 1312x516 | 2624x1032 | 8x6, 164x86 cell, 48f @ 24 fps | `marquee.json:1107` |
| `prop_loops/marquee_chase_body_3088.png` | 1224x522 | 2448x1044 | 8x6, 153x87 cell, 48f @ 24 fps | `marquee.json:1136` |
| `prop_loops/marquee_chase_body_3113.png` | 1000x516 | 2000x1032 | 8x6, 125x86 cell, 48f @ 24 fps | `marquee.json:1165` |
| `prop_loops/marquee_chase_body_3138.png` | 768x516 | 1536x1032 | 8x6, 96x86 cell, 48f @ 24 fps | `marquee.json:1194` |
| `prop_loops/marquee_chase_body_3163.png` | 528x516 | 1056x1032 | 8x6, 66x86 cell, 48f @ 24 fps | `marquee.json:1223` |
| `prop_loops/marquee_chase_body_3188.png` | 288x516 | 576x1032 | 8x6, 36x86 cell, 48f @ 24 fps | `marquee.json:1252` |
| `prop_loops/marquee_chase_on_glass_right_01.png` | 456x450 | 912x900 | 8x6, 57x75 cell, 48f @ 24 fps | `marquee.json:1307` |
| `prop_loops/marquee_chase_on_glass_right_02.png` | 376x1026 | 752x2052 | 8x6, 47x171 cell, 48f @ 24 fps | `marquee.json:1333` |
| `prop_loops/marquee_chase_on_street_lamp_00.png` | 40x918 | 80x1836 | 8x6, 5x153 cell, 48f @ 24 fps | `marquee.json:1281` |
| `prop_loops/marquee_chase_under_00.png` | 1920x774 | 3840x1548 | 8x6, 240x129 cell, 48f @ 24 fps | `marquee.json:1359` |
| `prop_loops/marquee_chase_under_01.png` | 1248x600 | 2496x1200 | 8x6, 156x100 cell, 48f @ 24 fps | `marquee.json:1385` |
| `prop_loops/marquee_chase_under_02.png` | 1920x600 | 3840x1200 | 8x6, 240x100 cell, 48f @ 24 fps | `marquee.json:1411` |
| `prop_loops/marquee_chase_under_03.png` | 1528x474 | 3056x948 | 8x6, 191x79 cell, 48f @ 24 fps | `marquee.json:1437` |
| `slices/marquee_body_2613.png` | 10x6 | 20x12 | - | `marquee.json:181` |
| `slices/marquee_body_2638.png` | 40x15 | 80x30 | - | `marquee.json:199` |
| `slices/marquee_body_2663.png` | 71x80 | 142x160 | - | `marquee.json:217` |
| `slices/marquee_body_2688.png` | 100x80 | 200x160 | - | `marquee.json:235` |
| `slices/marquee_body_2713.png` | 131x81 | 262x162 | - | `marquee.json:253` |
| `slices/marquee_body_2738.png` | 155x87 | 310x174 | - | `marquee.json:271` |
| `slices/marquee_body_2763.png`, `slices/marquee_body_3063.png` | 164x86 | 328x172 | - | `marquee.json:289` |
| `slices/marquee_body_2788.png`, `slices/marquee_body_2813.png`, `slices/marquee_body_2838.png`, `slices/marquee_body_2863.png`, `slices/marquee_body_2913.png`, `slices/marquee_body_2938.png`, `slices/marquee_body_2963.png`, `slices/marquee_body_2988.png`, `slices/marquee_body_3038.png` | 164x87 | 328x174 | - | `marquee.json:307` |
| `slices/marquee_body_2888.png` | 163x87 | 326x174 | - | `marquee.json:379` |
| `slices/marquee_body_3013.png` | 163x86 | 326x172 | - | `marquee.json:469` |
| `slices/marquee_body_3088.png` | 153x87 | 306x174 | - | `marquee.json:523` |
| `slices/marquee_body_3113.png` | 125x86 | 250x172 | - | `marquee.json:541` |
| `slices/marquee_body_3138.png` | 96x86 | 192x172 | - | `marquee.json:559` |
| `slices/marquee_body_3163.png` | 66x86 | 132x172 | - | `marquee.json:577` |
| `slices/marquee_body_3188.png` | 36x86 | 72x172 | - | `marquee.json:595` |

### roxy3d/out10tl

Geometry and placement source: `roxy3d/out10tl/leader.json`. For each row the grid and cell are at 1x. Double each cell dimension at 2x. A dash denotes an image or a layout without a grid in the manifest record.

| Filename(s) | 1x W x H | 2x W x H | Sheet grid, cell, timing | First source entry |
|---|---:|---:|---|---|
| `leader_body.png` | 59x112 | 118x224 | - | `leader.json:53` |

### roxy3d/out10tps

Geometry and placement source: `roxy3d/out10tps/props.json`. For each row the grid and cell are at 1x. Double each cell dimension at 2x. A dash denotes an image or a layout without a grid in the manifest record.

| Filename(s) | 1x W x H | 2x W x H | Sheet grid, cell, timing | First source entry |
|---|---:|---:|---|---|
| `jukebox_tube_pink.png` | 205x226 | 410x452 | - | `props.json:78` |
| `jukebox_tube_pink_front.png` | 157x148 | 314x296 | - | `props.json:112` |
| `jukebox_tube_teal.png` | 119x183 | 238x366 | - | `props.json:95` |
| `jukebox_tube_teal_front.png` | 67x18 | 134x36 | - | `props.json:129` |
| `tv_glow.png` | 147x132 | 294x264 | - | `props.json:61` |

### roxy3d/out10tpoll

Geometry and placement source: `roxy3d/out10tpoll/manifest.json`. For each row the grid and cell are at 1x. Double each cell dimension at 2x. A dash denotes an image or a layout without a grid in the manifest record.

| Filename(s) | 1x W x H | 2x W x H | Sheet grid, cell, timing | First source entry |
|---|---:|---:|---|---|
| `hold_00.png`, `hold_01.png`, `hold_02.png`, `hold_03.png` | 252x288 | 504x576 | 1x1, 252x288 cell, 1f | `manifest.json:280` |
| `projector_beam0.png` | 50x51 | 100x102 | 1x1, 50x51 cell, 1f | `manifest.json:431` |
| `projector_beam1.png` | 50x46 | 100x92 | 1x1, 50x46 cell, 1f | `manifest.json:452` |
| `projector_beam2.png` | 42x37 | 84x74 | 1x1, 42x37 cell, 1f | `manifest.json:473` |
| `projector_lens.png` | 15x18 | 30x36 | 1x1, 15x18 cell, 1f | `manifest.json:410` |
| `projector_pilot.png` | 17x19 | 34x38 | 1x1, 17x19 cell, 1f | `manifest.json:368` |
| `projector_vents.png` | 28x32 | 56x64 | 1x1, 28x32 cell, 1f | `manifest.json:389` |
| `unroll_00.png`, `unroll_01.png`, `unroll_02.png`, `unroll_03.png` | 1008x1152 | 2016x2304 | 4x4, 252x288 cell, 16f @ 18 fps | `manifest.json:172` |

### roxy3d/out10titems

Geometry and placement source: `roxy3d/out10titems/manifest.json`. For each row the grid and cell are at 1x. Double each cell dimension at 2x. A dash denotes an image or a layout without a grid in the manifest record.

| Filename(s) | 1x W x H | 2x W x H | Sheet grid, cell, timing | First source entry |
|---|---:|---:|---|---|
| `beam-a.png` | 1685x910 | 3370x1820 | 5x5, 337x182 cell | `manifest.json:241` |
| `beam-b.png` | 1770x1185 | 3540x2370 | 5x5, 354x237 cell | `manifest.json:257` |
| `bridge-base.png`, `bridge-full.png`, `bridge-lit_bg.png`, `bridge-lit_bg_dry.png` | 204x216 | 408x432 | - | `manifest.json:365` |
| `gnome-1.png`, `gnome-2.png`, `gnome-3.png`, `gnome-4.png`, `gnome-5.png`, `gnome-6.png`, `gnome-7.png` | 34x32 | 68x64 | - | `manifest.json:101` |
| `gumball.png` | 41x64 | 82x128 | - | `manifest.json:29` |
| `haze.png` | 1920x220 | 3840x440 | - | `manifest.json:289` |
| `j6.png` | 59x99 | 118x198 | - | `manifest.json:41` |
| `nachos-alternate.png`, `nachos.png` | 116x78 | 232x156 | - | `manifest.json:89` |
| `occ_bridge_board.png` | 107x149 | 214x298 | - | `manifest.json:413` |
| `occ_bridge_board_00.png` | 95x106 | 190x212 | - | `manifest.json:425` |
| `occ_bridge_board_01.png` | 51x105 | 102x210 | - | `manifest.json:437` |
| `payphone.png` | 50x75 | 100x150 | - | `manifest.json:17` |
| `pigeon-1.png`, `pigeon-2.png`, `pigeon-3.png`, `pigeon-4.png` | 32x34 | 64x68 | - | `manifest.json:317` |
| `pigeon-fly.png` | 320x136 | 640x272 | 10x4, 32x34 cell | `manifest.json:301` |
| `soda-alternate.png`, `soda.png` | 112x76 | 224x152 | - | `manifest.json:65` |
| `tv-flicker.png` | 294x110 | 588x220 | 7x2, 42x55 cell | `manifest.json:273` |
