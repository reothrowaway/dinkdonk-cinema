# Job 42 · Emote playback at DGG speed

16 Dec 2026 · `experimental/emote-speed` · baseline b8a6492f (brief on 37e51407).

AlienPls used to change pose every 400 ms. It now advances every 50 ms, the same as the chat GIF. RIPBOZO went from 16 poses held for 840 ms each to 444 at 30 ms each. Its actual loop is 13.32 s. The old grouping rounded it up to 13.44 s. A 30 fps output samples the current pose at each draw, so it can skip a source frame when the source runs faster than 30 fps. Playback stays on time.

## How it works

- `shared/gl-emotes.js` supplies the sampler and atlas to the auditorium, the lobby via `gl-lobby-emotes.js`, the T1/T2/T3 shots and the flight. Removed the other WebP reduction in `gl-lobby2.js`. The QA run served candidate scripts on the QA pages before the six branch scripts were replaced. No HTML, room loading gates, FPS choices, art or HTML fallback changes.
- Decode every frame at source size with ImageDecoder. Sum individual delays, use the page clock for synchronized animated images and search cumulative end times. [Chromium's decoder](https://chromium.googlesource.com/chromium/src/%2B/HEAD/third_party/blink/renderer/platform/graphics/deferred_image_decoder.cc) treats delays of 0–10 ms as 100 ms. MOPPING uses DGG's current 32 px GIF when available. The janitor keeps cpMOP.
- Read the page's actual CSS animations. Sample each simple sheet at its step centers with browser easing and direction, including alternate legs. Use the existing walker phase as a stable key for each CSS start. Preserve delays, wrapped positions, transforms, tint, sleep poses and CSS end states. Continuous curves and finite intros are sampled at about 60 Hz. For multiple tracks, find their common period and sample it when it fits in 360 samples. For longer combinations seek CSS at elapsed time when the sample changes, at intervals of at most 1/60 s or a shorter sprite step. These curves are an approximation between samples.
- Keep the existing cell scales. The lobby, shots and flight use 4096² textures. Short sequences can stay resident. Long ones use one cell per simultaneous pose, shared across walkers when possible. A cell used in this draw stays pinned through the draw. Align moving rectangles to 16 px and upload their premultiplied RGBA and four 2×2-filtered mips only when the pose changes. Static additions and custom pictures still batch their atlas mip generation. No whole-sheet generation on animation ticks.
- An LRU holds prepared cell pixels and mips for reused poses. The limits are 512 MiB per room atlas and 32 MiB for each shot or flight atlas, plus source decodes, scratch space and any overlap during an atlas swap. Complex time seeks bypass that cache. The first version rebuilt the cell mips on every repeat. Caching brought uncapped auditorium upload calls from 0.124 to 0.021 ms/draw in separate visits. Casts differed.
- In `shared/gl-room.js`, the auditorium opts into an 8192² texture on devices that support it. It keeps already drawn poses on the GPU until the occupied rows pass 6500 px. Remaining poses then stream through reusable cells. Existing tile math assumes a 4096² sheet, so the room renderer corrects the UV inset on the larger texture to keep exactly 1.5 texels on each edge. This costs up to 256 MiB extra texture storage including the mips. The 4096² path streams from the start. The size check does not measure free GPU memory.

## Source and room checks

Used the [DGG stylesheet](https://r2cdn.destiny.gg/emotes/emotes.css) in a plain document and the image URLs it selected. Captured each stepped CSS pose in Chromium at the middle of its interval. For animated images, independently decoded the original GIFs and delays with Pillow to avoid browser screenshot jitter. In each real-chat QA room, requested each name from its actual atlas and read the WebGL cells back at the corresponding times, including the loop boundary. No fabricated messages or chatters. The room readbacks test the full sequence independently of display rate.

Both rooms matched every count and delay below, with zero wrong midpoint indices, blank captures or GL errors. First and last pose mip checks found no empty levels. MAE is the mean absolute RGB difference on black, 0–255, after scaling back to source size. Both rooms gave the same values. Resampling and premultiplication make small pixel differences expected.

| Emote | Frames | Delay ms | Loop ms | MAE |
|---|---:|---:|---:|---:|
| AlienPls | 128 | 50 | 6400 | 3.00 |
| RIPBOZO | 444 | 30 | 13320 | 2.10 |
| WHISPERING | 430 | 20 | 8600 | 2.53 |
| HUH | 100 | 20 | 2000 | 1.95 |
| Cooked | 82 | 20–40 | 1680 | 2.70 |
| NAILS | 160 | 46.875 | 7500 | 4.50 |
| Askers | 99 | 35.354 | 3500 | 1.61 |
| CuckCrab | 92 | 40 | 3680 | 3.27 |
| Aware | 57 | 28.947 | 1650 | 4.56 |
| WooYeah | 22 | 80 | 1760 | 3.77 |
| NODDERS | 4 | 80 | 320 | 3.85 |
| peepoRiot | 8 | 100 | 800 | 3.06 |
| MOPPING | 4 | 30 | 120 | 3.90 |
| DankWave | 10 | 20 | 200 | 2.99 |
| WOOF | 17 | 61.765 | 1050 | 1.26 |
| PEPE | 1 | still | — | 4.57 |
| YEE | 1 | still | — | 3.80 |

CAUGHT held after 300 ms and GIGACHAD after 1500 ms. GODSTINY currently exposes no active keyframes, so only its still state could be checked. Sleeping AlienPls stayed on one pose. Gold WEOW, purple Cabge and cpMOP (15 frames, 380 ms) loaded. Separately checked advancement for Sippy, BONK, BLICKY, MALARKEY, SICKO and KYSNOW. These spot checks do not cover every pose of every DGG emote.

## Short tours

Before → after, with the original and candidate scripts in isolated GPU-enabled headless Edge at 1920×1080. Real chat via a separate relay, everyone=1, glroom=1, director and events off, requested filters off. No competing Blender work. Uncapped used fps=0 with browser vsync and its frame limit disabled. The 60 and 30 settings delivered about 54 and 27 room draws/s here in both versions.

The lobby went wide for 3 s, into the poll for 3 s, close for 2 s (3.97×), out for 3 s and recovered for 2 s. The auditorium went wide for 3 s, followed a chatter while dimming for 5 s, held close for 2.5 s, went wide while brightening for 5 s and recovered for 2.5 s. Inspected wide, zoomed and lights-down captures. Each visit had its own live audience. The uncapped comparison uses the later 12.2 s warmups on both sides. Original capped visits had 8.8 s warmup, candidates 12.2 s. The cast changed substantially during the job, especially in the auditorium.

Counted room draw entries and the largest gap between draws within each window. These are page measurements. CPU sums renderer process time per draw. Upload measures JS wall time in all WebGL2 texSubImage2D and generateMipmap calls, including other textures and excluding asynchronous GPU completion. RAM is the summed renderer working set and VRAM is whole-board use, both peak samples at the five window ends. Neither isolates allocations by the atlas.

| Room and cap | Walkers | Draws | Draws/s | Worst ms | CPU ms/draw | Upload ms/draw | RAM MiB | VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lobby uncapped | 37 → 41 | 7036 → 10040 | 539.7 → 770.8 | 37.6 → 20.0 | 3.06 → 2.10 | 0.012 → 0.015 | 716 → 902 | 3564 → 3489 |
| Lobby 60 | 33 → 40 | 703 → 700 | 53.8 → 53.7 | 57.7 → 25.2 | 3.49 → 7.63 | 0.053 → 0.351 | 645 → 1057 | 3612 → 3483 |
| Lobby 30 | 33 → 39 | 352 → 350 | 27.0 → 26.8 | 43.6 → 41.3 | 5.44 → 6.25 | 0.105 → 0.235 | 623 → 778 | 3588 → 3464 |
| Auditorium uncapped | 98 → 94 | 4606 → 4407 | 255.3 → 244.3 | 170.9 → 20.9 | 5.48 → 5.59 | 0.001 → 0.000 | 1167 → 839 | 2335 → 2690 |
| Auditorium 60 | 43 → 95 | 953 → 952 | 52.8 → 52.8 | 199.7 → 196.7 | 5.51 → 7.88 | 0.002 → 0.003 | 935 → 858 | 2607 → 2676 |
| Auditorium 30 | 44 → 96 | 478 → 481 | 26.5 → 26.7 | 217.7 → 206.2 | 9.55 → 13.82 | 0.003 → 0.004 | 964 → 861 | 2545 → 2721 |

Draws/s and maximum gap in ms by camera window. The auditorium moves in while dimming and out while brightening.

| Room and cap | Wide | In | Close | Out | Recovery |
|---|---:|---:|---:|---:|---:|
| Lobby uncapped | 526 / 10.5 → 658 / 4.3 | 578 / 18.7 → 826 / 18.5 | 653 / 4.4 → 1012 / 18.9 | 519 / 37.6 → 761 / 20.0 | 421 / 8.1 → 631 / 4.7 |
| Lobby 60 | 53 / 57.7 → 54 / 25.2 | 54 / 28.2 → 54 / 20.9 | 54 / 20.6 → 54 / 24.2 | 54 / 20.6 → 54 / 21.5 | 54 / 20.9 → 53 / 24.5 |
| Lobby 30 | 27 / 43.6 → 27 / 40.6 | 27 / 40.1 → 27 / 40.3 | 27 / 40.6 → 27 / 41.3 | 27 / 41.0 → 27 / 40.8 | 27 / 40.5 → 26 / 40.5 |
| Auditorium uncapped | 464 / 5.0 → 328 / 8.6 | 198 / 170.9 → 227 / 20.8 | 261 / 13.3 → 267 / 11.7 | 223 / 47.6 → 229 / 20.9 | 177 / 22.4 → 189 / 20.0 |
| Auditorium 60 | 54 / 28.3 → 54 / 21.3 | 51 / 199.7 → 50 / 196.7 | 54 / 20.7 → 54 / 26.7 | 53 / 66.5 → 54 / 61.5 | 53 / 24.8 → 54 / 25.3 |
| Auditorium 30 | 27 / 40.4 → 27 / 40.5 | 25 / 217.7 → 26 / 206.2 | 27 / 40.5 → 27 / 40.5 | 27 / 70.8 → 27 / 52.3 | 27 / 88.7 → 27 / 53.7 |

### Interpreting the runs

The original auditorium sampler missed some CSS animations entirely. For example, at 85 walkers it reported seven animated names in the wide window, compared with fifteen in the updated room. The first 4096² version with a larger CPU cache still needed about 0.075 ms/draw in upload calls and ran at 255 draws/s versus the old 329. The larger GPU texture alone left one CSS track seeking every frame. Combining the common-cycle cache and GPU retention reached 302 draws/s at 87 walkers. The final implementation also indexes resident poses directly and preserves the prop tile inset.

In the final uncapped auditorium visit, previously drawn poses stayed on the GPU and there were no texture updates during the two settled windows. The final baseline rerun had 98 walkers on average versus 94 in the candidate. Uncapped auditorium throughput fell 4.3% overall, mostly in the opening wide window (464 → 328 draws/s). CPU per draw rose 0.11 ms overall. The moving windows reached 227 and 229 draws/s with 94 walkers. The largest gaps fell to 20.8 and 20.9 ms on that visit. Earlier and capped visits show that the intermittent long lights-down gap still exists. Capped draws/s stayed close to baseline with a larger crowd, with higher CPU time per draw. Chat, camera targets and loading activity varied, so these runs cannot isolate the speed difference due to the code alone. The 60 lobby return was repeated because the camera picked up a follow on the first attempt. The repeat reached 1.01×. Lobby 60 CPU rose from 3.49 to 7.63 ms/draw. Its cast included PARDNER on the on-demand CSS path, which still incurs style sampling and repaint work. The first run used 3.76 ms/draw but ended at 1.85×, so it is excluded from the table.

## Playback and checks

- Local [10-second comparison](../cache/a42/emote-speed.mp4), 960×540 at 30 fps. DGG source GIFs alongside 1:1 crops from 1920×1080 QA lobby WebGL captures. For the comparison only, locked the camera wide, hid speech overlays and put the two emotes on existing counter clerks. Both room captures and the originals start together and use the same 300 timestamps. All sampled indices matched each version's timeline. This isolates playback from capture jitter. Other people are from real chat.
- Local [portable OBS flight](../cache/a42/flight.mp4), 30 fps. Recorded the complete 53.333 s Christmas flight plus lead and tail in the isolated QA profile. 103 of 103 cards drawable, 42 from the lobby and 61 seated. The flight exposed 128 AlienPls poses over 6400 ms. OBS wrote 1731 video frames. Checked decoded frames from the lobby through the auditorium. The recording uses the page's flight without an OBS scene switch or film capture. Both videos preceded the final cache tuning. The flight script itself is unchanged since recording. Rechecked the final sampler in both rooms and the shot atlas after tuning.
- Checked the branch pages without script overrides at fps=30. Both rooms loaded with real chat, no console or page errors. Inspected T1, T2, hold and T3, with space left in the shot atlas. These are spot checks. Only the two room atlases received the full per-pose comparison. The flight diagnostic counts precomputed poses, so it can omit complex tracks sampled on demand.
- Local evidence stays under the ignored `cache/a42/` in this worktree. Keep both MP4s before removing the worktree. Source tests and timings use Chromium with ImageDecoder. If decoding is unavailable or fails, animated images can fall back to a still. Extreme numbers of simultaneous distinct poses can exhaust a sheet. No atlas overflow was observed.
- Branch only for Claude's review. No changes to main, live services, hosting or the zip.
