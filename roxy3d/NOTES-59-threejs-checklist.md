# Astra 59 · Three.js checklist QA · 17 Dec 2026

**Hold for review.** [Row-by-row checklist with live and 3D pairs](three/p59/checklist.md) · [15 selected full clips](three/p59/clips/) · [Before the strip fix](three/p59/before/59-17-scroll-3d.png) · [After](three/progress/59-17-scroll-3d.png)

Local standby-3d, experimental/threejs-world, base 00464b2c3fbbc88737c76553346713dc44c540f0. Uncommitted. Evidence is local. No changes to the live pages, materials, postprocessing, bakes or PROGRESS. No deployment, packaging, timing runs or OBS use.

| Scope | Same | Different | Missing |
|---|---:|---:|---:|
| Lobby A1–D8 | 13 | 22 | 4 |
| Auditorium H1–H7 | 1 | 6 | 0 |

These are row judgments against the current winter rooms. A row can differ even when its controls work. The four missing items are the 48-phase light loop, searchlights, moving jukebox and TV spill, and the prop animation set. Decision 10 keeps the mesh rooms throughout. The older projected-plate specification no longer applies.

## What changed

- **Poll.** shared/three-poll.js now reads a mounted screen band. The original source was detached and had no usable card spacing, so the 3D screen stayed on the first six titles. An isolated builder draft went from four films to eight through /dd/draft. Used panel Open, Zoom and Close, then cleared it. [Elf and Scrooged](three/progress/59-15-strip-3d.png) now scroll through and wrap to Home Alone. Fresh outlines, fallback titles, the clock and result label are closer to the live cards. The test ballot had titles and years only. Clock, winner and percentage strings passed a separate canvas drawing check with a test card. No public poll or real result was changed or tested.
- **Emotes.** shared/three-crowd.js, shared/three-aud-cards.js and shared/three-aud-life.js now limit interpolation to the edges of magnified source pixels. The atlas gradients, output dimensions and mip selection remain intact. Checked [lobby](three/progress/59-7-close-3d.png) and [seats](three/progress/59-37-seat-fixed.png) at 3×. Small originals still show their pixels. Random subjects differ, so this is a visual check without a matched-subject sharpness measurement.
- **Events.** cinema-3d.html and shared/three-events.js keep the cast measurable, find hand props under the actual body node and show the original effects layer at the directed view. [Glyph signs](three/progress/59-56-glyph-cascade-3d.png), the snowball, victory banner and [stall heart](three/progress/59-60-restroom-gag-3d.png) now read. Black Hole uses a ground plane. The lip can still clip the ring.
- **Marquee Photo.** Early trials hit invalid dimensions and then a browser error when copying a cross-origin canvas. Removed that copy. The original sleeve now handles the camera and frozen print at the directed view, without the clip under the hidden camera. [Final take](three/progress/59-66-marquee-photo-3d.png) stayed in 3D with zero GL error. One portrait is clear but the left half looks blank. The photo and stage effects are hidden when the camera detaches.
- **Infinity Foyer.** shared/three-model.js consumes the separate incident frame and releases the hinges afterward. Sampled Screen 3 left rotation went from 0 to 1.43 radians and back to 0. [Door and echo faces](three/progress/59-54-infinity-foyer-3d.png) now follow the wall. There is still edge speckling.

## Handoff for Claude

Estimates are independent engineering ranges including a focused real-chat check. They exclude owner review and new render time.

| Priority | Cause and next check | Estimate |
|---|---|---:|
| 1 · Cast visibility | Floor cards intersect the entrance lip. Kiosk, stall partitions and audience heads hide key poses. Test actor-aware camera offsets and clear standing space in Black Hole, Quickdraw, Restroom Gag, Mirrorball and Popcorn Run. Check both photo tiles and the echo depth bias. | 1–2 days |
| 2 · World effects | Directed HTML effects depend on the stage transform. Move the remaining photo, combo, reeducation and reaction layers onto anchored cards for alternate camera views. Preserve the frozen portrait without reading cross-origin pixels. | 1–2 days |
| 3 · Animated lighting, on hold | The mesh path lacks the live additive phase pass, sky beams and several emissive and chase bindings. Map them to the model after look feedback. | 2–4 days |
| 4 · Props and street | The scenery collector reproduces only part of the menu, window and prop sequences. Complete winter placements and loop bindings, then check traffic variants. | 1–2 days |
| 5 · Auditorium | Seat-back masks, rail depth and the darker surround reduce visibility of the tray and running cast. Check handoffs and corridor framing with a full house. The stripe test confirms an alpha aperture in 3D. Live shows chroma green. Confirm the intended compositor in a later integration test. | 0.5–1 day |
| 6 · Conditional states | Wait for eligible real chat and inspect the conversion, rare guests, gifts and combo effects. Exercise shared-room follow and votes separately. | 2–4 hours plus waiting |

## Evidence and limits

Used a private test server on 18787 and a read-only real DGG feed on 18788, with headless Edge on 18789. Both pages used everyone=1. The QA relay was independent of the owner's services. The same 135-seat layout reached 117 occupied on both sides. All 13 manual lobby presets reached the stage while the hall stayed off. The test background was visible through the 3D film opening before and after filter 10. Forced WebGL loss and glroom=0 both returned to the live lobby. The final session logged only the two expected fallback warnings.

All nine lobby and six auditorium releases finished on both sides via Run event with Auto off. Clips are silent headless captures of the 3D side. Use the linked clips directory for review. The parent folder contains earlier attempts too. The six auditorium clips, Mirrorball and Aristortle are from the first pass. Seven affected lobby shows have replacement takes. Checked decoded sequences and action frames at native scale. Claude arranges the independent second viewing. Please watch the crowded entrance, the photo print and the dark aisle in particular.

No eligible Yee wearer at the conversion check. The snowball matchup uses the panel's own casting path and does not prove reeducation. Source checks and context images are identified in the checklist. No synthetic chat, hosted or LAN exercises, exhaustive rare-event coverage or full pre-show schedule. All QA processes and listeners were closed.
