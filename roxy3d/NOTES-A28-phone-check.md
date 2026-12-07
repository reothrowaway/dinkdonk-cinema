# Phone Check · 7 Dec 2026

| 1. Auditorium today, dim phase | 2. Researched ImageGen draft | 3. Updated room |
|---|---|---|
| [![Christmas auditorium with real chat](phonecheck/01-auditorium-dim.png)](phonecheck/01-auditorium-dim.png) | [![Usher checking a row of phones](phonecheck/02-phone-check-imagegen.png)](phonecheck/02-phone-check-imagegen.png) | [![QA usher's beam lands on the second handset](phonecheck/03-phone-check-qa.png)](phonecheck/03-phone-check-qa.png) |

All three files are 1920 × 1080. Image 1 is the unedited page on `experimental/phone-check` at `df4b0d0c`. The isolated pages server on 18774 served `auditorium.html?everyone=1&relay=127.0.0.1:18775&director=0&bridge=0`. The relay received real DGG presence and messages. The page loaded layout 16 and its 2× art. At capture, 16 guests were seated, WebGL was active, and the stage reported `dim`, `lights-down` and `dim-done`. The capture recorded no page exceptions, console errors or HTTP errors.

## Follow-up 3 · Timing and sightlines

The revised 1920 × 1080 recording runs 25.27 seconds at 30 fps. All 758 frames decoded at 1280 × 720. Image 3 shows the second check, with two phones still lit. This take had 122 seated guests and received 113 real chat messages. [Full local recording](phonecheck/phone-check-event-3.mp4) · [Updated image 3](phonecheck/03-phone-check-qa.png)

The usher takes the entrance ramp when needed, then goes directly to two adjacent rows chosen for their short stair approach. He can also turn on the stairs after completing a visit. A pending check calls him in sooner at lights-down. Assigned visits and escorts retain their walker. In the recorded cold entry, the cue waited 12.83 seconds for the fade and usher, then spent 4.95 seconds on the wide approach with the event phones dark. The first beam hold came 2.41 seconds after the phones lit. From reveal through the return, the staged action lasted **15.41 seconds**.

The cast follows walking direction, then distance from the aisle within each row. In the first take the usher hid the nearest handset from the fixed camera. The revised blocking tests offsets along the stair against the projected handset positions and keeps the usher above the flanking backrests. The camera ramps into its usual easing over 0.85 seconds. At the final phone the torch lowers and fades to 24% while the guest rises above the seat, bows and straightens. The remaining return walk retains its chat clearance.

Each event phone is now a slightly tilted, dark-edged blue-white handset with a soft reflection toward the chin. Its 42 px sprite replaces the earlier 82 px glow and is baked at 2× for both renderers. In the independent 720p review, the handset screens measured 14–15 px wide and the hand light and first phone were about 150 px apart. The phones went dark by 9.75, 13.75 and 16.00 seconds, each with a separate 📵. The reviewer saw the final bow and recovery, a clear stair walk and an eased return to wide around 21 seconds. Chat stayed clear and all event props cleared.

The three settled-dim timing runs acknowledged the cue in 0.02–0.63 seconds. Each paired a ten-second dim baseline with the complete cue, including the wide approach, on the RTX 3050 in 1920 × 1080 headless Edge. The capped legs paced page animation callbacks. The uncapped leg disabled the frame limit. Real chat was on, cinema filters were off, and the process guard excluded Blender throughout each accepted run. The table gives average fps followed by p95, p99 and worst frame intervals in milliseconds.

| Period | 60 fps · fps / p95 / p99 / worst | 30 fps · fps / p95 / p99 / worst | Uncapped · fps / p95 / p99 / worst |
|---|---:|---:|---:|
| Settled dim | 59.9 / 17.2 / 18.5 / 34.4 | 30.0 / 33.9 / 34.2 / 43.6 | 458.6 / 3.0 / 3.9 / 11.6 |
| Full event including approach | 59.9 / 17.3 / 17.9 / 37.8 | 30.0 / 34.2 / 35.0 / 43.3 | 471.6 / 3.1 / 3.9 / 16.7 |
| Wide approach | 60.0 / 17.3 / 17.8 / 21.3 | 30.0 / 34.0 / 39.6 / 43.3 | 419.7 / 3.3 / 4.0 / 7.8 |
| Push-in | 60.0 / 17.4 / 17.7 / 17.9 | 30.0 / 33.8 / 34.4 / 35.8 | 420.1 / 3.2 / 4.4 / 16.7 |
| Held framing | 59.8 / 17.2 / 18.5 / 37.8 | 30.0 / 34.1 / 34.8 / 35.9 | 578.7 / 2.4 / 3.3 / 13.8 |
| Pullback and walk-away | 60.0 / 17.3 / 18.1 / 25.4 | 30.0 / 34.6 / 35.1 / 35.4 | 401.1 / 3.3 / 5.0 / 6.7 |

With Auto off, the QA panel showed “waiting for the usher” before the cue played. Auto completed with 122 seated guests and declined a repeat that dim. The three event phones went dark in order in both runs. Two Film cuts, one before the reveal and one after the first pocketed phone, cleared the cue within 250 ms. The latter started with zero carriers and removed all three loaned phones. Escape during the wide approach also canceled the cue and kept the camera wide. The room console and HTTP checks were clean. Claude’s portable QA OBS review of this revision is open.

## Follow-up 2 · Stream-size readability

The follow-up 2 recording opens wide, follows the checks and ends on the usher walking away. It runs 32.47 seconds at 1920 × 1080 and 30 fps. All 974 frames decoded at 1280 × 720. The recording had 121 seated guests and received 98 real chat messages. Claude's preceding QA OBS recording was reviewed at a higher reported occupancy. [Revised recording](phonecheck/phone-check-event-2.mp4)

The director now frames both rows and their aisle stops with its usual camera easing. It holds up to 3.2× through the checks, then returns to wide after the last phone. Reduced-motion mode keeps the wide view. Each event phone uses an 82 px baked glow with a 2× texture in the DOM and WebGL renderers. The usher favors phones a few seats into a row. A brighter cone ends in a warm spot on the handset, and the light at his hand and his cap stay visible at each stop. The 📵 float grew from 26 to 39 stage pixels. The final guest dips 10 stage pixels and tilts 12°. The bubble layout reserves space for the cast, the floats and the usher until he reaches the cross-aisle. He takes another 2.4 tiles along that aisle before accepting ordinary patrol work.

An independent reviewer watched decoded frames at 720p. The three bright phone faces measured 26–29 pixels across, excluding their halos. The center, right and left phones went dark by 14.5, 16.5 and 20.5 seconds. The reviewer could follow the hand light to each landing spot, read all three red floats, and see the last guest straighten by 21.4 seconds. Chat cleared the action and the return walk. The view was wide again by about 25 seconds, and the usher moved on without checking the same guests again.

Run event can take over an unassigned patrol between waypoints, including the return leg. Queued visits keep their place. An usher still in the tunnel or handling an assigned visit, guide or escort keeps the cue waiting. In the 30 fps run the cue started within 0.13 seconds. A separate busy-room run waited 62.5 seconds for the usher. The QA panel showed “Phone Check · waiting for the usher” during a cold lights-down entry, then “Playing Phone Check.” This panel run began with zero carriers. A Film command after the first phone went dark interrupted the cue and cleared all three borrowed phones within 250 ms.

With 121 seated guests, both the manual recording and an automatic lights-down entry completed in 27.2 seconds. Both reached 3.2×, extinguished three phones in order and returned to 1×. Auto declined a second check in the same dim. These runs and the film-cut test reported zero page exceptions, console errors or HTTP errors. Tests used headless Edge with real chat on 18775 and the QA pages on 18774.

**Frame timing.** Each run paired a settled, dim wide shot with the entire event in the same 1920 × 1080 room on the RTX 3050. The table shows average fps, then p95, p99 and worst frame interval in milliseconds. There were 120–121 seated guests. The harness paced animation callbacks for the 60 and 30 fps legs and removed the frame limit for the uncapped leg. Cinema filters were off. The baseline lasted 16 seconds at 60 and 10 seconds at 30 and uncapped. The process guard discarded attempts that overlapped Blender. These are page measurements. A stream-load OBS measurement of this revision remains open.

| Period | 60 fps · fps / p95 / p99 / worst | 30 fps · fps / p95 / p99 / worst | Uncapped · fps / p95 / p99 / worst |
|---|---:|---:|---:|
| Settled dim | 60.0 / 17.6 / 18.2 / 19.5 | 30.0 / 33.9 / 37.6 / 49.1 | 329.8 / 4.4 / 5.6 / 8.8 |
| Full event | 60.0 / 17.3 / 18.4 / 23.9 | 30.0 / 33.9 / 34.8 / 53.4 | 360.4 / 4.2 / 5.5 / 16.0 |
| Push-in | 60.0 / 17.4 / 17.6 / 18.2 | 30.0 / 33.9 / 43.5 / 53.4 | 295.7 / 5.2 / 7.2 / 9.0 |
| Hold | 60.0 / 17.3 / 18.4 / 23.9 | 30.0 / 33.8 / 35.0 / 46.4 | 387.5 / 3.9 / 5.2 / 16.0 |
| Return | 60.0 / 17.3 / 18.6 / 21.2 | 30.0 / 34.0 / 34.5 / 34.8 | 333.6 / 4.2 / 5.4 / 9.9 |

## Stage 2 QA result before follow-up 2

The Stage 2 screenshot and recording are in the local `standby-phonecheck/roxy3d/phonecheck/` review folder.

The original manual cue ran for 15.0 seconds with 121 seated guests. Its H.264 recording includes the lead-in and walk-away, runs for 17.77 seconds at 1920 × 1080 and 30 fps, and decoded through all 533 frames. [Original recording](phonecheck/phone-check-event.mp4)

The [Stage 1 review](phonecheck/review-1.md) supersedes the earlier proposal below. Both Auto and Run event light two or three phones, preferring carriers and lending phones to other awake guests when needed. The cast spans two adjacent rows within 4.5 tiles of the same stair aisle. The existing capped patrol usher walks at normal patrol pace and holds the existing lens and beam on each phone for about 1.8 seconds. Each guest pockets the phone and gets a small 📵 float. The last guest dips, then the usher lowers the torch and walks back. Each event screen uses the existing phone tile and one 72 × 72 baked glow drawn at 36 × 36, including in the WebGL renderer.

The scheduler waits for `dim-done`, an available patrol usher and a wide pre-feature view. It tries once successfully per lights-down outside the random pool. A named Run event works with Auto off and has the usual 90-second wait. The QA panel and screening room expose the event. During testing, continuous chatter initially kept the usher's queue full. The scheduler now also offers a waiting cue at the waypoint between duties. New visits stay queued through the sweep and return. The event owns the selected guests' phone timers until cleanup, removes loans, and applies the usual post-shush cooldown. Interval ices keeps its own crew walker.

**Real-chat checks.** Headless Edge used `?everyone=1`, the isolated room on 18774 and relay on 18775. With Auto off, the auditorium panel command progressed from waiting to playing to finished. On a separate dim entry, Auto completed in 15.0 seconds and declined an immediate repeat. Both runs showed 3 → 2 → 1 → 0 lit phones and released all three guests. Neither run produced a page exception, console error or HTTP error.

A third run began with zero phone carriers. Guests borrowed phones, the first phone went dark, then a panel Film command interrupted the sweep. Within 250 ms the room reported Film, the cue reported interrupted, and the borrowed phones and event floats were gone. The room's ordinary patrol beam remained available. This run also had a clean console.

**Frame timing.** The comparison measured the auditorium page at 1920 × 1080 in headless Edge on the RTX 3050 with real chat, the wide camera and cinema filters off. Each run paired 14.7–16 seconds of settled dim with a full event in the same room. The harness paced page animation callbacks for the 60 and 30 fps legs and removed the frame limit for the uncapped leg. Blender process checks ran throughout. A render interrupted the first uncapped attempt. The table uses the subsequent Blender-free run. These measurements cover page callbacks. The stream-load OBS and 4K playback test remains with Claude.

| Target and period | Frame intervals | Average fps | p95 ms | p99 ms | Worst ms |
|---|---:|---:|---:|---:|---:|
| 60 · settled | 959 | 60.0 | 17.4 | 18.0 | 19.0 |
| 60 · event | 900 | 60.0 | 17.2 | 18.7 | 32.5 |
| 30 · settled | 479 | 30.0 | 34.0 | 34.4 | 52.9 |
| 30 · event | 450 | 30.0 | 33.9 | 36.3 | 48.9 |
| Uncapped · settled | 6,350 | 432.2 | 3.8 | 6.1 | 12.1 |
| Uncapped · event | 6,323 | 421.5 | 4.4 | 6.0 | 16.5 |

**Playback review.** On the first take, chat overlapped the usher and the final dip was hard to distinguish at 720p. The QA build now reserves the beam, cast and floats in the existing bubble layout and gives the last guest a 6 px dip with an 8° tilt. On the final recording, an independent reviewer saw the right, left and middle phones go dark at roughly 4.9, 8.9 and 10.9 seconds. All three red symbols and beam endpoints were visible. The final guest straightened by 11.8 seconds. Opening chat cleared before the first check. Claude's portable QA OBS recording is the next review step.

Image 2 uses image 1 as the camera and lighting reference. The single generation was resized from 1672 × 941 to the delivery size. The warm beam and cool phones read separately. The guest pocketing the first phone is hard to pick out at the beam tip. In motion, align the tip with that lap and hold it there through the turn of the phone. Keep incoming chat bubbles on their ordinary queue.

## What the references changed

- The first lookup used the full suggestion verbatim in Google Images. Google returned a JavaScript challenge. The same wording in image search returned theater photos, followed by searches for the individual parts. [Exact Google Images query](https://www.google.com/search?tbm=isch&q=Phone+Check+%28Auditorium%29%3A+before+the+movie+starts%2C+a+few+phone+screens+light+up+in+the+dark.+The+usher+sweeps+the+rows+with+a+flashlight%2C+and+the+phones+go+dark+one+by+one.+A+little+%22silence+your+phones%22+gag+built+into+the+scene.)
- The usher-at-row photo gives the pose its slight lean from the aisle. Pasadena Playhouse instructs ushers to aim low. Give the nearby seat piping a warm ivory highlight and the closest cheek a trace of reflected light. Keep the beam narrow across the legroom. [Usher and seated audience](https://img.buzzfeed.com/buzzfeed-static/static/2023-03/7/22/asset/4cd88617593e/sub-buzz-1788-1678228545-2.jpg) · [Playhouse flashlight instructions, p. 2](https://friendsofthepasadenaplayhouse.org/uploads/8/1/7/0/81706730/dress_code_and_usher_duties_pph_may_2017.pdf#page=2)
- The museum's metal cinema torch supplies the barrel and lens shape. Use a pocket-sized version, carried low against the existing capped sprite. [Bill Douglas Cinema Museum, item 72077](https://www.bdcmuseum.org.uk/explore/item/72077/) · [Cincinnati Arts Association usher manual, flashlight guidance](https://www.cincinnatiarts.org/assets/doc/2019-CAA-Manual-for-all-Volunteer-Ushers-d9f022b92d.pdf#page=34)
- A phone held near the lap picks out the underside of one face. In the wide shot, use the shipped pale-blue phone tile and let its reflection disappear with it. Alamo's pre-feature phone PSA supplies the timing of the reminder. Here, the last guest quietly putting the phone away delivers the punch line. [Cinema audience phone photograph](https://cnalifestyle.channelnewsasia.com/entertainment/checking-phone-impulse-watching-tv-movie-462181) · [Alamo Drafthouse pre-feature PSA](https://www.youtube.com/watch?v=_1COD6IIcwI)

## Stage 1 proposal · When it runs

Choose **dim only**. In [the page](../auditorium.html), `autoPhase` enters dim at 90% download and enters film on a poll at least 10 seconds after detecting completion. Polls recur about two seconds after the preceding request finishes. A download first seen complete can give the usher roughly ten seconds, while a slow last 10% can give minutes. The panel can also hold dim indefinitely. Our manually cued frame was captured 7.8 seconds after the dim command, with the six-second fade settled. A typical automatic dwell was not measured. The normal usher starts entering four seconds after lights-down and still has to walk in. A short dim may legitimately pass without a check.

| Cue time | Action |
|---|---|
| 0–2 s | At a free patrol waypoint, pick one occupied row and a short, reachable aisle approach. Two or three awake guests with phones make the cast. Keep any already lit. If needed for a manual cue, the selected phone carriers raise theirs about half a second apart. |
| 2–4 s | The capped usher takes the last steps to the row end via the main or right stair aisle and turns. The lens travels from the tread to the first guest's lap. Start the sweep on arrival. Skip approaches that cannot fit. |
| 4–8 s | Sweep near to far. At each lap, pause about 0.4 s. The guest tilts the screen edge-on, its light contracts, then the phone disappears behind the seat. Leave about a second between replies. The last guest gives one small sheepish dip. Reduced motion uses discrete light holds and a stationary last guest. |
| 8–10 s | Lower the torch to the tread, release the row, and resume the existing patrol from that aisle. Give checked phones their normal post-shush cooldown so they stay pocketed through the beat. |

**Start and interruption rules.** Check the auditorium route, active/visible source, `phase === 'dim'`, actual house lights down, pre-show screen on Auto, and a wide camera. Require two reachable active, seated, awake phone carriers in one row. Skip departing, escorted and shush-assigned guests. Require a present, free patrol usher with no guide, shush, kick visit, escort or queued duty. Honor the existing event lock and hall-activity guards, including ices, intermission, discussion, house-out, screen shots, screen push, follow, pending follow and outro. Keep phase/camera/visibility checks live. If film starts, a guest leaves or a staff duty intervenes, release the cast and beam immediately. Restore timer ownership and the usher's route without clearing queued work.

**Auto** gets one successful check per dim entry. Try at a free patrol waypoint while the window is open, ahead of the ordinary 3–6 minute event timer. Require two already-visible phones, allow a third, and quietly skip if the house never qualifies. **Run event** uses the auditorium's named request even with Auto off. It may raise the existing phones of two or three eligible carriers. Honor the standard 90-second wait, 500 ms retry and request-ID deduplication. Never hold the film for either path.

| Panel field | Copy |
|---|---|
| What it does | An usher sweeps a row with a flashlight, and guests quietly pocket their phones one by one. |
| What it needs | Lights down before the film, a wide shot, a free usher and two seated phone carriers in one row. Auto waits for two lit screens. |

## Stage 1 proposal · Implementation and checks

Use the [house event scheduler](../concepts/cinema-mods/preshow/house-events.js) and the existing patrol's aisle geometry, lens, gradient polygon and oval pool in `updateBeam`. Own the cast's `phoneT` only during the cue. Avoid triggering `noteMessage`, shush or kick logic to stage it. The [shipped auditorium items](../shared/auditorium-items.js) already include the Blender phone tile. Draw its tilt and small underglow locally in both the WebGL guest path and DOM fallback. The one new modeled detail proposed is a small editable torch barrel aligned to the current lens on the existing usher. Stage 2 supplies its room-lit sprite and checks the fit against image 2 at stream size.

Expected incremental work is one retargeted beam and up to three small phone draws. Reuse the current beam layer and skip effect updates while idle. Measure baseline versus candidate with the same room settings, comparable real-chat occupancy, full resolution, both rooms loaded and the owner's OBS recording / hardware-decoded 4K playback load. Run 60 fps, 30 fps and uncapped. Separate settled wide, active sweep, lights-down/up fades, and repeated wide/close moves during fades. Include a fade-overlap case with an available usher and an interrupted cue at lights-up. Report frame count, p95/p99 and worst frame time, OBS missed/skipped frames, and GPU memory. Review the full event recording for row occlusion, first-phone extinction, chat readability, and the handoff to film.

STATUS: REVIEW
