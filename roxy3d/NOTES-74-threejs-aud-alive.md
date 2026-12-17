# Job 74 · Auditorium lighting · 17 Dec 2026

[Final comparison](three/p74/eye-8.png) · [Lights up](three/progress/74-8-up.png) · [Lights down](three/progress/74-9-down.png) · [Seated](three/progress/74-10-seated.png) · [Seated in the dark](three/progress/74-11-seated-down.png) · [Midpoint](three/progress/74-12-midpoint.png) · [Real chat](three/progress/74-13-real-chat.png)

I chose pass 8. At room size the sconces light the wall, the tree reads as a separate source, and the small exit and tread lights lead the eye through the dark. At 2× the warmer light across the seat backs and the softer dark marks below them bring the rows closer to draft 16. Pass 7 scored slightly better in the dark. I kept the extra reflected red because it makes the seats easier to read with the lights up. The dark rows are still cooler than the plate. The ribbons, foliage and upholstery have harder edges, particularly at 2×. The corridor floor pools are more distinct.

The table reports mean absolute RGB differences in 8-bit levels as a check on the visual choice. Lower values indicate less difference across the whole view.

## Visual review

Each sheet places the approved draft 16 plate on the left. The right side is the 3D geometry with the live cards omitted for the plate comparison. Both wide shots use the hall camera at 1920 × 1080. The two seated views use the same camera at 2× centered on (900, 575). I used `qa11/cinema_draft_16@2x.png` and `qa11/cinema_draft_16_dim@2x.png` with the job 49 background and wide resampling. The dim plate is the lights-down reference. There is no separate draft 16 dark PNG here.

| Pass | What changed by eye | Wide up / down MAE | Seated up / down MAE |
| --- | --- | --- | --- |
| [0 · Baseline](three/p74/eye-0.png) | Narrow lights floated on a dark wall. The corridor was green, the tree blew out around the crown and the seats lacked grounding. | 7.11 / 5.07 | 12.40 / 8.34 |
| [1 · Pools](three/p74/eye-1.png) | The four lamps lit the pleats and the exits became visible. Too much spill washed over the posters and red wall. | 8.04 / 5.41 | 13.70 / 8.32 |
| [2 · Glass and pine](three/p74/eye-2.png) | Poster faces recovered and the cool floor pools were clearer. Dense gold flecks made the garlands look woven. | 7.52 / 5.22 | 12.68 / 8.60 |
| [3 · Rows and stage](three/p74/eye-3.png) | Contact shadows anchored the seats. The star emerged. The stairs looked floodlit and the cool screen light reached the greenery. | 7.01 / 5.36 | 12.55 / 10.06 |
| [4 · Narrower inserts](three/p74/eye-4.png) | The treads separated and the screen cast stayed below the trim. A rectangular patch was visible under the planters. | 6.58 / 4.79 | 11.51 / 8.27 |
| [5 · Local returns](three/p74/eye-5.png) | Rounded falloff removed the floor patch. Seat shadows and pin lights survived the dim state. | 6.61 / 4.69 | 11.58 / 7.92 |
| [6 · Warm highlights](three/p74/eye-6.png) | More distinct bulbs, deeper seats and warmer poster lamps. The dark wreaths looked too bright, and the topper sat high. | 6.60 / 4.66 | 11.18 / 7.75 |
| [7 · Star and wreaths](three/p74/eye-7.png) | The star settled onto the crown and dark wreaths receded. Black marks still stood out on the seats. | 6.55 / 4.57 | 11.20 / 7.67 |
| [8 · Selected](three/p74/eye-8.png) | Reflected red softened the marks on the seat backs. The feet still sit in shadow and the curtains have deeper folds. | 6.43 / 4.64 | 10.76 / 7.89 |

## How it works

The existing up and dim maps contain enough information for this pass. I used the local fixture bounds from the auditorium mesh and the row coordinates in `three/aud/seats.json`. The two plate images are only comparison inputs. There was no new bake, cloud use or runtime art dependency.

- `shared/three-aud-light.js` adjusts the linear light at each endpoint. The four sconces warm the acoustic pleats with the lights up and cast red pools in the dark. Wreaths and pine have small gold and red reflections in room coordinates. I suppressed the oversized lenses covering the existing tree star. A warm pool reaches the corner, floor and cabinet. The cool screen return is concentrated on the cross aisle below the stage. It follows the room fade and does not sample the film.
- Two corridor lamps light the wall around the three framed posters. The poster faces keep their contrast and the dark runner has three cool pools. Amber sources follow the two different tread spacings. The red and green exits stay legible. Contact shadows use separate pedestal and cushion footprints at the actual floor heights, with the opening below rows C–E left clear.
- `shared/three-materials.js` applies this only to the auditorium materials, moves the existing star slightly down and forward to meet the needles, and carries the lamp mask in the opaque HDR samples. The original lighting interpolation remains in linear space. `shared/three-post.js` uses that mask in the existing full-resolution bloom chain for the parked hall. It retains a small amount of the previous diffuse glare. The flight B meshes keep their own lighting. The film cutout still draws after the post pass.
- During staging the first shader used a reserved GLSL identifier. I renamed it before taking the first candidate sheet. The baseline ANGLE X4000 warning for `f_decodeMap` also appeared during comparisons. I filtered that repeated warning in later captures.

## Verification and handoff

The installed modules ran in headless Edge at 1920 × 1080 on the experimental cinema page with `?everyone=1`, real DGG traffic and filters off. I checked the seating screen, switched to Film, used the house controls for [down](three/progress/74-14-fade-down.png) to [dark](three/progress/74-15-film-down.png) and [up](three/progress/74-16-fade-up.png) to [lit](three/progress/74-17-film-up.png), restored Auto, then cut back to the lobby.

The white area in the film screenshots is the page background through the opening. [WebGL readings](three/p74/aperture.json) taken after the hall draw at 23 points across both fades, including both endpoints, gave alpha 0 at the center and four inset corners every time (115 checks). The outside control stayed at 255. Auto restored the center to 255. There were no page or WebGL errors in the installed run. This checks the page aperture without an OBS film source.

All three modules passed `node --check`. The two existing modules have backups in `three/p74/before/`. The third, `shared/three-aud-light.js`, is new and must travel with them. The QA browser and both test services exited and ports 18780–18782 were clear. Work is local on `experimental/threejs-world` from `45041570`. No speed tests, live page changes, PROGRESS edit, commit or deployment.
