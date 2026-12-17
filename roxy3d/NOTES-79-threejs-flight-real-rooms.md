# Astra 79 | Fly through the real rooms | 17 Dec 2026

[Whole route, both ways](three/p79/contact-sheet.jpg) · [All 63 labeled pairs](three/p79/pairs/) · [Verification](three/p79/verified.txt)

## What changed

The two spans of camera.bin now select the existing p63/lobby.glb and aud/aud.glb. The only other model requested was lobby/extras.glb. The flight shares the room lighting, snow, slush, sign, posters and KTX2 materials. The job 77 bus and sedan follow the production paths with their own wheels, lamps and reflected light. The live traffic simulation keeps its own vehicles. The job 78 close tile eases in on the approach and out above the seats. The marquee redraws its lettering at close density on the street.

Screen 1 swings on the production pivots. Each leaf carries its wreath, bow and upholstery buttons. The garland ends at the sides. Only the velvet folds behind Screen 1 part. A light trap blocks the sky behind them until the authored fade. I separated the auditorium door mesh into its two moving leaves and stationary trim. The auditorium supplies the real corridor floor, decorated wall, lights and tunnel. For the missing reverse faces I used the 12 F97 lining bounds with a shaded wall, brass rail and ceiling, plus a door overlap and three strips behind the open risers. The lining drops out behind the camera so the wide cutaway stays open.

The live auditorium simulation draws its walkers, seat poses, hats and items through the moving camera. Flight speech keeps its depth tests using the roster seat anchors. The moving screen uses the existing preshow canvas and the parked view resumes the live UI. The two slide clocks and speech overlays can differ on arrival. The moving lobby uses the 3D holiday figures in place of fixed-view actors.

## Review

- [Street](three/p79/pairs/in-08-0475-coach.jpg), [car](three/p79/pairs/in-09-0495-oncoming-car.jpg), [glass front](three/p79/pairs/in-12-0606-entrance.jpg), [doors at 33.30 s](three/p79/pairs/in-23-1000-wreaths.jpg), [opening](three/p79/pairs/in-26-1053-wreaths-in-motion.jpg), [corridor](three/p79/pairs/in-28-1140-corridor.jpg) and [auditorium entry](three/p79/pairs/in-32-1270-auditorium-entry.jpg).
- Return through the [underpass](three/p79/pairs/back-06-1230-underpass.jpg), [corridor](three/p79/pairs/back-08-1140-corridor.jpg), [swinging doors](three/p79/pairs/back-10-1042-swing.jpg), [entrance](three/p79/pairs/back-17-0606-entrance.jpg) and [street](three/p79/pairs/back-21-0390-approach.jpg).
- [Original](three/p79/01-old.jpg) and [first pass](three/p79/02-test.jpg) exposed the distant camera outside the sky shell. I hid that shell in flight and eased distance haze at altitude. [Approach](three/p79/04-approach.jpg) and [middle](three/p79/05-middle.jpg) caught a branch at the lens and slits over the tunnel. The tree and bulb glows ease away for clearance, then return behind the camera. See [clearance](three/p79/06-clearance.jpg) and [the door sequence through the dark cut](three/p79/07-doors.jpg). The final wide check also caught a change of audience height and costumes when the simplified flight faces handed over. Using the live hall cards removed the extra flight atlas in the connected world. Compare the [last moving view](three/p79/11-final-in-1599.jpg) with the [parked audience](three/p79/11-final-arrived.jpg).
- Off-screen headful Edge at 1920 × 1080, DPR 2, everyone=1, server 18785 and real relay 18786. Old references use 7a165beb. Pairs match camera rows. People, snow, titles and animated lights vary between takes.
- Checked 87 route snapshots and continuous trips both ways. The sampled camera depth matched camera.bin within 0.000001, with the original 1,600 rows at 30 Hz and the dark cut between 1100 and 1101. Reconstructed hinge angles were within 0.00000005 radians of the source. I found no remaining holes, flickering surfaces or lighting jumps at the sampled joins. The checks cover the seating state and sampled frames, not every possible event or live film state. The final run received 50 real chat messages. All 175 expected KTX2 files loaded once. The 1,386 outbound and 1,389 return samples showed one visible room at a time, live hall sprites, no duplicate flight atlas and no WebGL errors.

## Texture residency and pack

Same material counter as jobs 70, 71 and 78. The renderer and an independent 16-byte block sum over each mip agree on this Edge setup.

| Window | Material textures | Resident bytes |
|---|---:|---:|
| Previous peak at departure | 196 | 1,293,316,320 |
| Both rooms wide | 174 | 1,100,378,336 |
| New peak in either direction | 175 | 1,105,970,768 |

Peak fell by 187,345,552 bytes (14.49%). Both rooms now remain resident during the whole trip, so the middle uses more than the old streamed A-only and B-only windows. The close tile adds 5,592,432 bytes. Separately, the high-density marquee costs 8,017,920 extra RGBA bytes while close. The material totals exclude dynamic textures, render targets, geometry, CPU caches and driver overhead. [Old log](three/p79/out/old.log) · [Final log](three/p79/out/final.log)

- Rebuilt three-ktx2.json for the two rooms. Kept all shared maps including the A-2 and A-3 gloss. Regenerated package/three-v1.sha256 and checked every file and package/art.js. 478 → 364 entries, 362 unchanged hashes, one updated index and one new file. The packaged payload shrank by 285,253,769 bytes.
- [Added](three/p79/pack-added.txt) roxy3d/three/route/travel.json (45,707 bytes). [Generator](three/p79/tracks.cjs) extracts just the paths, angles, fold travel and panel bounds. **Include travel.json explicitly at handoff. Git currently ignores it.**
- [Removed from the pack](three/p79/pack-removed.txt) A.glb, B.glb, motion.json, flakes.bin, flakes.json and 55 route-only PNG/KTX2 pairs. The original source files remain local for comparison. [Manifest generator](three/p79/pack.cjs).
- Camera SHA-256 `2be4e672e2852ebf746b95047679cfc9dd336976a3d9dd17d256d7d64ad23285` unchanged. Manifest SHA-256 `c2e807f90da4075cd41e7c1de8575c1c14f7f3130d2a1c84539317c2c85262fd`.

No live page, PROGRESS, commit, speed test or OBS work. Closed the isolated Edge sessions and stopped the test services by PID. No remaining listeners on 18785 or 18786. Weekly usage was 55%.
