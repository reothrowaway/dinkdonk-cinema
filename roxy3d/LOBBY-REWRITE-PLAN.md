# Lobby rewrite: plan (14 Dec 2026)

Owner, 14 Dec 2026, after the perf pass of job 32: stop the tuning and plan a rewrite of how the lobby is drawn ("the
most important thing is actually doing it"; WebGL or three.js is secondary). This plan is for review. Nothing in it is
built yet. It replaces nothing live until the owner says so.

## Why the lobby is expensive today

- The lobby is a web page of about **700 composited layers** (job 32 trace, 14 Dec): ~150 static occluder slices from
  `roxy3d/out10t` plus the marquee, poll, props and items packs, and ~50-140 walkers. Every walker has its own GPU
  layer (`.w { will-change }`, `translate3d`), and every scenery piece in front of a walker then needs a layer of its
  own. That is how the browser keeps the depth order. It is built into the DOM approach: the 5 Dec tests (walkers off
  their layers, every prop on a layer) made it worse under stream load (`roxy3d/PROGRESS.md`, 5 Dec, job 23).
- Each layer is drawn into GPU tiles at the zoom it was last shown. **On every zoom back out from the poll the tile pool
  hits Chromium's 512 MiB limit**: 3 of 3 returns in job 32, with "missing content" reported each time. Those missing
  tiles are the fog, the black blocks and the vanishing emotes the owner sees. Scenery tiles are about two thirds of
  the pool. A raster-scale reset on the way out (14 Dec) did not stop it and made the worst frames longer.
- Settled, the same page is fast, because the browser reuses the cached tiles: ~290-313 fps uncapped in headless Edge
  (2 Dec). In OBS at 2560x1440 it reaches ~51 fps uncapped settled and ~40 while zooming (job 32 baseline).

## What went wrong with the first WebGL lobby (1-2 Dec, jobs 10-13)

`experimental/webgl-lobby` (`shared/gl-lobby.js`, 1,251 lines) copied the DOM's paint order into GL. It drew **every
piece every frame**, kept several render-to-texture surfaces (18-35 megapixels a frame), uploaded both videos each
frame, reran the weather passes, and rebuilt its list from the DOM each frame (`getAnimations`, computed styles: ~8.6 ms
of script). Result: 78 vs 313 fps uncapped headless, 2-25 fps in OBS. Its inventory (`NOTES-A10-lobby-inventory.md` on
that branch) stays the reference list of everything the lobby draws.

The auditorium's WebGL room (`shared/gl-room.js`, live since 2 Dec) works because the room itself costs almost nothing:
one plate, and a **depth map** baked from the slices (`roxy3d/tools/room-depth.mjs`). A chatter is hidden per pixel
where a nearer slice covers it. There are no slice quads, no tiles and 63 layers in all, at 270-720 fps uncapped in job 32.

## Design: the still picture stays a picture, only what moves goes on the GPU

```
DOM, below      plate <img> (its own layer, uploaded once, no tiles), light-loop <video>,
                "underlay" elements that keep their HTML (the poll's picture panes, mapped TV/LED faces), each with a z
GL world        ONE WebGL2 canvas, transparent: everything that moves or sits between people:
                walkers (shadow, body, emote, reflection, umbrella, held items), staff, NPCs, cat, pigeons,
                vehicles and their lamps/spray, prop loops (popcorn, menus, poster bulbs), doors, claw/jukebox/TV
                lights, marquee bulbs, steam, searchlights, splashes, event actors
                + "covers": plate pixels redrawn over an underlay element where a nearer static slice is in front
DOM/GL, above   mist and rain canvases (already GL), #hang, #fx, speech bubbles, the cinema look filter, the panel menu
```

1. **Static scenery costs nothing per frame.** Bake the lobby's static slices into depth maps like the auditorium
   (`room-depth.mjs` on `out10t` and the static parts of the add-on packs: z_index + alpha, `_depth` and `_depth2`,
   2x). The GL world reads them per sprite pixel: `alpha *= 1 - coverage by nearer slices`. Because the canvas is
   transparent, the plate underneath shows through exactly where a slice is in front. The slices are cut from the
   plate's own pixels (`--check` verifies it). Pieces that are not plate pixels (Dear Leader, canopy whole/seam
   underlay, menus, some item-pack pieces) become sprites.
2. **The fading groups use a per-depth multiplier.** The front glass and the marquee canopy fade to 25% when zoomed in.
   In the shader that is a small table of z ranges with a coverage multiplier, set from the same `--mqa` value.
3. **Fill cost is proportional to what moves, not to the screen.** The canvas draws ~100-400 small quads a frame, in
   one or a few batches (texture atlas). Premultiplied alpha with alpha 0 does additive light inside the same normal
   blend, so normal and additive pieces share a batch. No offscreen surfaces. No video uploads: the light loop stays a
   DOM video under the canvas.
4. **The renderer reads state, never the DOM.** Positions, poses, frames, alpha and z come from the lobby's JS objects
   (walker records, vehicle records, loop clocks). The first WebGL lobby lost ~8.6 ms a frame to reading styles and
   animations. Where state lives only in DOM today, the system gets a small state object first.
5. **Keep the simulation, move the drawing.** As in the auditorium, the lobby's simulation (chat, room SSE, routes,
   director, events, panel commands) stays as it is. Each visual system gets a `sprites(out, now)` function. Its DOM
   elements stop being shown (and stop costing layers) once the GL world draws it. `?glroom=0` keeps the HTML lobby,
   and a WebGL failure or context loss reloads into it, as in the auditorium.
6. **Underlays for what must stay HTML.** The poll's DOM picture panes sit low on the back wall (z 1094-1392). They stay
   HTML under the canvas. The GL world draws covers (plate pixels where the depth map is nearer than the underlay's z)
   over them and occludes sprites behind them by their polygon. The same mechanism holds any later exception.
7. **Emotes reuse what works.** The auditorium's atlas (`gl-room.js` emotes: CSS sprite sampling, GIF and animated
   WebP frames, rare cells, sleep variants) and the fly-through sampler already turn DGG emotes into GL cells. The lobby
   uses the same atlas at its 50 x 74 px size, with 2x cells for close-ups.
8. **One library question, answered by the numbers.** Default: extend our own WebGL2 code (shared atlas, the
   auditorium's proven paths, no new dependency in OBS's CEF). three.js stays an option if the phase 0 benchmark shows
   no difference. Either way the work is the same: moving the drawing of each system.

## Success criteria (measured, not assumed)

- Portable OBS 2560x1440, real chat, the poll zoom tour (3x in and out) plus follows: **no missing-content reports and
  no black blocks**. GPU tile pool well under its limit at every point.
- Uncapped in OBS: settled and during zooms **at least 2x today's** (~51 / ~40 fps). 60 fps synced holds. 30 fps holds
  with margin. Main-thread and GPU-process time per frame both lower than today.
- Picture: a frozen frame matches the HTML lobby at wide and close framing within the A/A noise (job 12 reached 0.71%
  wide / 6.33% close and needed work at close), with every system visible. Events, filters, fly-through, panel
  commands and the hosted edition keep working.
- If phase 0 misses the 2x target, stop and report before porting anything.

## Phases (each checked before the next)

0. **Benchmark the floor (1 short session, Claude).** Rework `concepts/lobby-glfloor.html` (branch
   `experimental/lobby-glfloor`, written 14 Dec, not yet run) to this design: DOM plate and light-loop video under a
   transparent GL canvas, the real depth maps, the room's real chatters as atlas sprites, the poll zoom tour. Measure
   against `lobby-qa.html` in headless Edge and in the portable OBS at 30, 60 and uncapped, plus the tile pool. Gate:
   at least 2x headroom and no missing content.
1. **Depth maps and parity (Astra).** `room-depth.mjs` for the lobby layout (out10t + static pieces of out10tm,
   out10tl, out10tpoll, out10titems, out10tps), `--check` every slice against the plate, and list the pieces that must
   be sprites. Deliverable: `_depth@2x.png`, `_depth2@2x.png`, the exception list and the check numbers.
2. **The GL world with walkers (Claude + Astra).** `lobby-qa.html?glroom=1`: plate, video, depth maps, walkers with
   shadow, emote (atlas), name tags (as in the auditorium), reflection, foot light classification, hops, umbrellas,
   held items, staff, doorway clips. DOM walker bodies hidden while the GL world runs. Frozen-frame checks against the
   HTML lobby, then the phase 0 tour again.
3. **Moving scenery, system by system (Astra, from briefs).** Prop loops; vehicles (slices, lamps, indicators, spray,
   wakes, police bar); cat, pigeons, steam, searchlights, splashes, prints; screen, WC, stall and glass doors; claw,
   jukebox, TV light; marquee bulbs, plus the marquee text bands as a canvas texture; LED signs (already canvases);
   menus and posters; gnome; Dear Leader; poll underlay with covers. One frozen-frame check per system, and the tour
   after each group.
4. **Events, transitions and looks.** The directed shows (Mirrorball, Black Hole, Infinity Foyer, Glyph Cascade,
   Marquee Photo, the fight cloud, Quickdraw, turtle, re-education): port their world actors, or draw them above the
   canvas in HTML while they run (rare, short), whichever matches better. The fly-through hand-over (hide the canvas
   and stop drawing under the flight, as `DD_AUD.camHidden` does). The cinema looks keep filtering the whole stage.
5. **QA and promotion.** A full QA pass (Astra) in the QA room with real chat, the events screening room, all 13
   looks, the panel, the hosted edition and the zip. OBS confirmation at 30, 60 and uncapped. Picture check at wide
   and close and during events. Recorded transitions for the owner. Then the owner decides; promotion goes everywhere
   with the HTML lobby kept behind `?glroom=0`.

## What stays the same

Art packs and their SHA-256 manifests (new depth maps are added files); the 1920x1080 layout, 2x art and canvas sized to
devicePixelRatio x zoom (rule 3); real chat only; the room server, panel and commands; the auditorium; OBS scenes and
transitions; the HTML lobby as fallback.

## Risks

- **The amount of behavior.** The lobby is 9,400 lines with dozens of visual systems that write DOM styles directly.
  Each needs a state object and a sprite function. That is where most of the time goes, not in the renderer.
- **Emote fidelity at lobby size and in close-ups** (CSS sheets, REE-style moving offsets, rare cells, late loads).
  The auditorium and fly-through samplers cover most cases, and each one is checked against the DOM.
- **Underlay edges** (poll covers, door clips) can show seams. Each is checked on a frozen frame at close-up.
- **OBS CEF behavior** can differ from headless Edge (the first WebGL lobby fell much further in OBS). Phase 0 measures
  in OBS before anything else is built.
- **Context loss and VRAM.** Explicit texture budget, restore on context loss, and fall back to `?glroom=0`.

## Work split and cost

Claude plans, writes the briefs, builds phase 0 and the core of phase 2, reviews every step and promotes. Astra
(GPT-6.3 Astra, high) builds the depth tooling, the system ports from briefs, and the QA passes, which keeps the two
weekly usages even (Codex was at 32% on 14 Dec). Rough size: phase 0 one session; phases 1-2 two to three sessions;
phase 3 three to five sessions; phases 4-5 two to three sessions. The auditorium's port took about two days. The lobby
has several times as many systems.

## Review taken (Astra job 33, 14 Dec 2026, `NOTES-33-lobby-rewrite.md`)

Claude took all of these points:
- **The slices are not plate pixels** (96.7% of opaque samples differ from `lit_bg_dry@2x`). The fixed pieces (151) are
  composited once, in z order, into `roxy3d/out10tdepth/foreground@2x.png`. Over a moving sprite the shader draws the
  foreground's colour by its coverage (source-over), not only attenuation. Depth maps: `_depth@2x`, `_depth2@2x`
  (same-z alpha combined first; the lower-depth layer is an approximation where three depths overlap).
- **No z-range fades.** Glass (11) and canopy (25) placements stay sprites in the atlas with their own fades, as do the
  entrance neon, the claw and prop lights, the poll pieces, both menu states and the item-pack animations
  (`out10tdepth/pieces.json`).
- **The light loop adds to the base below everything** (`#world` has no stacking z). Keep the matched 4K pair and the
  lit fallback; check bright additive overlaps against the real backdrop.
- **The poll stays HTML at first**, with its real fabric masks, roll state, hidden standee and the empty soft-light
  layer that keeps its text sharp (34480e7d). Covers use the foreground colours at each band's z.
- **Reuse `shared/gl-emotes.js`**; budget its 4096 atlas, the two depth textures (63 MiB) and long-session churn.
- **The gate compares against the same-day HTML control**, settled and moving separately, and also counts presented
  frames, not only animation callbacks. Recheck after each system. `out10x9` (the Christmas pack, today's default) is a
  separate bake.

Phase 0 result: the floor runs 2.2-3.0x the HTML lobby in the portable OBS during zooms (27x settled), holds 60 synced
where HTML falls to 38-54, and had no missing content in either engine. Open before phase 2: the poll group's close-up
tile memory (~440 MiB of a 512 MiB pool at the close hold), a 114.6 ms return gap in Edge, uncapped CEF presentation
not keeping up with callbacks.
