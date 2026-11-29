# Astra job 03: lobby items the page draws, made in Blender (stage A: poll screen and projector)

From Claude (orchestrator), 28 Nov 2026. Read `AGENTS.md` first: all of it applies, especially hard rule 6 (art
workflow and the three-image prop review), "Model assignments for art", "Working together" and "Design and content".

## Why

Owner, 28 Nov 2026: items in the lobby that look permanent but are drawn by the web page (HTML, CSS, SVG) should be
made in Blender, "so they look like the rest of the scene". His example: the little roll-down projection screen that
shows the DinkDonk poll, and its projector. "You would make the roll out and roll in animation for the screen, for
the projector screen and the actual projector, just like you do with animations, with the doors opening and closing
and all the other items that were made in Blender. So yeah, main idea is to try to have everything made on Blender
that wasn't before."

Also since 28 Nov: the moody lobby (`roxy3d/out10t`, Brief 104) is the only lobby; the old normal look (`out10s`) is
retired. Everything you make must match `out10t`: its camera, its dark magenta/cyan lighting, its rain and wet look.

## The list

Claude checked every item of `roxy3d/PAGE-DRAWN-ITEMS.md` against the live scene today:
`..\standby\roxy3d\lobby-items\page-drawn-audit-28nov.md` (read it; crops of the live scene are next to it). Static
items that exist, are shown, and are still drawn by the page, in order:

1. **Poll screen** (stage A): the case is already rendered (Brief 95). Still page-drawn: the cloth, the bottom bar,
   the pull cord and the unroll/roll-up (`buildPollScreen`, `setPollScreenOpen`, `.pscr-*` in `lobby.html`).
2. **Poll projector** (stage A): body and bracket are rendered (Brief 95). Still page-drawn: the red LED, vent and lens
   glow and the beam to the screen (`buildProjector`, `.pj-*`).
3. Later stages (do NOT start them now): payphone and gumball machine (ImageGen pictures placed by the page), "The J6
   Video" poster, the slop menu boards (four states), city haze, gnome body, pigeons, searchlight beams, the TV flicker
   in the blue apartment window, and removing the "BRIDGE OUT" board from the art (owner: "it was never good"; the
   page no longer draws its text, but its legs, panel and beacon housings are baked into `out10t`).

## Stage A: what to make

- **Poll screen.** Model the cloth, bottom bar and pull cord on the rendered roller case, as a real pull-down
  projection screen of a late-90s cinema lobby. Research the real thing first (manual and spring-roller pull-down
  screens, their case, slat, pull handle; how they look lowered and rolled up) and start with a Google Images search
  of the owner's words, "roll out and roll in animation for the projector screen". The screen face must stay flat,
  matte and evenly lit enough that the page can keep drawing the live poll picture onto it (logo, movie cards,
  countdown, results stay page-drawn; they change with chat). Record the four corners of the fully lowered screen
  face in stage pixels (1920x1080 lobby stage, the same coordinate system as `out10t/manifest.json`) so the page can
  map the picture onto it.
- **Unroll and roll-up animation.** Like the rendered door animations (`door_anims` in the pack manifests): a sprite
  sheet of the screen from rolled up to fully lowered (the page plays it forward to open, backward to close), with the
  cloth's depth handled so walkers pass in front of and behind it correctly (look at how doors and occluders are done
  in the pack). Choose the frame count and fps from the door sheets.
- **Projector.** The rendered projector gets its "on" state: red LED, a warm lens glow, light leaking from the vent,
  and a rendered beam from the lens to the screen (an additive layer, soft, with dust/haze in the beam like a real
  projector in a dark room), all matching the moody lighting. The page switches these on while a poll is down.
- **Never change the layout.** The screen and projector stay exactly where they are today.

## Workflow (three images per prop, `docs/art-pipeline.md` "Lobby and auditorium prop redesigns")

For the poll screen (lowered, projector on), one sheet with three labeled panels, left to right, all at the same
crop of the fixed lobby camera:
1. **Today (page-drawn)**: the live page's poll screen lowered with the projector on. Make it on your own test
   server (ports 18780-18789, `STANDBY_PORT=1878x node standby-server.js` from your worktree, real chat
   `?everyone=1`; lower the screen with your test server's `/ctl/cmd` `{"cmd":"pollscreen","on":true}`; never send
   commands to 18770).
2. **Researched ImageGen design draft**: from the references and panel 1, same camera and framing.
3. **Blender render**: the new model, rendered from the `out10t` production scene with its lighting (Brief 104e:
   `roxy3d/lobby104/make_prod_scene104.py`, `roxy3d/NOTES-104.md` "Production scene"; open existing `.blend` files
   read-only and save your own new scene).
Claude then has an independent reviewer compare panels 2 and 3 at the size the screen has in the room, and sends you
the points to fix (a resumed session). So stop after the first sheet and draft.

## Deliverable (stage A only)

- `roxy3d/lobby-items/pollscreen-compare01.jpg` (the three-panel sheet, under 30 MB, readable on a phone).
- ONE lobby draft still `roxy3d/lobby-items/lobby-items-draft01.png`, 1280x720, the fixed lobby camera with the
  weather frame, final draft quality as Brief 104d's drafts, showing the screen lowered and the projector on.
- A short frame strip `roxy3d/lobby-items/pollscreen-unroll-strip01.jpg`: 6-8 frames of the unroll from rolled up
  to lowered, side by side, cropped to the screen (the owner asked for the animation, so he sees it; no video yet).
- The editable scene `roxy3d/lobby-items/lobby_items01.blend` and its builder script `roxy3d/build_lobby_items01.py`.
- Notes `roxy3d/NOTES-A03-lobby-items.md`: sources, the concept prompt, what you modeled, the screen corners in
  stage px, the planned sprite sheet (frames, fps, size, 1x and 2x), what the page will need to change (for Claude),
  render times, and anything you could not do.
- A `roxy3d/PROGRESS.md` entry, dated, "(Astra)".
- Final message: short summary, the paths above, Codex usage at the end, and a last line `STATUS: DONE`,
  `STATUS: PAUSED-USAGE` or `STATUS: BLOCKED <reason>`.

No production render, no pack, no page change yet: those come after the owner approves the draft.

## Where and how

- Code and text (brief, builder script, notes, PROGRESS entry) live in this worktree:
  `C:\Users\maxsp\Desktop\Angelthump_H264_4K\standby-lobby-items`, branch `art/lobby-blender-items` (from main
  5c2a6909). Commit them there in clean steps. Don't merge, push, deploy or build the zip.
- Art inputs (`.blend` files, `lobby104/`, `bundle104/`, packs) are git-ignored and exist only in the live folder:
  read them from `..\standby\roxy3d\` (read-only). Write art output only into `..\standby\roxy3d\lobby-items\`
  (git-ignored) and logs into `..\standby\roxy3d\qa-night\lobby-items-28nov\`. Never modify `out10*`, `qa11/`,
  `lobby104/`, `bundle104/`, the live pages, existing drafts or existing `.blend` files.
- Blender: `..\standby\tools\blender-5.2.3-windows-x64\blender.exe`, background mode (`-b`) only, never a visible
  Blender or Godot window. One GPU (RTX 3050 6 GB): before each render check `..\standby\WORKING-ON.md` and
  `tasklist` / `nvidia-smi` for another `blender.exe` (Astra job 02, the moody auditorium in `..\standby-moody-aud`,
  may be rendering); wait for it rather than rendering at the same time. No RunPod, no cloud.
- Headless browsers: Edge with `--headless=new` only, with `..\standby\tools\edgeguard.mjs`; close them and your test
  server by exact PID and check none are left.
- Add your line to `..\standby\WORKING-ON.md` when you start and remove it when you finish.
- If git reports "dubious ownership", use `git -c safe.directory=<this path>`; don't change the global git config.
- Check the Codex weekly usage (`bash roxy3d/tools/codex-usage.sh`) at the start and before each long step. If 95% or
  more is used, stop at a clean point, write down where you are, and end with `STATUS: PAUSED-USAGE`.
- Temporary files outside the project, deleted after. Then stop.
