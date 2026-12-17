# DinkDonk Cinema: inventory of both rooms for a three.js port (as of 16 Dec 2026)

Read-only research from the `standby/` checkout (main at `ba0b51fe`) plus read-only `git show` of notes on
experimental branches. Links are relative to this file (`../../../` = `standby/`). Line numbers drift; the function or
constant names next to them are the stable anchors. No Blender, server, GPU or state-changing git command was used.

## 0. Current state: what changed since the task brief was written

### Takeaway
The brief describes the lobby as an HTML page of pre-rendered layers. Since **15 Dec 2026 the live lobby is already a
hand-written WebGL2 "GL world"** (`shared/gl-lobby2.js` + `gl-lobby-scenery.js` + `gl-lobby-emotes.js`), with the HTML
lobby kept behind `?glroom=0`. The **Christmas art is the default in both rooms** while `XMAS` is on: lobby `out10x9`, not
`out10t`; auditorium draft 16, not 15. Both rooms now cap their own frame rate (30 by default). Any three.js plan starts
from this GL baseline, not from the DOM lobby.

### Cited Findings
- The live lobby reads `wantWorld = q.get('glroom') !== '0'`, imports `./shared/gl-lobby2.js` and calls `createLobbyWorld({...})` with a `scene` object built from the page's own simulation state (props, marquee, menus, birds, gnome, traffic, police, sirens and so on). Any failure calls `fallbackWorld`, which reloads with `glroom=0` — [lobby.html:646-700](../../../lobby.html)
- Promotion: "Owner: 'push it live'. Merged `experimental/lobby-rewrite` into main and made `lobby-gl-candidate.html` the live `lobby.html` (d3d70271)… `?glroom=0` gives the old HTML lobby; WebGL2 refusal, context loss and atlas overflow fall back to it on their own" — [roxy3d/PROGRESS.md:5320ff](../../PROGRESS.md)
- Christmas default: `const XMAS = q.get('xmas') !== '0'`, `LOOK_DIRS = { gamer: XMAS ? 'out10x9' : 'out10t' }`. The comment says "in January the default flips" — [lobby.html:647, 741-745](../../../lobby.html)
- Auditorium: `const DRAFT = … : (XMAS ? '16' : '15')`, `ART = 'roxy3d/qa11/'`; `GLROOM = q.get('glroom') !== '0'` — [auditorium.html:441, 477-487](../../../auditorium.html)
- GL lobby DOM split: the plate `#bgimg` and the light-loop video stay DOM. The GL output is **two** canvases, `#gl-foreground` (z 1390) and `#gl-walkers` (z 1401), plus `#gl-cloth` (z 1391, the poll cloth band) and `#gl-reactions` (z 85000). The CSS hides the DOM walkers, props, vehicles, LEDs, TV face, marquee text, menus, pigeons, gnome and similar elements once `#stage.gl-lobby2` is set — [lobby.html:311-335](../../../lobby.html)
- Frame cap: `shared/fps-cap.js` is loaded first. It wraps rAF and paces every callback to 30 (default), 60 or uncapped from the panel top bar. `?fps=<0|10-240>` wins over the panel. "CSS animations and video run on the browser's own clock and are not paced here" — [shared/fps-cap.js:1-8](../../../shared/fps-cap.js); [AGENTS.md:244](../../../AGENTS.md)
- Open job at the time of writing: Astra job 42 (emote animation speed). The GL atlases cap each emote at 16 frames (`MAX_FRAMES = 16`), so AlienPls (128 frames at 50 ms) plays at 2.5 fps. The 4096² atlas cannot simply hold more frames (RIPBOZO has 444) — [roxy3d/PROGRESS.md:5480ff](../../PROGRESS.md)
- `roxy3d/NOTES-A10-lobby-inventory.md` (named in the brief) exists only on branch `experimental/webgl-lobby` (559 lines; the full layer register, depth contract, switch index and 2x memory table). It is not on main — `git show experimental/webgl-lobby:roxy3d/NOTES-A10-lobby-inventory.md`

### Inferences
- A three.js port is the third rendering of the lobby: DOM (fallback), the live hand-rolled GL world, then three.js. Its gate is to beat or match `gl-lobby2` under the owner's load, not the DOM lobby.
- Both seasons matter. Any export or bake has to cover `out10x9` (default until January) and `out10t` (`?xmas=0`, the default from January), and auditorium drafts 16 and 15.

### Gaps
- Whether the owner still wants the Christmas packs after January is stated only as a code comment ("in January the default flips"), not as a dated decision in PROGRESS.

---

## 1. Lobby: every visual element and behavior, and how each is drawn

### Takeaway
Everything static is a Cycles render from one fixed orthographic camera: base plate, occluders and depth slices, a 6 s
additive light loop, a foreground rain video, door sheets, prop loops, vehicles, NPC sheets, and layer packs for the
marquee, Dear Leader poster, jukebox and TV, poll screen and items. Everything that moves or changes is page-drawn on
top: walkers, staff, traffic motion, LED and marquee text, the TV face, the poll picture, weather shaders, page-drawn
life, events, speech bubbles and the cinema filter. In the live GL world the moving and occluding parts are WebGL
sprites over a DOM plate and video, with occlusion from baked depth maps and a baked foreground.

### Cited Findings

**Scene and stage**
- Isometric late-90s cinema on a rainy night: street with traffic, bus stop and taxis, glass doors, box office (rope queue, two windows), snack bar (three registers), claw machine, bench, usher podium, corridor to screens 1-3 (right wing) and the restroom (left wing) — [docs/lobby.md:16-29](../../../docs/lobby.md)
- Fixed 1920×1080 stage world, scaled by `SB.mountStage` (letterbox or `fit=cover`). Iso projection `P(u,v,z) = [900 + (u-v)·60, 350 + (u+v)·30 - z]`, depth `1000 + round((u+v)·100)` — [docs/lobby.md:221-241](../../../docs/lobby.md)
- Floor plan in tiles: building u 0-13, v 0-9; glass front v≈9; sidewalk v 9.15-10.5; road v 10.6-13.5; lanes v 11 / 12.75; named points G (usher gate), J (corridor junction), HUB, ARCADE — [docs/lobby.md:236-241](../../../docs/lobby.md)

**Pre-rendered base pack (`out10t` / Christmas `out10x9`)**
- Pack files (out10t has 128 top-level entries, 150 MB on disk): `base`, `bg`, `lit_bg`, `lit_bg_dry`, `full` (each 1x and @2x), `light_loop.webm` (1080p) and `light_loop_2x.webm` (4K), mist maps `catch/height/light/rim` and `light_floor.png`, `occ_*.png` occluders, slices, `doors/`, `cat/`, `janitor/`, `items/`, `claw/`, `ads/`, vehicles — directory listing of [roxy3d/out10t/](../../out10t/)
- Manifest: 41 occluders, 14 prop loops. Projection `{"origin":[900,350],"tile_x":[60,30],"tile_y":[-60,30],"vertical_px_per_blender_unit":73.4847}`. Brief 104 block: "the interior is lit by its own sources in magenta and cyan, the bonsai fountain stands on the candy case… no wet loops, and the light and shadow of marquee, poster, jukebox and TV are in the scene pictures"; layer packs `props: out10tps, marquee: out10tm, leader: out10tl` — [roxy3d/out10t/manifest.json](../../out10t/manifest.json) (keys `projection`, `brief104`)
- Contract inherited from out10: `base` is the per-channel temporal minimum of the light cycle. `light_loop` is a positive difference above base (144 frames, 24 fps, 6 s, 48 unique phases ×3), drawn `plus-lighter` under walkers. `rain_fg.webm` is 1080p only. Occluders are `occ_<group>.png` with `depth_slices`. Door sheets are 16 frames (4×4) at 18 fps. PNG alpha is straight, additive layers are RGB on black — [docs/art-pipeline.md:84-139](../../../docs/art-pipeline.md)
- Light-loop rules: the 4K loop is the exact complement of `base@2x`. Wet `wet_*` sheets stay 1x (590 MB decoded at 2x). out10t has no wet loops — [docs/art-pipeline.md:115-139](../../../docs/art-pipeline.md); [roxy3d/NOTES-104.md:983-1000](../../NOTES-104.md)
- The fountain (bonsai fountain on the candy case) and the corridor fountain are baked static art. The lobby page has no fountain animation (`corridor_fountain` is an occluder entry) — [roxy3d/out10t/manifest.json](../../out10t/manifest.json) (`corridor_fountain`); [roxy3d/NOTES-104.md:409](../../NOTES-104.md)

**Glass and other translucent stacks**
- 36 glass and canopy placements (11 glass, 25 marquee, seam copies included) stay separate atlas sprites with their own fades. They are not part of the fixed foreground bake. The front glass and canopy fade to 25% when zoomed in (`--mqa`, quantized in 0.02 steps, panel "See-through when zoomed in", `mqfade` default 0.75) — [roxy3d/NOTES-33-lobby-rewrite.md:5-30](../../NOTES-33-lobby-rewrite.md); [docs/lobby.md:174](../../../docs/lobby.md)
- Job 10's verdict on DOM to GL: "the lobby's front glass and stacked translucent pieces need a sorted quad list, not a depth map" — [roxy3d/PROGRESS.md:4369-4372](../../PROGRESS.md)
- Walkers near the glass use `frontV` (u 2.9-13.1): outside always in front of the glass slices, inside always behind — [docs/lobby.md:266-268](../../../docs/lobby.md); [lobby.html:3679](../../../lobby.html)
- The front door leaves are two hinged SVGs whose vertices and z change with proximity (`.frontdoor`) — A10 inventory, "Pavement, street life and doorways" row (`experimental/webgl-lobby`)

**Rain and mist (page shaders over the baked rain)**
- Layers: baked rain in `light_loop` (on); `rain_fg` video (in front of people, fed into `#rain2` as a texture); `#rain2` extra rain, a WebGL shader (`RAIN2_FS`) reading `light/catch/height` maps; `#mist` splash mist (off by default, `mist=1-4`); `#rain` 2D fallback (520 drops) — [docs/lobby.md:339-370](../../../docs/lobby.md)
- Weather state machine: light, steady, downpour, curtains, deluge. Each state holds 40-120 s and crossfades over 12-20 s; the shader gets uniforms `uW` and `uS`. Extra rain steps at 24 fps (`rainfps`). A red/green mask is built at load: red = extra rain may fall, green = baked `rain_fg` shows — [docs/lobby.md:349-370](../../../docs/lobby.md)
- Christmas packs: the manifest declares `"weather": "snow"` and sets `WINTER`, so the rain-only page effects are off; snow and icicles come from the `XA` actors — [lobby.html:707, 4991](../../../lobby.html)

**Marquee (`out10tm`)**
- Street marquee: 24 canopy slices plus one whole seam underlay, 30 chase sheets (48 cells, 2 s, 24 fps; 26 pass the default peak threshold, including ground receivers at z 5). Its light and shadow are baked into out10t. The two board text lines (40 chars each) are a DOM face cut into 19 bands — A10 inventory, "Street marquee" row; [roxy3d/NOTES-104.md:1097-1110](../../NOTES-104.md)
- Text rules: automatic `NOW SHOWING · title` / `SCREEN 1 · ★ rating`; seconds 20-34 of each minute show the house status (`mqhouse`); one-liners in the last 12 s of each minute (`mqlines`, Christmas list in `MQ_LINES`); custom lines from the panel — [docs/lobby.md:148-151](../../../docs/lobby.md); [lobby.html:770](../../../lobby.html)
- Memory: the whole marquee (24 slices + 26 chase sheets) is the largest 2x allocation, 246.57 MiB of 575.55 MiB of named lobby art — A10 inventory, "GPU memory at 2x"

**Jukebox, TV, claw machine (`out10tps` + base pack)**
- The jukebox is a depth piece of the base pack. The TV is in the snack-bar back wall (`partition_right`). `out10tps` adds five additive light images (TV glow at z 2042, pink/teal tubes at 2558 with front pieces at 2745). The claw body is in the base pack, with four additive chase images at z 3021 (idle/play/win at 420/110/140 ms) — A10 inventory, "Claw, jukebox and news TV" row
- Behavior: about 1 arrival in 14 plays the claw and about 1 in 9 wins a Buddy plush; dance emotes dance at the jukebox's four spots and the tubes pulse; the TV shows BREAKING NEWS on "BREAKING…" in chat, on a DinkDonk combo and every fifth minute (Christmas: a Yule log, `tv_yule`) — [docs/lobby.md:170](../../../docs/lobby.md); [lobby.html:301-303](../../../lobby.html)
- The TV picture is page HTML (`.tvscr`) mapped onto the pack's `screen_quad` — [roxy3d/PAGE-DRAWN-ITEMS.md](../../PAGE-DRAWN-ITEMS.md) ("TV picture (L18)")

**Dear Leader poster (`out10tl`)**
- One `leader_body` (59×112 / 118×224) at z 1675 with its light and shadow baked into the base. The DOM portrait (`.dlp`, WEOW emote) is only a fallback — A10 inventory, "Dear Leader…" row; [docs/lobby.md:162-163](../../../docs/lobby.md)

**Poll screen and projector (`out10tpoll`, `shared/poll-screen.js`)**
- The roll-up screen hangs on the corridor back wall (u 0.1-3.98, v 0.45). The panel's "Lower / Roll up" runs a 2.6 s unroll. The picture comes from `/dd/draft.json` (read every 2 s): poll being built, then VOTE NOW with countdown, then results (posters for up to ~10 films, a list beyond that). While the screen is down, walkers stop to watch (`WATCH_SPOTS`) — [docs/lobby.md:580-591](../../../docs/lobby.md)
- Blender version: 16-pose unroll sheet (4×4, 252×288 cells at stage (870,200)) split into 4 depth bands (z 1107/1202/1297/1392); lit hold layers; projector light layers (beam in three pieces, lens, pilot, vents; plus-lighter). The live poll picture is mirrored (MutationObserver) into four clipped panes mapped onto `picture.quad_px`. Source `roxy3d/lobby-items/lobby_items03.blend` — [docs/lobby.md:592-604](../../../docs/lobby.md)
- In the GL lobby the poll picture panes stay HTML "underlays" under the canvas; the GL world draws covers over them — [roxy3d/LOBBY-REWRITE-PLAN.md:65-67, 151-152](../../LOBBY-REWRITE-PLAN.md)
- Poll zoom: `pollZoom = clamp(fit * director.zoom / ZOOM * POLL_ZX, 1.2, 10)`. The cap is 10 (was 4). The panel's `pollzoomx` (0.5-2.5) multiplies it — [lobby.html:934, 9665-9666](../../../lobby.html)

**Doors, LEDs, posters, loops**
- `playDoor(key)` plays a door sheet once (open about the first 35%, hold, close) and winds back to the hold on re-trigger. Keys: screens, `wc`, `stall<n>` — [docs/lobby.md:558-562](../../../docs/lobby.md)
- LED door signs: page canvases (5×7 dot font, amber line 1, red line 2, scrolling 75 ms/column; 648×138 px each). Film posters from dinkdonk.mov are mapped onto `poster_frames`. Poster bulbs chase on entry and at random. Restroom light picks `wc_vacant`/`wc_occupied` — [docs/lobby.md:564-578](../../../docs/lobby.md); A10 inventory ("Source dimensions")
- Prop loops: popcorn, menu boards, soda logo, TICKETS letter, poster bulbs (idle/chase), arcade screens, each with its own fps/frames — [docs/art-pipeline.md:104-105, 127-133](../../../docs/art-pipeline.md)
- Slop menu text (POLITICS SLOP …): page strips cut per wall slice so clerks sort in front. Both menu states are atlas sprites (22 placements) in the GL lobby — [roxy3d/PAGE-DRAWN-ITEMS.md](../../PAGE-DRAWN-ITEMS.md); [roxy3d/NOTES-33-lobby-rewrite.md:27](../../NOTES-33-lobby-rewrite.md)

**Street life**
- Vehicles: `sedan_a`, `sedan_b`, `taxi`, `bus`, both directions. A car every 6-16 s, a bus every 50-100 s. Bodies come as depth slices along their length, with brake and indicator light variants, roof-rain/spray/wake loops (48 frames, 24 fps) and `door_open` sets; there is also a police variant. Riders board and alight; jaywalkers get "BONK" — [docs/lobby.md:414-425, 542-556](../../../docs/lobby.md); [docs/art-pipeline.md:109-111](../../../docs/art-pipeline.md)
- Searchlights on the cinema roof sweep the sky. Since out10s/out10t the beams start at the rendered lamps (two adjacent cells per beam, one at z 3, one at 3200) — [lobby.html:537, 8270-8284](../../../lobby.html); A10 inventory ("Rendered street replacements")
- Neighborhood life (L9): roof and noodle-shop steam, six apartment windows switching over minutes (wall clock), TV flicker in the blue window, neon dips, pigeons that fly up when a bus stops, the dog in a window, snarkers, umbrellas in gusts (inside-out), blown newspaper, puddle splashes, wet footprints (≤30), step splash rings — [docs/lobby.md:155-168](../../../docs/lobby.md); [roxy3d/PAGE-DRAWN-ITEMS.md](../../PAGE-DRAWN-ITEMS.md)
- Brief 95/96 baked many former page drawings into the art: skyline, Dogtober poster, projector, poll case, bridge board, wet-floor sign, items, street states, police bar, steam, splash, inside-out umbrellas (`manifest.brief96.page_must`) — [docs/art-pipeline.md:56-57](../../../docs/art-pipeline.md)
- Christmas revision 09 actors: tree with toy train, roof Santa and reindeer, snowman with car gag, falling icicles, nutcrackers, Santa hats, snowball fight, Yule-log TV, holiday menus; register B closed for winter — [roxy3d/PROGRESS.md:4595-4606](../../PROGRESS.md); [lobby.html:4807-4991](../../../lobby.html)

**Staff and NPCs**
- Staff are DGG emotes (`Cinema.defaultEmote('roxy-<role>')`): cashier ×2, clerk ×3, usher, with rendered caps (Santa caps in Christmas). Counter staff stand 18 px higher — [docs/lobby.md:500-511](../../../docs/lobby.md); [lobby.html:1830](../../../lobby.html)
- Jannies: a DGG moderator's message brings a cpMOP penguin (`assets/cpMOP.webp`, a 15-frame animated WebP) wearing their name. It mops one of 4 spots and clocks off after 600 s of silence. The cat follows a sleep/stretch/walk/sit cycle from sprite sheets. There is an optional 3D janitor sheet (`janitor=3d`) — [docs/lobby.md:512-523](../../../docs/lobby.md)
- Other actors: the golden WEOW (5%, arrives by bus, aura and sparkles), Aristortle the turtle, the gnome (NiceMeMe emote), the canvasser (Buddy with clipboard) — [docs/lobby.md:152-166](../../../docs/lobby.md); [roxy3d/PAGE-DRAWN-ITEMS.md](../../PAGE-DRAWN-ITEMS.md)

**Events and skits (lobby)**
- Released lobby performances in the panel dropdown: `black-hole`, `mirrorball`, `infinity-foyer`, `glyph-cascade`, `yee-vs-pepe` (snowball fight at Christmas), `restroom-gag`, `quickdraw`, `aristortle`, `marquee-photo`. Rule: "Lobby events run while the auditorium is in Seating or Lights up, and wait while the director follows, zooms or the poll is open"; Run event works with Auto off — [control.html:880-892](../../../control.html)
- Event actors are world-space SVG groups (Mirrorball ball, shafts and floor; Black Hole vortex; Infinity Foyer nested scene; Glyph Cascade; Marquee Photo) in `concepts/cinema-mods/lobby-events.js`. They mount as SVG in `#world` with a z — [concepts/cinema-mods/lobby-events.js:1-40](../../../concepts/cinema-mods/lobby-events.js)
- In the GL lobby, event cast bodies with costumes stay HTML while they perform (`.gl-performer`) — [roxy3d/PROGRESS.md:5235ff](../../PROGRESS.md) (job 36 summary); [lobby.html:320](../../../lobby.html)
- Reeducate (panel): a Yee wearer bursts into their Pepe, PEPE WINS; it runs in both rooms (lobby `case 'reeducate'`) — [lobby.html:7718-7734](../../../lobby.html)

**Director camera**
- One camera transform: `translate(960 - x·z, 540 - y·z) scale(z)`. Wide shot at zoom 1 (`widezoom` 1-1.6). An automatic follow of an arrival every 150 s (×0.85-1.2), zoom 1.85 (1.2-3). Critically damped springs (zoom 1.5 s, position 0.75 s, 1.4 s back to wide), clamped to the stage. Keys F/R/W/D — [docs/lobby.md:526-541](../../../docs/lobby.md)
- Room director "peek" spots (≤7 s): wcat, eatfresh, sign, cashiers, snack, usher, poster1-3, cat, shelter. Restroom gag follow ≤30 s — [shared/room.js:1-30](../../../shared/room.js)
- Art density: `dpr() = min(MAXK, stageScale × devicePixelRatio × (director ? ZOOM : 1))`; 2x art when >1.3 — [docs/lobby.md:277-281](../../../docs/lobby.md)

**Chat bubbles and names**
- Bubbles are screen space (`#bubbles`, z 86000, never zoomed). Default 8 (2-14), 5.5 s each, three modes (static default, leash, stack), six styles, spring placement and soft keep-out rects. Floor names follow rules (followed > jannies > newest) — [docs/lobby.md:461-498](../../../docs/lobby.md); A10 inventory ("Screen-space speech")
- They stay HTML in both GL plans ("Keep HTML") — [roxy3d/WEBGL-ROOMS-PLAN.md:23-25](../../WEBGL-ROOMS-PLAN.md)

**Chatter lighting**
- Each walker takes one of nine looks from where it stands (SVG colour matrices via `data-lt`). Outdoors comes from the blurred `light.png`; indoors from `light_floor.png` (`manifest.scene_light`, magenta/cyan rim or lift). Mirrored reflections on wet pavement (`refl`) — [docs/lobby.md:157-158](../../../docs/lobby.md); [roxy3d/NOTES-104.md:1105-1106](../../NOTES-104.md)

**Cinema filters (13 looks)**
- Presets: After-hours mall, Pearl diffusion, Chrome & cyan, Pink halation, Miami dusk, Anamorphic neon, Star-filter glass, Curved CRT, VHS rental, Milk-glass pastels, Ultraviolet arcade, 35 mm midnight, Neon rain. There are per-room strengths, a seeded per-room order and a default 30 s director — [shared/obs-look-director.js:8-11](../../../shared/obs-look-director.js)
- They are drawn in the page as one SVG filter graph over the whole stage (`#cinema-page-look`, sRGB, mirroring the OBS `cinema-looks.shader`) — [shared/page-look.js:1-30](../../../shared/page-look.js)
- Owner rule: the live rooms' Cinema filters dropdown holds any of the 13 looks or Off; the director defaults on with a 30 s change — [AGENTS.md:272](../../../AGENTS.md)

**Control-panel commands handled by the lobby**
- `runEvent`, `follow`, `random`, `next`, `wide`, `pollscreen`, `pollzoom`, `director`, `every`, `zoom`, `peek`, `gag`, `fly`, `reeducate`, `remove`, `add`, `say`, `reset`, `settings` — [lobby.html:7717-7800](../../../lobby.html)
- State posted to `/ctl/state` every 1.5 s (director state, chatters with status) — [docs/lobby.md:611-636](../../../docs/lobby.md)

**Pre-rendered vs page-drawn: the master list**
- `roxy3d/PAGE-DRAWN-ITEMS.md` lists every page-drawn lobby item with its switch and a "for a Blender version" note (last updated 11 Nov 2026; several items were baked later by Briefs 95/96/104) — [roxy3d/PAGE-DRAWN-ITEMS.md](../../PAGE-DRAWN-ITEMS.md)
- A10 classifies every family (plate, occluders, marquee, poster, props, items, traffic, poll, events, weather, speech, looks) with file:line anchors and a "Draw in GL" column — A10 inventory, "What goes on screen"

### Inferences
- In a real 3D scene, about 150 fixed occluder slices, the glass stack and the wall-top fixes become geometry. Depth sorting would then come from a z-buffer instead of the iso `depth(u,v)` key. The baked light (loop, chase sheets, light pieces) is the hard part: it is camera-space imagery, not textures on geometry.
- Systems that are data, not drawing, transfer directly: weather state, marquee text, poll data, LED text, director, panel commands, events logic.

### Gaps
- A list of exactly which PAGE-DRAWN items remain page-drawn in out10t/out10x9 (after Briefs 95/96/104) does not exist in one current document. PAGE-DRAWN-ITEMS.md predates those bakes, and A10 is on a branch.

---

## 2. Auditorium: every visual element and behavior

### Takeaway
One fixed orthographic Cycles camera. Lit and dim plates are crossfaded by a single uniform in the live WebGL room
(`shared/gl-room.js`). Walkers are hidden per pixel by two baked depth maps. The ~160-237 depth slices are no longer
loaded in GL mode. Names, bubbles, the screen's pre-show slides, glow, beam and dust stay HTML. The film is never in the
page: OBS pins the VLC capture through `obs-bridge.js`, and the keyed room cuts a hole at the screen quad.

### Cited Findings
- Scene: chatters come through the tunnel and entrance corridor at the back, climb the stair aisle and sit. The page runs the pre-show, dims the lights and has the film pinned onto the screen in OBS — [docs/auditorium.md:3-5](../../../docs/auditorium.md)
- Art: draft 15 (rainy, Moody 04 lighting) or draft 16 (Christmas), 1920×1080 + @2x, lit and `_dim` plates, `_depth(@2x)` and `_depth2(@2x)` maps, `draftNN/`, `_bands`, `_dim_bands`, a checksum list — directory listing of [roxy3d/qa11/](../../qa11/)
- Layout 16: camera `rotation_degrees [60,0,45]`, `ortho_scale 32`, `k 0.70711`, `Ox 890`, `Oy 370`; 8 rows, 135 seats; 237 slices; screen corners TL (1098.9,149.2) TR (1478.7,339.1) BR (1478.7,600.7) BL (1098.9,410.8); `page_layers.baked_house_lights: true` — [roxy3d/qa11/cinema_layout_16.json](../../qa11/cinema_layout_16.json)
- Projection `P(u,v,z) = [Ox + (u-v)·60·k, Oy + ((u+v)·30 - z)·k]`, emote height `EH = 45·k`, max width `66.6·k`; depth key `(u+v) + z/KZ` (KZ 90), z-index `1000 + round(key·100)` — [docs/auditorium.md:145-185](../../../docs/auditorium.md)
- WebGL room: `GLRoom.create`, `load({lit, dim, depth, depth2})`, `draw({cam, fade, sprites, hole})`. The canvas is sized to stage scale × devicePixelRatio and the camera is applied in the shader, so close-ups sample the 2x textures directly. Sprites carry quad, uv, z, alpha, brightness and an optional backrest clip `[edge, slope, cx]` — [shared/gl-room.js:1-25](../../../shared/gl-room.js)
- Depth maps: `room-depth.mjs` writes per pixel the nearest slice's z_index (16-bit) and alpha; `_depth2` holds every other slice under it, so soft seat-back edges don't let a chatter show through. `--check`: 0 of 3.9 M slice pixels differ from the plate at 2x — [docs/auditorium.md:19-34](../../../docs/auditorium.md); [roxy3d/PROGRESS.md:4353-4356](../../PROGRESS.md)
- Seating logic: front row B is the "wheelchair row", where only YEE emotes sit; mentioning someone seats you next to them; otherwise a weighted random seat (row weights B 0.5 … F 1.5 … I 0.8, main block favored). Route: entrance, cross-aisle, stair aisle (u 3.475 or 15.15), treads, legroom, seat; the seated pose sits at `seat.z + SIT_Z`, scale 1.2, with a backrest clip — [docs/auditorium.md:217-252](../../../docs/auditorium.md)
- Walking: 1.35 tiles/s flat, 0.85 on stairs; right of way; "Everyone leaves" exits split the middle block at its centre; queue limit 270; full house waits outside — [docs/auditorium.md:221-249, 398-402](../../../docs/auditorium.md)
- Lights down/up: a 6 s crossfade via the registered `--dim` property (HTML) or one fade uniform (GL); `dim-ready` / `dim-done`; row light (front rows brighter in the dark); emotes `brightness(.5)` in the dark — [docs/auditorium.md:314-326](../../../docs/auditorium.md); [roxy3d/WEBGL-ROOMS-PLAN.md:30-36](../../WEBGL-ROOMS-PLAN.md)
- Phases: seating, dim, film, up. Auto: download ≥90% → dim; completed for 10 s → film. Shots `push` (camera onto the screen 10 s after lights down; zoom fits the screen box ×0.94), `movie`, `outro`; separate `house` and `camera` commands (29 Nov) — [docs/auditorium.md:279-312](../../../docs/auditorium.md)
- Pre-show: a 960×540 HTML "projector" affine-mapped onto the screen quad (Up next, Now loading with progress, memes and the emote rider, In the audience credits roll, "Which came out first?", Last rated film). Releases are looked up via Cinemeta — [docs/auditorium.md:327-354](../../../docs/auditorium.md)
- Film key: in keyed OBS the plates have a transparent opening at the screen corners and the film sits under the browser source (Color Key on #00ff00). The page sends `{film, w, h, quad}` to the bridge on every camera step — [docs/auditorium.md:404-424](../../../docs/auditorium.md); [obs-bridge.js:1-30](../../../obs-bridge.js)
- Screen shots T1/T2/T3: Cycles camera moves (T1 8 s into the screen, then the bridge cuts OBS to "Film fullscreen"; T2 10 s back out over the heads with a live 4K hold plate and depth; T3 11 s back to the room). Real chatters are drawn into each frame on a WebGL canvas (`shared/aud-shots.js`) with per-frame camera and depth; a Christmas set is used while XMAS is on — [docs/auditorium.md:426-457](../../../docs/auditorium.md)
- Shot files: VP9 1920×1620 at 30 fps (color + two 960×540 depth tiles), 241/301/331 frames, camera tables `T1-3-camera.json`, `hold_t2(@2x).png` + depth tiles; the scene is `aud111/aud111.blend` (Moody 04, down) — [roxy3d/NOTES-A05-moody-videos.md:11-13, 63-70](../../NOTES-A05-moody-videos.md)
- Jannies: mods' cpMOP penguins mop the front floor (up to 6). Screen duty applies while lights are down, the camera is pushed or shots run; janny area is set in the panel. Usher: flashlight patrol in the dark, spotlight visits, kicks (`kick` 0.5), shushes for phones. Bans and mutes get an escort walk-out — [docs/auditorium.md:356-396](../../../docs/auditorium.md)
- Entrance corridor (draft 14+): arrivals walk the purple corridor; the door opens at `door_wait_point`; everyone leaves through it. The door is a 16-frame sheet with a static-slice cutout — [docs/auditorium.md:125-138, 207-210](../../../docs/auditorium.md)
- Sleeping emotes: chatters quiet for `doze` × 0.8-1.6 nod off. The emote animation stops (frozen first frame) and eye lids come from `shared/emote-sleep.json`; z's float; the shots draw `sleep:<emote>` atlas cells — [docs/auditorium.md:269-277](../../../docs/auditorium.md)
- Released auditorium events: `aisle-vendor`, `popcorn-run`, `popcorn-pass`, `beach-ball`, `interval-ices`, `phone-check` (auditorium events never fill roles) — [control.html:893-901](../../../control.html)
- Other live behavior: Reeducate, `yeefront` (all Yee wearers to the front row), litter accumulating (up to 140 pieces), intermission, house notice, a Christmas carol on jam-emote combos, crowd reactions to combos, applause at lights-up, the golden WEOW — [docs/auditorium.md:76-81, 490](../../../docs/auditorium.md); [roxy3d/PAGE-DRAWN-ITEMS.md](../../PAGE-DRAWN-ITEMS.md) (Auditorium); [roxy3d/PROGRESS.md:4615-4626](../../PROGRESS.md)
- Page-drawn auditorium items: aisle step lights, row-end lamps, cove strip, EXIT halos, litter, phones, screen glow and spill (film colour from the bridge), projector beam with 48 dust motes, usher flashlight, z's, floating marks, golden aura — [roxy3d/PAGE-DRAWN-ITEMS.md](../../PAGE-DRAWN-ITEMS.md) (Auditorium table)
- Auditorium control commands: `flylook`, `runEvent`, `phase`, `movie`, `outro`, `phaseAuto`, `lights`, `house`, `camera`, `houseOut`, `houseNotice`, `intermission`, `litter`, `screen`, `shot`, `reeducate`, `follow`, `random`, `next`, `wide`, `director`, `every`, `zoom`, `remove`, `add`, `say`, `reset`, `settings` — [auditorium.html:4900ff](../../../auditorium.html)
- Latest perf (job 41): the cinema filter was the room's main cost (wide 241-272 fps with a look, 822 without; the GL room itself is 2 draws/frame with no uploads). Fix: skip the green-key steps when no green screen shows. The worst moving light fade is still 117 ms — [roxy3d/PROGRESS.md:5465ff](../../PROGRESS.md)

### Inferences
- The auditorium is the easier room to make truly 3D: a static camera, almost no animated scenery, and existing Cycles camera paths (T1-T3, fly B) that already move a real 3D camera through it.
- The baked lit/dim plates encode the "house lights" as two images. A live 3D scene would need either two light setups with baked lightmaps or a plate-on-proxy-geometry approach to keep the Cycles look.

### Gaps
- Where the slices for draft 16 (237) vs draft 15 come from in detail (Astra job 26 notes) was not read here.

---

## 3. Between the rooms: transition today

### Takeaway
The lobby→auditorium move is a **pre-rendered 53.3 s Cycles fly-through video** (1,600 frames, 30 fps, color plus depth
tiles). It plays on a WebGL canvas over the lobby, with every live chatter drawn in as an upright emote card occluded by
the video's per-frame depth. At the end the page asks `obs-bridge.js` to cut OBS to the cinema scene. The way back is a
plain OBS cut ("Cut to lobby"), with no video.

### Cited Findings
- Player: `shared/transition.js` plays `roxy3d/fly/transition(-xmas)/transition.webm` (colour on top, two depth tiles below) in a WebGL canvas over the stage. In part A (lobby, street, hallway) the lobby keeps running underneath, so each chatter is where the lobby has them now. In part B (auditorium) seated people come from the room's auditorium roster. "Sprites are upright and turn with the camera; the per-frame depth hides them behind walls, counters and seat backs." The cinema screen in part B shows the pre-show slides — [shared/transition.js:1-22](../../../shared/transition.js)
- Start: key T, `?fly=N`, or the panel's "Fly to the auditorium" (`cmd 'fly'`, cut mode). The auditorium is put in its wide shot, the picture shifts by the lobby's crop during the black cut (A1100 → B1), and the OBS copy asks the bridge to cut OBS to the cinema scene — [shared/transition.js:16-21](../../../shared/transition.js); [lobby.html:7734](../../../lobby.html); [control.html:693](../../../control.html)
- Card geometry: `ZPP = 73.4847` px per world unit vertical, `XPP = 84.8528` px per world unit horizontal (60 px per tile / √2 basis), card 1.6×1.0 world units, 4096 atlas, screen-sized name labels — [shared/transition.js:30-44](../../../shared/transition.js)
- Bridge: `POST /warm-cinema` puts the auditorium source off-canvas in the lobby scene so OBS loads it; `POST /cut-to-cinema` cuts the program. The panel uses `/warm-lobby` and `/cut-to-lobby` for the return. Each cut uses the Cut transition and restores the usual one 1.5 s later — [obs-bridge.js:1-30](../../../obs-bridge.js); [control.html:719-736](../../../control.html)
- Video spec (v11 "moody" route 97b): 1,600 frames at 30 fps; final file 1920×1620 VP9 (1920×1080 colour + two 960×540 depth tiles), 68.5 MB rainy; the Christmas set is 117 MB at 17.6 Mbit/s — [roxy3d/NOTES-A05-moody-videos.md:13, 76](../../NOTES-A05-moody-videos.md); [roxy3d/PROGRESS.md:4657-4664](../../PROGRESS.md)
- **What the fly-through .blend files contain** (judged from notes; Blender not opened):
  - `fly/v11/production_A.blend`: "`fly/v10/production_A.blend` with materials, lights, receiver collections and room additions from `lobby104/bundle104/bundle/pipe/scene.blend`. Starts at the out10t lobby. The 30 static marquee, poster and jukebox/TV layers from out10tm, out10tl and out10tps are composed with the base slices and marquee lettering for frame 1. The moving camera sees the physical models. The route's falling rain, impacts, canopy exclusion, doors, vehicle paths and exposure curve remain engaged." — [roxy3d/NOTES-A05-moody-videos.md:9](../../NOTES-A05-moody-videos.md)
  - `fly/v11/production_B.blend`: "Fly v10 corridor and camera, Moody 04 **up**, frozen from master frame 1. The audience is entering for seating. Global frames 1571–1600 use the draft-15 lights-up page plate." — [roxy3d/NOTES-A05-moody-videos.md:10](../../NOTES-A05-moody-videos.md)
  - Light linking: A 59 sets, B 24, Film 23. 211 stationary lamp matrices in the lobby and 42 in the arrival auditorium were corrected. The sky dome is excluded from opaque depth through A frame 87. Rain evaluated as 82,880 vertices — [roxy3d/NOTES-A05-moody-videos.md:15, 31](../../NOTES-A05-moody-videos.md)
  - Camera rows switch between ORTHO and long-lens PERSP at the ends: an "ortho → narrow frustum handoff at 3.0 s (0.546 px max mismatch)" so frame 1 matches the iso page — [roxy3d/PROGRESS.md:679](../../PROGRESS.md); [roxy3d/aud101/render67.py:230-252](../../aud101/render67.py)
  - Folder `fly/v11/` also holds `camera_path.json`, `bus_path.json`, `car_path.json`, `mapping.json`, `pipeline.py`, `render67.py`, `pack_page.py`, `compress_depth65.py`, `make_endpoints.py`, a cloud bundle `roxy-cloud-bundle-a05.tar.gz`; its README reads "Fly v11. Route 97b. Moody lobby, then lights-up auditorium" — [roxy3d/fly/v11/](../../fly/v11/)
- Known mismatch: the fly-through's last frames were rendered with the draft 13 hall, so the corridor appears at the cut — [docs/auditorium.md:137-138](../../../docs/auditorium.md)
- In the GL lobby the canvases are hidden under the flight (`#stage.gl-lobby2.gl-flying`) and redrawn once it ends — [lobby.html:318, 702-712](../../../lobby.html)
- Measured cut costs: the first cut to a hidden room freezes 466 ms (auditorium) / 213 ms (lobby). Keeping the off room live costs frames in the shown room — [roxy3d/PROGRESS.md:4402-4415](../../PROGRESS.md) (job 14); return-cut stalls of 309 ms median at 30 fps under recording load (job 24) — `git show experimental/lobby-keep:roxy3d/NOTES-A24-lobby-keeper.md`

### Inferences
- One live three.js scene could replace the fly video, both OBS scene switches between rooms and the warm/cut bridge calls, which fits "depend on OBS as little as possible". The film capture and "Film fullscreen" (T1) would still need OBS.
- `production_A/B.blend` hold the full-geometry lobby (from the Brief 104 production scene) and the auditorium corridor/hall (Moody 04). They are the most complete single source scenes for a 3D export of both rooms, already joined by a camera route.

### Gaps
- `production_A.blend` / `production_B.blend` were not opened (as instructed). Object counts, whether both rooms sit in one world coordinate frame, and modifier and geometry-node usage are unverified.
- Christmas fly-through scenes (`final08.blend`, `winter.blend`) live in the sibling worktree `standby-xmas`, which was not inspected — [roxy3d/PROGRESS.md:4644-4645](../../PROGRESS.md)

---

## 4. Source art: .blend files, scripts, Blender version, camera, render settings

### Takeaway
Everything is Blender 5.2.3 Cycles with OptiX denoising and AgX, rendered natively at 3840×2160 and area-reduced to the
1920×1080 layout. Both rooms use an orthographic camera at rotation (60°, 0, 45°): lobby ortho_scale 22.627, auditorium
32. The out10t production scene (`lobby104/…/scene.blend`, from `lobby_draft37.blend` ← `rerender96/lobby_draft34.blend`)
is **not present in this checkout**. The in-repo lobby scenes are older (Brief 57, draft 23). The auditorium source for
drafts 15/16 (`aud-moody/roxy_cinema_moody04.blend`) is also not in this checkout.

### Cited Findings
- "Blender 5.2.3 is used everywhere. Locally it lives in `tools/blender-5.2.3-windows-x64/` (not in git)" — [docs/art-pipeline.md:21-22](../../../docs/art-pipeline.md)
- Lobby camera: "orthographic, elevation 30 deg (rotation X = 60 deg), yaw 45 deg. Then 1 tile projects to (60, 30) px when the ortho scale gives 84.853 px per Blender unit → ortho_scale = 1920/84.853 = 22.627" — [roxy3d/BRIEF.md:39-40](../../BRIEF.md)
- Same for the auditorium: "orthographic, rotation (60, 0, 45) deg, ortho_scale 22.627416998, 1 tile = 1 BU projects to (60, 30) px, 1 BU of height = 73.4846922835 px, world (x, y, z) = (u, -v, zpx/73.48)" (draft 1); later drafts widened to ortho_scale 32 (k 0.7071) — [roxy3d/BRIEF-28-cinema-draft1.md:16-20](../../BRIEF-28-cinema-draft1.md); [roxy3d/qa11/cinema_layout_16.json](../../qa11/cinema_layout_16.json)
- Lobby production settings: rendered once on the 3840×2160 grid; 1x = 2×2 area reduction of linear RGBA before the display transform; Blackman-Harris 2.5 px filter at 4K; adaptive 256/64 samples, threshold 0.01, OptiX denoising, Persistent Data, AgX with HDR glare — [docs/art-pipeline.md:115-122](../../../docs/art-pipeline.md)
- Brief 104 drafts: "256 / 64 samples, threshold 0.01, seed 1701, OptiX denoiser, Blackman-Harris 1.5 px, the scene's glare and AgX"; "The lobby scene renders with caustics on and exposure 0.25" — [roxy3d/NOTES-104.md:182, 450](../../NOTES-104.md)
- Lobby draft size: one still, fixed iso camera, 1280×720, final quality, with one composited weather frame — [docs/art-pipeline.md:213-214](../../../docs/art-pipeline.md); [AGENTS.md](../../../AGENTS.md) (hard rule 6)
- **out10t lineage**: production scene `lobby104/make_prod_scene104.py` → `bundle104/bundle/pipe/scene.blend` (31.1 MB, 7,771 objects) from `lobby_draft37.blend`. Marquee is in the scene as an unseen caster (180 meshes, 63 lights, 60 bulbs in 4 chase groups); poster as caster; jukebox a depth piece (26 objects); TV in `partition_right`; light linking 59 of 64 — [roxy3d/NOTES-104.md:928-957](../../NOTES-104.md)
- Draft chain: `lobby104/build_draft35.py` copies `rerender96/lobby_draft34.blend` → `lobby_draft35.blend`, then 36 and 37; the fountain is appended from `fountain/fountain103.blend` — [roxy3d/NOTES-104.md:172-179, 494](../../NOTES-104.md)
- Job 104: 172 items (49 background phases + wrap, dry, 63 depth pieces, 48 door poses, restroom light 2, claw chase, jukebox tubes, TV glow, marquee, poster body, scene-light map, sprites, mist). Light pieces are solved as display(dark + own light) − display(dark). Rendered on RunPod for $2.26. `pack104.py` produced `out10t` (764 files, 155 MB, 396 byte-identical to out10s), `out10tps`, `out10tm`, `out10tl` — [roxy3d/NOTES-104.md:911-981](../../NOTES-104.md); [roxy3d/PROGRESS.md:3246](../../PROGRESS.md)
- **Not on disk here**: `roxy3d/lobby104/`, `roxy3d/rerender96/` and `roxy3d/aud-moody/` do not exist in this checkout. `find` lists no `lobby_draft3*.blend` or `roxy_cinema_moody04.blend` — directory check run for this note
- .blend files tracked in git (34): `roxy3d/cloud/brief57/upload/bundle/out10i/_work/pipeline/scene.blend` (newest tracked lobby production scene, "draft 23 sign + floodlight fix"), `roxy_pass10(_draft).blend` (draft 13 state), `roxy_cinema_draft2…13(_dim).blend`, `roxy_vehicles(_pass9).blend`, `roxy_cat.blend`, `roxy.blend` and earlier pass files — `git ls-files '*.blend'`; [docs/art-pipeline.md:451-456](../../../docs/art-pipeline.md)
- Local (untracked) .blend files under `roxy3d/`: `fly/v11/production_A.blend`, `production_B.blend`, `fly/v9/*`, `aud101/aud101.blend`, `fountain/fountain103.blend`, `lobby-items/lobby_items01-03.blend` (poll screen and projector), `items-d/items_d01/02.blend`, `items-d/projection_port15.blend`, `marquee/marquee_draft27.blend`, `leader/leader_draft29.blend`, `props/props_draft93.blend`, `qa11/corridor/corridor_draft.blend`, `corridor_full90_dim.blend`, `style/style_model.blend` — `find roxy3d -name "*.blend"` run for this note
- Auditorium production: draft 13 was Cycles OptiX on the RTX 3050, native 4K, adaptive 64-384 samples, threshold 0.007, seed 341997, AgX; sources `roxy_cinema_draft13.blend`, `_dim.blend`; builder `build_cinema_draft13.py` — [docs/art-pipeline.md:355-359](../../../docs/art-pipeline.md)
- Draft 15: "promotes frame 1 of `aud-moody/roxy_cinema_moody04.blend` to the normal plate and frame 2 to the dim plate"; builder `roxy3d/build_cinema_moody04.py` (frame 1 = up, frame 2 = down, constant keyframes switch lights). Input was `qa11/corridor/corridor_draft.blend` (lit draft 13 hall plus the Brief 88 corridor; 3,033 mesh, curve and text objects) — [roxy3d/NOTES-A02-moody-auditorium.md:20, 134, 154](../../NOTES-A02-moody-auditorium.md)
- Draft 16 (Christmas): Astra job 26, draft 15 dressed for Christmas, same camera, seats, routes and screen; 10,293 files (~975 MB) — [roxy3d/PROGRESS.md:4615-4624](../../PROGRESS.md)
- Christmas lobby `out10x9` and its packs (`out10x9m/l/ps/poll/items`, 2,516 files). Editable scenes `final26/final08.blend` and `canary/winter.blend` were kept in the sibling `standby-xmas` worktree — [roxy3d/PROGRESS.md:4595-4606, 4644-4645](../../PROGRESS.md)
- Depth bakes for the GL lobby: `roxy3d/out10tdepth/` and `out10x9depth/` (`_depth@2x.png`, `_depth2@2x.png`, `foreground@2x.png`, `pieces.json`) from `roxy3d/tools/lobby-depth.mjs --check`. 96.71% of opaque fixed samples differ from `lit_bg_dry@2x`, so the foreground colour must be baked; 151 fixed placements are composited, 36 glass and canopy pieces stay sprites. Encoding: high z byte, low z byte, coverage, 255 — [roxy3d/NOTES-33-lobby-rewrite.md:16-36](../../NOTES-33-lobby-rewrite.md)
- Mist and surface maps (`catch`, `rim`, `height`, `light`) come from a 16-sample AOV pass and a 32-sample denoised light pass — [docs/art-pipeline.md:143-157](../../../docs/art-pipeline.md)
- Prop redesign workflow (original render, ImageGen design, updated Blender render, independent review). All design and Blender work goes to GPT-6.3 Astra, or to Opus 5.5 when Codex usage is at 90% or more — [AGENTS.md](../../../AGENTS.md) ("Model assignments for art"); [docs/art-pipeline.md:180-190](../../../docs/art-pipeline.md)

### Inferences
- For a three.js export, `fly/v11/production_A.blend` (lobby, derived from the Brief 104 production scene) and `production_B.blend` (corridor and hall, Moody 04) are the best in-checkout starting points. The canonical out10t scene and moody04 would have to be recovered from wherever `lobby104/` and `aud-moody/` now live.
- The scenes rely on Cycles features with no realtime equivalent: light linking (59 of 64 sets), caustics, AgX plus glare, 4K adaptive sampling. A realtime port needs baked lightmaps or camera-projected plates to keep the approved look.
- The ortho iso camera has exact numbers (rotation 60/0/45, scale 22.627 or 32, origin pixels). An `OrthographicCamera` in three.js can reproduce the page framing pixel-exactly, so frozen-frame parity checks against today's room are possible.

### Gaps
- The current location of `lobby104/` (production scene, `lobby_draft37.blend`), `rerender96/lobby_draft34.blend` and `aud-moody/roxy_cinema_moody04.blend` was not found. They are likely in a removed worktree, the NAS or a sibling folder, all out of scope for this read.
- The view-transform "look" setting (AgX base vs a contrast look) and exact exposure were not confirmed per scene, because no .blend was opened.

---

## 5. Walkers: paths, depth and occlusion, emotes, sprite sizes

### Takeaway
Walkers are simulation objects (plans of waypoint steps) drawn as emote cards. The lobby uses hand-placed straight
routes plus an `ambientPath` planner over a footprint list; the auditorium follows the layout JSON routes. Occlusion is
iso depth sorting in DOM mode and baked depth maps in GL mode. Emotes are DGG CSS sprites, GIFs and WebPs sampled into a
4096² atlas (16-frame cap).

### Cited Findings
- Lobby plans: `{to}`, `{wait}`, `{until}`, `{alpha}`, `{call}` steps; "walk in a straight line (no pathfinding; routes are hand-placed waypoints)"; 2.0 tiles/s × pace; `blockedAhead` waits up to 1.5 s — [docs/lobby.md:109-123](../../../docs/lobby.md)
- Route geometry lives in the page, not the manifest (`LAYOUTS[3]`, `DOORS`, `SPOTS`, `JAN_SPOTS`, `HUB`); the manifest's `staff_positions` / `queue` are not read — [docs/lobby.md:314-317, 733-737](../../../docs/lobby.md)
- Later `ambientPath(from, to)` and the events' `guest-routes.js` give a footprint-based planner: `FIELD = [-8, 0.13, 20, 10.7]`, furniture rectangles (podium, box office, snack counter, jukebox, standees, bench, claw, queue ropes, street lamp, shelter…), `FOOT 0.14`, `TURN 0.065` — [lobby.html:6760](../../../lobby.html); [concepts/cinema-mods/guest-routes.js:1-30](../../../concepts/cinema-mods/guest-routes.js)
- Lobby sprite size: `EH = 50` px, width cap `MAXW = 74`; "A chatter is 28 x 50 px = 0.68 m" in the scene — [lobby.html:828, 1763](../../../lobby.html); [roxy3d/NOTES-104.md:49](../../NOTES-104.md)
- Auditorium sprite: `EH = 45·k` (≈31.8 px at k 0.7071), `MAXW = 66.6·k`, seated ×1.2 (`SIT_SCALE`), `SIT_Z` 48 — [docs/auditorium.md:108-110, 147](../../../docs/auditorium.md)
- Lobby depth: `depth(u, frontV(u,v))` with vehicle slices, wet prints at depth−2, splashes −1; occluder slices carry their own z_index — [docs/lobby.md:243-270](../../../docs/lobby.md)
- Facing: `shared/emote-facing.json` (left/right/front), `SB.faceEmote` mirrors on `du - dv` — [docs/lobby.md:408-410](../../../docs/lobby.md)
- Emote atlas: emotes are sampled from DGG's own CSS in a hidden probe iframe (GIF/WebP via ImageDecoder, sleep variants, item pictures), packed into one 4096×4096 texture a few cells per frame. `gl-lobby-emotes.js` is a lobby-only copy that stages one cell at a time — [shared/gl-emotes.js:1-12](../../../shared/gl-emotes.js); [shared/gl-lobby-emotes.js:1-3](../../../shared/gl-lobby-emotes.js)
- Walk gaits per emote (`gaits`), hops and squash, combos jump for 2.6 s, umbrellas outdoors (88×80 cells, anchor at the handle grip), held items (popcorn, soda, cocoa, stub) — [docs/lobby.md:169, 400-425](../../../docs/lobby.md); [docs/art-pipeline.md:112](../../../docs/art-pipeline.md)
- Shared room server: the server decides who walks in, each walker's random choices (seeded), auditorium seats and the director's follows; every screen gets the same events — [shared/room.js:1-30](../../../shared/room.js)
- Caps: lobby `CAP` 40, `HARD_CAP` 55, ≤80 figures; auditorium 135 seats, queue 270 — [docs/lobby.md:397-398](../../../docs/lobby.md); [docs/auditorium.md:226](../../../docs/auditorium.md)
- Flight interface: `DD_FLY.figures()` exports id, nick, tile coordinates, stand height, status, alpha, colour, emote name, measured size and flip — A10 inventory, "Flight and bridge"

### Inferences
- Walkers stay 2D billboard cards in any 3D port. The fly-through already does exactly that (upright cards that turn with the camera, occluded by depth), so it is the closest existing prototype for walkers in a moving 3D camera.
- Lobby walker positions are already in world units (u, v tiles = metres per NOTES-104; z px / 73.48 = Blender units), which maps directly onto the Blender world frame (x = u, y = -v).

### Gaps
- The lobby's walk areas are not a navmesh. They are hand routes plus rectangle obstacles, so a 3D port has no ready nav data beyond these rectangles and waypoints.

---

## 6. Hard constraints a port must keep (AGENTS.md)

### Takeaway
Full 1920×1080 layout and 2x art density at every zoom; real chat only; live vs QA copies on an experimental branch;
the 30 fps default cap plus 60 and uncapped legs; minimal OBS dependence; perf measured in short tours under the owner's
real load; promotion to all four copies only on the owner's word.

### Cited Findings
- Live vs QA: risky work in `lobby-qa.html` / `auditorium-qa.html` first; back up a live file before replacing it — [AGENTS.md:41-42](../../../AGENTS.md)
- Real chat only: `?everyone=1`, never `?demo=1`, also for screenshots, QA and perf — [AGENTS.md:43-44](../../../AGENTS.md)
- Full render resolution: "The 1920x1080 layout, the 2x art and the canvases sized to devicePixelRatio × zoom are there so director zoom-ins stay sharp. A performance fix must not lower them." — [AGENTS.md:45-46](../../../AGENTS.md)
- Don't stop port 18770; test ports 18771-18779 (Claude) / 18780-18789 (Astra) — [AGENTS.md:47-48](../../../AGENTS.md); [AGENTS.md](../../../AGENTS.md) ("Ports")
- Byte-exact art with SHA-256 manifests; public repo, no secrets — [AGENTS.md:72-78](../../../AGENTS.md)
- Experimental branch for new ideas; promotion to main, hosted and the zip waits for the owner. A finished change ships to local, GitHub, hosted (`web/deploy/deploy.sh` + SHA-256 compare) and zip (`package/build.js` + smoke test) — [AGENTS.md:202-206](../../../AGENTS.md)
- Depend on OBS as little as possible: only scene switches, cinema transitions and the film capture; visual effects belong in the page — [AGENTS.md:223-225](../../../AGENTS.md)
- Take every measured gain; profile first in short tours (~2-3 min per room, poll zoom included); "any method is open, a new renderer or a rewrite included (three.js, WebGL, Godot, others)… a full rewrite is the owner's call" — [AGENTS.md:226-236](../../../AGENTS.md)
- Test like the stream: uncapped comparisons under the owner's OBS recording (NVENC), VLC 4K x265 game capture, both rooms loaded — [AGENTS.md:237-243](../../../AGENTS.md)
- The pages cap their own frame rate (30 default); uncapped legs use `?fps=0`; the OBS browser sources run at 30 on purpose (style); test at 60, confirm at 30, add uncapped — [AGENTS.md:244-253](../../../AGENTS.md)
- Zoom wide↔close repeatedly in both rooms; measure auditorium fades separately; preserve visual fidelity, compared at wide and close and during lighting changes — [AGENTS.md:254-258](../../../AGENTS.md)
- More RAM or VRAM for less stutter is fine (note it) — [AGENTS.md:259](../../../AGENTS.md)
- Transitions: after any change, record it in the portable QA OBS with real chat and give the owner the video — [AGENTS.md](../../../AGENTS.md) ("Performance and OBS", transition bullet)
- Prior library decision: "Hand-rolled WebGL2, no engine library (owner, 1 Dec 2026, after a look at PixiJS v8, regl and TWGL)"; "WebGL2 is the only GPU path in OBS (probe in the portable OBS 32.2.2, Chrome 127, RTX 3050): WebGPU has `navigator.gpu` but no adapter" — [roxy3d/WEBGL-ROOMS-PLAN.md:62-66](../../WEBGL-ROOMS-PLAN.md)
- The rewrite plan already names three.js as an option "if the phase 0 benchmark shows no difference" — [roxy3d/LOBBY-REWRITE-PLAN.md:71-73](../../LOBBY-REWRITE-PLAN.md)

### Inferences
- A three.js scene in OBS's CEF must run on WebGL2 (no WebGPU adapter in OBS 32.2.2 / Chrome 127), with a `?glroom=0`-style fallback and context-loss recovery like both current GL rooms.
- The "1 Dec: no engine library" decision is a recorded owner decision. Adopting three.js reverses it and should be asked as an explicit owner question.

### Gaps
- None material.

---

## 7. Prior performance evidence

### Takeaway
The first WebGL lobby (1-2 Dec) lost badly to the HTML lobby: 78 vs 313 fps uncapped, and 2-25 fps in OBS. It redrew
everything each frame, used offscreen surfaces (18-35 MP/frame), uploaded videos and read the DOM. The second design
(14-15 Dec) won and went live: DOM plate and video below, a transparent GL world for what moves, baked depth plus
foreground, scenery sheets grouped (~326 → 32 draws) and bounded frames in flight. The HTML lobby's problem was about
300-800 compositor layers and the 512 MiB GPU tile pool. The VRAM budget under the owner's load is tight: 5.3-5.9 GB of
the 6 GB board.

### Cited Findings
- Job 12/13 (1-2 Dec): GL lobby 91 vs 296 fps settled, then 78 vs 313; zooms 57-73 vs 241-292; worst 158 vs 17 ms; GPU draw alone 3.7 ms > a whole HTML frame (3.2 ms); script ~8.6 ms/frame; GPU memory 3.8 vs 2.2 GB. Portable OBS: HTML 1 late at 60 / 0 at 30; WebGL 963 late at 60 (2-25 fps, worst 1,050 ms) and 234 at 30 — [roxy3d/PROGRESS.md:4377-4400](../../PROGRESS.md); [roxy3d/WEBGL-ROOMS-PLAN.md:72-77](../../WEBGL-ROOMS-PLAN.md)
- A13 profile: CPU actor composition 3.84 ms, room layer cards 2.58, draw-list 2.39; GPU auxiliary surface draws 2.84-4.23 ms; projected coverage 18.1-35.0 MP auxiliary per frame; `getAnimations` 0.95 ms — `git show experimental/webgl-lobby:roxy3d/NOTES-A13-lobby-speed.md`
- Why it lost: "copied the DOM's paint order into GL. It drew every piece every frame, kept several render-to-texture surfaces (18-35 megapixels a frame), uploaded both videos each frame, reran the weather passes, and rebuilt its list from the DOM each frame" — [roxy3d/LOBBY-REWRITE-PLAN.md:21-27](../../LOBBY-REWRITE-PLAN.md). Job 33's review adds that attributing all the time to style reads overstates the evidence — [roxy3d/NOTES-33-lobby-rewrite.md:7](../../NOTES-33-lobby-rewrite.md)
- Compositor layers: L7 census "303 layers, 301 drawing, 60 MP. Reasons: Overlap 112, Canvas 75, WillChangeTransform 65…"; churn +267/−265 layers in 10 s; job 22 trace "~300 layers, Overlap the top reason, ~1,500 repeat raster tasks per close-up" — `git show experimental/lobby-layers:roxy3d/NOTES-L7-lobby-layers.md`. Job 32: ~700-818 layers (Christmas room), and the tile pool hits Chromium's 512 MiB limit on every poll zoom-out (3 of 3), which explains the black blocks and fog — [roxy3d/LOBBY-REWRITE-PLAN.md:9-19](../../LOBBY-REWRITE-PLAN.md)
- Painted (non-layered) walkers lost under load (job 23): zoom-out −22.8% median, fly-through 60 → 39.9 fps uncapped — `git show experimental/lobby-layers:roxy3d/NOTES-A23-lobby-walkers.md`
- Return-cut stalls (job 24): median longest gap 309 ms baseline vs 59.8 ms with a keeper at 30 fps under recording; held promotion — `git show experimental/lobby-keep:roxy3d/NOTES-A24-lobby-keeper.md`
- VRAM under the owner's load (job 15): "The two ordinary 30 fps recordings peaked at 5,332 and 5,038 MiB on the 6,144 MiB board… browser helpers 1,723 MiB… VLC 782 MiB. The first uncapped HTML recording reached 5,856 MiB, leaving 288 MiB, and OBS began missing deadlines" — `git show experimental/stream-load:roxy3d/NOTES-A15-real-load.md`. Job 38: board peak 5.51 GB (GL) vs 5.76 GB (HTML) — [roxy3d/PROGRESS.md:5191-5200](../../PROGRESS.md)
- Second design results: job 35 2.72-4.81× uncapped presented frames, 26-39 layers vs ~300-350, ~950 MiB GL textures; job 36 (Christmas) 4.88-6.49×, 22-36 layers vs 740-818, 664-799 MiB less dedicated GPU memory than HTML; job 38 at 30 fps renderer CPU 3.7 vs 13.6 ms/frame, 0 vs 81 missing; job 39 fixed the uncapped wide stalls (bounded frames in flight, grouped scenery textures ~326 → 32 draws, wide 6.5 → 425 presented/s). Still open at promotion: one 350 ms director gap, a flight with 12/12 skips, slower ready time 11.4 vs 7.2 s — [roxy3d/PROGRESS.md:5123-5230](../../PROGRESS.md)
- The WebGL auditorium under real load: 0 late frames vs 8, cut stall 57 vs 437 ms, 60 synced, 168 uncapped — [roxy3d/PROGRESS.md:4413-4418](../../PROGRESS.md)
- GPU memory estimates: lobby named art at 2x 575.55 MiB (marquee 246.57); everything at 2x 1,165 MiB; auditorium plates with mips ~90 MB, depth ~33 MB, door ~22 MB, atlas 16-64 MB — A10 inventory ("GPU memory at 2x"); [roxy3d/WEBGL-ROOMS-PLAN.md:57-58](../../WEBGL-ROOMS-PLAN.md)
- Lobby uncapped headless today: 294-690 fps (GL); auditorium 84-130 before job 41, 282.7 → 372.8 after — [roxy3d/PROGRESS.md:5440-5470](../../PROGRESS.md)

### Inferences
- What won is a design principle, not a library: per frame, draw only what moves; never read the DOM; no full-screen offscreen passes; no per-frame video uploads; few batches; bounded GPU queue. A three.js port must keep all of these. three.js scene-graph traversal, transparent sorting and per-object draws could reintroduce the costs that sank the first attempt.
- A true 3D scene (geometry plus baked lightmaps) at 2x sharpness would add textures on top of the current ~1 GB of GL textures, against only about 300-1,100 MiB of free VRAM under the owner's load. Texture budget and compression (BC7 is available in OBS's WebGL2) are first-order risks.
- A camera moving between rooms means both rooms' assets are resident at once. Today OBS keeps the two sources loaded anyway (both pages), so the total may be comparable, but it has not been measured.

### Gaps
- No NOTES-A22 file was found on any listed branch (L7 cites "Astra job 22, `experimental/obs33`, NOTES-A22"); `experimental/obs33` was not listed.
- No measurement exists of a real-geometry (non-plate) 3D lobby in OBS CEF, three.js or otherwise.
