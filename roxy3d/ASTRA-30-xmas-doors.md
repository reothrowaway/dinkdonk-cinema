# Job 30 (GPT-6.3 Astra, high): Christmas decorations on the three screen doors

From Claude (orchestrator), 13 Dec 2026. Read `AGENTS.md` first: all of it applies, especially hard rules 1, 2, 3, 6,
8, 9 and 10, "Model assignments for art" (the design workflow) and "Working together". Then the latest entries of
`roxy3d/PROGRESS.md`, `roxy3d/NOTES-29.md` (the earlier door fix) and this brief. Work in this worktree
(`standby-xmasdoors`, branch `experimental/xmas-doors`, cut from `main` at `284da322`). Write only inside this
worktree. Claude has written your line in `../standby/WORKING-ON.md`.

## Why

The Christmas lobby (`roxy3d/out10x9` and its layer packs, live since 6 Dec) has three double doors to the screens,
each with a wreath and a garland. When a door opens (`roxy3d/out10x9/doors/screen_N(@2x).png`, 16 poses, 4x4,
manifest `door_anims`), the decorations go wrong:

- **Screen 1** (fixed on 10 Dec, revision 2 in `NOTES-29.md`, but the fix is wrong; owner, 13 Dec: "I don't think you
  fixed it correctly"). The single wreath was cut in half at the seam between the leaves, so each leaf carries half a
  wreath: open, the left leaf shows a broken green "C". The garland across the doorway was split the same way: one
  piece hangs diagonally down the left leaf and a stub sticks out at the right jamb. Blocky green specks appear along
  the fascia garland above the door and beside the poster frame in the open poses only (leftovers of the diff-patch
  packing in `pack_xmas29_door_rev2.py`). See `roxy3d/xmasdoors30/screen1-door-closed-vs-open.jpg` and
  `screen1-door-open-closeup.jpg` (the shipped sheet drawn over `base@2x.png`, frames 0 and 10).
- **Screens 2 and 3** were never fixed: their sheets (6 Dec) keep the wreath and the garland floating in the open
  doorway in every open pose, as the owner first reported for Screen 1 (`roxy3d/xmasdoors30/owner-3-door.png`).

## The design (owner approved, 13 Dec 2026)

The same for all three doors:

1. **One wreath per leaf**: two smaller wreaths per double door, each hung on its own leaf (centered on the leaf, at
   about eye height, on a ribbon or over-door hanger as real ones are). Each wreath is part of its leaf: it swings
   with it and is hidden with it as the leaf turns away. No wreath is ever cut.
2. **Garland as a swag over the door frame**: it hangs from the header and ends tied off at (or just past) the two
   jambs, in the same place whether the door is closed or open. Nothing crosses the opening.
3. The string lights on the jambs and frame stay on the frame. Everything else stays as it is.

## What to do (the design workflow from AGENTS.md)

1. **Research online first.** Start with a Google Images search of the owner's request in plain words ("christmas
   wreath on each door of double doors", "garland swag over door frame"), then the parts: a wreath on each leaf of
   commercial or theatre double doors, how wreaths hang on a door (ribbon, over-door hook), garland swags over door
   headers and how their ends are tied off at the frame, and padded, tufted theatre doors with brass push plates like
   ours. Link every source in the notes.
2. **ImageGen concept** from those references and today's door, framed like the lobby's fixed camera (crop of a
   door, closed and open), with the moody lobby's dark magenta/cyan light.
3. **Blender.** Work on a copy of the Christmas master: `production.blend` in
   `//NAS-3TB-1TB/1TB/Angelthump-archive/standby-xmasvisual/roxy3d/xmasfix29/work/` (check its SHA-256 against
   `1d25fb0c7c750742530ef974a144465538fd225a90906dd01b4c4f20e8bfc385`, from `NOTES-29.md`). Sol's render setup is in
   the same folder (`production.json`, `manifest-input.json`) and on `experimental/christmas`
   (`//NAS-3TB-1TB/1TB/Angelthump-archive/standby-xmas/roxy3d/winter_render26.py`); Claude's 10 Dec door scripts are
   `roxy3d/render_xmas29_door_rev2.py` and `roxy3d/pack_xmas29_door_rev2.py` (read them for how the door poses are
   posed and rendered; do not reuse the cut-at-the-seam approach or the diff patching). Those NAS folders are
   read-only for you: copy what you need into `roxy3d/xmasdoors30/work/`. Never modify an existing `.blend`; save
   your scene as a new file. Parent each wreath to its leaf; build the swag as wall/frame decoration. Render locally
   (no RunPod: no budget is named). Check `../standby/WORKING-ON.md` and `nvidia-smi` for another `blender.exe` first.

## Deliverable of this job (draft only; stop after it)

- `roxy3d/xmasdoors30/doors-compare01.jpg`: the three labeled panels, left to right, **1. Today (shipped sheet)**,
  **2. ImageGen draft**, **3. Blender render**, Screen 1 at the fixed camera's crop, each panel showing the door
  closed and fully open (the hold pose), readable on a phone.
- ONE lobby draft still `roxy3d/xmasdoors30/xmasdoors-draft01.png`, 1280x720, the fixed lobby camera with the weather
  frame, final draft quality, with Screens 1 and 3 fully open (hold pose) and Screen 2 half open.
- The editable scene `roxy3d/xmasdoors30/xmas_doors30.blend` (new file) and its builder script
  `roxy3d/build_xmas_doors30.py`.
- `roxy3d/NOTES-30.md`: the sources (every part), the concept prompt, what you modeled, render times, and a plan for
  the production step: which pack files hold each door's closed look and would change with the new design (base,
  lit and dry backgrounds, light loops, glow, mist, depth or occluder layers, the `out10x9*` layer packs, the
  fly-through if it shows the doors), how you would render all 16 poses of the three door sheets at 1x and 2x as whole
  frames (not diff patches), and an estimate of the render time. Also look at the other door sheets in
  `out10x9/doors/` (restroom entry, stalls) and report whether any has decorations that stay behind when it opens
  (report only; do not change them).
- A dated `roxy3d/PROGRESS.md` entry marked "(Astra)".
- Commit your files on `experimental/xmas-doors` (stage your own files only, never `git add -A`; art in ignored
  folders stays local). Do not push.

The production step (the three door sheets, any closed-state patches, the manifest and SHA-256 checksums, the page)
waits for the independent review and the owner's look at this draft. Claude will resume this session for it.

## What must stay the same

- Everything else in the lobby: the camera, the moody light, the doors' size, timing and frame count, the other
  Christmas decorations and actors, the layout.
- `main`, the live server on 18770, the relay on 18765, the hosted edition and the zip: do not touch them.

## Rules for this job

- Real chat only if you open a page (`?everyone=1`); never `?demo=1`. Your ports: 18780-18789. Stop your own test
  servers, Blender and headless browsers by exact PID and check none are left.
- No computer use: do not drive other apps on this PC.
- Stop at a clean point once Codex weekly usage reaches 90% (it is about 27% now) and say exactly where you stopped.

End with the STATUS line: `STATUS: done | stopped at 90% | blocked: <why>`.
