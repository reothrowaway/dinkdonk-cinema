# Astra job 21: double-check the walker change before it goes live (animations and paths)

Brief by Claude (Opus 5.5), 4 Dec 2026. Branch `experimental/aud-walkers`, worktree `../standby-walkers`, at `43a1fb40`.
Owner, 4 Dec 2026, after job 20: "double check really thoroughly if this is actually good and doesn't mess up with the
animations or the pathing of the emotes, and if it's all okay, then promote it." You do the checking; Claude promotes
on your verdict. Read `AGENTS.md`, `roxy3d/NOTES-walkers-4dec.md` (the change), `roxy3d/NOTES-A20-walker-timing.md`
(your timing), and the diff `git diff 3e39fc8a 43a1fb40 -- auditorium.html`.

## What is being checked

`auditorium.html` on this branch is the **live candidate**: main's live page plus the walker change (it differs from
`auditorium-qa.html` only by the same 4 QA lines as on main). Check this file first; use `auditorium-qa.html` only where a
QA hook needs it. The change has two parts:

1. **Walker step memo.** Each chatter's style values (figure position, body tilt/squash, shadow, opacity, depth, emote
   clip, Zzz and name position) are rebuilt only when a number they are made from, or the element, changed. If it is
   wrong, a chatter would stop at a stale position, slide without its name, show a wrong clip on the seat back, sit at
   the wrong depth, or a carried prop (the canvas places vendor trays, ices and serving cups from the HTML layout) would
   drift.
2. **Paused hidden emote animations.** `#stage.glroom.emote-pause .w .emote { animation-play-state: paused }`. The
   WebGL canvas draws emotes from its own atlas and clock, so nothing on screen should change. If it is wrong, an emote
   somewhere would freeze: any chatter whose HTML emote is visible while the room is in WebGL mode, the HTML room
   (`?glroom=0`, the automatic fallback), the T1/T2/T3 shots or the fly-through.

`?walk=ref` is the old behavior (A). The default is the new one (B). `?walkcheck=1` recomputes, after every chatter's
step, what the old step writes and compares it with both the `style()` cache and, new in `43a1fb40`, the element's own
inline value (normalized by the browser). `DD_WALK.stats()` gives `checked`, `bad`, `firstBad`.
`roxy3d/tools/walkscenario.mjs` is Claude's driver (`PAGE=auditorium.html`, `STEPS`, `DOZE`, `WALK=ref`); extend or
replace it as you need.

## Do

**Paths (where chatters go and how they get there)**
1. **Negative control first.** Show that `walkcheck` catches a bad value: on a running page, write a wrong transform
   straight onto one chatter's figure and one name (DevTools, not via `style()`), confirm `bad` rises and `firstBad`
   names it, then reload.
2. **Parity everywhere chatters move**, live candidate, `?walkcheck=1`, real chat, with checks and mismatches per step
   (expected 0): arrivals through the entrance corridor to their seats (a room `reset` makes the real roster walk in
   again), late arrivals ducking, stepping out and back (seat passes, `reentryPass`), `seat` and `follow` on real
   chatters, the usher and the `janny`, the litter clock and the sweep, lost glasses picked up, the phone joke, dozing
   and waking on a message (`doze=20`), an emote change while walking and while seated (whatever real chat does; say if
   it did not happen), hops and reactions to chat, **every auditorium event in the panel's list once with Auto off**
   (`aisle-vendor`, `popcorn-run`, `popcorn-pass`, `beach-ball`, `interval-ices`; each needs its own room phase),
   `reeducate` (needs a real Yee wearer; say if there was none), lights down and up, film, outro, Everyone leaves and
   the house open again, zooms with follows, and the director's own rotation for at least 10 minutes. Also once each with
   `?glroom=0` and `?glab=1` in its DOM view.
3. **Paths A vs B.** Frame-by-frame comparison between two page loads is impossible (random paths), so compare behavior:
   for a `reset` arrival wave and an Everyone leaves / return, per chatter: time from the door to the seat (and from the
   seat to the exit), path length, stuck walkers (not seated and not moving for more than 5 s), walkers outside the
   room's walkable area, and depth flips (a chatter jumping in front of or behind a seat back). A and B should match in
   distribution and have no stuck or out-of-bounds walkers that A lacks.
4. **Long run.** The live candidate for at least 30 minutes with real chat and the director on: `walkcheck` still 0, no
   page errors, heap and walker count steady (removed chatters must not keep their memo alive).

**Animations**
5. **No frozen visible emote.** Through all of step 2, sample every chatter about 10 times a second: count any `.w
   .emote` (or child) that is visible on screen (computed visibility, inside the camera's view, not fully transparent)
   while its animation is paused. Expected 0 in the WebGL room; in the HTML room and the DOM view the pause must not apply.
6. **The canvas emotes animate as before.** For every animated emote in the room (not one sample), the frame the canvas
   draws advances over 10 s in B as in A (`DD_GLAB` gives the sprites; `GLEmotes.frameOf` sets the frame). Sleeping
   emotes stay on their still frame in both.
7. **Everything else keeps moving**: names (rainbow names included), bubbles, Zzz, the pre-show credits and slides,
   the door, the vendor and the event props, the Reeducate burst.
8. **Fallbacks**: `?glroom=0` emotes animate; the WebGL failure path (force a context loss with `WEBGL_lose_context`)
   reloads into the HTML room with animating emotes.
9. **Shots and fly-through in the portable QA OBS** (copy of the established `OwnerCopy2` collection, your ports, the
   live candidate as the auditorium source): T1/T2/T3 and the fly-through to the auditorium, A and B. Decode frames and
   show that animated emotes change between frames in both (crops of at least three animated emotes per view).
10. **Stream-size clips for review**: one short 1080p clip per arm (A, B) of an arrival wave plus one zoom to 2.6 on a
    seated animated emote, and a contact sheet of decoded frames from each. Claude will look at them.

## Rules

- Real chat only (`?everyone=1`). Commands may act on real chatters; don't use `add` or `say` (fake chatters or
  messages), `?demo=1`, or chat floods. Full render resolution. Your ports 18780-18789. Never touch 18770, 18765, 18790.
  No tree kills; close everything you start by exact PID and check none are left. The owner's OBS and VLC are not
  needed for this job; leave them alone.
- Your line in `../standby/WORKING-ON.md` for the whole job. Before headless or OBS batches, check `nvidia-smi` for
  `blender.exe` and no other `headless` line. Claude is not using the GPU during this job.
- Don't change the walker code in `auditorium.html` or `auditorium-qa.html`. If you find a bug, stop that part, write it
  up with the evidence (steps, values, frames) and go on with the rest. Live pages on main, `shared/*.js`,
  `obs-bridge.js` and `control.html` stay unchanged. Nothing to main, hosted or the zip.
- Git-ignored files the pages need can be copied from `../standby` (read only there).
- Write only inside this worktree, `roxy3d/qa-night/a21/` and the files the rules above allow.
- Codex weekly usage: pause at a clean point at 95 % used.

## Deliver

`roxy3d/NOTES-A21-walker-doublecheck.md`: one table with every check above (pass / fail / not covered, the numbers,
the evidence file), anything that differs between A and B, any bug with its evidence, and a clear verdict: **safe to
promote** or **not**, and why. Commit notes and tools on `experimental/aud-walkers` and push. End with
`STATUS: done | partial | blocked - <one sentence>`.
