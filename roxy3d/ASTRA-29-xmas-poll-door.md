# Job 29 (GPT-6.2 Sol, high): two Christmas lobby glitches, the poll screen and the entrance door

From Claude (orchestrator), 10 Dec 2026. Read `AGENTS.md` first: all of it applies, especially hard rules 1, 2, 3, 6,
8 and 9, "Model assignments for art" (since 10 Dec every Codex job runs on GPT-6.2 Sol, high, and stops at 90% weekly
usage) and "Working together". Then the latest entries of `roxy3d/PROGRESS.md` and this brief. Work in this worktree
(`standby-xmasvisual`, branch `experimental/xmas-visual`, cut from `main` at `e71b0570`). Write only inside this
worktree, plus your one line in `../standby/WORKING-ON.md` (Claude has written it for you).

## Why

The owner watched the Christmas lobby (revision 09, `out10x9` and its layer packs, live on main since 6 Dec) and
reported two glitches on 10 Dec 2026. Their screenshots are in `roxy3d/xmasfix29/`.

1. **The poll screen** (the roll-up screen on the corridor back wall, here showing "THE NEXT POLL STARTS SOON", seen
   zoomed in by the director): `owner-1-poll-screen.webp`.
   - Thin bright **vertical lines** run top to bottom across the screen (about three), like seams between pieces.
   - The **Christmas decorations behind the screen show through it**: a garland sprig with lights at the bottom right
     and a dark gift- or figure-shaped silhouette on the right side. Things behind an opaque screen must not be seen.
2. **The entrance door** (under the marquee ticker, the door with the wreath): `owner-3-door.png`.
   - When the door opens, the **wreath and the string lights stay where the closed door was**, floating in the dark
     doorway, and the garland stays drawn across the opening. Owner: "if the door opens, they should not be there".
   - Wanted: whatever hangs on the door leaves with it (moves with the door leaf or is hidden while open); decorations
     on the frame or wall stay.

## What to do

1. **Find the cause of each before changing anything.** Read the code first: the poll screen is built in
   `lobby.html` (`buildPollScreen`, `renderPollScreen`, `setPollScreenOpen`, `pollScreenBox`, the `out10x9poll` pack),
   the door is part of the lobby's door/layer handling and the `out10x9*` packs. Say for each whether it is
   page-side (layering, masks, z-order, tiling, scaling seams) or in the art (a pack layer baked with the decoration
   in it). Reproduce it in a page with real chat first (`?everyone=1`), at the wide shot and with the director's poll
   zoom (the panel's "Zoom to the poll screen", or the page's `zoomToPollScreen`).
2. **Fix it with the smallest change that removes it,** keeping the full render resolution (hard rule 3) and the look
   of everything else. Prefer a page-side fix. If the art itself is wrong, re-render only the layer that needs it in
   Blender locally (no RunPod: no budget is named), stage it in a new folder, verify it, then replace the pack files
   with a new SHA-256 manifest (hard rule 8; never re-save art by hand).
3. Make the change in `lobby-qa.html` first. When it works there, apply the same change to `lobby.html` on this
   branch (the branch is not live; Claude promotes after the owner's OK).

## What must stay the same

- Everything else in the lobby: the poll screen's text, unroll animation and behavior, the door's timing, the other
  Christmas actors (train, roof Santa, snowman, icicles), the layout, performance.
- `main`, the live server on 18770, the hosted edition and the zip: do not touch them.

## Deliverable

- For each item: a **before** and an **after** still from the same view: the poll screen at the director's poll
  zoom (as in the owner's screenshot), and the entrance door open, at the fixed camera, plus one wide still of the
  whole lobby after the fix to show nothing else changed. Put them in `roxy3d/xmasfix29/`.
- `roxy3d/NOTES-29.md`: the cause of each, what you changed (files, lines), what you checked and what is still open.
- Commit your changes on `experimental/xmas-visual` (only your files; not `git add -A`). Do not push; Claude reviews and
  pushes.

## Rules for this job

- Real chat only (`?everyone=1`; the relay on 18765 is the owner's, read it, never start or stop it). Never `?demo=1`.
- Your ports: 18780-18789. Stop your own test servers and headless browsers by exact PID and check none are left.
  Check `WORKING-ON.md` and `nvidia-smi` before a Blender render or a headless batch.
- No computer use: do not drive other apps; check videos by decoding frames.
- Stop at a clean point once Codex weekly usage reaches 90% (it is about 85% now, so keep the job lean: diagnose
  first, render only if the art is truly wrong). If you stop early, say exactly where.

End with the STATUS line: `STATUS: done | stopped at 90% | blocked: <why>`.
