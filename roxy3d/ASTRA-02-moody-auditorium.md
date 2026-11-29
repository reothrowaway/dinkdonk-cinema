# Astra job 02: a Moody look for the auditorium (one styled draft)

From Claude (orchestrator), 28 Nov 2026. Read `AGENTS.md` first: all of it applies, especially hard rule 6 (art
workflow), "Model assignments for art", "Working together" and "Design and content".

## Why

Owner, 28 Nov 2026: the dark "Moody" lobby (Brief 104, art pack `roxy3d/out10t`) succeeded so well that it becomes
the only lobby. He wants the same kind of moody look for the auditorium, made with the new Astra design workflow
(research, ImageGen concept, Blender), and will compare it with today's auditorium before anything goes live:
"after you make it, I can compare it with the normal auditorium and see if it actually looks better."

## What the Moody lobby did (match its spirit, not its colors blindly)

Read `roxy3d/NOTES-104.md` (stages 2-3) and the briefs `roxy3d/BRIEF-104c-lobby-dark-draft36.md` and
`roxy3d/BRIEF-104d-lobby-gamer-draft37.md`. In short: much darker overall, light only from real sources (pools
under lamps, sconce cones, neon and sign glow, the snack bar), strong contrast, a deliberate magenta/cyan mix, and
picture lights so the bright page-drawn posters are explained. Compare `roxy3d/out10s/base.png` (old) with
`roxy3d/out10t/base.png` (moody) to see the result.

## What to make

A Moody version of the current auditorium, draft 14 (`roxy3d/qa11/cinema_draft_14.png`, layout
`roxy3d/qa11/cinema_layout_14.json`). Scene sources: draft 13 (`roxy3d/roxy_cinema_draft13.blend`, builder
`roxy3d/build_cinema_draft13.py`) plus the entrance corridor of Brief 90 (`roxy3d/NOTES-90.md` says how the corridor
was built into the draft-13 scenes; `roxy3d/BRIEF-90-cinema-corridor-full-set.md`). Docs: `docs/art-pipeline.md`
section 5, `docs/auditorium.md`.

- **Lighting and materials only.** Same camera, same room, same seats (135), stairs, aisles, screen, doors, EXIT
  signs and corridor, in the same places. Nothing moves, so the layout JSON (seats, screen corners, routes, slices)
  stays valid. If a change would move geometry, don't make it; list it as a suggestion instead.
- **"Just a cinema"** (owner rule): only what a real cinema has. Wall sconces, step and aisle lights, row-end lamps,
  EXIT sign glow, the stage cove, screen masking, the projection port, picture lights on the corridor posters. No
  props or decorations a real auditorium wouldn't have.
- **The page draws some lights today** (aisle step strips, row-end lamps, stage cove, EXIT halos: see the Auditorium
  table in `roxy3d/PAGE-DRAWN-ITEMS.md`). In the Moody look, bake real versions of these into the render so they
  belong to the room; list which page-drawn ones would then be switched off.
- **The screen must stay usable.** The page pins the film (and pre-show slides) onto the screen's corners from the
  layout JSON. The screen surface stays where it is, flat and evenly lit enough that slides read; no glare or
  colored light across it.
- **Readable at stream size.** Emote walkers and seated chatters (small square emote pictures) must still read
  against the room: seats and floor dark but not black where people sit and walk. Give the floor and seat rows a
  minimum brightness like Brief 104d's walker floor rule, and report it.

## The design workflow (three images, as in `docs/art-pipeline.md` "Lobby and auditorium prop redesigns")

1. **Research first.** Start with a Google Images search of the owner's own words, "moody look for the auditorium",
   then real references: moody/boutique cinema auditoriums, Art Deco and late-90s multiplex houses at house-lights
   half, step and aisle lighting, sconce wash on acoustic walls. Save the source links in your notes.
2. **ImageGen concept.** Develop the look with ImageGen from the current draft-14 still (same camera, same layout).
   Pick one concept and save it.
3. **Blender.** Build it as an editable scene: a new `.blend` (never modify existing `.blend` files), render ONE still.
4. **Comparison sheet** with three labeled panels, left to right: **1. Current auditorium (draft 14)**,
   **2. ImageGen concept**, **3. Moody Blender draft**. Same framing in all three.

Claude then gives images 2 and 3 to an independent reviewer and sends you the points to fix (a resumed session),
so stop after the first draft and the sheet.

## Deliverable

- ONE draft still `roxy3d/aud-moody/cinema_moody_draft01.png`, 1920x1080, the fixed auditorium camera, house lights
  UP (the same state as `cinema_draft_14.png`, which is what the owner compares against), final render quality like
  draft 13 (Cycles OptiX, adaptive samples, AgX). The lights-down twin comes later, only in a full set the owner
  asks for.
- The ImageGen concept `roxy3d/aud-moody/concept01.png` and the sheet `roxy3d/aud-moody/compare01.jpg`
  (under 30 MB, readable on a phone).
- The editable scene `roxy3d/aud-moody/roxy_cinema_moody01.blend` and its builder script
  `roxy3d/build_cinema_moody01.py`.
- Notes `roxy3d/NOTES-A02-moody-auditorium.md`: sources, the concept prompt, what changed (lights, materials, their
  colors and strengths), floor/seat luma (0-255) where people sit and walk, which page-drawn lights the bake replaces,
  render time, and anything you could not do.
- A `roxy3d/PROGRESS.md` entry, dated, "(Astra)".
- Final message: short summary, the paths above, Codex usage at the end, and a last line `STATUS: DONE`,
  `STATUS: PAUSED-USAGE` or `STATUS: BLOCKED <reason>`.

## Where and how

- Code and text (brief, builder script, notes, PROGRESS entry) live in this worktree:
  `C:\Users\maxsp\Desktop\Angelthump_H264_4K\standby-moody-aud`, branch `art/moody-auditorium` (from main
  20ab46f0). Commit them there in clean steps. Don't merge, push, deploy or build the zip.
- Art inputs (`.blend`, `qa11/`, packs) are git-ignored, so they exist only in the live folder: read them from
  `..\standby\roxy3d\` (read-only). Write art output only into `..\standby\roxy3d\aud-moody\` (already created,
  git-ignored) and logs into `..\standby\roxy3d\qa-night\moody-aud-28nov\`. Never modify `out10*`, `qa11/`, the pages,
  existing drafts or existing `.blend` files.
- Blender: `..\standby\tools\blender-5.2.3-windows-x64\blender.exe`, background mode (`-b`) only, never a visible
  Blender or Godot window. One GPU (RTX 3050 6 GB): before each render check `..\standby\WORKING-ON.md` and
  `tasklist` / `nvidia-smi` for another `blender.exe` (another Astra job may render lobby items at the same time);
  wait for it rather than rendering at once. No RunPod, no cloud.
- Add your line to `..\standby\WORKING-ON.md` when you start and remove it when you finish.
- If git reports "dubious ownership", use `git -c safe.directory=<this path>`; don't change the global git config.
- Check the Codex weekly usage (`bash roxy3d/tools/codex-usage.sh`) at the start and before each long step. If 95% or
  more is used, stop at a clean point, write down where you are, and end with `STATUS: PAUSED-USAGE`.
- Temporary files outside the project, deleted after. Then stop.
