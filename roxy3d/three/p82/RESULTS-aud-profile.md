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
