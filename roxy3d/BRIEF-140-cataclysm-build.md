# Cataclysm event: build plan (queue 140, Claude, 23 Dec 2026)

Look: `cataclysm140/round3/` (round 2 plus corrections). Words and verdicts: `cataclysm140/IDEA.md`. Branch event/cataclysm. **Nothing goes live before the owner has seen it.**

## Principle
One clock. The server stores `cataclysm:{at}` (ms) for both rooms; every screen works out the state from `now - at`, so a reload or a late screen joins at the right moment. It stays wrecked until **Repair** in the panel:
the power dies for two seconds, everything is put back in the dark, the lights return section by section. While it is off it costs nothing: the normal scene, its visibility lists and shaders' results stay the same.

## Timeline (seconds)
0 omens · 8 first jolt, snow falls, cracks · 18 the street opens (8 s) · 22 flicker · 30 dark · 31.2 red lamps · 36-50 neighbors, sign, billboard, nutcracker, tree · 52-75 lava rises · 90 only aftershocks

## How (3D), `shared/three-cataclysm.js`
- **Light:** all lobby surfaces end in `illuminate(bounce,glow)` (three-lights.js). New uniforms: power per section (sign, house, front, neighbors), red lamps, lava. Baked light and glow times power, plus moon, red pools and lava glow by position and
  normal. People (`three-crowd.js`), page props (`three-scenery.js`) and vehicles get the same levels as a tint. The hall the same in `three-aud-light.js`.
- **Holes:** stencil portals. A mask in the shape of the hole is drawn first into the stencil; ground (bit 1) or building (bit 2) meshes skip those pixels; new models are behind it. The baked rooms stay untouched. The HDR target needs a stencil.
- **Loose things:** already separate: nutcrackers (Dressing6994, 6995), Tree, Marquee, parcels. Billboard, sign, posters, garlands: their triangles are copied out by box when the event is prepared; the original skips them only while the event runs
  (visibility lists off meanwhile).
- **New models** (Blender, `roxy3d/cataclysm140/build/`, one material, vertex colors with baked occlusion like the vehicles): rift walls, rim and slabs, pipe; torn left building with floors; caved roofs; right houses; rubble; glass; popcorn; for the hall
  the wall hole with pipes, panels, insulation, cracks, broken seats.
- **Moving:** snow slabs, dust, steam, smoke, fire, sparks (instanced cards); lava (shader); shake (camera offset, strength setting; never the page element, so bubbles shake too but the film doesn't).

## People
- Lobby: at 8 everyone stops and turns; from 18 run states: out, back in, into the screen doors, hide (counter, stalls, nutcracker). Nobody crosses the road line. New arrivals run in from the sides. Normal life (tickets, snacks, events) is paused.
- Hall: seated ones stay and look round; refugees come through the emergency exit, stand in front, most with phone light; the janny sweeps.

## Order
1 clock, panel, shake, light · 2 rift and lava · 3 loose things, snow · 4 buildings · 5 hall · 6 people · 7 TV alert, smoke, sparks · 8 cost, Astra's judgment, owner.

## Done when
1 all eleven moments of the concept can be recognized at 100 % · 2 off = pixel-equal to today · 3 no error, no stutter over 50 ms when it starts · 4 steady 30 fps at 1440p while it runs · 5 reload in the middle continues · 6 Repair leaves the room
exactly as before · 7 the film stays at least 85 % free.
