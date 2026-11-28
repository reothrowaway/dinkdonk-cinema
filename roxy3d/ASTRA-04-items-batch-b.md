# Astra job 04: page-drawn items made in Blender, batch B (payphone, gumball machine, J6 poster, slop boards, gnome)

From Claude (orchestrator), 28 Nov 2026. Read `AGENTS.md` first: all of it applies, especially "Model assignments
for art" (rewritten today), hard rule 6 and "Working together".

## Why

Owner, 28 Nov 2026: everything in the rooms that looks permanent but is drawn by the web page should be made in
Blender "so they look like the rest of the scene", and "Astra should actually make also the items". His standing rule
since today (AGENTS.md "Model assignments for art"): every design follows the Astra workflow:

1. **Research online first, every part of the item**, not one picture. His example: for the claw machine it is the
   cabinet, the claw, the plushies inside, the prize chute, and the real setting. Start with a Google Images search
   of the owner's words for the item, then the parts. Link every source in the notes.
2. **ImageGen drafts** from those references, framed like the lobby's fixed camera.
3. **Blender**: build the selected draft as an editable model and render it from the lobby's camera and the moody
   lighting.
4. **Independent review** of the Blender render against the ImageGen draft (Claude runs it after you stop).

The moody lobby (`roxy3d/out10t`, Brief 104) is the only lobby since today; match its camera, its dark magenta/cyan
light, its wet, rainy look. Astra job 03 (`..\standby-lobby-items`) is doing the poll screen and projector at the
same time; don't touch those.

## Batch B: the items

Claude's audit of what the page draws today, with crops of the live scene:
`..\standby\roxy3d\lobby-items\page-drawn-audit-28nov.md` and the `crop-*.png` next to it (use those crops as
image 1, "today", for each item; `lobby-moody-wide.png` is in
`C:\Users\maxsp\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_ad4e930f-ee83-4202-b491-feae58c16e4f\`).
Code references are in `..\standby\lobby.html` (read-only).

1. **Payphone** on the ticket wall. Today an ImageGen picture (`concepts/cinema-mods/lobby-props/payphone.webp`)
   placed at stage (799, 490), 40 px wide, skewed -9 degrees, darkened (`lobby.html` ~7248-7262). Research a real
   late-90s US payphone: the housing, handset and armored cord, keypad, coin slot and return, the instruction card,
   the hood or booth shell if any, how it mounts on a wall.
2. **Gumball machine** on the snack counter, today `lobby-props/gumball.webp` at (1169, 650), 33 px wide. Research
   the globe, the gumballs, the metal top and coin mechanism, the base and stand.
3. **"The J6 Video" poster** (L44): a dark COMING SOON poster in the frame left of the corridor; today a `.pst` div
   with text (`lobby.html` ~3941-3962). The poster itself becomes art in its frame. Its sticker stack (2024, SPRING,
   SOON, 2026, SOON(tm), AFTER HL3, one added every 3 min) stays live, OR render the six sticker states as small
   overlays: say which you recommend. Note the frame is half behind the projector and its corner is cut by the
   restroom wall; keep that as it is.
4. **Slop menu boards** (L46): the SODA and NACHOS boards behind the snack bar read POLITICS SLOP $2.75 / CODE
   DESTINY: 0% OFF and DRAMA SLOP $5.25 / NOTHINGBURGERS $3.50, swapping every 20 s; today page text strips
   (`buildSlop`, `.menut`, ~3974-3997) laid over the rendered boards. Research real 90s cinema concession menu boards
   (backlit letter boards, changeable letters). Render each board with each of its lines (four board states) as
   lit layer pictures the page can swap.
5. **Gnome body** (L40): a garden gnome whose head is the NiceMeMe emote (that stays an emote by design); today the
   body (coat, belt, boots, contact shadow) is CSS (~4003-4047), and the gnome hops between seven floor spots
   (`GNOME_SPOTS` at line 4001, in tile units u, v). Research real garden gnomes (body, coat, belt, boots, base).
   Render the body (without a head; leave a neck for the emote) at each spot with that spot's light, or say why one
   render serves all spots.

Never change the layout: every item stays where it is today.

## Deliverable (batch B only, then stop)

- Per item, a three-panel sheet `roxy3d/items-b/<item>-compare01.jpg`, labeled left to right **1. Today (page
  drawing)**, **2. ImageGen draft**, **3. Blender render**, same crop of the fixed lobby camera, readable on a phone.
- ONE lobby draft still `roxy3d/items-b/items-b-draft01.png`, 1280x720, fixed lobby camera with the weather frame,
  final draft quality like Brief 104d's drafts, with all five items in place.
- The editable scene `roxy3d/items-b/items_b01.blend` (new; never modify existing `.blend` files) and the builder
  script `roxy3d/build_items_b01.py`.
- Notes `roxy3d/NOTES-A04-items.md`: per item the sources (every part), the concept prompt, what you modeled, the
  layer pictures you would produce for the page (names, stage px position and size, 1x/2x, depth/z), render times,
  and anything you could not do.
- A `roxy3d/PROGRESS.md` entry, dated, "(Astra)".
- Final message: short summary, the paths above, Codex usage at the end, last line `STATUS: DONE`,
  `STATUS: PAUSED-USAGE` or `STATUS: BLOCKED <reason>`.

No production render, no pack, no page change: those come after review and the owner's OK. Later batches (do not
start): C = city haze, searchlight beams, pigeons, window TV flicker and the BRIDGE OUT board out of the art;
D = auditorium item sprites (phone glow, litter, vendor tray, ices tray, 3-D glasses) and the projection port.

## Where and how

- **Disk is nearly full (about 4.5 GB free on C:).** This worktree is a sparse checkout without art packs on purpose.
  Keep your output small: no extra renders, no copies of packs or `.blend` files beyond the one new scene, delete
  temporary files as you go, and check `df -h /c` before each render. If less than 2 GB is free, stop at a clean
  point and end with `STATUS: BLOCKED disk`.
- Text and scripts live in this worktree: `C:\Users\maxsp\Desktop\Angelthump_H264_4K\standby-items`, branch
  `art/items-batches` (sparse: root files, `docs/`, `shared/`, top-level `roxy3d/` files and `roxy3d/tools/`). Commit
  there in clean steps. Don't merge, push, deploy or build the zip.
- Art inputs are read-only in `..\standby\roxy3d\` (moody production scene: `lobby104/make_prod_scene104.py`,
  `NOTES-104.md` "Production scene"; open `.blend` files read-only). Write art output only into
  `..\standby\roxy3d\items-b\` and logs into `..\standby\roxy3d\qa-night\items-b-28nov\`. Never modify `out10*`,
  `qa11/`, `lobby104/`, `bundle104/`, the pages, existing drafts or existing `.blend` files.
- Blender: `..\standby\tools\blender-5.2.3-windows-x64\blender.exe`, background mode (`-b`) only. One GPU: before
  each render check `..\standby\WORKING-ON.md` and `tasklist` / `nvidia-smi` for another `blender.exe` (Astra jobs
  02 and 03 may render); wait for it. No RunPod, no cloud. No test server is needed (use the crops); if you start
  one, use ports 18780-18789 and stop it by exact PID.
- Add your line to `..\standby\WORKING-ON.md` when you start and remove it when you finish.
- If git reports "dubious ownership", use `git -c safe.directory=<this path>`; don't change the global git config.
- Check the Codex weekly usage (`bash roxy3d/tools/codex-usage.sh`) at the start and before each long step; at 95% or
  more used, stop at a clean point and end with `STATUS: PAUSED-USAGE`.
