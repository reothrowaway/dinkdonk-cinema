# Astra job 42: emote animations play at their real DGG speed (16 Dec 2026)

Owner, 16 Dec 2026: "Some emote animations are kinda slow, and not how they really look in dgg chat. Example: AlienPls".
Branch `experimental/emote-speed`, worktree `standby-emotespeed` (from main 37e51407). New Codex session: read
`AGENTS.md`, the newest entries of `roxy3d/PROGRESS.md`, `roxy3d/NOTES-39-uncapped-stalls.md` (the GL lobby's atlas
and mip work) and this brief.

## Cause (Claude, checked against DGG's live CSS and GIFs today)

Both WebGL rooms bake each emote's animation into one 4096² atlas and keep **at most 16 frames** per emote
(`MAX_FRAMES = 16` in `shared/gl-lobby-emotes.js` for the lobby and `shared/gl-emotes.js` for the auditorium; the same
16 in `shared/aud-shots.js` for the T1/T2/T3 screen shots, 24 in `shared/transition.js` for the fly-through). The loop
length is kept, so a long animation becomes a slideshow:

- **GIFs**: AlienPls is `6b2008e636993.gif`, 128 frames x 50 ms (20 fps, 6.4 s loop). We keep every 8th frame, each
  held 400 ms = 2.5 fps. 28 of DGG's 38 animated GIF emotes are hit: RIPBOZO 444 frames (840 ms per pose), WHISPERING
  430, Listening 326, DonoWall 227, SWEEPING 207, COKEJAW 198, Dancer 171, ITSBECAUSEYOUREYELLING 171, TINYING 169,
  BlackGuyLaptop 158, MonkeyListening 149, SpeedLaugh 145, ARRIVE 112, HUH 100, ApeHands 92, MODS 84, Cooked 82, ...
- **CSS sprite sheets** (`steps(n)` with n > 16) are sampled at 16 points too: NAILS steps(160), Askers 99, CuckCrab 92,
  BINGQILIN 90, JustCantProveItYet 70, SMASHit 68, nathanFeels 59, DANKMEMES 57, Aware 57, RightThere 44, YEEHAW 38,
  FiveHead 34, PARDNER 33, Sippy/MALARKEY 31, RaveDoge 27, WooYeah 22, OOOO 21, Sippy-hover 20, WOOF 17. Sampling 16
  points of a steps(n) loop also skips frames unevenly.
- Simply raising the cap doesn't fit: an emote cell at `cellH 128` with margins is ~192x167 px, so the atlas holds
  ~500 cells; RIPBOZO alone would need 444.

## Do

1. **Goal: every animated emote plays like it does in DGG chat** (same frames, same timing), on the walkers in the lobby
   and the auditorium, then in the T1/T2/T3 screen shots and the fly-through transition. Match Chrome's own playback:
   GIF frame delays as Chrome plays them in an `<img>`/background (including its handling of 0-1 cs delays), and the
   CSS animation's own `steps()`, duration, direction and easing. In Chrome every element showing the same GIF plays in
   step; CSS sprite animations start per element. Matching that is fine.
2. **Method is open.** One idea from Claude, not a requirement: long animations don't need all their frames in the
   atlas. Keep the decoded frames in RAM (more RAM is fine, note it) and give each long animation one cell (per look:
   tint, sleeper) that is re-uploaded when its frame changes, all walkers of that emote sharing it; the mips of such a
   cell must stay right (e.g. cells aligned to a 32 px grid and their mip levels uploaded too, so the 4096² mip chain is
   never rebuilt per frame; job 39 removed those rebuilds on purpose). Short animations can stay as they are. Other
   designs (texture arrays, a second texture, eviction) are fine if they measure as well or better.
3. **Keep what works**: full render resolution (rule 3), sleeping emotes (closed eyes, no animation), the gold/purple
   tints, `PLAY_ONCE` emotes (GODSTINY, CAUGHT, GIGACHAD play once), transforms baked with the page scale, emotes whose
   sprite sheet wraps (WOOF), the loading card waiting for the first audience, and the `?glroom=0` HTML fallbacks
   (they play natively; don't change them).
4. **Check the look against DGG**: render each test emote from DGG's own `emotes.css` in a plain page (reference) and
   in each room, and compare the frame sequence and timing by decoding captured frames (no computer use). Test at least
   AlienPls, RIPBOZO, WHISPERING, HUH, Cooked, NAILS, Askers, CuckCrab, Aware, WooYeah, plus short ones that are already
   right (NODDERS, peepoRiot, MOPPING, DankWave) and still emotes, so none regress. Real chat only for the rooms
   (`?everyone=1`); the reference page may show the emotes directly (it's not a chat simulation).
5. **Perf**: one short tour per room (zooms wide -> tight -> wide; auditorium lights down/up), before vs after, uncapped
   (`?fps=0`), 60 and 30: frames, worst gaps, CPU per frame, upload time, RAM and VRAM. A cost is acceptable if it is
   small and noted; a regression in the lobby poll zoom or the auditorium fades is not.
6. Work in the QA pages first (`lobby-qa.html`, `auditorium-qa.html` and copies of the shared files as needed), then
   bring the change to the live files on this branch. Edits to `shared/gl-lobby-emotes.js`, `gl-emotes.js`,
   `gl-lobby2.js`, `gl-room.js`, `aud-shots.js`, `transition.js` are allowed on this branch, with `node --check`. A
   change to `transition*.js` needs a recording in the portable QA OBS (`../standby/roxy3d/qa-night/obs-portable`) with
   real chat. Don't touch `control*.html`, `standby-server.js`, `obs-bridge.js`, `web/`, `package/` unless reported first.

## Rules

- Ports 18780-18789. Never touch 18770/18765/18790 (the owner's; if they're off, that's his choice). If the chat relay
  is off, run a test relay on your own ports as earlier jobs did.
- Before any timing: `nvidia-smi` must show no Blender and no other heavy GPU job. WORKING-ON lines
  (`standby-emotespeed/WORKING-ON.md`, `standby/WORKING-ON.md`) for the whole job.
- Art folders git ignores (`roxy3d/qa11` parts): link them into the worktree as before; remove the links (as links,
  `rmdir`, never recursive deletes through them) at the end.
- Keep C: above 10 GB. Stop your processes by exact PID. No computer use. Codex weekly usage: stop at a clean point
  at 90 %.
- Nothing to main, live, hosted or the zip; Claude reviews and ships.

## Deliverable

- Commits on `experimental/emote-speed`, pushed.
- One short side-by-side video for the owner (MP4, about 10 s): AlienPls and RIPBOZO as DGG plays them, in the room
  before, in the room after, at stream size.
- `roxy3d/NOTES-42-emote-speed.md`: the method, the per-emote check (frames and timing vs DGG), perf and memory before
  and after per room, what remains. A `roxy3d/PROGRESS.md` entry (append only).

Write only inside the worktree and, for the portable OBS and WORKING-ON.md, the standby folder.
End with `STATUS — DONE`, `STATUS — PARTIAL (reason)` or `STATUS — BLOCKED (reason)`.
