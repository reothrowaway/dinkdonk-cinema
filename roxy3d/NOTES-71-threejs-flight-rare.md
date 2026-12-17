# Astra 71 | Flight memory, KTX2 preparation and rare events

17 Dec 2026 · `standby-3d` · `experimental/threejs-world` over `3b2a2d9d` · local changes only

[Flight inspector](three/p71/flight.html) · [Street and counter](three/progress/71-30001-outside-and-counter.png) · [Dark cut and auditorium](three/progress/71-30002-cut-and-seats.png) · [Trigger pairs](three/p71/events.html) · [CSV](three/p71/events.csv) · [Caption fixes](three/progress/71-30003-caption-fixes.png)

## Flight residency

Job 70 kept 229 decoded map uploads (4,509,398,764 bytes) throughout both flight sections. The new peak is 196 uploads (3,909,155,836 bytes), a reduction of 600,242,928 bytes or 13.31%. A settled pair still uses 174 uploads (3,106,967,484 bytes). The measurements cover material texture allocations, including print mip levels. Other GPU users, driver allocation granularity, buffers, framebuffers, dynamic layers and other browser resources are outside the totals.

| Direction | Authored rows | Maps held or preloaded | Peak uploads | Peak bytes |
|---|---|---|---:|---:|
| Into cinema | A 1–560 | A and lobby | 196 | 3,909,155,836 |
| Into cinema | A 561–819 | A | 81 | 1,772,040,988 |
| Into cinema | A 820–1100 | A and incoming B | 114 | 2,372,283,916 |
| Into cinema | B 1101–1600 | B including the hall | 34 | 604,161,628 |
| Back to lobby | B 1600–1351 | B including the hall | 34 | 604,161,628 |
| Back to lobby | B 1350–1101 | B and incoming A | 114 | 2,372,283,916 |
| Back to lobby | A 1100–451 | A | 81 | 1,772,040,988 |
| Back to lobby | A 450–1 | A and incoming lobby | 196 | 3,909,155,836 |

`shared/three-materials.js` records every GLB root that uses each cached texture. Route-only maps are decoded without GPU uploads until needed. A new request invalidates earlier upload batches. The selected root stays drawable during loading. Each batch adds up to 64 MiB before yielding. Once a room is parked the other room warms again for direct cuts. A cut into a retired room or a reversal right at a boundary can have a preparation delay while the current view remains visible. No speed or playback timing measurements.

`shared/three-flight.js` follows the authored rows. All 17 base sheets used in A intersect the first camera frustum by primitive bounds. Many span the outside and inside together, including sheets that reach the last A row. See `three/p71/survey.mjs`. Releasing a sheet by its street name risks a missing interior surface. On the way in, drop the hidden hall before adding A, retire lobby-only maps after row 560, warm B from row 820 and release remaining street and shared lobby textures at the dark cut except for the print used in B. On the way out, start with B and the hall, add A from row 1350, retire B at the cut and rebuild the parked lobby from row 450. Preload windows account for the existing maximum of three authored rows per update. No change to source resolution or the camera path.

**RAM tradeoff.** The warm path retains the decoded CPU sources for reupload. With PNGs this is about 4.50 GB after first flight (about 3.10 GB more than job 70's flight-only cache). This counts the base-level pixel payload once, excluding generated print mipmaps. Browser-managed image backing and scratch buffers can change actual process memory. No repeated route requests on the return trip.

### Evidence and limits

Captured the WebGL scene with real people at every authored camera row in both directions, 3,200 JPEGs at 1920×1080 in `three/p71/capture-frames/` plus selected PNGs under `three/progress/`. The diagnostic run stepped through the camera track one row at a time, including the last B row before parking. The capture omits separate DOM overlays. A harness variable typo stopped the first attempt at row 4. The complete rerun replaced those rows. The [flight inspector](three/p71/flight.html) compares both directions at any row. Dynamic actors and messages naturally differ.

- Independent WebGL storage and deletion tracking agreed with the byte counter. Every selected root had all its maps on every sampled draw. No WebGL errors. The test received 461 real MSG frames, read one empty index, requested zero KTX2 files and fetched all 229 PNG maps once each. `capture-reverse.json` contains both directions. Each sample stores part, row, direction, page bytes, WebGL map count, WebGL bytes, root readiness, GL error and destination.
- Decoded and scanned every image for dark frames and abrupt visual changes. Reviewed the handoffs, exterior, entrance, largest changes, counter, dark cut, corridor, under-seat passage, landing and return. The only near-black interval (thumbnail mean below 1/255) was 1078–1117 in both directions. The original shows the same [edge of the street](three/progress/71-30004-baseline.png), [dark cut and under-seat geometry](three/progress/71-30005-baseline.png). I found no new blank surfaces or visible texture pop-in. This is a sampled visual review alongside complete automated coverage.
- `windows.cjs` also exercised both directions at the largest allowed row increment and 80 aborted preload sequences. The [applied-page check](three/progress/71-30006-cuts.png) ran both ways with normal playback and no source interception or WebGL instrumentation. It exercised direct cuts during both legs and a reversal at the dark cut. No page or WebGL errors were reported. The page settled back to 3,106,967,484 bytes. See `three/p71/final.log`. The no-sidecar test fetched one index and all 229 PNGs once with zero KTX2 requests. A separate loader stub checked the missing-file and incorrect-size branches.

## Conversion once the owner authorizes KTX-Software

From the repository root with a current `ktx` on PATH, run the following single command.

```powershell
node roxy3d/three-ktx2.cjs
```

Only `node roxy3d/three-ktx2.cjs --plan` ran here. It reads the four runtime GLBs, including down-light variants, resolves material extras and deduplicates all 229 PNG paths. The plan uses UASTC LDR 4×4 quality 3 for all maps. The 216 packed maps keep the authored linear square-root data for the shader, with no sRGB conversion and one level. The eight auditorium gloss textures keep job 70's 1024² sampling. All base-color dimensions are unchanged. The 13 prints use sRGB with generated mip chains. Print heights that need block alignment round up to the next multiple of four, with no cropping. Recheck lettering and edges after encoding. The separate AgX lookup table is outside the material set.

The converter writes new sibling files, checks them with `ktx validate` and verifies the dimensions, mip count, model and transfer function. Source and output SHA-256 values are included. A separate checkpoint allows resuming without overwriting existing art. Only a completed set replaces `roxy3d/three-ktx2.json`. Ship that index with the page, including its empty default when PNG-only. The material library checks the index once, uses the existing bundled KTX2 loader for matching entries and falls back to the original PNG on missing entries or load errors. Restore the empty index and reload to turn preference off. The converted sidecars and populated index will need explicit inclusion in any later shipping lists.

No encoder or installer ran. No compressed output, transcoding, compressed memory savings or compressed visual quality are claimed. CLI reference checked against [Khronos ktx create](https://github.khronos.org/KTX-Software/ktxtools/ktx_create.html).

## Real-chat watch

17 Dec 2026, 05:27:11–06:27:13 UTC. The pair was open for about 59½ minutes within the hour. A reload at 05:36:41–05:37:13 switched from the original to the staged fix. Pair 001 is the baseline start, pair 088 the candidate start. The other **508 pairs** record individual page triggers. Both views ran at 1920×1080 with `?everyone=1` on the same isolated read-only DGG relay. The observer only recorded accepted branches in the test responses. No buttons, forced rolls, test costumes or simulated messages. Each cue has both pictures under `three/progress/71-<number>-<cue>-<source>-{3d,live}.png`. The two pages choose some actions independently. Counts are per page and a Santa trip has separate departure and delivery records.

| Trigger | 3D | Live | Observation |
|---|---:|---:|---|
| Dear Leader shout | 216 | 228 | Accepted message injections. The speech queue can display them later. |
| Santa sets out | 6 | 6 | Hat and carried parcel. |
| Gift delivered | 6 | 6 | Both reached three parcels under the tree. |
| Claw win | 7 | 7 | Cabinet clipped the 3D announcement in 070. Rechecked in 179, 358, 485 and 492. |
| BREAKING NEWS | 12 | 12 | All from the five-minute slot. No separate chat-triggered TV cue observed. |
| Siren | 1 | 1 | ALARMA, pairs 013 and 014. These record the combo request. No WEEWOO or confirmed mid-street flashing-bar pair. |
| Golden WEOW bus, DinkDonk bell, cat hearts | 0 | 0 | Unobserved. Parity unverified. |
| Reeducate with Yee | 0 | 0 | The panel emits this command through `shared/room.js`. An eligible wearer alone does not start it. |
| Canvasser | 0 | 0 | Removed from the live lobby in `a2078454`. Neither current page has that routine. |

The garland obscured letters in BREAKING NEWS (029 and 075). The claw machine and front trim hid part of WON A BUDDY! (070). `cinema-3d.html` marks those two announcements. `shared/three-crowd.js` draws them at their projected positions over room geometry in the fixed lobby view. Camera projection, free-view and flight depth, actors and the existing 1.15-second lifetime are unchanged. The paired crops show subsequent real events. Speech bubbles can still cover an announcement and a snapshot can catch the companion page before or after a short effect. The watch logged neither page exceptions nor failed pairs. All 1,020 screenshot headers were verified at 1920×1080. The evidence is local and includes real chat.

## Handoff

Checked staged files before swapping them into the experimental checkout. `node --check` passed for all three changed shared modules and the converter, and `git diff --check` passed. The two test servers and read-only relays used 18780/18781 and 18783/18784, with 18782 for isolated headless Edge. External page requests were blocked. No OBS or VLC test. The tests stopped and released their ports. Weekly usage was 46% at the last check. No downloads or installs, art changes, edits to live pages, staging, commit, push, deployment or PROGRESS change. The pre-existing .gitattributes, .gitignore and untracked world pack remain untouched.

STATUS: COMPLETE — Astra 71 applied locally. Flight and PNG fallback checks passed. KTX2 encoding and unobserved triggers remain unverified.

