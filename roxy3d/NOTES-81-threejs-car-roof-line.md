# Astra 81 · Car roof reflections · 17 Dec 2026

Local `standby-3d`, `experimental/threejs-world`. The only runtime edit is [shared/three-traffic.js](../shared/three-traffic.js). The baseline is the shader at 588e5a8f. No model, manifest, filter settings, live page, hosted copy or flight path changed in this job. Left uncommitted for Claude.

## What made the line

The [owner's crop](three/p81/00-owner-crop.png) matches the [local reproduction](three/p81/08-bus-stop-before.png). Job 77 added a narrow white-blue clear-coat highlight to upward-facing surfaces. Its phase was `fract(.69*x + .33*site.z + .2*site.y)`, peaking at 0.5. That fixes a diagonal in the world. In the lobby projection its slope on a level roof is −0.176 and the effect repeats every 1.45 road units as the car drives. The window shader replaces the final surface color but also had repeated stripes of its own.

[02 · original](three/p81/02-line.png) and [03 · only that paint term disabled](three/p81/03-isolate.png) hold the same red sedans in the same lanes. The white line disappears with the headlamps, road lights, glass and postprocessing still on. The curved amber lines left behind come from the repeating window and bulb masks, the thin rim and the oscillating panel normals.

## Fix

- Replaced those patterns with a broad cool sky reflection and warm reflections aimed at the pole, shop and marquee. The slight curvature follows the local panel, rotated with the vehicle. The mesh still defines the hard edges. No extra textures or draw passes.
- Shaded the hood and trunk against the base of the cabin, gave the lower body less light than the shoulder, and added soft red bounce at the back. Used the regular Christmas [red](out10x9/vehicles/sedan_a_plus@2x.png) and [blue](out10x9/vehicles/sedan_b_minus@2x.png) slices as the shape and shade reference. The 3D paint still responds to the street.
- [First pass](three/p81/05-crown.png) and [bus](three/p81/07-vent.png) showed the roof needed more shape and the vent needed its contact shading back. The final pass restores that shadow and strengthens the broad sky highlight. Head, brake, indicator and patrol light controls, road reflections, tire shadows, cabin lights and pooling are unchanged.

## Comparison set

Each wide pair includes all three spots in both directions. The three detail columns are native crops from the director at 3×. [Final fleet overview](three/p81/final-zoom.jpg) and [wide road crops](three/p81/final-wide.jpg).

| Vehicle | Wide | Dark stretch | Street lamp | Marquee |
| --- | --- | --- | --- | --- |
| Red sedan | [wide](three/p81/pairs/sedan_a-wide.jpg) | [dark](three/p81/pairs/sedan_a-dark.jpg) | [lamp](three/p81/pairs/sedan_a-lamp.jpg) | [marquee](three/p81/pairs/sedan_a-marquee.jpg) |
| Blue sedan | [wide](three/p81/pairs/sedan_b-wide.jpg) | [dark](three/p81/pairs/sedan_b-dark.jpg) | [lamp](three/p81/pairs/sedan_b-lamp.jpg) | [marquee](three/p81/pairs/sedan_b-marquee.jpg) |
| Taxi | [wide](three/p81/pairs/taxi-wide.jpg) | [dark](three/p81/pairs/taxi-dark.jpg) | [lamp](three/p81/pairs/taxi-lamp.jpg) | [marquee](three/p81/pairs/taxi-marquee.jpg) |
| Patrol | [wide](three/p81/pairs/patrol-wide.jpg) | [dark](three/p81/pairs/patrol-dark.jpg) | [lamp](three/p81/pairs/patrol-lamp.jpg) | [marquee](three/p81/pairs/patrol-marquee.jpg) |
| Bus | [wide](three/p81/pairs/bus-wide.jpg) | [dark](three/p81/pairs/bus-dark.jpg) | [lamp](three/p81/pairs/bus-lamp.jpg) | [marquee](three/p81/pairs/bus-marquee.jpg) |

The [final dark sedan](three/p81/10-bus-stop-after.png), [lamp view](three/p81/09-lamp.png) and [bus vent](three/p81/11-vent-shadow.png) show the revised material. To check for a residual ridge, [profile.ps1](three/p81/profile.ps1) samples the old diagonal and 18 captured pixels above and below, using the median of 101 luma values along each parallel to limit the effect of flakes. These are 8-bit screenshot values, not light intensities.

| Red roof at 3× | Before, above / center / below | After, same pixels |
| --- | --- | --- |
| Dark | 116 / 151 / 111 | 45 / 49 / 51 |
| Lamp | 107 / 149 / 106 | 81 / 86 / 89 |
| Marquee | 115 / 153 / 114 | 55 / 58 / 62 |

## Verification

Off-screen headful Edge, 1920×1080 at DPR 2, own 18785 server and real 18786 relay, everyone=1. The local [capture harness](three/p81/shots.mjs) pins the two vehicles at u = 1.14, 5.49 and 8.46 in lane 11 and 0.70 farther along in lane 12.75, with brakes on the second vehicle. Chat, flakes and patrol flashes vary. Also exercised continuous passes in both directions with each type at wide and 3×. These checks sample the rendering, not every frame of every possible drive.

Flight A uses the same finish on the actual bus and oncoming sedan. Matched route rows [460](three/p81/pairs/flight-460.jpg), [478](three/p81/pairs/flight-478.jpg), [490](three/p81/pairs/flight-490.jpg) and [515](three/p81/pairs/flight-515.jpg) show the approach. Vehicle positions match at all four rows. The parked lobby control zoom in the logs differs because of the extra passes before the final flight. The active flight camera uses the route. An additional [perspective check](three/p81/final-flight.jpg) substitutes each variant in both lanes at row 490 in the test browser only. The production convoy is unchanged.

[Baseline log](three/p81/out/ref.log) and [final log](three/p81/out/final.log) recorded 48 and 123 real chat messages respectively, 179 unique KTX2 responses each, no page or shader errors, no asset failures and zero WebGL errors at the checks. No speed or OBS tests. `node --check shared/three-traffic.js` and `git diff --check -- shared/three-traffic.js` passed. Closed the isolated Edge instances and stopped only the test children (46452 and 43272) by PID. Verified all owned PIDs exited and no listeners remained on 18785/18786. Codex weekly usage 56%.
