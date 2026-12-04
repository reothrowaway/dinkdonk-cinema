# Auditorium walker step: values built once, hidden emotes paused (4 Dec 2026, Claude)

Branch `experimental/aud-walkers`, `auditorium-qa.html` only (live pages unchanged). Owner, 3 Dec 2026, picked
"auditorium chatter movement" as the next optimization after the lobby bake (Astra job 19) came to nothing.

## Where the time went

After the sprite-list cache, Astra job 18b's real-load profile put the walker step first among the page's scripts
(`step` + `style` ~170 ms/s inclusive, uncapped). A line profile and a Chrome trace on this branch (headless Edge
2560x1440, real chat, full house of 135 seated, WebGL room, ~103 fps; `roxy3d/tools/sprprof.mjs`,
`roxy3d/tools/walktrace.mjs`) showed two separate costs:

1. **Script:** every frame, for every chatter, the step built ~10 style strings (`toFixed`, template strings), and
   `style()` then compared each with the cached one and found it unchanged. Actual style writes under `#world` were
   only 20-100 per second in a settled house (`walktrace.mjs` counts them), so nearly all of that work produced
   nothing. On top: `w.em.dataset.flip` (a DOM read, ~8 ms/s) and `performance.now()` twice per chatter.
2. **Native style recalc:** in the WebGL room the chatters' own HTML is `visibility: hidden`, but their emotes' CSS
   animations (sprite-sheet steps of animated emotes) kept running. Invalidation tracking showed ~25 animated emote
   spans restyled every frame, plus the layerize/pre-paint work after them, although nothing of them is drawn: the
   canvas draws each emote from its own atlas and clock (`gl-emotes.js frameOf`, a random phase per chatter, never the
   HTML animation).

## Change

- **Step (`?walk=ref` = as before):** each value is rebuilt only when a number it is made from, or the element,
  changed since its last build: the emote clip (hide, emote size, flip), the figure's position, the body's tilt/squash,
  the shadow (lift), opacity, depth, the Zzz and the name's position. `style()` still keeps the last written value,
  and nothing else writes these properties, so the element always holds what the old step would write.
  The flip comes from the sprite list's attribute cache (MutationObserver; records taken right before the read, so a
  `SB.faceEmote` earlier in the same frame is seen). `performance.now()` is read once per frame for all chatters.
- **Hidden emotes paused:** `#stage.glroom.emote-pause .w .emote { animation-play-state: paused }`. Only in the WebGL
  room, only the chatters' own (hidden) emotes; bubbles, names, Zzz and the pre-show credits keep animating.
  `?glroom=0` (and DD_GLAB's DOM view) drop `.glroom`, so the HTML emotes animate there as before.

QA flags: `?walk=ref` (old step, emotes animating), `?walkcheck=1` (after every step, recompute what the old step
writes for that chatter and compare it with the values on its elements; `DD_WALK.stats()` counts checks and
mismatches), `DD_WALK.stats()` (walker loop time per frame).

## Checked (headless Edge 2560x1440, real chat, full-house seed, WebGL room, ports 18771/18772)

- **Parity** (`roxy3d/tools/walkscenario.mjs`, `?walkcheck=1`): 5,963,649 chatter-frames, **0 mismatches**, through
  settled, zoom 2.6 with follows, lights down + follow, film, house up during the film, outro, seating, the litter
  clock, popcorn-pass / beach-ball / aisle-vendor / popcorn-run, Everyone leaves (47 walking at once) and the house
  open again, the sweep, director on. A second run with `DOZE=20` (12 dozers with Zzz and breathing):
  5,640,605 chatter-frames, 0 mismatches. The old step against itself (`walk=ref`): 537,509, 0. No page errors.
- **Hidden emotes:** all 135 chatters' emote elements compute `visibility: hidden` in the WebGL room; their 24 CSS
  animations show as paused, none running. The canvas's emote frames come from `GLEmotes.frameOf(info, phase, now)`
  (a random phase per chatter), so pausing the hidden HTML animations cannot change what the canvas draws.
- **Speed**, uncapped headless (the renderer main thread saturated, so fps = main-thread headroom), ABBA x2, each a
  fresh load after 50 s, 5 s rAF count then an 8 s trace:

  | | A `walk=ref` | B (new) |
  |---|---|---|
  | fps (4 loads each) | 674 / 509 / 533 / 402, mean 530 | 939 / 1011 / 744 / 762, mean 864 |
  | walker loop per frame | 0.47-0.59 ms (worst 5.1-5.5) | 0.12-0.14 ms (worst 1.4-4.8) |
  | style recalc (UpdateLayoutTree) per frame | 0.14-0.29 ms | 0.09-0.13 ms |
  | layerize per frame | 0.13-0.22 ms | 0.03-0.10 ms |

  About 0.7 ms less main-thread work per frame. This regime (hundreds of fps, nothing else running) magnifies
  per-frame costs; OBS and the owner's real load are Astra job 20's.
- Memory: one small object of numbers per chatter.

## Open

- Not yet timed in OBS (portable 30/60/uncapped) or under the owner's real load: Astra job 20.
- Not live. Promotion waits for the owner.
