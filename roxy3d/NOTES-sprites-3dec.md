# Auditorium sprite list: cached inline values (3 Dec 2026, Claude)

Branch `experimental/aud-spritelist`, `auditorium-qa.html` only (live pages unchanged). Owner, 3 Dec 2026, picked this
alongside Astra job 17 (lobby return pause).

## Where the time went

Astra job 16 found that the WebGL auditorium's main-thread cost is mostly building the sprite list each frame
(152 ms/s settled). A line-level CPU profile (`roxy3d/tools/sprprof.mjs`, headless Edge, real chat, 135 chatters,
140 pieces of litter) put most of it in the list function's own lines. These are reads of inline CSS values: each
`el.style.left` etc. serializes the value to a string, which is then parsed again.

| What | ms/s |
|---|---|
| litter rects, opacity, z-index (140 elements) | ~50 |
| held items and caps (display, visibility, rect) | ~34 |
| carried-tile test (every svg in every body, `closest`) | ~18 |
| scan of every room element for loose props | ~10 |
| emote flip (`dataset.flip`) | ~8 |

## Change (`glBuildFast`, default in the QA page)

The values are parsed once per element and parsed again only after that element's attributes change. A
`MutationObserver` watches exactly those elements. Its records are taken synchronously (`takeRecords`) at the start of
every list, so a change made earlier in the same frame is seen. Further changes:

- The carried-tile answer is kept per body until something inside that body is added, removed or re-classed.
- The phone position is cached the same way.
- The arm and lost-glasses lookups use cached live collections.
- Loose props come from three live class collections, kept in document order.

`glBuildRef` is the old list, unchanged.

QA flags:
- `?spr=ref`: build the list the old way.
- `?spr=ab`: alternate the two every 2 s.
- `?sprcheck=1`: build both every frame and count frames whose lists differ.
- `DD_SPR.stats()`: build time for each builder.

## Checked (headless Edge 2560x1440, real chat, full-house seed, ports 18771/18772)

- **Parity:** 47,866 frames with `sprcheck=1`, 0 differing lists (`roxy3d/tools/sprscenario.mjs`). The run covered:
  - settled room, wide view, zoom 2.6 with follows
  - lights down, Film, house up during the film and down again
  - outro, Seating
  - the litter clock and its sweep
  - the five pre-show event requests and intermission on/off
  - director on, with 8 carried tiles on screen at the end

  The sprite list is the only thing the page's WebGL drawing reads from these elements, so identical lists mean the
  same picture. The beach-ball arms and loose popcorn/lost glasses were not on screen at the sample moments. Their
  code changes are small (cached live collections), but they are not separately proven.
- **Build time:**

  | Run | Old (`glBuildRef`) per frame | New (`glBuildFast`) per frame |
  |---|---|---|
  | with 140 pieces of litter (separate runs) | 1.56 ms | 0.35 ms |
  | alternating every 2 s in one page, litter swept (~3,170 frames each) | 0.74 ms (worst 1.6) | 0.18 ms (worst 0.6) |

  That is −76% to −77%. In one 15 s profile the list's inclusive time fell from 166 to 32 ms/s.
- No page errors. Memory: one small cached object per watched element.

## Open

- Not yet timed in OBS (portable 30/60/uncapped) or under the owner's real load. The GPU was given to Astra job 17.
- Not live. Promotion waits for the owner.

## Fix after Astra job 18 (3 Dec 2026, Claude)

Astra job 18 (`roxy3d/NOTES-A18-spritelist-timing.md`) found two visible regressions: floor litter missing (376 vs 236
sprites on a wide frame) and an empty hand after an interrupted popcorn pass. Its diagnosis was right: the observers'
callbacks were empty, and records the browser had already delivered to a callback (at a microtask checkpoint between
frames) are no longer returned by `takeRecords()`. A change made outside the frame callback, such as litter set from
opacity 0 to 1 in a later callback or a held item un-hidden when an event is cancelled, left a stale cached value. My
first parity run missed it because its litter was restored at full opacity on load.

Fix: both callbacks now drop the same cache entries (`sprDrop`, `sprBodDrop`); `takeRecords()` still runs at the
start of each list for changes made earlier in the same frame.

Checked with Astra's probes (headless Edge 2560x1440, real chat, full-house seed, ports 18771/18772):
- `sprscenario.mjs --pictures` (litter clock on, 140 pieces fading in, wide, close 2.6, lights-down fade, popcorn pass,
  the pass interrupted by a wide command): 0 differing lists over 8,581 frames, 0 after the interruption, and all five
  reference/candidate picture pairs byte-identical (SHA-256 of the PNGs).
- `SPR_PROP=popcorn-pass --props`: 0 differing lists through the full 15 s pass and its hand-off (1,775 frames).

Job 18's timing used the broken build. Its swept-floor numbers are hardly affected (no litter; the held-item fault
touches single sprites): uncapped under real load 233.0 -> 257.8 fps. The with-litter numbers included omitted drawing and need a re-run on this build.
