# Lobby rewrite phase 5 • 15 Dec 2026

Branch `experimental/lobby-rewrite` from 86247c43. Real DGG room on isolated relay 18781 and server 18782. Headless Edge and the portable A37 OBS collection only. Native 2560×1440 QA sources with 2x art. Traces, CDP logs and recordings stay in `cache/a37/`.

## A. Poll zoom

Worst callback intervals, ms. Each cell compares the job 36 GL run (three cycles) with this job's final GL-first run (qa-trim, seven cycles). Recovery means wide after zooming out. The 30 fps limit is 50 ms, the others 34 ms. [Detailed measurements](NOTES-37-evidence/gaps.csv) include the intermediate run with the previous startup sequence.

| OBS | Initial wide | In | Hold | Out | Recovery | Incomplete after |
|---|---:|---:|---:|---:|---:|---:|
| 30 | 38.6 → 37.5 | 78.3 → 41.8 | 38.1 → 37.3 | 40.3 → 38.6 | 39.0 → 41.9 | 0 / 2,491 |
| 60 | 24.0 → 20.9 | 98.9 → 23.4 | 22.3 → 22.5 | 27.2 → 23.2 | 24.5 → 23.2 | 0 / 4,994 |
| Uncapped | 13.6 → 12.0 | 13.4 → 14.9 | 14.1 → 12.0 | 13.3 → 12.1 | 69.0 → 27.6 | 0 / 21,856 |

The key variable was **what the browser had already loaded**. The portable harness used to start a complete rainy HTML lobby before navigating to the Christmas tests. Even after renderer changes that sequence produced 99.8 / 80.8 / 71.8 ms worst gaps near 36–37 s in the three runs. Starting on a tiny local waiting page lets the actual GL room be the first scene, as on a fresh source. Extended the tour past a minute to include the delayed browser task. In the 60 fps task trace (`qa-empty-60`) it still ran at 39.782 s, costing 10.8 ms with no callback over 34 ms. **This result applies to GL startup.** Switching a running HTML source to GL can still stall. The improvement cannot all be credited to page code.

### Attribution

Ran `glfloor-tour.mjs` with A37 and A36 set to 1, A37_STACKS=1 (500 µs CPU samples plus timeline, GPU and task data at 60, lighter categories uncapped). Use `node roxy3d/tools/glfloor-hitches.mjs qa-stacks-60` and the other labels below, with argument 2 for the GL half of paired visits. Offsets are relative to the named window. All measured intervals over 34 ms in these diagnostic GL visits are listed. Job 36's timing-only files cannot identify the original stacks.

| Trace | Window and gap | Work during gap |
|---|---|---|
| qa-stacks-60 | out 3 +2027.1 ms, 36.6 ms | 21.1 ms Chromium main task, 20.2 ms thread time |
| qa-repeat-60 | out 3 +1774.8 ms, 35.1 ms | Same task, 30.9 ms wall, 29.6 ms thread |
| qa-paired-60 | in 2 +410.4 ms, 39.8 ms | Same task, 28.4 ms wall, 27.2 ms thread. Three short parallel worker decodes overlap the end |
| qa-stacks-unlimited | None in callbacks | Export stalled. Repeated with a smaller trace |
| qa-repeat-unlimited | Initial wide +689 ms, 68 ms | GPU command buffer wait/Finish, 64.7 ms. Out 3 peaked at exactly 34.0 ms |
| qa-paired-unlimited | Recovery 1 +2318.2 ms, 36.6 ms | 34.7 ms native program, only 0.6 ms minor GC, GPU under 1.2 ms. Slim trace lacks the posting site. A purge is plausible but unconfirmed |

The recurring native task is the discardable memory manager's scheduled purge, posted from AllocateLockedDiscardableMemory with a 60,000,000 µs delay. No evidence of a shader link, long upload, atlas change, major GC or text rebuild accounting for those 60 fps hitches. An alternative PNG decode still yielded 86.4 ms in wide 3 (69.3 ms purge at 36.476 s in qa-png-60). Dropped that experiment.

### Renderer and Edge

- The lobby uses its own atlas uploader derived from gl-emotes. Stage one native cell at a time instead of retaining a 64 MiB canvas per bank. Slice uploads around 1 ms and yield after three animated WebP frames. Keep GPU size, frame placement and mipmaps. Defer swaps during moves unless pressure reaches 3600 pixels. Warm captions at least to the standard 4x close density.
- Avoid redundant hidden Christmas train, sheet and wall images, repeated dog class changes and per-sprite synchronous GL error checks. The QA toggle stays opt-in. The shared uploader used elsewhere is untouched.
- The seven-cycle per-view main-thread means span 2.87–4.26 ms at 30, 2.55–4.10 at 60 and 3.07–5.11 uncapped. Still above the soft 2.5 ms goal.
- Three consecutive GL Edge visits reported 4 / 12,174, 8 / 11,993 and 0 / 13,935 incomplete presentations. Raw flags were 8, 18 and 0. That is 12 / 38,102 versus 61 / 32,376 previously. The last-visit spike did not repeat. These are real residual misses and the sequence alone does not distinguish transient load from a browser issue.

For the longer clean-source pass set A37_EMPTY, A37_LONG and A37_QUICK to 1 alongside A36 and A37. Start and close with `glfloor-obs.ps1` for each rate. Use `glfloor-tour.mjs 60 qa-trim-60 gl` etc. A37_QUICK omits separate tile dumps. The candidate gate below includes them.

### One-hour memory checks

Both uncapped Edge visits ran with the camera director and automatic events on. Windows GPU process dedicated usage and renderer private bytes were sampled every minute. Presentation counts cover a 15-second trace each minute. Compare arithmetic means over minutes 15–30 inclusive and 46–60, in MiB.

| Visit | Repacks | Dedicated | Private | Working set | Incomplete |
|---|---:|---|---|---|---:|
| [First](NOTES-37-evidence/first-soak.csv) | 14 | 2407.92 → 2430.47 (+0.94%) | 381.19 → 444.39 (+16.58%) | 627.47 → 694.60 | 66 / 271,544 |
| [Repeat](NOTES-37-evidence/qa-soak-gl.csv) | 8 | 2416.31 → 2430.89 (+0.60%) | 454.82 → 461.15 (+1.39%) | 712.36 → 726.97 | 57 / 343,920 |

The first run failed on private bytes. No loss or console error in either hour. In inter-sample browser dumps at minutes 50 and 55 of the first run, Blink held about 246 MiB committed for 22 to 96 MiB of objects. The larger snapshot included 78,391 plane-root transforms and 87,068 canvas source wrappers. The atlas scratch did not grow with each repack.

For the repeat I cached native LED columns (bounded by the seven-dot masks per color), skipped redundant bubble and hidden winter transforms, explicitly released expired caption backing stores and guarded against individual cells wider than the texture. I also sampled the compositor layer tree once a minute instead of keeping a continuous inspector stream. With A37_HEAP=1, non-deterministic browser dumps taken *after* minutes 1, 15, 30, 45 and 59 showed 257 MiB committed to Blink at all five readings, 77–81 MiB in V8 and 24–29 MiB in the resource cache. No forced collections. The second run met the 5% criterion, at a higher absolute private footprint and with fewer people (37 peak versus 47). That verifies a plateau in this run. It does not isolate a unique cause of the earlier growth or prove a lower memory ceiling.

Frozen wide and 2.6x comparisons in local cache/a37/last-wide.png and last-close.png show the same populated room. Mean RGB differences were 0.83 and 2.85 out of 255. Some animated faces and edges under the faded canopy differ. The comparison keeps both render paths available for the same instant. It also recovered into HTML after forced context loss.

## B. QA and delivery rehearsal

The test room uses real DGG arrivals with everyone=1, Christmas by default, rain via xmas=0. Local `glfloor-qa.mjs` drives control-qa.html. It blocks the three owner ports. No panel file or live scene edits.

### Panel

Switched the target room both ways and confirmed each of 13 lobby looks and Off with the auditorium left independently on Miami dusk. Checked the default 30 s automatic change. The filter surrounds the stage containing the GL surface. Tested camera director on and off, random follow, wide, poll close-up and return, automatic events both ways, manual cues, all three bubble positions and six styles, count, all name modes, crowd, queue, janitor, weather, mist, front fade, zoom and both custom marquee lines. A saved eight-film draft produced the poll cards, the open voting display and the closed cloth in the QA room. Three automatic lobby posters reached the renderer.

The old appearance selector is retired in shared/settings.js. Neither panel offers a Christmas switch, a local vote button or a file upload for movie posters. The season is a URL choice. Only the local draft's state was changed to exercise the voting screen. No external vote, poll creation or file upload. Local stills include `cache/a37/panel-{marquee,poll,vote,wide}.png`.

### Event review

I took the two blocking points from the independent job 36 review. The event driver now marks the part of the Black Hole spiral crossing the SVG ring. Only there do the cast use their original transformed bodies, with their own name and visibility. Outside the ring the GL name scales around the foot with the emote. For the rainy fight, the same eight puff positions, motion, CSS colors and dimensions now render at the fight's world depth. Moving witnesses to a DOM overlay instead caused them to cover the claw machine, so I dropped that approach. The snowball cue used to time out at exactly 18 s, before the next tick could report a completed 3.5 + 8.5 + 6 s sequence. GL now allows 20 s without lengthening the show. The retry finished.

[Black Hole](NOTES-37-evidence/black-hole.png) and [rain fight](NOTES-37-evidence/cloud.png) show HTML above GL from the same paused action. In the first pair the tiny walkers are visible on the lip of the ring. In the second the bystanders in front of the puffs remain readable. The [Reeducate comparison](NOTES-37-evidence/reeducate.png) catches the burst on a different real guest. The lettering animation advances slightly between captures.

DGG's AMOGUS uses an nth-child hue filter. The probe now samples the single child inside the same wrapper as the visible emote and bakes the CSS hue into the atlas. I did not force a particular emote, cast or route. The previous edge cases with a guest behind the snowman, the glass and the claw, shifted ducks, or a very faint name cannot be ruled out with different guests. The speech and animation frames in a frozen pair can differ. This is not a pixel match. The portal and cloud were the priority.

### Local clips for Claude

All files below are relative to `cache/a37/obs/recordings/`. Verified 1920×1080 at 30 fps. Times in seconds are approximate cue observations in each recording, with lead-in and tail outside them. Reviewed decoded frames across every clip. Use the complete takes listed here. Earlier interrupted takes remain private. One rain cue lost the house phase during the package build and was repeated successfully. Reeducate waited for a live eligible guest.

| Action | MKV | Action interval | Decoded check |
|---|---|---|---|
| marquee-photo | `2026-12-15 08-09-33.mkv` | 8.52–20.59 | Three people group for the print. Card appears above the crowd. |
| black-hole | `2026-12-15 08-10-05.mkv` | 2.48–20.59 | 34 participants. The ring now contains the shrinking cast and names. |
| mirrorball | `2026-12-15 08-10-37.mkv` | 9.54–23.68 | 18 dancers, ball, light patch and changing floor poses. Patch timing can differ. |
| infinity-foyer | `2026-12-15 08-11-13.mkv` | 6.9–21.86 | Doorway loop, disappearing body and repeated return visible. |
| glyph-cascade | `2026-12-15 08-11-46.mkv` | 8.22–21.87 | Eight cards spell PEPE WINS in order. Street occlusion still needs close review. |
| restroom-gag | `2026-12-15 08-12-54.mkv` | 14.23–30.67 | Two guests, approach and reaction at the stalls. |
| quickdraw | `2026-12-15 08-13-36.mkv` | 3.24–13.44 | Both duelists, costumes and DRAW/BANG readable above the room. |
| aristortle | `2026-12-15 08-14-02.mkv` | 2.46–32.98 | Road crossing and reaction with moving traffic. No named actor required. |
| yee-vs-pepe | `2026-12-15 08-16-44.mkv` | 5.88–23.73 | Christmas costumes, snowballs, KO and banner, finished after timeout fix. |
| flight | `2026-12-15 08-22-25.mkv` | 3.79–71.2 | Lobby, flight, populated auditorium, warm return and populated lobby. |
| cloud | `2026-12-15 08-24-08.mkv` | 3.51–16.58 | Rain, solid fight puffs, front spectators, KO and banner. |
| reeducate | `2026-12-15 08-25-15.mkv` | 4.31–14.77 | Eligible real Yee, transformation and victory text with camera recovery. |

The return test used a local stand-in at 18783 for the bridge's warm and cut requests, with an OBS Lua timer switching the actual disposable scenes. The auditorium source was kept warm offscreen. Draw count stopped while the GL canvas was hidden and resumed with live actors. Consecutive frames around 69 seconds show a direct cut to an occupied lobby with speech. The QA lobby loads transition-qa.js. The candidate uses the live transition.js and needs the live collection checked at promotion.

### Remaining checks

- [Native walker crops](NOTES-37-evidence/looks-walk.png) show Off, Anamorphic neon, 35 mm midnight and Neon rain in reading order. Both figures and text receive the filter. With xmas=0 the same panel path passed a shorter look, marquee, bubbles, weather, camera and voting-display pass.
- A page-scoped WebGL2 refusal, WEBGL_lose_context on the populated lobby and a 256×256 atlas override each reloaded glroom=0 in the same season with 60 HTML walker elements and no JS exceptions or console errors. The context test had 55 people before loss. The real chat load reached 56 on the picture pass. No fake flood or extrapolation to a larger crowd.
- Both builds include `shared/gl-lobby2.js`, `shared/gl-lobby-emotes.js` and `shared/gl-lobby-scenery.js` via the shared tree and the updated `concepts/cinema-mods/lobby-events.js` via cinema-release.js. The last file exposes the performer role and the crossing marker. No other event file changed.
- `package/art.js` adds `_depth@2x.png`, `_depth2@2x.png`, `foreground@2x.png` and `pieces.json` in **each** of `roxy3d/out10tdepth/` and `roxy3d/out10x9depth/`, plus `roxy3d/out10bounds/out10t-bounds.json` and `roxy3d/out10bounds/out10x9-bounds.json`. All ten exist in the 14,655-entry list also used by web/build.js. Hosted list only, no deployment.
- Built `node package/build.js --base-package ../dist/pkg-trim/DinkDonk-Cinema --out cache/a37/package-final/DinkDonk-Cinema --gl-qa`. The rehearsal switch is restricted to new scratch outputs and maps lobby-qa.html to lobby.html. Normal builds still take the live file. Extracted the 1,555 MiB ZIP into cache/a37/extracted-final and matched SHA-256 for the QA page and all 14 files above. Port 18784, real relay 18781, glroom=1. The fresh package reached 22 ready GL actors and 12 seated in auditorium draft 16. Stills and console passed. Stopped the test server.

## C. Promotion candidate only

`lobby-gl-candidate.html` SHA-256 `02d69166a1adc4108b8861d869cb0223a60a750659eb7780c65b789f46487936`. GL is the default. Use `?everyone=1&glroom=0` for HTML and add `&xmas=0` for rain. The QA file still needs glroom=1. The source served to OBS today, lobby.html, is unchanged.

### Diff audit

The pre-rewrite comparison at 7bfe627c had a single difference, the QA transition include. Compared current lobby.html to lobby-qa.html again before copying (339 additions, 54 deletions). These are the non-renderer differences and shared call-site changes to check.

- Restored the production `shared/transition.js` include. The old QA include loads a different flight implementation. Both expose the flyqa canvas.
- Scoped the shifted Christmas Quickdraw marks to GL. The eastern live mark is hard to reach around the tree. The HTML fallback keeps the old marks. The two-second winter fight timeout allowance applies to GL only.
- Scoped the dog class and bulb-kind caches to GL. HTML still toggles the class and looks up the bulb kind on each original update.
- Equivalent plumbing retained for shared calls. The loud reaction flag is supplied at creation so canvas text can use it, instead of adding the same class immediately afterward. The light dip uses the same keys in a shared constant. LED planes, sheet frames, shot coordinates, Christmas shadows and event poses carry extra renderer data. The HTML path still applies its own transforms, native sheet animation, labels and clipping. The GL-only LED cache, body visibility, bubble positions and catalog probe do not replace the HTML renderer.
- The only event-module changes from the pre-rewrite version are the read-only performer query and overRing marker in `concepts/cinema-mods/lobby-events.js`. No alternative event implementation, controls, weather defaults, chat source, new presets or old QA transition experiment accompany the candidate.

### Exact-file gate

A37=1, A36=1, A37_EMPTY=1, A37_CANDIDATE=1. Fresh source per rate, one GL-default visit followed by an explicit HTML visit in the same process, three poll cycles per visit. Run `node roxy3d/tools/glfloor-tour.mjs edge qa-candidate-edge gl dom`, then repeat with the portable wrapper and rate in both argument positions (30, 60, unlimited). No extra rainy HTML warmup. Same observation hooks, camera commands and local eight-film draft as job 36. No frozen-mode overrides. Use `node roxy3d/tools/glfloor-evidence.mjs qa` and A35_PRESENTED=1 with glfloor-table.mjs. [104 timing windows](NOTES-37-evidence/qa-windows.csv) and [32 tile samples](NOTES-37-evidence/qa-tiles.csv). CPU means use thread time per callback. Missing counts are distinct presentations with missing content, separate from raw pipeline flags.


**Hold for review.** On the candidate, all OBS zooms met the callback limits. Zero incomplete presentations in 17,766 in OBS. Edge had one in 9,936, during the first close hold. Across all views, GL main thread averaged 1.99 ms in Edge, 3.61 at 30, 2.56 at 60 and 1.80 uncapped. The 2.5 ms goal remains open at both capped rates. The uncapped OBS gain in full presentations was 5.73× in, 7.22× held, 5.85× out and 4.86× in wide recovery.

**The initial wide failed the 2× presentation target.** In six seconds Edge reported 50 full presentations from 2,686 callbacks (8.33/s versus HTML 63.63/s). Uncapped OBS showed 249 from 3,627 (41.48/s versus 80.13/s). The longest intervals between corresponding PipelineReporter end events were 289.4 and 142.9 ms respectively, versus 46.7 and 32.8 in HTML. At 30 and 60, the first wide reported 180/180 and 361/361 with longest intervals 37.6 and 19.2 ms. Counted STATE_PRESENTED_ALL starts inside the wide marks and paired each with its async end by process and local ID. These measure browser presentations. Encoder output can differ. A dropped sequence does not count as an incomplete presentation.

A separate [GL-only repeat](NOTES-37-evidence/verification.csv) got 916 and 540 full presentations in those six seconds (152.6/s and 90.0/s), longest intervals 36.8 and 122.4 ms. Zero incomplete presentations in 13,925 and 16,339 across the repeat tours. One 49.9 ms callback gap on the initial uncapped wide before moving, with no stack in the timing trace. No move exceeded 15.5 ms in the repeat. A disposable QA test of gl.finish() after each draw still got only 305 full presentations in six seconds in uncapped OBS and a 171.2 ms interval. Discarded it. The startup discrepancy varies, and the original paired results stand. Investigate compositor drops on the first wide before a live trial. Do not infer the visible frame rate from callbacks.

Also tested the default URL directly. Refused WebGL2, forced loss and forced overflow returned 47, 48 and 49 HTML walkers with no console errors. The candidate flight with shared/transition.js is `cache/a37/obs/recordings/2026-12-15 08-41-28.mkv` (1920×1080 at 30, 74.43 s). Cue at 4.03 s, cut request 57.23 s, return request 68.26 s. Confirmed the warm calls, canvas pause and populated return in the disposable collection. Decoded consecutive frames across the cut near 69 s. No empty frame.

The following pairs are HTML / GL. Tile and label storage in MiB, callback p95 and worst gaps in ms, main and GPU process thread time in ms per callback. Rates count whole windows. The p95 column takes the median of per-window percentiles.

#### Edge

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-candidate-edge-2-dom | 42–45 | 724–768 | 424.39 | 72.26 | 22 | 5599 |
| qa-candidate-edge-1-gl | 51–55 | 23–35 | 105.22 | 65.81 | 4 | 38063 |

DOM had 11 of 2360 presented with missing content, including 1 of 900 during travel. Layers 724–768, median close 424.39 MiB.

GL had 1 of 9936 presented with missing content, including 0 of 4580 during travel. Layers 23–35, median close 105.22 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 63.80 / 447.62 | 7.02× | 63.63 / 8.33 | 0.13× | 22.60 / 4.10 | 34.80 / 12.50 | 15.41 / 2.02 | 18.70 / 5.17 | 0 / 0 |
| in | 55.64 / 531.39 | 9.55× | 55.11 / 287.02 | 5.21× | 28.90 / 2.80 | 49.10 / 7.40 | 17.65 / 1.85 | 14.87 / 3.79 | 1 / 0 |
| hold | 65.52 / 565.99 | 8.64× | 65.41 / 466.94 | 7.14× | 19.70 / 2.40 | 33.00 / 6.90 | 15.21 / 1.74 | 6.99 / 3.15 | 1 / 1 |
| out | 63.39 / 459.34 | 7.25× | 63.39 / 323.10 | 5.10× | 21.90 / 2.80 | 149.50 / 29.70 | 15.75 / 2.14 | 11.71 / 4.19 | 0 / 0 |
| wide again | 53.34 / 423.27 | 7.93× | 53.34 / 122.25 | 2.29× | 31.50 / 3.10 | 42.90 / 17.50 | 18.41 / 2.33 | 22.12 / 5.04 | 9 / 0 |

#### OBS 30

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-candidate-30-2-dom | 42–44 | 719–760 | 447.59 | 58.86 | 170 | 2311 |
| qa-candidate-30-1-gl | 43–44 | 24–32 | 133.81 | 91.73 | 0 | 2336 |

DOM had 84 of 1130 presented with missing content, including 19 of 442 during travel. Layers 719–760, median close 447.59 MiB.

GL had 0 of 1168 presented with missing content, including 0 of 451 during travel. Layers 24–32, median close 133.81 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 29.95 / 29.99 | 1.00× | 29.95 / 29.99 | 1.00× | 36.20 / 35.30 | 41.00 / 37.70 | 17.60 / 3.56 | 23.05 / 8.18 | 0 / 0 |
| in | 28.96 / 30.07 | 1.04× | 28.69 / 29.94 | 1.04× | 42.30 / 35.60 | 74.70 / 37.60 | 18.87 / 3.64 | 18.65 / 7.50 | 10 / 0 |
| hold | 30.05 / 30.01 | 1.00× | 29.94 / 30.01 | 1.00× | 38.50 / 35.10 | 42.10 / 39.00 | 17.19 / 3.05 | 9.59 / 5.81 | 1 / 0 |
| out | 29.77 / 30.05 | 1.01× | 29.77 / 30.05 | 1.01× | 39.70 / 35.00 | 57.00 / 36.20 | 17.90 / 3.52 | 16.82 / 6.93 | 9 / 0 |
| wide again | 27.32 / 29.93 | 1.10× | 26.22 / 29.48 | 1.12× | 66.40 / 35.30 | 71.70 / 37.90 | 19.94 / 4.25 | 29.95 / 8.61 | 64 / 0 |

#### OBS 60

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-candidate-60-2-dom | 43–45 | 729–771 | 467.73 | 45.29 | 78 | 4096 |
| qa-candidate-60-1-gl | 45–47 | 22–32 | 112.42 | 70.25 | 0 | 4692 |

DOM had 32 of 1742 presented with missing content, including 10 of 730 during travel. Layers 729–771, median close 467.73 MiB.

GL had 0 of 2346 presented with missing content, including 0 of 903 during travel. Layers 22–32, median close 112.42 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 35.10 / 60.03 | 1.71× | 35.10 / 60.03 | 1.71× | 40.20 / 18.70 | 44.20 / 22.60 | 17.65 / 2.70 | 32.11 / 6.52 | 0 / 0 |
| in | 44.08 / 59.96 | 1.36× | 44.34 / 59.96 | 1.35× | 36.90 / 18.30 | 106.90 / 20.90 | 18.34 / 2.52 | 21.05 / 5.37 | 1 / 0 |
| hold | 57.09 / 60.10 | 1.05× | 57.09 / 60.10 | 1.05× | 22.40 / 18.10 | 34.60 / 20.60 | 15.04 / 2.12 | 7.26 / 4.14 | 0 / 0 |
| out | 52.59 / 59.94 | 1.14× | 52.19 / 60.07 | 1.15× | 31.90 / 18.10 | 36.70 / 19.60 | 15.41 / 2.46 | 14.81 / 5.05 | 9 / 0 |
| wide again | 31.74 / 60.05 | 1.89× | 31.40 / 59.71 | 1.90× | 52.20 / 18.40 | 70.40 / 19.80 | 20.57 / 3.02 | 39.50 / 6.37 | 22 / 0 |

#### OBS uncapped

| Visit | Crowd | Layers | Tile pool | Poll labels | Raw misses | Reports |
|---|---:|---:|---:|---:|---:|---:|
| qa-candidate-unlimited-2-dom | 44–47 | 733–774 | 436.56 | 71.41 | 254 | 6276 |
| qa-candidate-unlimited-1-gl | 45–46 | 24–34 | 107.78 | 70.31 | 0 | 42446 |

DOM had 126 of 2803 presented with missing content, including 10 of 1121 during travel. Layers 733–774, median close 436.56 MiB.

GL had 0 of 14252 presented with missing content, including 0 of 6443 during travel. Layers 24–34, median close 107.78 MiB.

| View | Callbacks/s | Ratio | Presented/s | Ratio | p95 | Worst | Main | GPU process | Presented missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wide | 80.13 / 604.17 | 7.54× | 80.13 / 41.48 | 0.52× | 15.20 / 2.50 | 29.50 / 6.00 | 12.21 / 1.63 | 22.92 / 3.91 | 0 / 0 |
| in | 72.02 / 504.46 | 7.00× | 72.02 / 412.55 | 5.73× | 19.90 / 2.80 | 30.10 / 9.20 | 13.59 / 1.94 | 21.16 / 4.39 | 7 / 0 |
| hold | 83.01 / 614.20 | 7.40× | 83.01 / 599.32 | 7.22× | 13.20 / 2.10 | 22.70 / 7.10 | 11.92 / 1.60 | 12.65 / 3.27 | 116 / 0 |
| out | 76.23 / 512.51 | 6.72× | 76.23 / 445.76 | 5.85× | 16.60 / 2.70 | 27.70 / 9.50 | 13.01 / 1.91 | 19.14 / 4.21 | 3 / 0 |
| wide again | 53.04 / 492.12 | 9.28× | 49.39 / 240.17 | 4.86× | 26.30 / 2.80 | 45.20 / 7.70 | 17.29 / 2.00 | 41.85 / 4.80 | 0 / 0 |


### Promotion checklist for Claude and the owner

1. Decide whether to proceed after the clip and performance review. Re-diff the then-current live HTML and events file. Back up the current live files, preserve intervening work, and do the final smoke check in QA first.
2. On approval, copy the candidate to lobby.html, bring the two event hooks into concepts/cinema-mods/lobby-events.js and copy the three new shared modules and ten art files listed above. Apply the package/art.js list. The optional package rehearsal flag is unnecessary for shipping. Both builds already copy shared and the event module. Retain the production transition. Keep the explicit HTML opt-out available for rollback.
3. Check both seasons and fallback in real chat, the 4K weather loop, poll text during repeated moves, automatic and manual events, looks, door and prop ordering and both cuts in the portable OBS. Check a fresh GL source separately from an already warm HTML source. Have an independent reviewer check the event clips at stream size.
4. For a finished, checked release in the same turn, update local live files, commit and push the approved changes to GitHub, build and deploy the hosted edition with the normal deploy script, compare the deployed pages, modules and art against the local build by SHA-256, then rebuild the normal ZIP. Extract into a fresh directory, test on a spare port with a real relay, verify GL and watch a fresh auditorium reach its seats. If the hosted or package copies diverge, keep the backup and reconcile before calling the release complete.

None of these promotion actions was run in job 37.
