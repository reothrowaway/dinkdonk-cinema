# Christmas blockout • 5 Dec 2026 (Astra)

**Phase B complete.** Recommend A in both rooms. In the lobby the bench-end tree reads from tip to stand, while the ticket booth hides most of B. In the auditorium the stage-right tree reads from the wide shot and clears the keyed film by 85 stage px. The corridor tree also fits, although it is smaller in the fixed camera. [Lobby board](xmas/blockout-xmas-lobby01.png) · [Auditorium board](xmas/blockout-xmas-aud01.png)

## References for placement

- Started with the owner's exact phrase and each setting. Google returned its search shell to the noninteractive client. The equivalent image search surfaced the tree supplier's on-site photographs at Cineworld Bolton. Trees stand at the sides of the concessions counter, leaving the service front open. [Google Images, lobby](https://www.google.com/search?tbm=isch&q=%22Christmas+makeover%22+cinema+lobby) · [Google Images, auditorium](https://www.google.com/search?tbm=isch&q=%22Christmas+makeover%22+cinema+auditorium) · [Beech's installation photos](https://beechs-xmas-trees.co.uk/blogs/news/cineworld-bolton-xmas-trees-supplied)
- The Michigan Theater's November 1994 lobby-tree photo in Claude's research supplies the period reference. Its archive record was unavailable to the web reader in this pass. The Alabama Theatre's much larger lobby took a 20-foot film-themed tree. Our dimensions come from the available floor and camera, rather than scaling that installation directly. [Ann Arbor District Library, BN065_065_005](https://aadl.org/BN065_065_005) · [Alabama Theatre installation interview](https://www.otmj.com/theatre-ready-for-its-close-up-the-alabama-outfitted-for-the-holidays-by-nyc-designer/)
- For cinema staff and Santa hats, use the Alabama Theatre staff photographs and the Georgia archive's usher for head-to-counter scale. The supplier photo and Shea's holiday installation show how a display can occupy a side bay with room for staff and visitors. [Alabama Theatre staff and decorations](https://yellowhammernews.com/birmingham-couple-brings-holiday-cheer-to-the-alabama-theatre/) · [Usher and holiday display](https://dlg.usg.edu/record/gsu_oneal_1082) · [Shea's entrance, glass doors, wreaths and garlands, p. 1](https://media.sheas.org/wp-content/uploads/2024/03/17143916/Sheas-Call-Board-Holidays-November-December-2024-FINAL.pdf#page=1)
- The Hollywood street photographs show bulb runs around long marquees and decorations above sign lettering. Historic window displays keep light and detail inside the glass. Use the fixed perimeter of each little shop bay and keep the sign faces legible. [Hollywood theatre photographs](https://losangelestheatres.blogspot.com/2020/12/hollywood-christmas.html) · [AP's window photographs](https://apimagesblog.com/historical/2023/12/4/grand-illumination-nyc-shop-windows-of-christmas-past)
- The snowy Second Avenue theater and the 1964 Times Square photograph separate the bright upper canopy from the dark area beneath. Belfast shows road slush alongside soft snow on a footpath and shelter. For roofs, sills, awnings, billboard caps and plowed edges, put snow on exposed horizontal surfaces, retain the readable vertical faces and leave two broken wheel tracks per active lane. [Snowy movie marquee at night](https://photocontest.smithsonianmag.com/photocontest/detail/walking-along-2nd-avenue-on-a-snowy-night-in-new-york-city/) · [1964 marquee and street lighting](https://shop.walkerlawres.com/products/nite-theater-times-square-new-york-city-usa-1964-wl00144) · [Shelter and thawing road](https://www.geograph.org.uk/photo/5697411) · [Snow on masonry ledges, p. 5](https://npgallery.nps.gov/GetAsset/bed38ac9-47b8-427d-9d22-4a4bd52496f0#page=5) · [Manhattan winter street photo collection, including parked vehicles](https://commons.wikimedia.org/wiki/Category:Snow_in_Manhattan,_New_York_City)
- The Atlanta Symphony holiday photograph shows shallow greenery along the stage front. The balcony installation at Shea's supplies the repeating garland and wreath spacing for our side wall. Use steady low bulbs below the picture in both house-light states. [Atlanta Symphony stage photograph, p. 10](https://pac.uga.edu/wp-content/uploads/2025/05/ASO_Messiah.pdf#page=10) · [Shea's installation](https://media.sheas.org/wp-content/uploads/2024/03/17143916/Sheas-Call-Board-Holidays-November-December-2024-FINAL.pdf#page=1)
- Cocoa at the seat and an audience sing-along have direct cinema precedents. The Santa visit, gift, PEPE–YEE snowball exchange, fireplace TV and poster changes come from the owner's chosen scope. Use the existing DGG performers and the TV, poster and signage faces already registered in the room. [Alamo holiday program and menu](https://www.boxofficepro.com/alamo-drafthouse-is-celebrating-the-season-with-a-holiday-menu-merch-and-programming/) · [DGG holiday emotes](https://wiki.destiny.gg/view/Christmas_Emotes_(disambiguation)) · [Owner decisions and local meme sources](XMAS-RESEARCH.md)

## Lobby placement

The fixed camera maps metres to the 1920 × 1080 stage with x = 900 + 60(u − v) and y = 350 + 30(u + v) − 73.485z. All pixel sizes below are at 1×. For standalone tree, gift and life pieces, foot depth is 1000 + round(100(u + v)). Wall, roof and sign pieces belong to their existing parent slices. The 1280 × 720 board includes the complete camera and a separate key.

| Item | Position and dimensions in tiles/metres | 1× stage size or anchor, depth and placement reason |
|---|---|---|
| A • bench-end tree | (12.72, 6.65), Ø0.42 × 1.62 tall. Stand 0.42 square, base z 0.015 | Approx. 36 × 128 px, tip (1264,811), depth 2937. The square ends 0.07 m inside the east edge, with 0.04 m between it and the bench footprint in v. Taller option. |
| B • ticket-end tree | (3.58, 8.61), Ø0.38 × 1.36 tall, base z 0.015 | 32 × 108 px, tip (598,615), depth 2219. Tucked west of the service windows behind the fixed front glazing. The glass and near-end booth trim may hide the gift. |
| Gifts | A (12.56,6.74), B (3.71,8.70), boxes 0.18 × 0.14 × 0.14 | About 19 × 20 px, foot depths 2930 / 2241. A visitor can put down the parcel from the aisle side. |
| Santa and observers | From (9.5,9.45) to A (12.19,6.95) via (10.015,8.275). To B (4.10,8.68) via (8.985,8.275), (6.945,8.215). Reverse to leave. Look spots A (11.68,7.18), B (4.66,8.63) | Native 28 × 50 px chatter. Feet sort at every step. Violet rings Ø0.32 m, about 27 × 14 px. B shares the overflow queue approach. During a busy queue the visit should yield there. |
| Snowball exchange | Near sidewalk u 3.42–6.20, v 9.29–10.14, z 0.055 for the outline | About 218 × 109 px. Two standing performers and a visible throw, east of the shelter, west of the outside talk ring. The lamp at v 10.30 and bus boarding lane at u 0.25–1.10 are clear. Keep ordinary walkers moving through between performances. |
| Near and far sidewalks, plowed curb | Near v 9.20–10.48, far v 13.66–16.30. Model covers visible length of u −9…20. Curb ridges v 10.50 and 13.55, width 0.13, z 0.07 | Across-walk vectors about 77 × 38 and 158 × 79 px. Ground depth. Split the near snow at the two roof footprints. Keep a little caught snow on the curb beyond each overhang. |
| Slush lanes | Road v 10.64–13.50, lane centres v 11.00 / 12.75, wheel marks ±0.29 m. Travelled surface z 0.012 | Road width projects 172 × 86 px. Preserve wet-dark tracks and neon pools between broken slush, under the wheels. |
| Outdoor fall and sheltered areas | Exterior air at the open sidewalk, road and far curb. Dry below u 7.2–11.8, v 9–10.2 (glass canopy), and u −0.17–2.90, v 9.08–10.21 (shelter). Dry public carpet outlined u 3.2–12.95, v 3.55–8.87; the rest of the building is also indoors | Exterior guide segments span z 0.37–1.46, about 13–16 px each. In production the roof catches the overhead layer. A foreground flake may pass **in front** of the building only where the depth mask allows it. |
| Canopy, marquee and shelter roof | Canopy 4.60 × 1.20, soffit z 2.055, top z 3.055. Shelter 3.07 × 1.13, top at 102/73.485 | Approx. 348 × 174 / 252 × 126 px top envelopes. Thin light-blue catch plates. Snow caps the frame and leaves the board fronts visible. |
| Roofs, billboards and sills | West roof u −5…−1.2, v −1…8.7, z 3.20. Tower u 6…16, v −5…−1, z 6.33. Annex u 15…17.5, v 0.5…6.5, z 0.79. Billboard top rails use the two manifest along-ranges. Sills at v 8.82, four columns and three elevations | Roof edge spans project at 60 horizontal and 30 vertical px/m along either floor axis. Billboard cap spans 234 / 162 px horizontally. Sills 0.58 m, 35 × 17 px, z about 0.99 / 1.74 / 2.49. Snow rests on horizontal lips, clear of the ad faces. |
| Awning lips and parked-car tops | Video v 9.09, u −4.82…−2.62; café v 7.78, u −7.45…−5.20; CABGE v 9.20, u −2.57…−1.38. Lip z about 0.49 / 0.65 / 0.68. Parked cars use the roof of their own vehicle mesh | Lip lengths project 132 / 135 / 71 px horizontally. A stationary car can carry a thicker roof cap than a moving sedan. Use its body and wheel contacts for placement. |
| Marquee and canopy bulbs | Three exposed sides of the same canopy, following top at z 3.075 and soffit fascia at 2.08. Each run 7 m | Front run 276 × 138 px, each return 72 × 36 px. Keep movable board lettering within its existing face. |
| Snack counter and tickets | Counter front u 5.6…11.6, v 4.63, z 0.39–0.47. Two 0.78 m ticket transoms at u 4.42, v 6.0 / 7.4, z 1.10 | Counter spans 360 px horizontally. Ticket runs span 47 px each. Mounted on fixed cabinetry above knee level, clear of service openings. |
| Screen garland and wreaths | Three current doors at u 4.8 / 8.2 / 11.2, v 0.09. Frame widths 1.60, tops z 2.035. Ø0.32 wreaths centred at z 2.235, v 0.10 | ~96 px frame span, ~19 × 25 px wreaths. Mount above the LED faces (top 145 world-z px) and beyond the swing. Pink = active. Two muted Ø0.38 guides at u 0.09, v 4 / 6.4 mark former doors only. Layout 3 placed the restroom there. |
| Entrance pair | Fixed glazed returns at (8.19,9.08) and (10.81,9.08), z 1.77, Ø0.34 | ~20 × 27 px each. Leave both active entrance leaves, posts and centre opening clear. |
| Shop window bulbs | Video u −4.69…−2.80, v 8.82, z 0.47; café −7.37…−5.28, 7.49, 0.67; corner bay −1.20…−0.18, 8.93, 0.69; CABGE −2.53…−1.80, 8.92, 0.70 | Top edges 113 / 125 / 61 / 44 px horizontally, each with a 0.20 m return. The four named windows are on the rendered west frontage. I used the separately framed NOODLES bay for “corner shop,” beside CABGE. |
| Staff hats and jannies | Cashiers u 3.45, v 7.4 / 6.0; clerks u 6.6 / 8.2 / 9.8, v 3.75; usher (5.3,3.8). Moppers visit (7,6.2), (10.2,7), (6.7,8.35), (11.9,5.6) | Label-only. Existing cap canvas 28 × 12, grip (14,10), atop the actor; penguin hat follows cpMOP's head. Marked examples at (663,626), (1167,659), (990,573), (1092,826). |
| TV, menu, marquee type | TV on partition behind snack counter, quad centred (1026,573), about 30 × 42 px across its stage bounds. Menu callout at (9.8,3.05,1.26); marquee front at v 10.2, letterboard centre (859,744) | Label-only. Fit the Yule log to the CRT face, specials to existing menu boards, one-liners to the 265 px-wide street face. Inherit each surface's crop and depth. |
| Portrait and J6 sticker | Portrait face centred (869,512), about 40 × 93 px, side wall near u 3.1, v 3.6. J6 card at stage (768,291), corridor end wall near u 0, v 2.2 | Label-only. Hat fits the existing portrait quad. Sticker is inside the existing 47 × 64 px card with its lower-corner clip. Page artwork stays attached to the original surfaces. |

### Clearance evidence

For each tree I passed its square footprint as an extra obstacle to the page's actual `guestRoute` function. From the entrance, all 14 destinations returned a path in both directions: the gift and look positions, bench, claw, queue entry, both ticket windows, all four dance spots and all three screen-door approaches. The gift routes above are the returned waypoints.

I also projected each cone and tested it against the full three door-sheet rectangles and 36 standing 28 × 50 px rectangles at cashier, service, bench, claw, jukebox, queue and talk-ring positions. Both final placements passed. An earlier bench-end position intersected a talker. In its revised position a janny at (11.9,5.6) can be partly hidden behind tree A in projection. B has a longer Santa visit behind the overflow line. The final lobby board traces the obscured B silhouette, both gift stops and Santa's routes over the fixed camera. The two editable trees retain their room depth.

## Auditorium placement

Layout 15 uses the same metre grid. Multiply the lobby camera's axis increments by 0.707107 and use origin (890,370). One metre of height projects to 51.96 stage px. The approved stage top is 43 world-z px, the front-floor elevation 24, and the corridor floor 0. The open cutaway's two visible supporting surfaces are the sconce wall and the return beyond the right curtain.

| Item | Layout position, size and z | 1× stage placement and reason |
|---|---|---|
| A • stage-right tree | (16.83,0.48), Ø0.64 × 1.50 m, floor z 24/73.485. Beyond the stage end at u 16.10 | ~38 × 88 px, tip (1584,642). Its leftmost pixel is 1564; the keyed picture ends at x 1479. Front edge of stand v 0.80, 0.50 m short of the nearest front-floor janny duty range. Covers a small piece of dark wall/floor beyond the speaker. Recommended. |
| B • corridor tree | (0.61,17.22), Ø0.36 × 1.12 m, z 0. Between poster centres v 16.15 and 18.25 | ~22 × 64 px, tip (185,690). Stand ends u 0.79, 0.06 m short of the runner edge at 0.85; entry centreline u 1.45. Covers a small patch of corridor baseboard. Less prominent in the room. |
| Garland and wall wreaths | Sconce-wall spans v 1.9–5.0 / 6.1–9.6 / 10.6–13.2, u 0.23; right return u 16.35–17.36, v 0.17. Garland z 4.03–4.25. Wreaths at v 3.42 / 7.85 / 11.9 and right-return u 16.84; z 3.60, Ø0.64 / 0.60 m | Horizontal runs 132 / 148 / 110 / 43 px, sag ~11 px. Wreaths ~27 × 36 px. Place outside the speaker and sconce positions. Pair garland and wreath silhouettes with gently lit bulbs in the later dim pass. |
| Stage bulbs | u 2.82–16.08, v 0.585, z 39/73.485 | 563 × 281 px along the sloped stage lip, below the film. Parent to the front face in both exposures. |
| Usher and janny hats | Usher walks the rear portal, aisle and row routes; sample (1.45,14.9). Front-floor mop points u 1.4 / 5.0 / 7.6 / 10.2 / 12.8 / 16.2, v 1.55, floor z 24/73.485 | Label-only. Cap art 28 × 12 before room scaling. Moving hat attaches to the actor, including Film-view duty positions. |
| Cocoa and sing-along | Example cup in row E at (9.3,8.7), floor z 96/73.485. Row G singer at (10.1,11.5), floor z 128/73.485 | Label anchors (915,657) / (831,704). Cocoa inherits the soda's 12 × 18 canvas and (6,16) grip. Keep singers seated for the pre-show cue. |
| Slides | Screen u 4.9244–13.8756, v 0, z 90–460 world-z px | Existing projected quad TL (1099,149), TR (1479,339), BR (1479,601), BL (1099,411). The holiday slides use this surface. Both projected tree silhouettes have zero intersection with the polygon. |

## Rain-to-snow inventory

The light loop, foreground weather, stills, depth pieces, actors and full-color state patches have separate owners in the renderer. Replacing only the high foreground video would leave rain moving behind the glass and splashing off the street.

| New Blender render | Winter output |
|---|---|
| Street plate, base, dry/phase-0 and full fallbacks, `light_loop` at 1×/2× | Recompute the snowy street, roofs, sign tops, sills, shelter, parked-car tops and slush. Derive the minimum base and complementary light phases together. Keep the bell, marquee spill and neon rhythm. Replace baked streaks, crowns, roof rain, moving gutter ripples and the old wet reflections. |
| `rain_fg.webm`, catch/light/height and occlusion maps | Snow foreground with the same camera and loop length. Particles behind glass, roofs or the interior matte stay clipped; the exposed canopy and shelter tops catch snow. Regenerate mist/catch maps for the new height where used. |
| Outdoor occluders, formerly wet highlights and their shadows | Recapture changed roof/glass/awning/street-furniture slices with snow caps and correct shadows. Brief 104 already baked most wet groups. Its one merged `wet_snack` sheet is an indoor light accent; retain after comparing to winter spill. |
| Parked and moving vehicle bodies, `roof_rain`, `spray`, `wake`, fallback `tyre_spray` | Parked cars take settled snow. Moving vehicles retain clear wheels/glass, existing sliced doors and lights, with thin roof residue. Replace animated roof impacts and water fans with light slush at wheel contact or an empty effect on packed snow. Use short broken tracks on the road. |
| `puddle_splash`, shelter drip and puddle rings | Substitute a small slush kick at the curb if retained. Remove continuous roof drips and circular puddle impacts from the snow pack, including fallback art. |
| `street_states` | Recut six apartment states, two neon dips, CABGE/NOODLES door patches, dog and both snarker patches where their source rectangles include winter pixels. Each affected patch must composite without a wet rectangular hole. |

| Page change (Claude) | Winter behavior |
|---|---|
| `#rain2`, base-video routing and fallback canvas `#rain` | Use snow variants for light, steady, downpour, curtains and deluge, progressing from sparse flakes to dense windblown snow. Map intensity, speed, gust and headlight response. Replace streaks, crowns and rain-only foreground routing, including loop-off and canvas fallbacks. |
| Extra mist, `wetfx`, puddles, street reflection and foot splash | Disable rain spray and ripple emitters. Keep dark wet reflection only in the tracked lanes; snow-cover masks suppress the mirrored chatter on white pavement. Keep the sidewalk beneath the canopy and shelter dry. |
| Umbrellas, gust flip, soaked arrivals and wet-floor sign | Retire the rain-open, wet, folded transition and inside-out routines for winter arrivals. Reuse up to four thawing boot prints from snowy arrivals. Count tracked-in slush for the wet-floor sign (five arrivals within 40 s, sign lasts 90 s). Shivering remains an emote gait. |
| Vehicle effects, shelter and street patches | Select winter slices/patches and suppress original rain fallbacks, including old tyre spray, roof drops, wakes, puddle gag and shelter drip. Preserve wheel/door/stop timing. |

| Keep as is | Reason |
|---|---|
| Both camera grids, pack scales, zoom, walker depth, 24 fps weather time base, traffic lanes and bus boarding | Winter art depends on those coordinates and clocks for registration. |
| Ticket and screen doors, bell, bulb chase, shop state timing, steam, pigeons and indoor activity | Their actions still fit the setting. Recut RGB where snow changes the pixels behind them. |
| Film/key, seats and aisle routes, light-state fade, emergency signs and moving door | Match new decoration layers to both existing house states. Keep the keyed polygon available throughout the fade. |

## Production estimate after layout approval

Single-GPU elapsed estimates below are planning allowances. The nearest local benchmark is Brief 104's 172-item production mix at 2–3 RTX 4090 GPU-hours. Winter changes more surfaces, vehicles and weather than that job did. The 5090 column assumes roughly 20–25% shorter rendering for the same work; no Christmas scene has been benchmarked. [Brief 104 production estimate](NOTES-104.md) · [Draft 15 two-state capture](NOTES-A02-moody-auditorium.md)

| Later work | RTX 4090 GPU-h | RTX 5090 GPU-h |
|---|---:|---:|
| Snowy lobby master, light cycle, foreground fall, changed depth and street/vehicle states | 3.0–5.5 | 2.4–4.4 |
| Lobby Christmas decorations, tree, gift, holdouts and depth crops | 0.35–0.8 | 0.28–0.65 |
| Auditorium Christmas layers in up and down states, soft contact shadows and edge masks | 0.4–1.0 | 0.32–0.8 |
| Hats for staff and penguins, cocoa, sack/gift and snowball sprites at both scales | 0.15–0.45 | 0.12–0.36 |
| Cheap full-loop draft, motion/flash/snow-mask tests and small production canary | 0.4–0.9 | 0.32–0.72 |
| **Total** | **4.3–8.65** | **3.44–6.93** |

RunPod listed $0.89/h for a 4090 and $1.39/h for a 5090 on 5 Dec 2026. Straight GPU time is about **$3.83–7.70** or **$4.78–9.63**, respectively. Allow roughly **$5–13** overall for billed startup, staging, short-lived storage and a retry. The later canary sets the actual rate and duration before the owner names a final cap. [RunPod Pod prices](https://www.runpod.io/pricing)

Local candidates are these two Workbench stills and small technical checks such as alpha/depth registration, screen-mask comparison, loop seams and sprite-anchor checks. Once the owner funds a production job, put its renderable drafts, canary and finals on RunPod, preferably where several workers can keep each GPU busy. Package and validate locally. The January removal is a normal pack swap.

## Decisions for the owner, after the pictures

- Lobby tree — A at the bench end (recommended), or B at the ticket end?
- Auditorium tree — A beside the stage (recommended), or B in the corridor?
- Door wreaths — Dress the three working screen doors and the entrance pair (recommended), or also put two wall wreaths at the former doors?

## Phase B files and verification

The local timing reservation was active. Blender 5.2.3 built the scenes on RunPod from the read-only lobby production scene and frame 1 of the auditorium’s approved production-15 source. The cloud worker verified the upload hashes before and after the renders. Both scenes passed the builder’s fixed-camera registration check before saving. Workbench could not load `libEGL.so.1` on the pod. Cycles reopened each saved blockout and rendered its flat object colors with six samples and ambient occlusion. Some existing light fixtures appear as bright disks in the fallback. The board annotations were applied locally on the CPU.

The returned archive matched its remote SHA-256. Both editable files decoded through the final Blender block and contain the Christmas collection, both named tree objects and the camera label anchors. I opened the two final PNGs, checked the dimensions and visually checked labels against the geometry.

| Local deliverable | Size | SHA-256 |
|---|---:|---|
| [Lobby board](xmas/blockout-xmas-lobby01.png) | 1280 × 720 | `a9104bd04c330f15b3421b04503ce13ac3b7e175c2aa1083d765cb0ee3c9aedf` |
| [Auditorium board](xmas/blockout-xmas-aud01.png) | 1920 × 1080 | `54c5e84702ca7da8f64da8796deb4121e926746bb1ce4ee76db88bf2874cefe7` |
| [Lobby scene](xmas/blockout_xmas_lobby01.blend) | 31,157,248 bytes | `5c3d8e559800ff3cf6084843d88fc26f67e41131710cecbc734eb650d5b00c07` |
| [Auditorium scene](xmas/blockout_xmas_aud01.blend) | 7,265,224 bytes | `78f316e97e0075adeabfb08abf5efe726e7fbf660e305074dfa2e0a2341bd76e` |

The source hashes are `bbefbf9cc4bf4b565ec64c83caa1f3fca2117cfa741159ae5e6706adf79cc6c9` for `lobby104/bundle104/bundle/pipe/scene.blend` and `58f010f56317ea656e641225b964d2720fce02f31c0d52b067064f7ac6cc9b71` for `aud-moody/roxy_cinema_moody04.blend`. The job 25 build, fallback and board scripts are in [build_blockout_xmas01.py](build_blockout_xmas01.py), [render_blockout_xmas01_cycles.py](render_blockout_xmas01_cycles.py) and [annotate_blockout_xmas01.py](annotate_blockout_xmas01.py).

## RunPod ledger • 5 Dec 2026

One pod ran at a time. Both used the existing cloud helper’s stock ranking, SSH provider and watchdog, with a temporary known-hosts file and ephemeral container storage.

| Pod | GPU and data center | Allocation to confirmed deletion | GPU rate | Estimated USD |
|---|---|---:|---:|---:|
| `1mam30f0m259lh` | A40 · EU-SE-1 | 0.92 min | $0.59/h | $0.0091 |
| `eec0jpp2rqxzwo` | RTX 4090 · EU-RO-1 | 2.68 min | $0.89/h | $0.0398 |

The first SSH launch timed out and cleanup deleted that pod. The second used a foreground command and returned both scenes and frames. RunPod confirmed **0 pods, 0 network volumes, $0/hour**. At 15:44 UTC the account balance showed a combined **$0.048350** charge, about **$0.05 of the $12 project cap**. The two per-pod amounts above use the elapsed times. RunPod’s hourly billing query had yet to publish an individual line for either pod.
