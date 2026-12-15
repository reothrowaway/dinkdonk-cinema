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
