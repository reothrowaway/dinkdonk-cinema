# Job 59 · Cinema parity review · 17 Dec 2026

**Hold for review.** The 3D page runs both rooms. Several motion layers are absent and some show casts disappear into scenery. [Implementation notes and estimates](../../NOTES-59-threejs-checklist.md) · [15 full clips](clips/) · [Original inventory](../../THREEJS-PARITY-LOBBY.md)

The comparison uses experimental/threejs-world at 00464b2c plus the uncommitted changes from this job. Live refers to the unchanged lobby.html and auditorium.html on the isolated server. Decision 10 supersedes the older plate projection requirement. Room comparisons use the normal directed camera, not fly shots.

**Reading the table** — same means no material difference found in the named behavior or the sampled action. Different means a visible or implementation gap. Missing means the named element or principal animation is absent. A pair illustrates the row, sometimes only its setting. For rare reactions and transport rules I label the code-only evidence. A still cannot verify a clock. Chats, actors and random follow targets differ between runs.

The two pages received real DGG messages with everyone=1. The references were captured separately at 1920×1080 with the same room settings and the director off for manual tests. All 15 released events reached finished on both sides. The linked silent H.264 clips cover the 3D cue through completion. Headless frames are spaced by capture timestamp and held at 24 fps for playback. The paired event PNGs preserve selected JPEG captures at full dimensions. Times indicate the selected 3D frame. See the clips for motion. Independent review is pending.



## A · Room

| ID | Check | Result | Evidence | Findings |
|---|---|---|---|---|
| A1 | Base and framing | different | [Live](../progress/59-04-lobby-live.png) / [3D](../progress/59-03-lobby-3d.png) · [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) | Same winter building and isometric composition. Roof color, sign contrast, shadows and close detail differ in the mesh render. Decision 10 supersedes projection. |
| A2 | Six-second light cycle | missing | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Static lighting survives. No 48-phase additive cycle on the room surfaces. A still shows the affected area only. |
| A3 | Depth and occlusion | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) · [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) | Geometry replaces 41 masks. Cards can intersect the entrance and front trim, especially when zoomed. |
| A4 | Canopy and glass | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) · [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) | The camera fade reaches the low-opacity state. Glass edges and sorting through people differ with the real panes. |
| A5 | Front leaves | same | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Both current pages disable FRONT. Neither shows the old hinged pair in this configuration. |
| A6 | Screen, WC and stall doors | different | [Live](../progress/59-55-infinity-foyer-live.png) / [3D](../progress/59-54-infinity-foyer-3d.png) · [Live](../progress/59-61-restroom-gag-live.png) / [3D](../progress/59-60-restroom-gag-3d.png) | Hinges follow sheet frames, including the separate incident clock after the fix. The open view differs. Checked the other hinge bindings in code, not each opening. |
| A7 | Snow and icicles | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Both have winter actors and no rain. Snow is sparser against the 3D street. |
| A8 | Searchlights | missing | [Live](../progress/59-04-lobby-live.png) / [3D](../progress/59-03-lobby-3d.png) | The live sky drawing has no corresponding beam pass from the 3D roof lamps. |
| A9 | Guest lighting and dry winter | same | [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) | Shared light-map lookup feeds the guest tint. No rain reflections, splashes or umbrellas. Did not sample all nine zones individually. |
| A10 | Thirteen filters | same | [Live](../progress/59-10-filter-live.png) / [3D](../progress/59-9-filter-3d.png) · [Live](../progress/59-32-key-live.png) / [3D](../progress/59-31-key-3d.png) | Shared page-look presets, strengths and 30 s clock. Manual #10 shown separately in each room. This is still a page filter, not the proposed single shader. All 13 lobby selections reached the stage with the hall off. |
| A11 | Loading reveal | same | [Live](../progress/59-02-loading-live.png) / [3D](../progress/59-01-loading-3d.png) · [Live](../progress/59-04-lobby-live.png) / [3D](../progress/59-03-lobby-3d.png) | Both covered scene setup with the loading card and revealed a populated room. Compared fresh starts. |

## B · Props and signs

| ID | Check | Result | Evidence | Findings |
|---|---|---|---|---|
| B1 | Marquee | different | [Live](../progress/59-57-glyph-cascade-live.png) / [3D](../progress/59-56-glyph-cascade-3d.png) · [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Lines and house text render. The mesh does not play the full bulb chase. |
| B2 | Jukebox and TV spill | missing | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) · [Live](../progress/59-53-mirrorball-live.png) / [3D](../progress/59-52-mirrorball-3d.png) | Crowd and dance spots remain. The cycling tube and glow layers are missing. |
| B3 | TV programming | same | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | The shared show clock and three-scenery television path carry the Yule log and news. No deliberate combo or exact fifth-minute comparison. |
| B4 | Claw game | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Play and plush outcome logic remain. The four-frame chase is absent. Did not force a win. |
| B5 | Dear Leader | different | [Live](../progress/59-14-poll-live.png) / [3D](../progress/59-13-poll-3d.png) | The poster is in place. The frame, lighting and surface differ at poll zoom. |
| B6 | Poll and projector | different | [Live](../progress/59-12-unroll-live.png) / [3D](../progress/59-11-unroll-3d.png) · [Live](../progress/59-14-poll-live.png) / [3D](../progress/59-13-poll-3d.png) · [Live](../progress/59-16-strip-live.png) / [3D](../progress/59-15-strip-3d.png) · [Live](../progress/59-18-scroll-live.png) / [3D](../progress/59-17-scroll-3d.png) | Screen deploys on the shared 2.6 s clock. Open and Zoom worked. After repair the moving strip shows all eight titles and wraps. Titles, spacing, glow and highlights still differ. Watch spots and zoom limit checked in source. |
| B7 | LEDs, posters, restroom sign | different | [Live](../progress/59-14-poll-live.png) / [3D](../progress/59-13-poll-3d.png) · [Live](../progress/59-61-restroom-gag-live.png) / [3D](../progress/59-60-restroom-gag-3d.png) | LED lettering, poster faces and vacancy state have bindings. Missing animated poster bulbs. Occupancy changes were not individually isolated. |
| B8 | Prop loops | missing | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | No equivalent full set of popcorn, menu, soda and TICKETS animations. The old arcade is already replaced by the claw in the reference. |
| B9 | Winter menus | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | The two menu layers alternate on the model. The set of 22 placements is incomplete. Register B remains closed. |

## C · People and street life

| ID | Check | Result | Evidence | Findings |
|---|---|---|---|---|
| C1 | Walkers | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) · [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) | Real chat, shared route and status code, same stage sizes. Upright faces read well. At the front, depth can cut faces. Magnified cards now sample near source texel centers. |
| C2 | Bubbles and names | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) · [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) | Shared HTML bubble timing, modes and styles. Names and bubbles sometimes overlap other faces. Different position and depth treatment of names. |
| C3 | Staff | same | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) · [Live](../progress/59-14-poll-live.png) / [3D](../progress/59-13-poll-3d.png) | Same two cashier and three clerk definitions, usher and hats. Positions follow the same winter staffing rules. Not all on duty at once. |
| C4 | Mop crew and cat | same | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Same spot selection, moderator and clock-off rules, cat cycle and Christmas offsets. Source comparison for the ten-minute changeover. |
| C5 | Special visitors | different | [Live](../progress/59-65-aristortle-live.png) / [3D](../progress/59-64-aristortle-3d.png) · [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Aristortle was directed. The gnome has its own card. Golden WEOW and canvasser arrivals are conditional. The bus and aura are not visually certified. |
| C6 | Traffic | different | [Live](../progress/59-65-aristortle-live.png) / [3D](../progress/59-64-aristortle-3d.png) · [Live](../progress/59-04-lobby-live.png) / [3D](../progress/59-03-lobby-3d.png) | Traffic follows the street, including passenger and impact logic. Meshes, lights, markings and rider intersections differ from sheet variants. No police combo forced. |
| C7 | Neighborhood | different | [Live](../progress/59-04-lobby-live.png) / [3D](../progress/59-03-lobby-3d.png) · [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Window and neon overlays, birds, footprints and street actors have paths. Steam and window flicker lack a matching animated pass. Did not wait a full wall-clock cycle. |
| C8 | Holiday actors | different | [Live](../progress/59-04-lobby-live.png) / [3D](../progress/59-03-lobby-3d.png) · [Live](../progress/59-59-yee-vs-pepe-live.png) / [3D](../progress/59-58-yee-vs-pepe-3d.png) | Tree, roof, snowman and train use winter actors and adjusted spots. Snowball cue tested. Relative depth differs. Gift run and every rare gag were not observed end to end. |
| C9 | Chat combos | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Shared rules and jump duration. Stage effects now visible at the directed view, without independent world placement. No controlled combo. The pair is context only. |
| C10 | Floating reactions | different | [Live](../progress/59-63-quickdraw-live.png) / [3D](../progress/59-62-quickdraw-3d.png) · [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | Float queue and directed FX are present. Placement and coverage differ around bodies. Rare strings were not all observed. |
| C11 | Small interactions | different | [Live](../progress/59-61-restroom-gag-live.png) / [3D](../progress/59-60-restroom-gag-3d.png) · [Live](../progress/59-14-poll-live.png) / [3D](../progress/59-13-poll-3d.png) | Entry spill, prints, sign, ticket, gait and shout code present. Sink and dryer detail and five-entry trigger were not isolated. Old arcade is out of the active scene. |

## D · Director and controls

| ID | Check | Result | Evidence | Findings |
|---|---|---|---|---|
| D1 | Director | same | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) · [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) · [Live](../progress/59-61-restroom-gag-live.png) / [3D](../progress/59-60-restroom-gag-3d.png) | Wide, 3× random follow, return and event framing worked. Shared springs, intervals, keys and peek logic checked in code. Did not test every shortcut. |
| D2 | Nine released shows | different | [Live](../progress/59-57-glyph-cascade-live.png) / [3D](../progress/59-56-glyph-cascade-3d.png) · [Live](../progress/59-67-marquee-photo-live.png) / [3D](../progress/59-66-marquee-photo-3d.png) | All nine ran from the panel. See individual clips below. Remaining depth and crowding issues prevent a parity pass. |
| D3 | Reeducation | different | [Live](../progress/59-6-crowd-live.png) / [3D](../progress/59-5-crowd-3d.png) | The burst layer can now show at the directed camera. The mesh path skips the live HTML body treatment. No eligible wearer at the check. Context only. |
| D4 | Panel commands | same | [Live](../progress/59-8-close-live.png) / [3D](../progress/59-7-close-3d.png) · [Live](../progress/59-14-poll-live.png) / [3D](../progress/59-13-poll-3d.png) · [Live](../progress/59-20-hall-live.png) / [3D](../progress/59-19-hall-3d.png) | Both pages accept director, wide, random, zoom, poll commands, settings, cues and room changes. Remaining handlers inspected only. No injected chat, removals or resets. |
| D5 | Room state and controls | same | State / source | Both room cards reported in /ctl/state. Auto false checked on the actual room control and server before each 3D cue. Same 1.5 s reporting loop. |
| D6 | Frame cap | same | State / source | Both simulation windows reported 30 at startup. Same fps-cap.js with 60 and URL override. No rate measurements. The 60 override and opt-out with fps=0 also reported their specified values. |
| D7 | Fallback | same | State / source | Deliberate WebGL loss returned to [the live lobby](../progress/59-39-recovery.png) with everyone=1. [Explicit glroom=0](../progress/59-40-optout.png) preserved the opt-out and fps=0. |
| D8 | Shared rooms | same | State / source | Lobby advertises peek,vote,timedstall and hall advertises vote. Local control and state verified. Snapshot, gating and vote-follow rules compared in code only. Hosted and LAN transport untested. |

## Auditorium

| ID | Check | Result | Evidence | Findings |
|---|---|---|---|---|
| H1 | Seating and queue | different | [Live](../progress/59-20-hall-live.png) / [3D](../progress/59-19-hall-3d.png) · [Live](../progress/59-22-seat-live.png) / [3D](../progress/59-37-seat-fixed.png) | The same 135-seat map reached 117 occupied in each original run. Queue lengths vary with real chat. Faces, glasses and seat-back clipping differ when close. |
| H2 | Lights | different | [Live](../progress/59-26-dim-live.png) / [3D](../progress/59-25-dim-3d.png) · [Live](../progress/59-28-dark-live.png) / [3D](../progress/59-27-dark-3d.png) · [Live](../progress/59-34-rising-live.png) / [3D](../progress/59-33-rising-3d.png) · [Live](../progress/59-36-up-live.png) / [3D](../progress/59-35-up-3d.png) | Lights dimmed, held and came back. Illumination on the side wall, people and floor differs in the mesh room. |
| H3 | Film opening | different | [Live](../progress/59-30-film-live.png) / [3D](../progress/59-29-film-3d.png) · [Live](../progress/59-32-key-live.png) / [3D](../progress/59-31-key-3d.png) | The live film screen stays green for keying. A striped background shows through the 3D alpha opening, also with #10 selected. No OBS composite tested. |
| H4 | Six released shows | different | [Live](../progress/59-69-aisle-vendor-live.png) / [3D](../progress/59-68-aisle-vendor-3d.png) · [Live](../progress/59-73-beach-ball-live.png) / [3D](../progress/59-72-beach-ball-3d.png) | All six cues finished. Small props and walkers compete with occupied seats and speech bubbles. See table below. |
| H5 | Jannies | same | [Live](../progress/59-20-hall-live.png) / [3D](../progress/59-19-hall-3d.png) · [Live](../progress/59-36-up-live.png) / [3D](../progress/59-35-up-3d.png) | Both runs reported mop staff in automatic front duty configuration. Counts change with time and attendance. Full cleaning cycle unverified. Two idle attendants were located at (1405,637) and (584,685) during the final 3D seat check. |
| H6 | Usher | different | [Live](../progress/59-77-phone-check-live.png) / [3D](../progress/59-76-phone-check-3d.png) · [Live](../progress/59-20-hall-live.png) / [3D](../progress/59-19-hall-3d.png) | Aisle motion and flashlight response present. The beam reads more easily than the usher between heads. |
| H7 | Pre-show | different | [Live](../progress/59-20-hall-live.png) / [3D](../progress/59-19-hall-3d.png) · [Live](../progress/59-24-break-live.png) / [3D](../progress/59-23-break-3d.png) · [Live](../progress/59-28-dark-live.png) / [3D](../progress/59-27-dark-3d.png) | Seating message, intermission countdown and dark phase work. Text contrast and surround differ. No timed end-to-end schedule or downloaded trailer. |

## Lobby shows

| Full clip | Action | Frames | 1080p readability |
|---|---|---|---|
| [black-hole](clips/black-hole.mp4) | different | [Live](../progress/59-51-black-hole-live.png) / [3D](../progress/59-50-black-hole-3d.png) · 11.8 s | The ring reads beside the restroom sign. Near edge still crosses the curb and loses part of the halo. Small shrinking bodies disappear into it quickly. |
| [mirrorball](clips/mirrorball.mp4) | different | [Live](../progress/59-53-mirrorball-live.png) / [3D](../progress/59-52-mirrorball-3d.png) · 13.2 s | Ball is obvious. Dancers bunch up behind the kiosk and chatter labels hide feet. |
| [infinity-foyer](clips/infinity-foyer.mp4) | different | [Live](../progress/59-55-infinity-foyer-live.png) / [3D](../progress/59-54-infinity-foyer-3d.png) · 9.6 s | Screen 3 opens. The diminishing row of faces is clear. Echo edges show speckling and the black opening differs. |
| [glyph-cascade](clips/glyph-cascade.mp4) | different | [Live](../progress/59-57-glyph-cascade-live.png) / [3D](../progress/59-56-glyph-cascade-3d.png) · 14.1 s | The carriers now have legible letters on posts. Faces and feet are harder to separate near the front rail. |
| [yee-vs-pepe](clips/yee-vs-pepe.mp4) | different | [Live](../progress/59-59-yee-vs-pepe-live.png) / [3D](../progress/59-58-yee-vs-pepe-3d.png) · 15.9 s | Two sides at the snowy entrance. The flying snowball and end banner read. Name tags can cover the thrower. |
| [restroom-gag](clips/restroom-gag.mp4) | different | [Live](../progress/59-61-restroom-gag-live.png) / [3D](../progress/59-60-restroom-gag-3d.png) · 25.7 s | The heart locates the occupied cubicle. Tall partitions hide most of the participants. |
| [quickdraw](clips/quickdraw.mp4) | different | [Live](../progress/59-63-quickdraw-live.png) / [3D](../progress/59-62-quickdraw-3d.png) · 7.2 s | The badge and airborne paper read. The two players merge with the crowd behind the canopy. Weak face-off. |
| [aristortle](clips/aristortle.mp4) | different | [Live](../progress/59-65-aristortle-live.png) / [3D](../progress/59-64-aristortle-3d.png) · 22.3 s | Vehicle and curb action stand out. The moving crowd and traffic make the actual impact easy to miss. |
| [marquee-photo](clips/marquee-photo.mp4) | different | [Live](../progress/59-67-marquee-photo-live.png) / [3D](../progress/59-66-marquee-photo-3d.png) · 14.7 s | The camera and raised print now show a frozen face. The other half looks empty in this take. Passersby cross the subjects. |

## Auditorium shows

| Full clip | Action | Frames | 1080p readability |
|---|---|---|---|
| [aisle-vendor](clips/aisle-vendor.mp4) | different | [Live](../progress/59-69-aisle-vendor-live.png) / [3D](../progress/59-68-aisle-vendor-3d.png) · 21.8 s | Cross-aisle speech sells the bit. The vendor is small and bubbles can cover the tray. |
| [popcorn-pass](clips/popcorn-pass.mp4) | different | [Live](../progress/59-71-popcorn-pass-live.png) / [3D](../progress/59-70-popcorn-pass-3d.png) · 6.5 s | Central handoff is traceable when watching the bucket. Other buckets and chat compete with the receiver. |
| [beach-ball](clips/beach-ball.mp4) | same | [Live](../progress/59-73-beach-ball-live.png) / [3D](../progress/59-72-beach-ball-3d.png) · 11.4 s | Striped ball travels above the seat backs. Followable at 1080p. Individual taps are much smaller. |
| [interval-ices](clips/interval-ices.mp4) | different | [Live](../progress/59-75-interval-ices-live.png) / [3D](../progress/59-74-interval-ices-3d.png) · 25.3 s | Cup and spoon show up. Tray overlaps the left aisle rail and staff. |
| [phone-check](clips/phone-check.mp4) | same | [Live](../progress/59-77-phone-check-live.png) / [3D](../progress/59-76-phone-check-3d.png) · 9.5 s | The bright beam and phone give a clear target. The usher disappears behind heads for part of the walk. |
| [popcorn-run](clips/popcorn-run.mp4) | different | [Live](../progress/59-79-popcorn-run-live.png) / [3D](../progress/59-78-popcorn-run-3d.png) · 39.8 s | At wide dark framing the runner blends into the rows and is hard to track into the corridor. |
