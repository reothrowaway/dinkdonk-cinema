# Astra 75 | Three.js promotion refresh and regression checks

17 Dec 2026 · `standby-3d` · `experimental/threejs-world` at `54e7e842` · local QA only

[Promotion and rollback](three/p69/PROMOTE.md) · [Manifest](../package/three-v1.sha256) · [Hosted lobby](three/p75/web75lobby.jpg) · [Hosted seating](three/p75/web75seats.jpg) · [Hosted Film](three/p75/web75film.jpg)

## Runtime pack

The refreshed v1 list contains **247 files, 658,500,486 bytes**, up 1,812,648 bytes from 242 files. The size excludes the manifest itself. Its SHA-256 is `061925e2418e8f92f1d851184d77fabff3223b11b1834536ea73987ba19ba745`. The original 242 digests are unchanged.

| Added runtime path | Bytes | Consumer |
| --- | ---: | --- |
| `roxy3d/three-ktx2.json` | 24 | Material loader's empty PNG-release index |
| `roxy3d/three/p72/lenses.json` | 44,748 | Winter lamp locations |
| `roxy3d/three/p72/practicals.png` | 478,638 | Lobby lighting |
| `roxy3d/three/p73/rolls.bin` | 1,083,204 | Winter cornice mesh |
| `roxy3d/three/p73/wrap.png` | 206,034 | Snow sheet |

Job 73 superseded `p72/rolls.bin` and `p72/wrap.png`. Neither is requested. The auditorium halo and spill changes use existing maps and shader code. The loader still uses PNGs. No compressed sidecars are included. The only permitted sibling outside the world directory is the exact index name. Both builders use the same checked list and report the count and payload.

At this revision three files in the manifest are tracked. The pre-existing local ignore changes expose 240 and four winter assets remain ignored. The guide names all four for explicit staging after review. Preserve the LFS rule for the 114,034,380-byte lobby GLB. The local ignore and attribute edits belong to the previous work and were left alone.

## Build evidence

- Used the existing job 69 shareable zip for its sanitized template, corner-pin shader and relay. Built to fresh `cache/job75` subdirectories with `--base-package` and the package builder's `--zip-dir`. No dependency install. The archive is `Y:\Angelthump-archive\standby-3d-scratch\job75\DinkDonk-Cinema.zip`, **2,172,675,708 bytes**, SHA-256 `0600a802b56287616c0edbf56950635af81eea58ddd9f87f6712d5d6def986b4`.
- Extracted from Y before testing. All 15,106 file paths and SHA-256 hashes matched the package build, 2,305,544,762 bytes expanded. Both outputs matched all 14,903 selected art entries including the manifest. Each had exactly the selected 3D assets, all 23 vendored files, the branch world page and shared 3D scripts. Checked draft 16 with 10,293 auditorium files, all three 3D collection sizes and the presence of the legacy collections.
- The built hosted server matched `web/server.js` by SHA-256. All five offline tests in `web/test/security.test.js` passed against that server on 18785. The manifest checks rejected traversal, another sibling, a duplicate, a corrupt index, a missing index and a short pack. Local QA scripts are in `three/p75/` including `verify.cjs`, `hash.cjs`, `windows.cjs`, `soak.mjs` and `zip.mjs`.
- Isolated headless Edge at 1920 × 1080 with `?everyone=1`, real DGG traffic and no injected chat. External browser HTTP requests were blocked. No frame timings or speed tests. OBS protocol peers exercised scene decisions and warm-up with a local image for screenshot replies. This does not verify a real film capture, OBS compositing or the hosted deployment.

## Hosted on loopback

The server on 18788 used isolated room data. The unkeyed world was refused, the setup link passed, the keyed template loaded and the second room remained empty at the first check. The panel and world used the correct key. Two room records shared one world ID, four event streams opened and both chat sockets received the relay. The fresh lobby showed the night grade, snow, lamps and real speech. Opening the poll and flying to 29 occupied seats with speech matched all 247 requests. The full reverse flight, direct cuts both ways, slide gating, Film with filter 5, T1 through T3, reversed T3 and T2, and Stop ran through the linked panel. The only program changes were T1 to Film fullscreen and T2 back to DinkDonk Cinema.

The uninterrupted console check ran 07:37:49–07:57:49 UTC on 17 Dec 2026. Recorded 917 MSG frames across the paired connections, including duplicate delivery to the two screens. There were **zero console errors, page exceptions or local HTTP errors**. There were 56 warning messages. The first six recorded were the existing ANGLE X4000 compiler diagnostic for `f_decodeMap` seen in jobs 72 and 74. The hosted logger counts later warnings without retaining their text. The shader returns a value on both paths and I found no associated rendering failure. The [last view](three/p75/web75final.jpg) was still in the occupied auditorium. See [hosted log](three/p75/web75.log).

## Extracted zip

[Fresh lobby](three/p75/zip75lobby.jpg) · [Occupied seats](three/p75/zip75seats.jpg) · [Lights down](three/p75/zipB-fade-down.png) · [Dark](three/p75/zipB-film-down.png) · [Lights up](three/p75/zipB-fade-up.png) · [Lit](three/p75/zipB-film-up.png)

- A new room stayed on `/cinema-3d.html`, with paired records and two chat sockets. I checked the lit neon and practicals, Christmas snow, marquee, night grade and real speech in the lobby and the occupied auditorium. The first landing had 27 occupied seats and the second had 29. Both runs requested the exact 247 paths. The selected night grade was `clear`.
- After the aperture and foreground draw, all 21 [samples](three/p75/zipB-aperture.json) across both house fades including the endpoints gave alpha 0 at the projected center and four inset corners (105 checks). The outside pixel stayed 255. Auto restored the center to 255. No GL errors. White in the screenshots is the browser background through the transparent opening.
- Tested the reverse flight interrupted by a direct cut, both panel cuts and both bridge cuts. The bridge disabled shots during a deliberate peer disconnect and reconnected. Slide gating, T1, T2 to hold, T3 to wide, reverse T3, reverse T2 and Stop passed. The bridge warmed the same source and changed program only at T1 and T2.
- Forced WebGL loss and restoration in the [occupied auditorium with Film active](three/p75/zipBrestored-aud.jpg) and again in the [lobby](three/p75/zipBrestored-lobby.jpg). Each reloaded into its own room, restoring four streams and two chat sockets. The hall was ready and the context reported no errors. No console errors, page exceptions or failed HTTP responses before fault injection.
- Browser request interception deliberately returned HTTP 503 three times for a route A base sheet and once for a B base sheet. The failed trip stayed in the lobby with a retry message and the original resident total. The next Fly refetched A on attempt four and reached the auditorium. B succeeded on attempt two and stayed cached. The [return trip](three/p75/zipBreplay.jpg) needed neither map again. The only four HTTP and console errors were the four forced failures. No page exceptions. [Regression log](three/p75/zipB.log).

### Streaming and uploads

The first QA script stopped at a fixed wait for the full parked-room byte count after the seats appeared. The second captured a [partial stream](three/p75/zipB-stream.json) and flagged the final checkpoint while the other room was still warming. That run completed the other checks including the retry and return to 3,106,967,484 bytes. An early sample during background uploads is insufficient to judge a settled room. I reran the landing separately with `warm.mjs`, waiting for the initial resident total before testing the parked hall.

The [final trace](three/p75/warm75-stream.json) and [log](three/p75/warm75.log) passed all five checkpoints. The material allocation was 3,909,155,836 bytes with A and lobby, 1,772,040,988 for A alone, 2,372,283,916 with B preloaded, 604,161,628 on B and 3,106,967,484 after both parked rooms warmed. The WebGL counter recorded texture deletions at transitions and no GL errors. The isolated window test also passed both directions at the largest authored row step and 80 aborted preload sequences. These totals count material textures only.

In the settled lobby and settled auditorium I instrumented 100 world draws each with 100 grade passes and 1,200 blur passes per room. The spill vector changed through 24 and 25 distinct values respectively. No intercepted 2D texture or buffer uploads occurred within those render calls. All four lamp geometry attributes and the 153 tracked texture versions stayed unchanged in each settled sample. The earlier hall probe overlapped the deliberate warm-up of lobby textures. This check covers the world and lighting passes, excluding chat sprites and other page layers.

## Handoff

No reproducible renderer regression required a code or look change. Changes are confined to the manifest, shared pack selection, both build scripts, the promotion guide and these notes, with local QA evidence under `three/p75/`. Stopped the test servers, relay, bridge, protocol peers and headless browsers. Checked their PIDs and found no listeners on 18785–18789. Removed the temporary build, extracted package, base templates and isolated hosted room data. The Y archive remains. Weekly usage was 49%. No downloads, installs, live edits, PROGRESS edits, staging, commits, pushes or deployment.

STATUS: COMPLETE — Astra 75 refreshed and verified locally. Hold promotion for the owner.
