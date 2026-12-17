# Astra 70 | Three.js texture memory | 17 Dec 2026

Applied locally on `experimental/threejs-world` over `6fab5f82` in `shared/three-materials.js` and `shared/three-flight.js`. All original art, manifests and URLs stay intact. The browser builds the compact textures in memory. No encoder, downloads of tools or assets, installs, live promotion, commit or PROGRESS change.

[Wide, director close, poll and counter](three/p70/compare-compact-lobby-sheet.jpg) · [Auditorium and flight](three/p70/compare-compact-aud-sheet.jpg) · [Release and reload](three/p70/recheck.jpg)

## How much is live together

One `cinema-3d.html?everyone=1` page on the RTX 3050 6 GB, headless Edge with ANGLE D3D11. The original 2.8 GB estimate misses simultaneous allocations. The parked lobby alone uses 3,477.49 MiB before the change. Flight A by itself references 1,941.49 MiB. Both parked rooms are bound even when only one is visible. The auditorium holds both lighting states for fades. Each flight adds both route sections at once. The original page kept those textures after returning.

| View | Original bytes | Applied bytes | Reduction |
|---|---:|---:|---:|
| Lobby with hall ready, before flight | 4,502,054,556 | 3,106,967,484 | 30.99% |
| Auditorium by direct cut, before flight | 4,502,054,556 | 3,106,967,484 | 30.99% |
| Flight A or B, either direction | 6,129,444,508 | 4,509,398,764 | 26.43% |
| Either room within 15 seconds of parking after flight | 6,129,444,508 | 4,509,398,764 | 26.43% |
| Either room after release | 6,129,444,508 | 3,106,967,484 | 49.31% |

### Decoded map storage in MiB, original → applied

Each GLB row includes shared maps. The union counts shared uploads once. A only and B only are increments above both warmed rooms. The 13 prints overlap between the lobby and A. One print is common to all four roots. A also uses 16 lobby bakes. B uses all 30 hall bakes.

| Set | Uploads | Base | Light | Gloss | Emit | Prints | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| p63/lobby | 145 → 144 | 2048.00 → 1485.50 | 512.00 → 373.91 | 512.00 → 383.48 | 368.00 → 146.57 | 37.49 → 37.49 | 3477.49 → 2426.95 |
| aud/aud | 31 → 31 | 448.00 → 370.54 | 128.00 → 113.22 | 128.00 → 32.00 | 112.00 → 20.33 | 3.74 → 3.74 | 819.74 → 539.82 |
| route/A | 81 → 81 | 1088.00 → 971.19 | 272.00 → 243.63 | 272.00 → 242.65 | 272.00 → 194.99 | 37.49 → 37.49 | 1941.49 → 1689.95 |
| route/B | 34 → 34 | 512.00 → 393.27 | 144.00 → 120.37 | 144.00 → 38.48 | 112.00 → 20.33 | 3.74 → 3.74 | 915.74 → 576.17 |
| Both warmed | 175 → 174 | 2496.00 → 1856.04 | 640.00 → 487.13 | 640.00 → 415.48 | 480.00 → 166.90 | 37.49 → 37.49 | 4293.49 → 2963.04 |
| A only | 52 → 52 | 832.00 → 767.97 | 208.00 → 192.71 | 208.00 → 193.04 | 208.00 → 147.39 | 0.00 → 0.00 | 1456.00 → 1301.11 |
| B only | 3 → 3 | 64.00 → 22.73 | 16.00 → 7.15 | 16.00 → 6.48 | 0.00 → 0.00 | 0.00 → 0.00 | 96.00 → 36.35 |
| Flight union | 230 → 229 | 3392.00 → 2646.74 | 864.00 → 686.99 | 864.00 → 615.00 | 688.00 → 314.28 | 37.49 → 37.49 | 5845.49 → 4300.50 |

Measured WebGL 2 texture creation, levels and deletion with URLs tagged during renderer initialization. Summed actual allocated dimensions × 4 bytes for RGBA8 or sRGB-alpha, including every print mip level. The independent totals agree with the page's texture byte counter through release and reload. These are decoded material allocations. Driver padding, physical residency under pressure, depth, multisampling, geometry, render targets, the color LUT, live overlays, chat and other applications are separate. For scale, the warm run also observed about 346 MiB of untagged 2D textures initially and 442 MiB after landing. The flight still leaves limited headroom on a 6 GB card. No OBS or VLC load test or timing measurements.

## Decisions

- **Pack solid areas at load.** Preserve the full texel grid on every 4K base. Test each 64×64 tile plus a one-texel border for one exact RGB value. Store that value directly or a pointer to a 66×66 tile with its original bilinear neighbors. The shader fetches the lookup from the same texture. Keep dense sheets intact if savings would be below 6%. The flight union has 119 compact textures. Packing and deduplication alone measured 3,177,552,124 bytes warmed and 4,579,983,404 in flight. This trades CPU work and scratch memory at load plus an extra shader lookup for smaller allocations. Without an available OffscreenCanvas 2D context the original bitmap path stays available and those savings and route disposal do not apply.
- **Resize only the eight auditorium gloss maps** from 2048² to 1024², including the ones reused in B. This saves another 70,584,640 bytes over packing, or 96 MiB against the original gloss sheets. No visible difference in the seating, film or B comparisons. All other gloss, light, emission, print and base grids retain their resolution.
- **Reject wider reductions.** From measured dimensions, halving all 2K light or all 2K gloss maps would each save 480 MiB warmed and 648 MiB in flight. Halving both would save 960 and 1,296 MiB. Halving emission would save 360 and 516 MiB. The counter, garland bulbs, star and glossy trim lose detail. Hall light also exceeds 0.5 in local tiles. Small bright emission details change even with a low hall average. See the candidate crops below.
- **Keep print mipmaps.** The bakes already have one level. Removing the print chains would save 9.37 MiB but visibly aliases small poster faces and lettering. The worst flight A print tile reaches 3.239. The panel and posters keep the original sampling.
- **Keep RGBA8.** RGB8 and RGBA8 gave identical readback on the 4K doors atlas ([paired preview](three/p70/native-rgba-rgb.png), RGBA left). Two alternating sets of eight cleared and read-back 4096² textures registered 720/673 MiB for RGB8 and 674/673 MiB for RGBA8 in whole-GPU readings. The readings are noisy, with no repeatable 128 MiB saving. No RGB saving is credited.
- **Share identical data.** The 229 distinct paths yielded 229 unique decoded hashes. The 4×4 zero map had two uploads solely from UV channel keys. Packed shaders supply explicit coordinates. Sharing that upload saves 64 bytes. All others retain their color space, wrapping and sampling distinctions.
- **Keep direct cuts warm.** Disposing every non-lobby map in a separate trial left 144 textures and 2,544,844,044 bytes, with lobby RGB mean difference 0.000015. That would put 562,123,440 bytes of uploads in front of a hard cut to the auditorium, and over 2.54 GB in the opposite direction. Both parked rooms therefore stay ready. Release only the 55 flight-exclusive GPU maps after a 15-second reversal window. Their decoded buffers cost **1,402,431,280 bytes (1.31 GiB) of system RAM** after first use. Later departures upload in batches of at most 64 MiB with the parked room visible until ready. A cut cancels preparation. This can delay departure. No claim about latency or speed.

## Visual gate

Each row links to side-by-side candidate crops at native scale. First five numbers are region mean absolute RGB error, 0–255, for half-width and half-height maps or disabled print mipmaps. Final three are the applied result. Regions use left,top–right,bottom in a 1920×1080 frame. Worst tile is the largest mean over a 16×9 grid of 120×120 tiles. All applied regions and tiles pass the strict <0.5 gate. I saw no visible change in the paired views.

| View and region | Light | Gloss | Emit | No print mips | Light + gloss | Applied full | Applied region | Worst tile |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [lobby](three/p70/before-lobby-detail.png) 525,244–1540,862 | 1.2156 | 0.9084 | 1.0253 | 0.1094 | 2.0545 | 0.00149 | 0.00187 | 0.00502 |
| [close](three/p70/before-close-detail.png) 520,315–1400,920 | 1.1291 | 1.2061 | 0.6245 | 0.1572 | 2.2468 | 0.00175 | 0.0017 | 0.00604 |
| [counter](three/p70/before-counter-detail.png) 290,270–1560,910 | 1.9095 | 2.2255 | 0.9590 | 0.0000 | 4.0185 | 0.00137 | 0.00112 | 0.00704 |
| [poll](three/p70/before-poll-detail.png) 420,191–1500,878 | 0.5494 | 0.5750 | 0.2607 | 0.0237 | 1.0643 | 0.00145 | 0.00104 | 0.00701 |
| [aud](three/p70/before-aud-detail.png) 480,380–1555,965 | 0.1430 | 0.0253 | 0.0159 | 0.0000 | 0.1598 | 0.01545 | 0.0252 | 0.16245 |
| [dark](three/p70/before-dark-detail.png) 450,330–1470,910 | 0.0569 | 0.0060 | 0.0157 | 0.0000 | 0.0606 | 0.00347 | 0.00587 | 0.03604 |
| [A](three/p70/before-A-detail.png) 583,214–1422,920 | 0.2337 | 0.2790 | 0.0955 | 0.2189 | 0.4823 | 0.00077 | 0.00062 | 0.00354 |
| [B](three/p70/before-B-detail.png) 481,256–1419,874 | 0.1270 | 0.0403 | 0.0201 | 0.0000 | 0.1579 | 0.02978 | 0.04249 | 0.2915 |

Compared against the current page's original maps, with no plate reference. Each pair replays the same WebGL scene and overlays in the same animation callback, swapping the visible sampler inputs between the original textures and the candidate. This holds camera, lighting and real people fixed. DOM labels are outside the measurement. Repeat-original controls reached at most 0.00464 region mean in B. The highest applied individual channel difference was 18 in B, where 0.0068% of pixels exceeded 8. Flight samples use rows 715 and 1390. Full-size PNG pairs are in `three/p70/compare-{view}-{current,compact}.png`, named as in the table. Use `compare` for the final look. The earlier packing-only run started in the auditorium and provides allocation data only.

## Checks and limits

- Existing local tools and read-only DGG relay on 18781, isolated server 18780 and headless browser control 18782. External page requests blocked, with expected resource errors in the first baseline run. Remote content fidelity is outside the check. No owner services or fake people. The candidate screen received 156 live messages, final matched comparison 88, release test 216 and unmodified-page smoke 125.
- `warm.log` records 174 → 229 → 174 uploads, immediate reverse, a direct cut during rewarming at 177, cleanup, another forward flight and a later reverse. Exactly 55 flight PNG requests on first use and zero additional requests across repeat trips. The applied code also defers cleanup if an interrupted initial bind is still pending. That specific slow-load race was not separately forced.
- `native.log` verifies the applied files with no shader, source or allocation instrumentation. Both directions restored the expected counts in bytes, with no reported WebGL or page exceptions. Two immediate cut screenshots caught the outgoing picture before repaint. See the settled views in the comparison sheets and `recheck.jpg`. No test listeners or headless jobs left. Both JS files passed `node --check` and `git diff --check`.
- Local evidence under `roxy3d/three/p70/` includes `pixels.json`, `before-*.json`, `warm-*.json`, `probe.log`, `before-errors.json` and `compare-errors.json`. Run `node roxy3d/three/p70/memory.cjs` to print the tables from saved data. The JSON error arrays contain full mean, region mean, maximum channel delta, percent of pixels over 8 and worst tile mean.

STATUS: COMPLETE — Astra 70 applied locally. Memory and visual checks passed. No promotion or commit.
