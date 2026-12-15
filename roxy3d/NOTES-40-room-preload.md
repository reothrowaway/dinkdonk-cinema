# Job 40 · Reveal a finished room · 15 Dec 2026

Branch `experimental/room-preload`, starting at `0129b11c`. The owner clarified on 15 Dec that a fresh source should never show art filling in from the top. Each page now starts black, holds its own opaque cover, then fades it away once over 550 ms. Both live-named pages **in this worktree** and their QA copies use the new `shared/room-loading.js`. No changes to the established shared modules, control, server, bridge or renderer.

## Watch a fresh load

Portable QA OBS, 1920×1080 H.264, 30 fps. The clips keep the lead-in before URL assignment and about five seconds of the revealed room. The chat is real. Read across to compare the two choices.

| Room | Default marquee | Plain black |
| --- | --- | --- |
| Lobby | [Card to lobby](NOTES-40-evidence/lobby-card.mp4) | [Black to lobby](NOTES-40-evidence/lobby-black.mp4) |
| Auditorium | [Card to auditorium](NOTES-40-evidence/auditorium-card.mp4) | [Black to auditorium](NOTES-40-evidence/auditorium-black.mp4) |

Use `?everyone=1` or `?everyone=1&loading=black`. Add `&loading=0` instead to bypass the cover, or `&loadingdemo=62` to hold a card. `&xmas=0` removes the holly and uses the rainy lobby and draft 15. The default snowy lobby and draft 16 use the Christmas card. `&glroom=0` selects HTML. `&preload=1` separately enables experimental warming of the other room. It defaults off.

## Design

I studied the Anything Else club's `club/loading.js` for the progress rail, status, moving character, demo and timeout. The Google Images requests for “loading screen”, “preload”, “late 90s cinema marquee” and “arcade attract screen” were inaccessible here. I used image search results instead. The useful references were a [centered progress display](https://id.pinterest.com/pin/3237030969255204/), [1990s cinema signage](https://pikabu.ru/story/interesnyie_fotografii_90_kh_chast_105_12013397), [arcade attract screens](https://www.inverse.com/article/5193-how-the-f-b-i-made-winners-don-t-use-drugs-the-arcade-motto-of-the-90s) and [striped cinema popcorn](https://www.berlin.de/ba-steglitz-zehlendorf/aktuelles/pressemitteilungen/2025/pressemitteilung.1601237.php).

The marquee redraws the cinema name in pink and cyan. A pixel popcorn carton hops along the segments. The card uses inline graphics and system text so it needs no separate art request. Both covers sit outside the filtered stage. The card follows the same centered 1920×1080 fit as its room. Progress comes from actual milestones and completed resource names. It measures steps, not transferred bytes. A stuck source asks for a reload after two minutes.

[ImageGen design draft](NOTES-40-evidence/draft.png) · [Built lobby at 62%](NOTES-40-evidence/lobby.jpg) · [Built auditorium at 37%](NOTES-40-evidence/auditorium.jpg)

## Opus review follow-up · 15 Dec 2026

I took the spacing, filter isolation and motion feedback. Moving ONK 27 units left leaves a 46-unit D–O gap. Both Ns now end at the same baseline. The carton lands on the rail and the kernel stays bright yellow as it shrinks. The percentage advances immediately. Captions advance in milestone order, holding each step for at least 500 ms from a paint frame and skipping superseded requests. The room readiness checks and fade timing are unchanged.

Both linked 1920×1080 screenshots were captured with VHS rental (preset 8) active on the room. In each room the JPEG matched the filter-off capture byte for byte with the mascot paused at the same instant. Card bounds matched the stage within 0.001 px at 1280×720, 1920×1080, 2560×1440 and 1600×1000. No edits to page-look.js.

The auditorium card clip's color change at frame 164 (5.47 s) matches the director's scheduled switch from 35 mm midnight to Chrome & cyan at 16:58:13.351 UTC, 5.406 s after OBS started recording and within two frames of the change.

Only the lobby card clip and its 30 fps timing row were refreshed after review. The auditorium card video still shows the earlier design. The screenshots show the revised design in both rooms.

## What opens the cover

- Both documents set a black root before external fonts and run the loader synchronously as the first stage child. The room builds and draws beneath it. The loader waits for the initial cinema data and room-specific work, fonts, and the first room snapshot when room sharing is enabled. The roster wait has a 10 s escape for offline walk-ins. Newly arriving chat and emotes continue normally.
- The final inventory checks stage image sources, inline CSS background and mask URLs, SVG images, and the retained prop sheets. It calls `decode()` and checks the same source, completion, natural width and height. It checks again after replacement URLs and after the short Ready beat, giving the room multiple frames behind the cover. The rooms handle alternatives such as the lower-density image, still background, text in place of unavailable remote posters and GL failure. A broken required local image with no fallback keeps the cover up. The loader stops polling after the fade starts.
- Lobby covers both current packs, `out10x9` and `out10t`. It waits for the room build, scene lighting, weather and mist maps, active light and rain loops through playback and a video frame callback where available, initial poll and movie data, posters, poll screen, layer packs and staff. GL waits for the existing scenery, foreground, both depths, prop and actor atlases, successful drawing, ready actors and poster callbacks. HTML waits for the mounted layers and the first bitmap frames of canvas prop loops. The original GL refusal path reloads the HTML renderer under cover.
- Auditorium waits for seats, screen geometry, initial feature data and artwork, lit and dim backgrounds and pieces, door art, projection booth and audience sheets. GL additionally needs the loaded depth pair, door and phone glow textures, prop entries in the atlas and an actual successful draw. The HTML dim set must be ready too when present. The packaged and hosted tests both included the real shared audience.
- Repeating the same URL on a newly created element can re-fetch a local no-store response in OBS. The pages retain small moving items as document-local blob URLs for street traffic, spray, footprints, umbrellas, carried items and SVG prop sheets. The final rainy pass also includes the puddle splash and inside-out umbrellas. Navigation frees the handles. At 2×, summing PNG lengths and width × height × 4 gives roughly 2.75 MiB compressed / 39 MiB raw for the snowy lobby, 5.29 / 206 MiB for rain and 0.89 / 15 MiB for the holiday auditorium. These are asset sizes. Residency, sharing and renderer memory vary. No resolution change.

## Final portable OBS checks

I used a temporary A40 copy of the portable collection with the two browser inputs, a test profile and local test bridge. No owner OBS, VLC or streaming. Real DGG chat via an isolated relay on 18781 because 18765 was offline. The test server was 18780. URLs were fresh after blanking both inputs and clearing browser cache for each pair. The lobby stays loaded while the auditorium starts. No Blender during timing. The uncapped check used the existing high source ceiling and frame-limit flags with a 60 Hz OBS output. Only 30 fps recorded.

Times in seconds from page navigation to fade start and nominal fade end. Gaps are in-page animation callback intervals in ms. The fade window is 0–600 ms, the settled window 600–5,000 ms relative to fade start. Callbacks do not count presented frames.

| Rate | Cover | Room | Start / end | Fade max | Settled callbacks/s | Settled p95 / max | OBS render / encoder skips |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 30 | Card | Lobby | 4.905 / 5.455 | 35.0 | 30.0 | 34.6 / 37.5 | 0 / 0 |
| 30 | Card | Auditorium | 1.704 / 2.254 | 52.4 | 29.8 | 34.7 / 67.3 | 0 / 0 |
| 30 | Black | Lobby | 4.770 / 5.320 | 34.8 | 30.0 | 34.8 / 38.9 | 0 / 0 |
| 30 | Black | Auditorium | 1.771 / 2.321 | 34.4 | 30.0 | 34.5 / 46.9 | 0 / 0 |
| Uncapped | Card | Lobby | 6.295 / 6.845 | 5.4 | 243.8 | 17.7 / 31.0 | 0 / idle |
| Uncapped | Card | Auditorium | 1.652 / 2.202 | 8.5 | 439.3 | 3.8 / 64.2 | 0 / idle |

A preliminary uncapped auditorium run reached the fade before the roster, with 170.5 ms during and 181.7 ms after. With the snapshot gate, the 161 ms burst ended at 1.212 s, behind the cover. The largest remaining auditorium gaps are comparable to the prior runs below. No repeated startup freeze or OBS skips appeared in these short checks. A single pass cannot establish zero added cost. The owner canceled further uncapped warming comparisons.

## Frame and resource evidence

I decoded every frame of the four delivery MP4s using FFmpeg. For luminance scans I area-averaged to 480×270 and checked the opening second, the left strip outside the sign, the transition frames and every fully revealed frame. The first 13 and 14 frames of the card clips were black, followed by the marquee. Both black clips stayed black through the first second. No white or partial-room flash. Frame numbers are zero-based. The first room light is estimated from the left strip. I counted the next 17 frames as fade.

| Clip | Total frames | First room light | First post-fade frame | Post-fade frames scanned | Unexplained fills |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lobby card | 327 | 161 | 178 | 149 | 0 |
| Lobby black | 326 | 158 | 175 | 151 | 0 |
| Auditorium card | 228 | 65 | 82 | 146 | 0 |
| Auditorium black | 230 | 67 | 84 | 146 | 0 |

I compared each post-fade frame against the median of the final 45. Reference pixels needed luminance ≥35 and range ≤12. I flagged 15×15 tiles with at least 64 such pixels when over 80% fell below half brightness. No tiles were flagged in the current four clips. In the new lobby recording, the caption changes before the fade were at frames 13, 31, 46, 63, 133 and 148. Ready appeared during the fade. All 149 fully revealed frames were clean. Contact sheets and the resource trace supplement this test, which cannot detect every fine or dark change on its own.

The final OBS resource observer found no room art image completing after reveal in either clip pair or the uncapped check. The lobby fetched `cinema_layout_13.json` around 10 s for existing flight preparation. Future event assets, emotes and changing polls are independent of startup. No console errors in these recordings.

## Browser coverage and builds

Fresh headless Edge at 1920×1080, real chat, QA pages and cleared cache. All eight revealed, with zero incomplete or zero-width stage images, no unavailable poster fallback and no console errors. The counts below are successful loader decodes, including duplicate DOM instances. They exclude the renderers' own bitmap decodes. All three lobby posters were present. The rainy run initially showed a new splash request when traffic reached a puddle. After retaining those sheets I repeated both rainy cases. No late room image in the 4 s repeat or the other six 2.4 s checks.

| Room | Christmas GL / HTML | Regular GL / HTML |
| --- | ---: | ---: |
| Lobby | 159 / 543 | 220 / 422 |
| Auditorium | 135 / 4,955 | 132 / 4,796 |

With WebGL2 deliberately refused, both pages automatically reached complete HTML rooms (4.11 s lobby, 6.44 s auditorium after fallback navigation). The auditorium logged its existing GL-off message and a failed WebGL shot preparation. The HTML room still drew all 4,955 images. GL camera shots remain unavailable in that forced condition.

I ran the hosted and package builders under `cache/a40`, using hard links for immutable art and no release zip. Both already copy the shared folder and room pages. I refreshed those files in the scratch builds and verified matching hashes before the final smoke. Hosted `/ctl/room-state` returned 200 with the right room key in both rooms, with zero keys on static art. Both package pages showed live chat and the package reported 118 seated. The last rainy-only sprite addition was checked separately in the QA pages. No edits to either builder. No deployment.

## Earlier cache experiment

The following data was already collected before the clarification. It uses the earlier readiness signal and the director off. Use the first table above for current reveal times. Two runs per arm in ABBA order per rate, A with both options off, B with both on. Each timing cell gives aggregate callback Hz / largest gap in ms. Settled sampling was 2.5–6.5 s after ready. Flight covers command to detected scene change and return covers cut through five more seconds. Both measure lobby callbacks. Scene polling was at 350 ms intervals, so gaps at window boundaries are uncertain. The first-flight and return skip columns count OBS render / encoder skips.

| Rate | Arm | n | Lobby ready s | Lobby | Hall ready s | Hall | Flight | Skips | Return | Skips |
| --- | --- | ---: | ---: | --- | ---: | --- | --- | --- | --- | --- |
| 30 | A | 2 | 4.288 | 30.0 / 42.2 | 0.500 | 29.7 / 73.2 | 30.0 / 57.1 | 0/0 | 30.0 / 36.5 | 0/0 |
| 30 | B | 2 | 3.838 | 30.0 / 46.4 | 0.548 | 29.6 / 100.0 | 30.0 / 63.8 | 0/0 | 30.0 / 36.2 | 0/0 |
| 60 | A | 2 | 4.830 | 59.9 / 33.1 | 0.597 | 58.6 / 70.0 | 60.0 / 43.2 | 0/0 | 60.0 / 18.5 | 0/0 |
| 60 | B | 2 | 4.222 | 59.8 / 28.9 | 0.647 | 58.7 / 60.5 | 60.0 / 40.7 | 0/0 | 60.0 / 18.6 | 0/0 |
| Uncapped | A | 2 | 6.478 | 369.0 / 30.3 | 0.644 | 499.2 / 63.1 | 288.8 / 53.3 | 0/0 | 1415.0 / 74.9 | 0/0 |
| Uncapped | B | 2 | 6.549 | 405.1 / 39.4 | 0.686 | 457.2 / 66.4 | 146.5 / 58.8 | 0/0 | 214.4 / 19.2 | 0/0 |

Warming showed no consistent advantage. Local cache headers restricted all 13 files per direction. The holiday queues read 152,674,818 bytes from the lobby and 20,420,396 from the auditorium. Hosted Edge could reuse the four auditorium GL plates, while local package loads transferred them again. Keeping this opt-in avoids those default transfers.

With `preload=1`, 2.5 s after readiness the loader fetches one low-priority file at a time and uses a shared browser lock where supported. It checks for hidden pages, camera motion, flights, shots and house fades and requeues interrupted work. Lobby requests the flight table and video, layouts, lit/dim and depth plates, door pictures and T1–T3. Auditorium requests the lobby manifest, base and light loop, foreground and depths, pieces, bounds and layer manifests. This warms only the first assets. It never creates a second renderer or decodes the other room.

## Handoff

The test processes and listeners are stopped, portable settings restored, temporary flight copies and linked scratch builds removed. The public evidence contains the draft, two held cards and four short clips. Opus passed the first version with fixes, addressed above. Claude handles integration and shipping. No merge to main, live update, hosted deployment or release build in this job.
