# Phone Check · Stage 1 · 7 Dec 2026

| 1. Auditorium today, dim phase | 2. Researched ImageGen draft | 3. Updated room |
|---|---|---|
| [![Christmas auditorium with real chat](phonecheck/01-auditorium-dim.png)](phonecheck/01-auditorium-dim.png) | [![Usher checking a row of phones](phonecheck/02-phone-check-imagegen.png)](phonecheck/02-phone-check-imagegen.png) | Reserved for Stage 2 after review. |

Both files are 1920 × 1080. Image 1 is the unedited page on `experimental/phone-check` at `df4b0d0c`. The isolated pages server on 18774 served `auditorium.html?everyone=1&relay=127.0.0.1:18775&director=0&bridge=0`. The relay received real DGG presence and messages. The page loaded layout 16 and its 2× art. At capture, 16 guests were seated, WebGL was active, and the stage reported `dim`, `lights-down` and `dim-done`. The capture recorded no page exceptions, console errors or HTTP errors.

Image 2 uses image 1 as the camera and lighting reference. The single generation was resized from 1672 × 941 to the delivery size. The warm beam and cool phones read separately. The guest pocketing the first phone is hard to pick out at the beam tip. In motion, align the tip with that lap and hold it there through the turn of the phone. Keep incoming chat bubbles on their ordinary queue.

## What the references changed

- The first lookup used the full suggestion verbatim in Google Images. Google returned a JavaScript challenge. The same wording in image search returned theater photos, followed by searches for the individual parts. [Exact Google Images query](https://www.google.com/search?tbm=isch&q=Phone+Check+%28Auditorium%29%3A+before+the+movie+starts%2C+a+few+phone+screens+light+up+in+the+dark.+The+usher+sweeps+the+rows+with+a+flashlight%2C+and+the+phones+go+dark+one+by+one.+A+little+%22silence+your+phones%22+gag+built+into+the+scene.)
- The usher-at-row photo gives the pose its slight lean from the aisle. Pasadena Playhouse instructs ushers to aim low. Give the nearby seat piping a warm ivory highlight and the closest cheek a trace of reflected light. Keep the beam narrow across the legroom. [Usher and seated audience](https://img.buzzfeed.com/buzzfeed-static/static/2023-03/7/22/asset/4cd88617593e/sub-buzz-1788-1678228545-2.jpg) · [Playhouse flashlight instructions, p. 2](https://friendsofthepasadenaplayhouse.org/uploads/8/1/7/0/81706730/dress_code_and_usher_duties_pph_may_2017.pdf#page=2)
- The museum's metal cinema torch supplies the barrel and lens shape. Use a pocket-sized version, carried low against the existing capped sprite. [Bill Douglas Cinema Museum, item 72077](https://www.bdcmuseum.org.uk/explore/item/72077/) · [Cincinnati Arts Association usher manual, flashlight guidance](https://www.cincinnatiarts.org/assets/doc/2019-CAA-Manual-for-all-Volunteer-Ushers-d9f022b92d.pdf#page=34)
- A phone held near the lap picks out the underside of one face. In the wide shot, use the shipped pale-blue phone tile and let its reflection disappear with it. Alamo's pre-feature phone PSA supplies the timing of the reminder. Here, the last guest quietly putting the phone away delivers the punch line. [Cinema audience phone photograph](https://cnalifestyle.channelnewsasia.com/entertainment/checking-phone-impulse-watching-tv-movie-462181) · [Alamo Drafthouse pre-feature PSA](https://www.youtube.com/watch?v=_1COD6IIcwI)

## When it runs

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

## Stage 2 implementation and checks

Use the [house event scheduler](../concepts/cinema-mods/preshow/house-events.js) and the existing patrol's aisle geometry, lens, gradient polygon and oval pool in `updateBeam`. Own the cast's `phoneT` only during the cue. Avoid triggering `noteMessage`, shush or kick logic to stage it. The [shipped auditorium items](../shared/auditorium-items.js) already include the Blender phone tile. Draw its tilt and small underglow locally in both the WebGL guest path and DOM fallback. The one new modeled detail proposed is a small editable torch barrel aligned to the current lens on the existing usher. Stage 2 supplies its room-lit sprite and checks the fit against image 2 at stream size.

Expected incremental work is one retargeted beam and up to three small phone draws. Reuse the current beam layer and skip effect updates while idle. Measure baseline versus candidate with the same room settings, comparable real-chat occupancy, full resolution, both rooms loaded and the owner's OBS recording / hardware-decoded 4K playback load. Run 60 fps, 30 fps and uncapped. Separate settled wide, active sweep, lights-down/up fades, and repeated wide/close moves during fades. Include a fade-overlap case with an available usher and an interrupted cue at lights-up. Report frame count, p95/p99 and worst frame time, OBS missed/skipped frames, and GPU memory. Review the full event recording for row occlusion, first-phone extinction, chat readability, and the handoff to film.

STATUS: REVIEW
