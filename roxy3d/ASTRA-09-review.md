# Astra job 09: review of Claude's 30 Nov QA perf changes (read-only)

Brief by Claude (Opus 5.5), 30 Nov 2026. Branch `perf/stutter-60fps-30nov`, worktree `../standby-perf60`. **Read-only
review**: do not edit, add or commit any file except `roxy3d/NOTES-A09-review.md` (your notes, uncommitted; Claude
commits them). No GPU, no OBS, no browser runs (Claude is running a 60-minute soak on the GPU). Read `AGENTS.md`, the
last entries of `roxy3d/PROGRESS.md` and your job 07/08 notes first.

## What to review

Two commits on top of main `60c88920` (the 29 Nov fixes are live there):

1. `9b3aba1c` - `shared/aud-shots-qa.js` and `shared/transition-qa.js`:
   - **Emote probe iframe** (`?emoteprobe=0` = as before): emotes are sampled (getComputedStyle, getAnimations,
     currentTime) in a hidden iframe that copies the page's stylesheets in order and mirrors the page body's children
     as empty shells (tag, id, classes) because DGG's CSS has sibling selectors. The iframe hangs off `<html>`, not
     `<body>`. Rebuilt when `document.styleSheets` changes (key = hrefs + inline style lengths). Claude checked all
     652 auditorium samples (326 emotes, moving and still) and all 326 lobby samples equal to in-page sampling
     (`DD_SHOTS.probeCheck()`, `DD_FLY_PROBECHECK()`), and measured 116-149 ms -> 20 ms of sampleEmote time in a full
     house's first prep (CPU profile).
   - **bitmapPrep** (`?bitmapPrep=0` = as before): the T2 hold plate (4K) and its depth tiles are decoded with
     `createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })` instead of an `<img>`
     uploaded with texImage2D. Texture hashes (`DD_SHOTS.texHash`) were identical. Emote sheets stay `<img>` (an
     ImageBitmap drawn smaller is filtered differently: tested, rejected).
   - `prepTick`: the early-prep interval body moved into a named function (meant to be identical).
2. `a017879a` - `auditorium-qa.html`: **door warm** (`?doorwarm=0` = as before): a copy of the door sheet (lit + dim
   twin child) at frame 0 rests on the door at `DIM_WARM`, hidden while the real door plays (`doorShot`), its opacity
   nudged every `WARM_AGE / 2` from `keepWarm`, so Chrome keeps both sheets decoded.

## Look for

- Behaviour differences from the old path in any case: emotes.css arriving late or retried (core.js `retryCss`,
  `loopEmotes` rewriting `#sb-emote-loop`), a style element whose CSSOM was changed without its textContent, fonts,
  the iframe in a page OBS keeps hidden (does `contentDocument`, link loading and `getAnimations` work while hidden?),
  CEF 127 (OBS 32.2.2) support of everything used, the hosted web edition (`web/`) and the zip (do they serve the
  same files?), memory or leaks (one iframe, ImageBitmaps closed), the door copy during lights fades, resolution
  changes (`applyArtRes`, 1x/2x door file), house out, `?doorwarm` with drafts that have no door or no dim door.
- Anything that could change pixels on stream, break the shots (T1/T2/T3), the fly-through or the door.
- Simpler or safer ways to get the same effect.

## Deliverable

`roxy3d/NOTES-A09-review.md`: findings ranked (blocker / should-fix / nit), each with file:line, the failure scenario
and a suggested fix. Say what you checked and found fine. End your reply with one line:
`STATUS: done | partial | blocked - <one sentence>`.
