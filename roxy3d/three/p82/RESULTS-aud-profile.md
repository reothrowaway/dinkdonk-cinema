# 3D auditorium profile, 17 Dec 2026 (Claude)

Uncapped (`?fps=0`), real chat (about 40-55 people outside, 120 seated), branch `experimental/threejs-world`,
off-screen Edge 2560x1440, RTX 3050 6 GB laptop GPU. Tool: `tour.mjs` (now with a per-frame WebGL GPU timer,
GPU power, clocks and limit reason, and texture upload volume). Profiles: `profiles/`.

## GPU headroom (GPU time per frame at full power)

During every uncapped test the GPU sat at its 75 W power cap (limit reason `0x4`, software power cap) at about
1,600 MHz. That is this laptop's full-power state, so the numbers below are the scene's GPU work at full power.

| Moment | GPU ms per frame | Share of GPU at 30 fps | Share at 60 fps |
|---|---|---|---|
| Wide, zooms, house lights | 7.4-8.5 | 22-26 % | 45-51 % |
| Film on screen | 9.6-10.5 | 29-32 % | 58-63 % |
| T1-T3 screen shots | 8.9-9.1 | 27 % | 54 % |
| Beach-ball event | 11.7-12.0 | 35-36 % | 70-72 % |

The single most expensive frame in each moment was 10-25 ms of GPU time (one 38 ms outlier while the lights settled).

## The 100-300 ms stalls

- They are not GPU work: no frame took more than 10-25 ms on the GPU while the gaps between frames reached 100-350 ms.
- CPU profile (`t4-aud-prof.cpuprofile`, analyzed with `frames.mjs`): 85 % of the time in frames over 30 ms is inside
  `texSubImage2D` called from `gl-emotes.js` `paint()`, i.e. animated emote poses being re-uploaded into the 4096²
  streaming atlas. Upload volume: 60-110 MB/s, 8-23 pose uploads per frame.
- Mechanism: uncapped, the page queues frames faster than the GPU finishes them; a large upload then waits until the
  GPU process can take it. With a frame cap leaving GPU idle time the queue stays short, but a GPU shared with OBS and
  VLC on stream can fill the queue the same way.

## Tried

| Change | Uploads | Gaps over 50 ms (short tour) | GPU ms per frame | VRAM | Verdict |
|---|---|---|---|---|---|
| Base (4096² streaming atlas) | 60-110 MB/s | 226 | 7.5-12 | 3.6-4.2 GB | - |
| Pixel-unpack-buffer uploads | same | no better (stall moved to `bufferSubData`) | 11.2-15 | same | reverted |
| `?emoteatlas=8192` (poses kept on GPU) | ~0 | 87 | 9.0-12.9 (+1.5-2) | +400 MB | not promoted: costs GPU time and VRAM |

Open: cut the upload volume itself (re-upload fewer pose changes per second, for example only for walkers on screen or
at a lower emote frame rate), then re-measure with the same tour.

Presented-frame counts from the trace are not usable with the off-screen window (the compositor drops its frames).

## Follow-up: big emote store re-test and swap fix (17 Dec 2026)

| Run (short tour, uncapped) | Store | GPU ms/frame | Renderer CPU ms/frame | GPU-process CPU ms/frame | Gaps >50 ms | Page VRAM peak |
|---|---|---|---|---|---|---|
| t6 base | 4096 | 9.46 | 11.1 | 15.6 | 226 | 3.0 GB |
| t8 base | 4096 | 9.32 | 14.1 | 15.5 | 101 | 2.4 GB |
| t6 big | 8192 | 9.97 | 8.2 | 20.2 | 87 | 3.1 GB |
| t8 big | 8192 | 9.63 | 11.0 | 19.6 | 51 | 4.15 GB (two big sheets alive) |
| t9 big + swap fix | 8192 | 9.60 | 9.8 | 19.4 | 229 | 3.1 GB |
| t10 base + swap fix | 4096 | 8.76 | - | - | 361 | 2.8 GB |

- The big store is not a measured gain: GPU-process CPU +4 ms and GPU +0.3 ms per frame, renderer CPU -2.5 ms. It stays
  opt-in (`?emoteatlas=8192`).
- The long-gap count swings 101-361 between runs of the same build, so under uncapped GPU saturation it is not a usable
  metric. Judge by GPU ms and CPU ms per frame.
- Kept: the face-bank swap frees the old sheet at once (`dispose()` in `gl-emotes.js`, `three-faces.js`), so at most two
  sheets are ever alive; an 8192² sheet warms its successor only at 95 % full.
