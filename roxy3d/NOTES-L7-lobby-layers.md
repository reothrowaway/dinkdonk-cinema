# Avenue 7, lobby compositor hygiene: first pass (Claude, 5 Dec 2026)

Owner, 4 Dec 2026, after Astra job 22 (`experimental/obs33`, NOTES-A22): "Yes, start it". Job 22's trace found the lobby
is limited by Chromium compositing and GPU-process work (~300 layers, Overlap the top reason, ~1,500 repeat raster
tasks per close-up, no tile memory shortage). Branch `experimental/lobby-layers`, `lobby-qa.html` only; live untouched.

Rig: headless Edge (GPU on, RTX 3050), 2560x1440, test server 18771 serving this worktree, test relay 18772, real DGG
chat (`?everyone=1`), 43-60 walkers. Tools: `roxy3d/tools/lobby-layers.mjs` (layer census at wide / close / wide plus
10 s of layer churn), `roxy3d/tools/lobby-perf.mjs` (uncapped ABBA: wide 8 s, close-up 6 s, wide, close-up, wide;
rAF fps, p95, worst; main-thread ms per frame). Round-to-round noise is large (the same baseline gave 199-295 fps
wide), so only consistent differences count.

## Census, current QA lobby (wide)

303 layers, 301 drawing, 60 MP. Reasons: Overlap 112, Canvas 75, WillChangeTransform 65, Trivial3DTransform 56,
WillChangeOpacity 54.

- 61 canvases (24 MP): the prop-loop sprite sheets and the additive-light canvases of 11 Nov. Deliberate (see below).
- 54 walker layers (`.w { will-change: transform, opacity }` plus `translate3d(.., 0)`).
- ~80 prop pictures (`img.prop`, `img.prop.mqfade`) and 13 prop loops promoted only for Overlap.
- Churn over 10 s: +267 / -265 drawing layers (props switching on and off layers as walkers and cars pass behind
  them: img.prop x123), 2,247 layer resizes (walker layers x1,582).

## Measured levers (uncapped, means)

| Variant | Layers (wide) | Wide fps | Close fps | Main thread ms/frame | Verdict |
|---|---:|---:|---:|---:|---|
| current QA lobby | 303 | 241 / 285 / 211 (three runs of the test) | 233 / 296 / 228 | 3.2-4.2 | baseline |
| `?addgl=0&loopcv=0` (light canvases back to blending) | n/a | 73 | 94 | 5.1 | 3x slower: the canvases are essential |
| `?wwc=0` (no walker will-change) | 311 | 219 | 231 | 4.2 | no gain: translate3d still layers them |
| `?propwc=1` (every prop always on a layer, no churn) | 447 | 223 vs 285 | 212 vs 296 | 3.9 vs 3.2 | worse in all 3 rounds: more layers cost more than churn |
| `?wwc=0&w2d=1` (walkers fully off GPU layers, 2D translate) | 229 | 262 vs 211 | 246 vs 228 | 3.6 vs 4.2 | candidate: +24 % wide, +8 % close, but some worst frames longer (65-109 vs 44-53 ms) and its runs had a few fewer walkers |

Lesson: in this lobby every extra layer costs; churn is cheaper than the layers that would stop it. The marquee chase
loops (23 depth slices, z 2641-3191 every 25) can't be merged without breaking depth order under the canopy.

## Open

`?wwc=0&w2d=1` needs the stream-load verdict (portable OBS, his recording and VLC 4K load, ABBA, 30 / uncapped) and a
picture check at wide and 2.6x (walkers are painted instead of composited: sub-pixel placement can differ). Handed to
Astra as job 23.
