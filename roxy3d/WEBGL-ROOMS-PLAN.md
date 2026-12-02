# WebGL rooms: plan (experimental)

Owner, 1 Dec 2026: rewrite how the lobby and the auditorium are drawn, so that each room is one WebGL renderer
instead of thousands of positioned HTML elements, CSS sprite sheets, opacity crossfades and stacked canvases.
Experimental branch `experimental/webgl-rooms` (worktree `../standby-webgl`); nothing reaches main, hosted or the
zip until the owner says so. Claude (Opus 5.5) does the shared renderer core and the auditorium; Astra (GPT-6.2,
jobs 10+) does the lobby on branch `experimental/webgl-lobby`, merged into `experimental/webgl-rooms`.

## Why

At 60 fps the last stutter is raster work in Chrome's GPU process: a lights fade repaints the tiles of thousands of
elements (slice pieces, their dim twins, every chatter's brightness filter, items, litter, lamps). The page has piled
up work-arounds for that (`keepWarm`, `DIM_WARM` twins, `entryramp`, `entrykeep`, `piecehold`, screen-row fades,
`animlayer`, `restbake`, `doorwarm`). In one WebGL canvas a fade is a uniform, a zoom is a matrix, and nothing has to
be kept decoded by hand: the textures stay on the GPU.

## What stays

- Everything that is not drawing: chat, walkers' logic and routes, director, events, room state, control panel, OBS
  bridge, shots and fly-through commands, the hosted edition, the zip, all URL switches and `window.DD_*` QA hooks.
- The 1920x1080 layout, the 2x art, full resolution at every zoom (rule 3). The canvas is sized to the viewport x
  devicePixelRatio and the camera is in the projection, so a close-up samples the 2x textures directly.
- HTML for text: names, speech bubbles, the screen's slides (preshow, intermission, notices). Text stays sharp and
  keeps its fonts and DGG emotes inside bubbles. The screen's slides sit under the canvas and show through a hole the
  room leaves on the screen, the same way the keyed film does today.
- `?glroom=0`: the room exactly as it is drawn today, for A/B and as the fallback while the experiment runs.

## How the auditorium maps

| Today | WebGL |
|---|---|
| `#bg` + `#bg-dim` plates, lit/dim 1x/2x | two textures (mipmapped); the lights fade is one uniform per frame |
| 159 depth slices cut into ~500 band pieces + dim twins, culled per chatter, kept warm | one baked **depth map** (`room-depth.mjs`: per pixel the nearest slice's z_index, 16 bit, and its alpha). A sprite's fragment is covered where `roomZ > spriteZ` (the page's own `piece.z > walker z` rule), blended by the slice alpha |
| entrance door sheet + dim twin + static-slice cutout mask | door frames from the sheet textures at the door's z; inside the cutout rect the door ignores the room's depth while it moves |
| walkers: emote element (DGG CSS animation), sitting cut at their backrest, brightness filter per row | cards from the emote atlas (the shots' sampler: probe iframe, animated frames, sleep frames), backrest cut in the shader (as the shots do), brightness as a vertex attribute |
| items, caps, gold/purple, glasses parts, lids, litter, aisle lamps, jannies, crowd reactions | sprites in the same batch, with lit/dark textures mixed by the fade uniform |
| glow spill, bloom, projector beam, dust | small shader passes |
| cinema looks (SVG feColorMatrix over the stage) | first: unchanged (the filter applies to the canvas and the HTML on top); later, if it measures better: a colour-matrix pass in GL and the filter on the HTML only |

The T2 hold in `shared/aud-shots.js` already draws the seated crowd in WebGL over a plate with depth occlusion,
animated emotes, sleepers and the backrest cut. The room renderer generalises it (orthographic room camera, every
walker, the room's depth map instead of a video depth tile) and the emote atlas/sampler moves to a shared file used by
the room, the shots and the fly-through.

## Stages (each checked before the next)

1. **Core + auditorium room and crowd** (Claude): `shared/gl-room.js` (context, textures, camera, plate, depth
   occlusion, sprite batch), `shared/gl-emotes.js` (atlas + sampler from aud-shots), `roxy3d/tools/room-depth.mjs`,
   wired into `auditorium-qa.html` behind `?glroom`. Check: pixel comparison with the DOM room (frozen page, wide and
   close, lit, mid-fade, dark), then 60/30/uncapped timing of fades and zooms in the portable OBS.
2. **Lobby on the core** (Astra, from the job 10 inventory): base, mist/rain passes, jukebox, TV, marquee, poster,
   poll screen and projector, lobby items, walkers.
3. **The rest of each room**: items, staff, events' props, effects; HTML overlays aligned with the GL camera.
4. **Whole check**: both rooms, transitions (recorded in the portable OBS), events, hidden-room show, a soak, an
   independent review by the other agent. Then the owner decides about promotion.

GPU memory estimate (auditorium): lit + dim plates at 2x with mips ~90 MB, depth map ~33 MB, door sheets ~22 MB,
emote atlas 16-64 MB. Today the same pictures live in Chrome's image cache and tiles.

## Decisions

- **Hand-rolled WebGL2, no engine library** (owner, 1 Dec 2026, after a look at PixiJS v8, regl and TWGL). Both rooms
  keep their own renderers (`shared/gl-room.js`, `shared/gl-lobby.js`) and share `shared/gl-emotes.js`.
- **WebGL2 is the only GPU path in OBS** (probe in the portable OBS 32.2.2, Chrome 127, RTX 3050, 1 Dec 2026): WebGPU
  has `navigator.gpu` but no adapter; WebGL2 has 16 texture units, 2,048-layer texture arrays, S3TC and BPTC (BC7)
  compressed textures, and works in a worker through OffscreenCanvas.
- **Goal: one canvas per room.** Anything still HTML between WebGL layers forces split canvases (the lobby's phase 2a
  needed 122 presenters, 6-9 ms of script a frame); it moves into WebGL. HTML stays only where it is above the whole
  picture (speech bubbles, controls).
- **Worth testing once each room is one canvas:** rendering in a worker (OffscreenCanvas) so chat and DOM work cannot
  hold a frame; BC7 textures for the big art (about a quarter of the memory, no PNG decode on a cut), only after a pixel A/B.
- **The lobby stays HTML; WebGL is for the auditorium only** (2 Dec 2026, after the owner's "one more round", Astra
  job 13). The HTML lobby draws its mostly still picture from Chrome's cached layers and plays its videos without copies:
  313 fps uncapped against 78 for the WebGL lobby, whose GPU work alone (3.7 ms) is longer than a whole HTML frame
  (3.2 ms), plus ~8.6 ms of script and 1.7 GB more GPU memory. In the portable OBS the WebGL lobby fell to 2-25 fps
  (963 late frames at 60, 234 at 30) against 1 and 0 for HTML. Branch `experimental/webgl-lobby` keeps the work for
  reference. The auditorium gains (HTML repaints thousands of pieces in a fade): 1 late frame at 60 against 6.
