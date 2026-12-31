# The projectionist's booth

First-person view for the stream (owner, 30 and 31 Dec 2026, queue 157): a 1990s projection room behind the auditorium where every control-panel function is a real object, with a way down into the hall.
Open it with the panel's **Projection booth** button or the key **B** (OBS: right-click the source, Interact).

| Input | Does |
|---|---|
| Drag | look around |
| Click | use a control (covers and guarded ones ask first) |
| Drag or wheel over a knob, slider or dial | change its value |
| Right click | zoom: hold it, or click once to stay and once more to go back |
| C or Space | stand up, sit down (from the hall: straight back to the desk) |
| W A S D, Shift | walk, faster |
| Click the binoculars | look at people: drag, wheel, click to hang them back |
| B | close |

`?booth=0` leaves it out, `?booth=seat` / `?booth=stand` opens with it. Pages without the panel's rights only get a message.

## Files

| File | What |
|---|---|
| `shared/three-booth.js` | the room, camera, walking, desk controls, light levels (it opens at LOW: `START`), focus, binoculars |
| `shared/three-booth-walls.js` | the 166 wall controls: what each one sends and shows |
| `shared/three-booth-hall.js` | where one can walk: stairs, secret door, the hall's floor, seats and rails |
| `shared/three-booth-crt.js` | the green monitors, displays and LED signs |
| `shared/three-booth-textures.js`, `three-focus.js` | textures (BC7 or .webp); depth of field, and filters kept off the booth |
| `roxy3d/three/booth/` | 21 atlases: `.glb`, `.json`, `.webp`, `.ktx2`, and `-dim.webp` = how much light each spot keeps with only the small lamps on |
| `roxy3d/booth/` | Blender sources. `WALLS.md` and `STAIRS.md` hold the measurements |

The booth's coordinates are the hall's plus `-DX` in x, so that the desk's window is on the screen's middle line.

## Changing the model

1. Edit the station (`st_*.py`, `console90.py`, `projector70.py`, `room90.py`); look at it with `preview_station.py`.
2. `assemble.py -- <file.blend>` builds the room once; set `BOOTH_BLEND` to that file.
3. `bake.py -- <out> <atlas> <size> <samples>` for every atlas that changed (4096 and 48; atlases ending in `c` and `reels` 2048), then `encode.py`, then the same `bake.py` call with `DIM=1`. It says whether the
   second light still fits the model: `False` = bake the atlas again.
4. `compress.py <pack> <out>` makes the `.ktx2` (the page can't tell an old one), `node package/booth-manifest.js` the list for the zip and the website.

`roxy3d/booth/clips/clips.mjs` records somebody using the booth in the portable test OBS.
