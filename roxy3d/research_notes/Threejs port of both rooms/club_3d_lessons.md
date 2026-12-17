# The Anything Else? club's port from pre-rendered art to a live three.js scene: lessons for porting the DinkDonk lobby and auditorium

Scope: local sources only, read 16 Dec 2026. All links are relative to this file (they point into `mrmouton/` and `standby/`; `../../../../` = `C:/Users/maxsp/Desktop/Angelthump_H264_4K/`). "PROGRESS:N" = `mrmouton/PROGRESS.md` line N. Nothing outside `mrmouton/` and `standby/` was opened. No web research.

Timeline in one line: owner asked for a "small test" 3D club on 10 Dec 2026 17:20 ([PROGRESS:1560](../../../../mrmouton/PROGRESS.md)); first model 17:45 ([PROGRESS:1569](../../../../mrmouton/PROGRESS.md)); five look passes M38-M42b on 10-11 Dec; feature parity passes M43-M47d declared "FULL PARITY" 11 Dec 11:40 ([PROGRESS:1644](../../../../mrmouton/PROGRESS.md)); owner chose 3D as the way forward 11 Dec 18:55 ([PROGRESS:1665](../../../../mrmouton/PROGRESS.md)); 3D became the default page everywhere 12 Dec 14:20 ([PROGRESS:1793](../../../../mrmouton/PROGRESS.md)); stream ending went live WebGL 13 Dec 00:01 ([PROGRESS:1831](../../../../mrmouton/PROGRESS.md)).

## 1. Export pipeline: how the club's glTF was made from Blender

### Takeaway
Astra exported the existing Cycles scene to one uncompressed binary glTF (37-40 MB, about 2,500 named meshes) plus sidecar JSON files: `camera.json` (an orthographic camera) and `lights.json` (mesh emitters). The real-time lights were a dead end: exported lights and emission came out far too bright and were scaled down by hand, and in the second model they were dropped. The room since then is unlit, "prelit" materials made from baked textures, and the look comes from page shaders. The page merges the ~2,500 pieces per material (3,478 draws down to 48-82).

### Cited Findings
- **Who and brief.** Astra (GPT-6.2 Astra, high) ran M36 from `briefs/ASTRA-M36-club-3d-export.md`. The brief asked for:
  - one binary glTF of `blender/m32/club-m32-wind.blend`, worked on a copy;
  - separate named nodes, not one merged mesh;
  - metallic-roughness materials, with procedural colours baked to textures of 2048 px or less;
  - emissive neon, low roughness on the floor, bar, glass and street;
  - `KHR_lights_punctual`, and a list of the lights glTF can't carry;
  - a `PageCam` node plus `camera.json`, because glTF can't carry lens shift or sensor fit;
  - 40 MB or less (Draco or meshopt allowed);
  - a reprojection check of six floor points or more (under 4 px), and one EEVEE re-import still.

  Sources: [briefs/ASTRA-M36-club-3d-export.md](../../../../mrmouton/briefs/ASTRA-M36-club-3d-export.md), [PROGRESS:1560](../../../../mrmouton/PROGRESS.md).
- **Export settings** (`blender/m36/export.py:138-143`, same in `write_glb.py`):
  - `export_format='GLB'`, `export_yup=True`, `export_apply=True`;
  - animations, morphs and skins off; cameras and lights on;
  - `export_image_format='AUTO'`, `export_keep_originals=True`, `export_shared_accessors=True`;
  - a Draco fallback (level 5, 16-bit quantization) is used only if the file is over 40,000,000 bytes, and the script asserts 40 MB or less.

  Sources: [blender/m36/export.py](../../../../mrmouton/blender/m36/export.py), [blender/m36/write_glb.py](../../../../mrmouton/blender/m36/write_glb.py).
- **M36 output.** The scene file was frozen at frame 1, and the 54 palms are at rest:

  | Item | Value |
  |---|---|
  | Mesh nodes | 2,525 |
  | Triangles | 521,734 |
  | glTF primitives | 3,449 |
  | Materials | 46 |
  | Size | 37,122,664 bytes |
  | Textures | 54 opaque JPEGs, 1024² or 384x192 |
  | Compression | none, no decoder needed |
  | Lights | 49 point + 7 spot |
  | `lights.json` | 1,257 emitting regions over 900 nodes (470 KB) |

  Source: [NOTES-M36.md:139-165](../../../../mrmouton/NOTES-M36.md).
- **What the export left out.** Moving and conditional parts stayed out of the model: the DJ, the bartender, the screen content, the walkers, the weather, the light cues, the conditional limbo and VIP geometry, reflection sleeves, ray-only apertures and projected pinspots. Source: [NOTES-M36.md:157](../../../../mrmouton/NOTES-M36.md).
- **Bake.** A local RTX 3050 OptiX bake sampled 1,815 source materials (dance-tile ramps, brick, grout, gradients) into base-colour and emission sheets. The Cycles-only reflection controls and the pixel-art compositor could not be carried over. Source: [NOTES-M36.md:161-163](../../../../mrmouton/NOTES-M36.md).
- **Lights.** Area lights (none in M32) and mesh emitters went to `lights.json`. Astra warned that using every emitter as a real-time light "would double-count lighting already represented by the punctual lights and emissive materials". Source: [NOTES-M36.md:165](../../../../mrmouton/NOTES-M36.md).
- **Camera registration.** PageCam turned out to be **orthographic** (50.526318 x 28.421053 world units, no shift). `camera.json` holds a Y-up position and an x,y,z,w quaternion. Nine landmarks (doors, dance corners, bar and DJ approach) reprojected within 0.5 px of the pack-m plate at 1920x1080. Sources: [NOTES-M36.md:167-183](../../../../mrmouton/NOTES-M36.md), [PROGRESS:1569](../../../../mrmouton/PROGRESS.md).
- **How the page reads the camera.** `applyCamera` builds an OrthographicCamera from `ortho_width`/`ortho_height`. It also handles Blender lens shift (as `setViewOffset`, perspective only), world background colour, and `view_transform === 'Standard'` (then `NoToneMapping`, "as the source renders"). Source: [club/3d-test.js:103-124](../../../../mrmouton/club/3d-test.js).
- **The brightness problem.** At 1x the room was pure white. The page scales the export's lights by 0.003 and emission by 0.04 (`?light=`, `?glow=`). The code comment says why: "Blender watts as candela, emission x8". Sources: [club/3d-test.js:51-53, 2139-2143](../../../../mrmouton/club/3d-test.js), [PROGRESS:1569](../../../../mrmouton/PROGRESS.md).
- **M38 switched to prelit, unlit materials.** M38 built `club3d-b` (39.0 MB) without a new Cycles render. A Python repacker (`blender/m38/build_model.py`) took the M36 bakes before JPEG compression, combined the channels in linear light, and wrote 27 embedded PNGs over 30 materials marked `KHR_materials_unlit`. It also stamped `asset.extras.clubLighting='M38'`. The page then hides all 56 punctual lights (`useBakedLight`). Every one of the 2,582 nodes and 9,712 geometry accessors is byte-identical to M36, and the camera landmarks still match within 0.5 px. Sources: [NOTES-M38.md:18-32](../../../../mrmouton/NOTES-M38.md), [blender/m38/build_model.py:1-30, 95-107](../../../../mrmouton/blender/m38/build_model.py), [club/3d-test.js:2132-2143](../../../../mrmouton/club/3d-test.js).
- **Why the repacker exists.** Its comment explains it: "M36 stored radiance divided by eight. Most enamel is itself emissive in the source scene. Feeding its base color to 56 lights counts it twice." Source: [blender/m38/build_model.py:22-30](../../../../mrmouton/blender/m38/build_model.py).
- **Later model versions** were all small rebuilds of the same file, each with the old model kept as a `?model=` rollback:
  - `club3d-c` (R1): a clean neon tube and glow on the sign, re-sampled through UVs (curves fitted to the stepped strips), plus 256² dance-floor charts. +0.8%. Sources: [NOTES-R1.md:9-26](../../../../mrmouton/NOTES-R1.md), [PROGRESS:1797](../../../../mrmouton/PROGRESS.md).
  - `club3d-d` (F3): medallion specks -69%, rounded steps, softened sofa seams, graded globes. +1.8%. The current default is 40,007,776 bytes. Sources: [PROGRESS:1813, 1819](../../../../mrmouton/PROGRESS.md), [club/3d-test.js:48](../../../../mrmouton/club/3d-test.js).
- **Merging per material.** The page clones each mesh's geometry with its world matrix and calls `mergeGeometries`, one merged mesh per material. Kept apart from the merge:
  - door leaves, because they swing;
  - wind palms, with their own wind material and frustum culling off;
  - vendor and bouncer figure parts, so they can be hidden together.

  The original pieces stay hidden "for the floor lookups, which are faster on small pieces". Draws went from 3,478 to 48-82. Sources: [club/3d-test.js:2137, 2164-2191](../../../../mrmouton/club/3d-test.js), [PROGRESS:1569](../../../../mrmouton/PROGRESS.md).
- **Node names.** GLTFLoader keeps each glTF node's name in `object.userData.name`, because `object.name` gets sanitized. Materials share texture sheets, so a material must be cloned before one fixture is changed. Source: [NOTES-M36.md:155](../../../../mrmouton/NOTES-M36.md).
- **Folder contents and the three.js copy.** The art folder holds `club.glb`, `camera.json`, `lights.json`, `manifest.json` (SHA-256 of each file) and, since F3, `lounge-flame.png`. three.js is the npm `three` 0.187.0 release (MIT), vendored as only the files the page loads (2.7 MB). Sources: [club/art/club3d-d/](../../../../mrmouton/club/art/club3d-d/), [PROGRESS:1560](../../../../mrmouton/PROGRESS.md).

### Inferences
- **Lobby export.** The lobby's `.blend` (out10t) can probably go through the same route:
  - Export it once to GLB with named nodes, `export_apply`, cameras on, uncompressed if it fits.
  - Bake the colours, then repack as unlit, self-lit materials, rather than trying to match Cycles with three.js lights.

  The club found real-time punctual lights a dead end for a scene whose look is mostly emissive and painted. Expect the same for the neon-heavy moody lobby.
- **Re-baking is avoidable.** Ask the exporter to save the bakes before JPEG compression (M38 depended on that). Later look changes can then be done with a repacker instead of a new bake.
- **Camera check first.** Make the reprojection check against the current plates a hard gate, and do it before anything else. The club's camera turned out orthographic, so stage pixels and the 3D world map 1:1. The lobby's and auditorium's cameras must be checked the same way: ortho or perspective, and lens shift. The page already has a lens-shift path for perspective cameras (`setViewOffset`).

### Gaps
- No note gives texture formats or sizes for `club3d-d` beyond "+1.8%". Whether its textures stayed PNG as in M38 is not stated.
- The download cost for hosted visitors of the 40 MB club model is never measured. Only the ending's 21.7 MB is.

## 2. How the club and beach share one scene, and how the camera moves

### Takeaway
The club and the beach are one tall orthographic picture: a 1920x2688 stage, with the club at stage y 0-1079 and the park and beach at 1080-2687, all in one world at 1/38 m per stage px. The camera never follows a Blender path between them. The 2D page's own scroll camera (centre x/y and zoom in stage px, `Beach.camAt`) drives the orthographic camera's `setViewOffset`. The beach is a light model with the beach pack's Cycles plates projected onto it from the page camera, a hybrid of 3D and pre-rendered art. Only the stream ending (E1) and the Quickdraw move use real 3D camera paths.

### Cited Findings
- **One world.** Both Blender scenes carry the same club camera. The beach scroll camera is "the same orientation 32 m further back on the same line of sight". So "stage pixel (x, y) anywhere on the tall 1920x2688 stage is the club camera's view offset by (x - 960, y - 540) px at 1/38 m per px". `camera.json` records the landing view (centre 960,2232, zoom 1.25) and the monument stop (906,1345). Source: [NOTES-M44.md:30-36](../../../../mrmouton/NOTES-M44.md).
- **The beach model** (`beach3d-a`):
  - 3,984,036 bytes, 1,711 nodes in 10 collections, 88,645 triangles;
  - 118 simple colour and emission materials, no textures, no compression;
  - 45 `Anchor •` empties with max reprojection error 0.01 px;
  - exported from **copies** of two `.blend` files, because a first export from one file had an old park.

  Sources: [NOTES-M44.md:14-45, 59-73](../../../../mrmouton/NOTES-M44.md), [blender/m44/export_beach.py:108-109](../../../../mrmouton/blender/m44/export_beach.py).
- **How the beach is coloured.** `3d-beach.js` composes the 2D page's beach canvas (960x804 at 24 fps: night and sunset plates crossfaded, sway, flame and surf loops, lights, rain). The 3D page projects that canvas onto the merged beach model, in one draw, from the page camera.
  - At the page camera every beach pixel is the pack's pixel. An alpha marker of 0.97 tells the final pass to skip outline, glow, bloom and grade there.
  - Faces the page camera never sees keep the model's flat colours, which only shows in free fly.

  Sources: [NOTES-M44.md:47-57](../../../../mrmouton/NOTES-M44.md), [club/3d-test.js:89-95](../../../../mrmouton/club/3d-test.js).
- **The director camera.** The crowd's `cam` (centre and zoom in stage px) sets `pageCam.setViewOffset(W, H, c.x - 960/z, c.y - 540/z, W/z, H/z)`, "so the picture is the page's own framing". Sources: [club/3d-test.js:1980-1991](../../../../mrmouton/club/3d-test.js), [NOTES-M43.md](../../../../mrmouton/NOTES-M43.md) ("The director's shot").
- **The trip camera.** `3d-crowd.js` reads `window.Beach?.camAt?.(now)`: the 2D beach.js function, ported unchanged. The 3D camera's x, y and zoom matched the page's at 65, 69 and 110 s (for example 906,1345,1.719 on both). Sources: [club/3d-crowd.js:1059](../../../../mrmouton/club/3d-crowd.js), [NOTES-M44.md:114](../../../../mrmouton/NOTES-M44.md).
- **Port, don't invent.** `club/3d-beach.js` is `club/beach.js` copied (2,068 lines), with only its drawing replaced and marked "3D:". Source: [NOTES-M44.md:82-89](../../../../mrmouton/NOTES-M44.md).
- **Near plane.** PageCam stands only ~30 m back, so the near edge of the sea is behind it. While the view's bottom edge is below stage y ~1040, the near plane moves to -90; with an orthographic camera the picture is the same. The club's mirrors still capture with the original near plane. Sources: [club/3d-test.js:2053-2063, 2075-2077](../../../../mrmouton/club/3d-test.js), [NOTES-M44.md:75-78](../../../../mrmouton/NOTES-M44.md).
- **The seam at stage y 1080.** It showed as a navy band, then a brightness step. The M45 fix:
  - the near plane moves from the seam down;
  - at the page camera the club model is clipped at stage y 1080 with a world clipping plane, and the beach model above it (`?seam=0` turns this off);
  - a flat road under the plate's first rows;
  - the club's last 48 rows ease into pack-m's own `lit.png` during trips.

  Sources: [NOTES-M45.md:40](../../../../mrmouton/NOTES-M45.md), [club/3d-test.js:96-99, 2223-2231](../../../../mrmouton/club/3d-test.js).
- **What runs when the club is off screen.** While `Beach.clubHidden` is set and the camera is the page camera:
  - the club's room life, tile boost, doors and wind step only every 0.5 s (`WARM_MS`);
  - its mirrors and fixture field pause, and its meshes are frustum-culled;
  - its crowd logic keeps stepping every 0.5 s ("Partial" in M44, fixed in M45).

  Sources: [club/3d-test.js:2036-2047, 2070-2078](../../../../mrmouton/club/3d-test.js), [NOTES-M44.md:119](../../../../mrmouton/NOTES-M44.md), [PROGRESS:1634](../../../../mrmouton/PROGRESS.md).
- **Layers.** People and the screen quad sit on layer 2. Page and fly cameras enable layer 2. The baked room mirror camera leaves layer 2 out, so chatters don't appear in the static mirrors. Sources: [club/3d-test.js:1603, 2195-2196, 2243](../../../../mrmouton/club/3d-test.js), [NOTES-Q5C.md](../../../../mrmouton/NOTES-Q5C.md) ("excluded layer 2").
- **Free fly** (Tab, WASD, Q/E, Shift) and orbit (O) use a separate PerspectiveCamera. At first, 3D-only keys could move the director's shot. M45 limited them to free fly, director off, or `?fly=1`. Sources: [club/3d-test.js:2003-2017](../../../../mrmouton/club/3d-test.js), [PROGRESS:1631, 1634](../../../../mrmouton/PROGRESS.md).
- **The live ending (E1)** uses a real Blender camera:
  - "the approved camera move sampled from the two Blender masters (1,290 frames + loop wrap, landmark error max 0.008 px, no speed or turn-rate jumps)";
  - stored as `camera.bin`, 8 floats a frame: position, quaternion, and a mix value for Blender's mixed ortho/perspective (OSL) camera;
  - rebuilt in `makeCamera` with a custom projection matrix;
  - played forward or in reverse (`ending.play(-1)`), with the ocean, sky, coves and surf as `coast.bin`, `panorama.bin` and `surf.bin`.

  Sources: [PROGRESS:1825, 1828](../../../../mrmouton/PROGRESS.md), [club/3d-ending.js:1-40](../../../../mrmouton/club/3d-ending.js), [NOTES-E1.md:24](../../../../mrmouton/NOTES-E1.md).
- **Owner rule, 11 Dec 2026.** "Camera moves and lights are designed in Blender and exported with the model". The Quickdraw winner's move was built live in three.js, and every frame was checked for speed and turn-rate spikes (`drafts/q1/camcheck.mjs`). Sources: [PROGRESS:1665, 1677](../../../../mrmouton/PROGRESS.md), [mrmouton/AGENTS.md](../../../../mrmouton/AGENTS.md) ("Camera moves are rebuilt, not patched").

### Inferences
- **One stage for lobby and auditorium.** The cinema can probably copy the "one tall stage" trick if both rooms are exported with one camera orientation. Then the lobby-to-auditorium move is just a view offset, and the existing 2D code (director, walk areas, spots) keeps working in stage pixels.
  - If the auditorium's camera has a different orientation or projection, as is likely, the club's method doesn't carry over.
  - In that case a sampled Blender camera path like E1's (`camera.bin`, with an ortho/persp mix value) is the proven way to bridge two framings.
- **Plan the hand-over from the start.** Budget for a seam (clipping plane plus a blend band), a near-plane move, and "the off-screen room steps slowly" logic. All three were found late in the club, in M44-M45.
- **Projected plates are a cheap option.** Projecting the current Cycles plates onto a simple model gives exact parity at the page camera at very low cost. It is a good first step for the auditorium (qa11 plates) or for the lobby's exterior. In free fly, though, swaying or animated parts are only painted on.

### Gaps
- No note says whether one orientation was required or merely convenient. It was convenient because the beach scroll camera already shared the club's line of sight. How the club would have joined a room with a different camera orientation was never tested.

## 3. Chatters: emote walkers, occlusion, walk areas, names and bubbles

### Takeaway
Chatters keep living in 2D stage pixels with the 2D page's code: routes, seats, shows and director, ported "as is" into `3d-crowd.js`. Only the drawing is 3D:
- camera-facing emote cutouts stand on a height map rendered from the page camera;
- names and bubbles are HTML over the canvas;
- animated emotes are decoded into textures.

Occlusion took four rounds (M46-M47d). The final answer at the page camera is **not** 3D depth. It is the 2D page's own walk-behind pieces, as a GPU cover map. Real depth is used only in free fly.

### Cited Findings
- **First version** (10 Dec 2026): emote cutouts as camera-facing sprites, with name boxes and bubbles as HTML over the picture. The walk, avoid and spot data of `pack-m/scene.json` were mapped onto the 3D floor through the page camera's ray. Animated emotes showed their first frame only. Source: [PROGRESS:1560](../../../../mrmouton/PROGRESS.md).
- **M43 port.** The club page's crowd code (floor, routes/A*, seats, talk groups, ranks, dancers, director, 7 shows, combos, supporters, VIPs, panel) was copied into `club/3d-crowd.js` "with its rules, timings and panel switches unchanged. Everyone lives in stage pixels (`w.x`, `w.y`) exactly as on the page; only the drawing is 3D". Source: [NOTES-M43.md](../../../../mrmouton/NOTES-M43.md) ("How it is built").
- **Where feet go.** The room is rendered once from the page camera into a 960x540 float target holding the world height of up-facing faces only, walls and risers discarded. A chatter's feet are the page camera's ray at that height, eased at 3 m/s, so there is no ray cast per step. The beach added a tall 960x1344 height map (4.9 MB). Sources: [NOTES-M43.md](../../../../mrmouton/NOTES-M43.md) ("Where a chatter stands"), [NOTES-M44.md:97-98](../../../../mrmouton/NOTES-M44.md).
- **Size.** The cutout uses the page's `place()` size rule (`personH * k * size * growth / 60`, a 60x88 box) and the page's poses: bob, dance moves at 118 BPM, show poses, and facing from `emote-facing.json`. M39 capped the size at the person height (54-70 px). Sources: [NOTES-M43.md](../../../../mrmouton/NOTES-M43.md), [NOTES-M39.md:55-58](../../../../mrmouton/NOTES-M39.md).
- **Animated emotes** (`club/3d-emotes.js`, M41):
  - each DGG emote gets a hidden copy of the page's own element, so the browser runs DGG's CSS sprite animation;
  - each frame (30/s at most), its computed `background-position` picks the sheet's part to draw;
  - Kick and 7TV WebP/GIF go through `ImageDecoder`;
  - one texture is shared by all wearers of an emote.

  Source: [NOTES-M41.md:61](../../../../mrmouton/NOTES-M41.md).
- **Emote bugs found later:**
  - **calc() positions.** 25 of 75 animated DGG emotes have a computed position like `calc(0% - 384px)`, which read as NaN, so the chatter showed a name but no picture. Fixed with a full `bgPosition` parser (M47b). Source: [NOTES-M47.md:180-188, 204](../../../../mrmouton/NOTES-M47.md).
  - **APNG and AVIF.** 27 DGG emotes are APNG or AVIF and showed as stills. Every DGG sheet now goes through `ImageDecoder`, with the type sniffed from the bytes. Source: [PROGRESS:1796](../../../../mrmouton/PROGRESS.md).
  - **PARDNER.** Its chained animations were folded into one keyframe run, `sb-chain`. Source: [PROGRESS:1744-1752](../../../../mrmouton/PROGRESS.md).
- **People drawn at room resolution looked washed out and dithered.** Sprites were rasterized at the 960x540 room size, and blending lost the marker that keeps them out of the room's grade. A red pixel 254,13,17 became 255,60,67. Mean RGB error against the 2D club was about 20.
- **Q5C "HD people"** fixed it. People are drawn after the room's effects at full output resolution, with depth from the room's final pass. Error fell 65-72% at every resolution, and all 40 of 40 pairs improved. Sources: [PROGRESS:1767-1776, 1783-1792](../../../../mrmouton/PROGRESS.md), [NOTES-Q5C.md](../../../../mrmouton/NOTES-Q5C.md) (table "Matched captures").
- **The occlusion story:**
  1. **M46.** Names hidden by room depth through clip-paths. This cost 10-20% with names always on and 100+ chatters. Source: [PROGRESS:1636](../../../../mrmouton/PROGRESS.md).
  2. **M47.** Names hidden by the page's own 271 walk-behind pieces and rules (`3d-pieces.js`), checked inside the normal page: 271/271 pieces and 276,531 piece pixels identical. Source: [PROGRESS:1640](../../../../mrmouton/PROGRESS.md).
  3. **M47b.** The west wall and vendor cart in 3D stood in front of sidewalk chatters that the page never covers (owner rules from 8 and 10 Dec). Fixed first with a "pull forward" depth map. Source: [NOTES-M47.md:189-207](../../../../mrmouton/NOTES-M47.md).
  4. **M47c, the final method** (`club/3d-occl.js`). At the page camera, everything in the people layer (cutouts, glow, rings, shadows, floor copies, vehicles, critters, beach page sprites) is squeezed into the nearest 1/128 of the depth range, so it all stands in front of the room. Each fragment is then dropped only where the page's own walk-behind piece covers it.
     - The cover map is one float per 2x2 cell over 960x1344, drawn on the GPU from two R8 atlases (club 4096x1612, beach 4096x3072).
     - Each value is the highest piece z-line drawn there.
     - Free fly keeps real depth.
     - Checked: 0 differing cells per chatter at 11 probes, and the 3D cutouts within 0-0.5% of the rule over 173 chatter-probes. Room depth had been off by up to 51 percentage points.

     Sources: [NOTES-M47.md:267-345](../../../../mrmouton/NOTES-M47.md), [PROGRESS:1642](../../../../mrmouton/PROGRESS.md).
  5. **M47d.** Rings and the supporter's glow follow the same cover map. Source: [PROGRESS:1644](../../../../mrmouton/PROGRESS.md).
- **Why room depth was rejected.** Per-chatter coverage examples: on the sidewalk the page shows 0% covered where 3D depth showed 36-51%; at the truss, page 22.3% against depth 2.7%. Source: [NOTES-M47.md:347-358](../../../../mrmouton/NOTES-M47.md).
- **Side effect.** "Light beams no longer add over a chatter in front of them", which matches the page but is a visible change. Source: [NOTES-M47.md:413-415](../../../../mrmouton/NOTES-M47.md).
- **Labels, bubbles, events and confetti** are DOM layers over the WebGL canvas (`#labels`, `#bubbles`, `#ev`). Their order had to be fixed to match the page: event art and confetti above the names. A comment edit then hid the confetti's `getContext` call, so confetti stopped drawing. Bubbles are kept 6 px inside the frame. Names zoom with the room. Sources: [PROGRESS:1637-1639](../../../../mrmouton/PROGRESS.md), [NOTES-M41.md:63](../../../../mrmouton/NOTES-M41.md), [club/3d-test.js:60](../../../../mrmouton/club/3d-test.js).
- **Pieces of the 2D art pack reused in 3D:**
  - mascots, traffic, critters and the boombox are the club's own rendered sprites on sprites anchored in the room, sized "so the page camera sees exactly the stage rectangle the club page draws" (`3d-life.js`);
  - the lifeguard, ball and frisbee were page pieces over the 3D picture, which later needed `3d-mirror.js` to put them in depth;
  - "sidewalk ghosts" were the pack sprites' own baked reflections, which were cut.

  Sources: [NOTES-M41.md:66-88](../../../../mrmouton/NOTES-M41.md), [PROGRESS:1601, 1634](../../../../mrmouton/PROGRESS.md).
- **Walker reflections.** The baked room mirrors leave people out. The chatters' floor reflections are separate copies, mirrored through the shader since M45. Cost: about 2.7 ms at 130 chatters (M43). Sources: [PROGRESS:1630, 1634](../../../../mrmouton/PROGRESS.md), [NOTES-M38.md:11](../../../../mrmouton/NOTES-M38.md).
- **Spacing.** 3D emotes are wider (60-75 px) than the art's queue marks (33 px apart), so the door queue piled up over the bouncer. The 3D page re-spaces the queue 60 px apart (`spaceQueue`). Source: [PROGRESS:1617](../../../../mrmouton/PROGRESS.md).

### Inferences
- **Keep walkers in stage pixels.** For the cinema, porting `shared/cinema.js` and the lobby's walk data unchanged, as stage-pixel logic, and drawing only in 3D saved the club days. Rewriting the crowd for 3D space would throw away tuned behaviour.
- **Occlusion.** The DinkDonk lobby already has walk-behind and depth pieces. Port the club's M47c cover map early, instead of going through room depth, clip-path names and pull-forward hacks, which took four rounds.
- **Draw people at output resolution from day one** (Q5C), even if the room renders at 960x540.

### Gaps
- No note records which three.js object type the cutouts use after Q5C (Sprite or custom quad). The code mentions `SpriteMaterial` patches (F1) and per-quad attributes (M47c), so both may be in use.

## 4. Parity with the old pre-rendered page: method and the hardest gaps

### Takeaway
Parity was judged with same-camera headless captures of both pages, region mean-RGB readings against the target plate, and an independent read-only Opus review after every pass. Lighting and colour (emission scale, violet fill, water, dance floor, darks), reflections (streaks, banding), and pixel-art outlines and posterize took five passes. Behaviour parity took a crowd port plus four occlusion rounds.

### Cited Findings
- **Method.** Both pages were captured headless at 1920x1080 from the same camera with no chatters (`tools/club-shot.mjs`). Git Bash needs `MSYS_NO_PATHCONV=1`, or `PAGE=/...` becomes a Windows path. Then an independent Opus review. Source: [PROGRESS:1579](../../../../mrmouton/PROGRESS.md).
- **Numeric comparison.** Mean absolute sRGB error on blurred, native-size images by region. M36 to M38: whole scene 44.6 to 19.2, sign 50.6 to 16.2, water 59.5 to 22.0. Point readings were also tracked pass by pass (floor (1000,600): target 79,45,143; pass 1 50,35,103; pass 2 75,40,140). Sources: [NOTES-M38.md:58-71](../../../../mrmouton/NOTES-M38.md), [NOTES-M39.md:80-94](../../../../mrmouton/NOTES-M39.md).
- **Passes and the gaps the reviews named:**

  | Pass | Fixed | Reviewer's next gaps or regressions |
  |---|---|---|
  | M38 (pass 1) | Neon/lamps unlit, no violet fill, point-light blobs, sidewalk hotspots, beige base, dark water | Dance floor overexposed, green cast, wavy banding, pink flood. Sources: [PROGRESS:1579, 1582](../../../../mrmouton/PROGRESS.md) |
  | M39 (pass 2) | Bright-pass-only streaks, world-anchored 2 px columns replacing sine banding, bloom, per-tile dance brightness, colour grade without green, per-part grades | Water washed lilac. Sources: [NOTES-M39.md:13-61](../../../../mrmouton/NOTES-M39.md), [PROGRESS:1587](../../../../mrmouton/PROGRESS.md) |
  | M40 (pass 3) | Navy water, source-hue streaks, hot magenta dance floor | Biggest gap: outlines + posterize, shadows 15-25 levels too light. Source: [PROGRESS:1590](../../../../mrmouton/PROGRESS.md) |
  | M41 (pass 4) | Depth outlines one native px wide (`outline=0`), 15-step posterize (`poster=0`), darker darks, water dashes, crisp floor reflections | Overshot darkness, posterize banding on smooth floor. Sources: [NOTES-M41.md:16-31](../../../../mrmouton/NOTES-M41.md), [PROGRESS:1592](../../../../mrmouton/PROGRESS.md) |
  | M42 (pass 5) | Pass 4's darkness undone, no posterize on floor/medallion, screen at full 1080p with the 3 px LED pitch | "Reads as the same club" and ready for testers; three small glitches. Sources: [PROGRESS:1601, 1603](../../../../mrmouton/PROGRESS.md) |

  The owner rated pass 3: "kind of getting there ... I'm actually quite impressed" ([PROGRESS:1591](../../../../mrmouton/PROGRESS.md)).
- **Tone mapping.** The page began with ACES. Because the source renders with the Standard view transform, it switches to `NoToneMapping`. Q5C had a tone-mapping nit fixed in dc2f956. Sources: [club/3d-test.js:70, 124](../../../../mrmouton/club/3d-test.js), [PROGRESS:1569, 1788](../../../../mrmouton/PROGRESS.md).
- **Reflections and mirrors.** M38 has three mirror cameras (floor, road, bay; 768x432 half-float, 7.59 MiB) that render once at a parked camera and one every 55 ms or less while moving. They exclude walkers. A top-down "fixture field" texture (1024x1280) holds the long streaks. Source: [NOTES-M38.md:11, 34-38](../../../../mrmouton/NOTES-M38.md).
- **Street reflections took another round (U3).** The asphalt's reflection shader was smoothed across pixel rows to remove column seams. A merge conflict with U1 in the same vertex shader caused a shader error on the first test load. Source: [PROGRESS:1835](../../../../mrmouton/PROGRESS.md).
- **Alpha markers.** The final pass treats pixels differently by an alpha "marker":
  - 0.99: chatters and sprites, not outlined or graded;
  - 0.97: beach plate pixels, passed through untouched;
  - 0.96: lit floor and pools.

  This was fragile. Additive sprites that wrote alpha wiped the floor's marker and made a hard seam at x 1185 (M42b). The ending fade wrote fade opacity into the alpha that marks the beach (QA4 #1). Sources: [NOTES-M41.md:20-22](../../../../mrmouton/NOTES-M41.md), [NOTES-M44.md:53-54](../../../../mrmouton/NOTES-M44.md), [PROGRESS:1601, 1616](../../../../mrmouton/PROGRESS.md), [qa/astra-4/REPORT.md:66-67](../../../../mrmouton/qa/astra-4/REPORT.md).
- **Screen.** `3d-screen.js` ports the page's `drawScreenText`, polls and LED renderer onto a quad laid over the `Screen •` node, with its corners from `scene.json` through the page camera's rays. At 960x540 the 3 px LED pitch can't be drawn, so it uses 4/2. Since M42 it is drawn at full 1080p. Sources: [NOTES-M41.md:60](../../../../mrmouton/NOTES-M41.md), [PROGRESS:1601](../../../../mrmouton/PROGRESS.md).
- **Mirror ball, flames, video:**
  - mirror-ball sparkles were page sprites on the music clock (M41);
  - the U1 party lights added a glowing mirror ball with moving glints (`3d-party.js`);
  - the lounge candle flame became an art file in `club3d-d` (`lounge-flame.png`);
  - the old ending movie was first drawn as a VideoTexture, which failed on first use (see section 6), and was later replaced by live WebGL.

  Sources: [NOTES-M41.md:74](../../../../mrmouton/NOTES-M41.md), [PROGRESS:1834](../../../../mrmouton/PROGRESS.md), [club/art/club3d-d/](../../../../mrmouton/club/art/club3d-d/).
- **Behaviour parity.** "Full parity" needed: crowd port (M43), beach port (M44), a fix pass plus a full audit table of every page feature (M45), and M46, M47, M47b, M47c and M47d. Each was followed by an independent review that usually found 3-14 items. Sources: [PROGRESS:1630-1644](../../../../mrmouton/PROGRESS.md), [NOTES-M45.md:91-118](../../../../mrmouton/NOTES-M45.md).
- **Items declared not possible or not applicable:**
  - old ending packs without a ground grid (the page clones its own DOM elements);
  - the DOM performance switches (`?still`, `?quiet`, `?bob`, ...).

  Source: [NOTES-M45.md:105, 118](../../../../mrmouton/NOTES-M45.md).
- **Later owner-requested look work after parity:**
  - QA5 found the road seam alpha (`1-s+s²`, 0.75 at mid-fade);
  - a Quickdraw cutout fringe;
  - Limbo's baked reflection on sand;
  - the R1 list of soft surfaces (medallion, steps, deck rim, floor streaks).

  Sources: [PROGRESS:1800-1801](../../../../mrmouton/PROGRESS.md).

### Inferences
- **Light-only and painted looks.** Expect the moody lobby's look (magenta/cyan neon, mist, rain on glass) to need the same pass structure: emission scale, fill, bloom/halo, outline and posterize for the pixel-art read, reflection streaks.
  - Budget about five look passes plus a numeric target table per region from the first pass.
  - Painted mist and haze effects were the hardest to port in the club: steam showed as speckle, haze cut the booth. Read [NOTES-M45.md:44](../../../../mrmouton/NOTES-M45.md) before porting the lobby's mist maps.
- **Alpha markers.** Avoid the alpha-marker system, or document it up front. Several regressions came from effects writing alpha.

### Gaps
- No overall "hours per pass" figure exists. The PROGRESS times show passes of about 45-90 minutes each on 10-11 Dec.

## 5. Performance: resolution, frame cap, draw calls, fps, memory, OBS

### Takeaway
Every 3D timing in the club notes is headless Edge (ANGLE D3D11, RTX 3050 Laptop 6 GB), uncapped or at the 30 cap. The 3D club runs hundreds of fps uncapped with 130 chatters (148-415 fps, 154-511 draws), far above the 2D club's measured ceiling under stream load. **No OBS or stream-load measurement of the 3D club was ever made**: every ship entry lists "Not checked: OBS".

### Cited Findings
- **Resolution.**
  - First: 960x540 (`px=2`) scaled up with hard pixels; `?px=1` full resolution.
  - Shift+P (M48a) switches live with no reload: it rebuilds the room render target (4x MSAA at px=1) and disposes the old one. The renderer's `antialias` is fixed at creation.
  - M48c added 1440p (px 0.75) and 4K (px 0.5).
  - Owner, 12 Dec 2026: 1080p is the default; choices are 1080p, 1440p, 4K and 960x540, saved per browser (`club3d.res`) and shown in the panel's Now line.

  Sources: [club/3d-test.js:32-46, 66-68](../../../../mrmouton/club/3d-test.js), [NOTES-M48.md:88-150](../../../../mrmouton/NOTES-M48.md), [PROGRESS:1666, 1777-1782, 1844](../../../../mrmouton/PROGRESS.md), [mrmouton/AGENTS.md](../../../../mrmouton/AGENTS.md).
- **Frame cap.** It is in the page loop: panel `fps` (30 default, 60, 0 = uncapped; `?fps=` wins) skips rAF callbacks until due. Source: [club/3d-test.js:1994-2000](../../../../mrmouton/club/3d-test.js).
- **Draw calls and fps** (headless, uncapped):

  | Stage | Scene | Draws | fps | Source |
  |---|---|---:|---:|---|
  | Before merge | — | 3,478 | — | [PROGRESS:1569](../../../../mrmouton/PROGRESS.md) |
  | M38 | empty, 960x540 | 40 | 747 (p95 2.3 ms) | [NOTES-M38.md:46-52](../../../../mrmouton/NOTES-M38.md) |
  | M39 | empty | 51 | 1,144 | [NOTES-M39.md:105-115](../../../../mrmouton/NOTES-M39.md) |
  | M41 | real chat | 106 | 587 | [NOTES-M41.md:111-116](../../../../mrmouton/NOTES-M41.md) |
  | M42 | 41 chatters | — | 274 | [PROGRESS:1601](../../../../mrmouton/PROGRESS.md) |
  | M43 | 50 chatters | — | 285 | [PROGRESS:1630](../../../../mrmouton/PROGRESS.md) |
  | M43 | 125 chatters | 511 | 148 | [PROGRESS:1630](../../../../mrmouton/PROGRESS.md) |
  | M44 | beach, 128 chatters | 154 | 258 | [NOTES-M44.md:164-170](../../../../mrmouton/NOTES-M44.md) |
  | M45 | club, 130 chatters | 415 | 174 (p95 7.4 ms; 1,184,848 triangles) | [NOTES-M45.md:143-155](../../../../mrmouton/NOTES-M45.md) |

  Floor reflections of chatters cost about 2.7 ms at 130 (M43).
- **Costs of single features:**
  - M47c occlusion: ~0.2 ms a frame (4-5% of the uncapped rate) ([NOTES-M47.md:380-393](../../../../mrmouton/NOTES-M47.md));
  - Q5C HD people: no mean change at 1080p, uncapped p95 +1.3 ms ([NOTES-Q5C.md](../../../../mrmouton/NOTES-Q5C.md), "Frame time");
  - outline + posterize: about 0.05 ms ([NOTES-M41.md:118-121](../../../../mrmouton/NOTES-M41.md)).
- **First-use hitches** were the main frame-time problem:
  - R4's beach detail atlas: first frames 97-99 ms (one 276 ms). Fixed by warming at load into a private render target; then 25-39 ms. Source: [PROGRESS:1821, 1824](../../../../mrmouton/PROGRESS.md).
  - Quickdraw: a 250-270 ms frame from the first paint of "wins!" text and the restyle of ~90 name boxes. Fixed by making texts at warm-up and dimming names by layer opacity. Source: [PROGRESS:1693-1700](../../../../mrmouton/PROGRESS.md).
  - `warm()` compiles programs with the move camera ahead of time. Source: [NOTES-Q1.md:28, 240-244](../../../../mrmouton/NOTES-Q1.md).
- **Live ending (E1):**
  - the 30 cap held 29.97-30.03 fps at 960x540 through 4K;
  - uncapped 4K has isolated 449-642 ms stalls at 100% GPU, cause not found; Astra recommends the 30 cap;
  - the 60 cap gave a median of 9.7 ms and a max of 29.5 ms in Claude's merged check;
  - extra GPU of about 29, 41, 53 and 88 MiB at 540p, 1080p, 1440p and 4K;
  - a 21.7 MB download for each hosted visitor.

  Sources: [NOTES-E1.md:35-73](../../../../mrmouton/NOTES-E1.md), [PROGRESS:1831](../../../../mrmouton/PROGRESS.md).
- **Memory:**
  - JS heap about 195-202 MB with 128-130 chatters;
  - the page-camera depth map about 20 MB on the GPU, the club-sunset texture about 8 MB, the height maps 4.9 MB each;
  - occlusion atlases 6.6 + 12.6 MB on the GPU, plus the same in RAM;
  - F2 staff sprite art about 70 MiB decoded plus GPU, because no mipmaps.

  Sources: [NOTES-M44.md:172-175](../../../../mrmouton/NOTES-M44.md), [NOTES-M45.md:157-160](../../../../mrmouton/NOTES-M45.md), [NOTES-M47.md:399-403](../../../../mrmouton/NOTES-M47.md), [PROGRESS:1812, 1816](../../../../mrmouton/PROGRESS.md).
- **Lesson from the 2D club under OBS** (PERF-02, 7 Dec 2026, before the 3D port), for comparison. Under the owner's real OBS recording plus 4K VLC load with 90-130 chatters, the 2D club got 23.1 fps during camera moves at the 30 setting. The bottleneck was OBS's browser GPU process: "~78 raster begin/end pairs per frame", one flush for every changing canvas or DOM layer. Source: [NOTES-PERF-02.md](../../../../mrmouton/NOTES-PERF-02.md) ("Result", "What costs the frames").
- **OBS never checked.** Every 3D ship entry lists it as not checked: "Not checked: OBS, Kick lines", "cost at 4K and in OBS unmeasured", "OBS, hosted or sustained full-crowd test" outside the check. Sources: [PROGRESS:1740, 1762, 1790, 1810](../../../../mrmouton/PROGRESS.md), [NOTES-F3.md:160, 329](../../../../mrmouton/NOTES-F3.md), [NOTES-U1.md:149](../../../../mrmouton/NOTES-U1.md), [NOTES-Q1.md:184, 204](../../../../mrmouton/NOTES-Q1.md).
- **Timing is noisy.** Measurements were declared invalid when another session's OBS or GPU work ran (M40). Single runs were "within browser scheduling noise" (M38, M39). Sources: [PROGRESS:1590](../../../../mrmouton/PROGRESS.md), [NOTES-M38.md:52](../../../../mrmouton/NOTES-M38.md), [NOTES-M39.md:101-103](../../../../mrmouton/NOTES-M39.md).

### Inferences
- **Fewer GPU flushes.** One WebGL canvas plus a few DOM overlay layers removes most of the per-layer raster flushes that limited the 2D club in OBS. That is the likely cause of the large headroom, but it was never confirmed in OBS.
- **The cinema port must close the club's biggest open item.** Per standby AGENTS.md ("Test like the stream"), run the owner's OBS recording, VLC 4K, uncapped and 30/60 legs, plus zoom in and out and the auditorium's light fades.
- **DOM overlays still cost raster flushes.** The names, bubbles and events stayed DOM in the club. Check their cost under OBS with a full crowd.
- **Warm every shader and texture at load.** Each first-use hitch found was a compile or upload on first use.

### Gaps
- No OBS, VLC or stream-load timing of the 3D club exists, and no GPU time per frame under OBS. No hosted-visitor load time is measured for the ~40 MB club and 4 MB beach models.

## 6. Bugs and dead ends found by reviews, and process lessons

### Takeaway
Most defects were found by independent read-only Opus reviews after each pass, and by Astra QA4 and QA5 report-only passes. Each finding was checked against the code before fixing. Notable traps:
- three.js r187 specifics: VideoTexture upload timing, SpriteMaterial's missing premultiply hook, re-uploading a texture at a new size;
- alpha-marker collisions;
- untracked art that worktrees and fresh checkouts didn't have;
- deploying other sessions' uncommitted work;
- sandboxed Astra unable to commit.

### Cited Findings
- **QA4** (Astra, 11 Dec 2026, 8 findings) and how they were fixed:
  1. **The first ending washed out, then lost the whole background.** three.js `VideoTexture` waits for `requestVideoFrameCallback`, so a paused, decoded frame had no texture yet. The fade also wrote opacity into the beach marker alpha.
  2. **Shows missing in 3D.** Conga, spill, yacht and cart had been built only in 2D after the port (`3d-crowd.js:1824` "unknown show"), and named talks, janny calls and the crowd ball had no 3D hook.
  3. **Wheel zoom** stacked on the view offset.
  4. **Restart** reset only the crowd camera.

  Q5A and Q5B fixed all of them in parallel worktrees; the merge had no conflicts. The re-review found a new FIX: camera keys ended the spill, yacht and cart. Sources: [qa/astra-4/REPORT.md:48-108](../../../../mrmouton/qa/astra-4/REPORT.md), [PROGRESS:1706, 1721-1740](../../../../mrmouton/PROGRESS.md).
- **F1 premultiply bug.** F1's change replaced `premultiplied_alpha_fragment` in sprites, but three r187 SpriteMaterial's fragment shader has no such chunk (`three.module.js:577`). The replace silently matched nothing: Dear Leader's gold tint was lost and soft edges drew too bright. Fixed with an end-of-shader hook. Source: [PROGRESS:1806, 1809](../../../../mrmouton/PROGRESS.md).
- **Texture resize bug.** three r187 re-uploads into the first size's storage when an image changes size, which gave `GL_INVALID_VALUE glTexSubImage2D` on the lifeguard's binoculars. Fix: a new texture when the size changes. Source: [NOTES-M48.md](../../../../mrmouton/NOTES-M48.md) (M48a, `club/3d-mirror.js`).
- **Leaks.** Live resolution switching was checked for GL object leaks by wrapping create/delete: renderbuffers and framebuffers stayed constant over 40+ switches. Source: [NOTES-M48.md](../../../../mrmouton/NOTES-M48.md) ("How it was checked").
- **Review catches:**
  - truss beam sprites pulled toward the camera washed out the frog, and additive sprites wrote alpha (M42b) ([PROGRESS:1616](../../../../mrmouton/PROGRESS.md));
  - a confetti `getContext` call hidden inside a comment by Claude's own edit ([PROGRESS:1639](../../../../mrmouton/PROGRESS.md));
  - a U1/U3 shader merge conflict that broke a shader on the first load ([PROGRESS:1835](../../../../mrmouton/PROGRESS.md));
  - an F3 roof piece drawn after the buzzing neon light, so the trim stopped flickering ([PROGRESS:1814](../../../../mrmouton/PROGRESS.md)).
- **Dead ends and reversals:**
  - real-time punctual lights at 0.003x, then dropped for prelit unlit materials (section 1);
  - room-depth occlusion, then the 2D page's pieces (M47c);
  - people at room resolution, then HD people (Q5C);
  - "HD people prototype was not chosen" at first, then built the same day ([PROGRESS:1782-1784](../../../../mrmouton/PROGRESS.md));
  - posterize on the floor, removed in M42;
  - pass 4 darkness overshoot, undone in pass 5;
  - the pre-rendered ending movie (re-render needed for a wedge defect), replaced with live WebGL (owner: "No more movie, please", [PROGRESS:1815, 1827](../../../../mrmouton/PROGRESS.md)).
- **Process lessons:**
  - **Untracked models.** The 3D models (`club3d-a/-b`, `beach3d-a`) were kept local and untracked at first, so "a fresh checkout can't build test3dclub without them". Worktrees for Astra jobs needed copies. They were committed on 12 Dec when 3D became the default. Sources: [PROGRESS:1618, 1718, 1793](../../../../mrmouton/PROGRESS.md).
  - **Astra couldn't commit.** The sandbox refused its git commits (`index.lock` in the main `.git`), so Claude committed Astra's work. Sources: [PROGRESS:1736](../../../../mrmouton/PROGRESS.md), [NOTES-E1.md:79](../../../../mrmouton/NOTES-E1.md).
  - **Other sessions' work swept in.** A commit picked up another session's uncommitted work (supporters/VIP). Rule since: deploy only from a clean worktree of a commit, because `deploy.sh` builds from the working copy. The 3D test's uncommitted server MIME lines were kept out of club deploys. Sources: [PROGRESS:1550, 1575](../../../../mrmouton/PROGRESS.md).
  - **Deploys while the stream was live** (main club, 7 Dec and 13 Dec). Sources: [PROGRESS:1222, 1842](../../../../mrmouton/PROGRESS.md).
  - **Job naming and logs.** Two jobs got the same number (M36 boombox and M36 3D export in one notes file). A relaunch reused another job's log name and truncated it. Sources: [PROGRESS:1539, 1569](../../../../mrmouton/PROGRESS.md).
  - **Missed job ends.** Astra relaunches without an `exit` line left usage watchers blind for ~40 minutes. The owner then required `tools/astra-job.sh`, which returns at job end or at 90% usage. Sources: [PROGRESS:1797](../../../../mrmouton/PROGRESS.md), [mrmouton/AGENTS.md](../../../../mrmouton/AGENTS.md).
  - **Job model.** `codex exec resume` takes the model from config.toml unless `-m` is given. M38 was launched on the wrong model, from a stale AGENTS.md read at session start. Sources: [PROGRESS:1575, 1580](../../../../mrmouton/PROGRESS.md).
  - **Who did what.** Opus 5.5 subagents did all passes M39-M48 and L3-L5, because Codex was at 90% weekly usage. Astra did the export (M36), pass 1 (M38) and, after the reset, Q5A/B/C, R1-R3, F1-F3, L1-L2, E1 and U1-U6. Sources: [PROGRESS:1583, 1710](../../../../mrmouton/PROGRESS.md).
  - **One job at a time.** The owner asked for only one Astra job at a time, because parallel jobs fought over the one GPU and the ports. Source: [PROGRESS:1804](../../../../mrmouton/PROGRESS.md).
  - **Squash-merge large art.** E1's unused 16.8 MB draft binaries never entered the public history because the branch was squash-merged. Source: [PROGRESS:1829, 1831](../../../../mrmouton/PROGRESS.md).
  - **Shows built after the port.** Shows built in the old 2D page after the 3D port started (conga, spill, yacht, cart, 11 Dec) had to be ported again (Q5A). Source: [PROGRESS:1706](../../../../mrmouton/PROGRESS.md).
  - **No server MIME types.** The club server didn't serve `.glb`, `.bin` or `.wasm` until the 3D test added them. Source: [PROGRESS:1560](../../../../mrmouton/PROGRESS.md).

### Inferences
- **Before the cinema port:**
  - add `.glb`/`.bin` MIME types to `standby-server.js` and `web/server.js`, the shared files edited on a copy;
  - put the 3D art folders in the repo allow-list and in `package/art.js`, so the zip and hosted copies can build;
  - freeze new 2D features in `lobby.html` while the 3D lobby catches up, or plan for porting them twice.
- **Keep risky three.js shader patches behind `?switch=` rollbacks**, as the club did for every effect, and keep the 2D page as the reference and rollback (the club's `/classic.html`).

### Gaps
- No single "post-mortem" document exists. These lessons are collected from PROGRESS and notes entries.

## 7. Notes on what the team would do differently, and what is still open

### Takeaway
No note says "would do differently" outright. The lessons are written as owner rules and decisions made after the fact:
- stay on three.js, not Godot;
- design camera moves and lights in Blender and export them with the model;
- render at 1080p by default;
- live WebGL instead of rendered movies;
- one Astra job at a time;
- run jobs through a script that returns when they end.

Open items: OBS, Kick lines, uncapped 4K stalls, lazy loading.

### Cited Findings
- **Owner, 11 Dec 2026.** "we will keep actually developing the 3D version". Stay on three.js, not Godot, because "Godot web = Compatibility/WebGL 2 only; the page, chat, emotes and panel already live in the browser". "Camera moves and lights are designed in Blender and exported with the model". Source: [PROGRESS:1665](../../../../mrmouton/PROGRESS.md).
- **Owner rules recorded in AGENTS.md:**
  - "The 3D club is the default club page" (12 Dec 2026);
  - "renders at 1080p by default";
  - "The stream ending is live WebGL ... The pre-rendered movie ... is only the `?ending=video` rollback ... don't re-render it".

  Source: [mrmouton/AGENTS.md](../../../../mrmouton/AGENTS.md).
- **Owner, 12 Dec 2026.** In 3D, "the only one that should have like an interface or something showing is the quick draw". Captions and word pop-ups over shows were removed or turned into emoji in 3D only. Source: [PROGRESS:1753-1756, 1763-1766](../../../../mrmouton/PROGRESS.md).
- **Accepted differences:**
  - name-hide edge cases;
  - tie-breaks (DOM order against chatter first);
  - free fly shows the beach plates on flat model faces;
  - the vendor and bouncer sprites cover the model's own static figures;
  - each page counts Quickdraw votes on its own, and Kick lines have no id.

  Sources: [NOTES-M47.md:405-416](../../../../mrmouton/NOTES-M47.md), [NOTES-M44.md:147-157](../../../../mrmouton/NOTES-M44.md), [NOTES-M41.md:86-88](../../../../mrmouton/NOTES-M41.md), [PROGRESS:1702](../../../../mrmouton/PROGRESS.md).
- **Open as of the last entries:**
  - OBS check, Kick lines (none came in), a natural chat-started conga or spill ([PROGRESS:1740, 1810, 1823](../../../../mrmouton/PROGRESS.md));
  - uncapped 4K stalls, white foam bits, lazy-loading the 21.7 MB ending for hosted clubs ([PROGRESS:1831](../../../../mrmouton/PROGRESS.md));
  - the 79 ms hitch as the beach returns in Reverse ([PROGRESS:1840](../../../../mrmouton/PROGRESS.md));
  - a faint dark rim on soft emote edges at close-ups, from straight alpha ([PROGRESS:1789](../../../../mrmouton/PROGRESS.md));
  - multi-frame emotes such as AUGH unresolved ([PROGRESS:1793, 1796](../../../../mrmouton/PROGRESS.md)).
- **Speed.** Parity went from first export to "FULL PARITY" in about 18 hours (10 Dec 17:45 to 11 Dec 11:40). This was possible because the 2D page's logic was copied whole ("Port, don't invent") and every pass was capture, review, fix. Sources: [PROGRESS:1569, 1644](../../../../mrmouton/PROGRESS.md), [NOTES-M43.md](../../../../mrmouton/NOTES-M43.md), [NOTES-M44.md:82](../../../../mrmouton/NOTES-M44.md).

### Inferences
These are the most transferable lessons for the cinema port, lobby first:
1. **Export.** Use a copy of the production `.blend`, named nodes, and a camera reprojection gate. Repack baked colours as unlit materials; don't use real-time lights to match a Cycles look.
2. **Keep the 2D logic.** Keep the walkers, director and events in stage pixels by copying `lobby.html`'s logic into modules. Change only the drawing.
3. **Plan the shared scene.** Decide early whether lobby and auditorium share one camera orientation (view-offset scroll, as club and beach did) or need a sampled Blender camera path (as E1 did). Build the seam, near plane and "other room idles" handling up front.
4. **Port these early:**
   - occlusion by the existing walk-behind pieces (M47c);
   - HD people (Q5C);
   - shader and texture warm-up.

   Each was a late fix in the club.
5. **Measure in OBS from the first playable build.** The club never did, and standby's rules require it.
6. **Commit the 3D art from the start**, with SHA-256 manifests, and update the zip and hosted build lists. Keep `?model=` and `?…=0` rollbacks for every effect, and keep the 2D page as the reference and rollback.

### Gaps
- No retrospective or "lessons learned" document exists in `mrmouton/`. I found no explicit statement of what the team would have done differently. The inferences above are drawn from the record of fixes and owner rules.
- `standby/roxy3d/research_notes/` holds no earlier notes on this port to compare with. The target folder was empty.
