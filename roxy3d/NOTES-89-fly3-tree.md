# Flight 3 Christmas tree • 18 Dec 2026

The tree stands upright on the way in and out. Its lights stay on the branches through the existing fade. The camera, other props and art files are unchanged.

## What caused the streak

The lobby export in `p63/lobby.glb` has two pieces of fir foliage. The main `Tree` has a narrow side. For example, at 1.0–1.2 m above the floor its needle vertices span about 0.69 m in X and 1.35 m in Z. The approach looks down that long axis and exposes a lopsided profile.

The black wedge comes from `Dressing6993`, labeled `07 | trimmed front boughs overlapping bench back`. It sits in front of the trunk, outside the group that fades. At row 695 the wedge remained when I hid all 11 children of `Tree` and the halos in the QA page. Hiding just the extra boughs removed it. The streak was visible well before the fade starts at 716.

## Tree-only changes

- `shared/three-model.js:702` passes the existing flight row to the winter detail update.
- `shared/three-winter.js:32–33,90–101` turns the fir around its trunk at X 9.94, Z 6.08 while the marquee obscures most of it. The turn eases from 0 to −1.25 radians over rows 376–430 so the star visible through the roof gap moves smoothly. The tree then holds still. The separate boughs stay hidden while the tree is turned. At 806 the original pose returns with the tree still faded out and behind the lens. Running the rows backward reverses the same change. A cut to the lobby also restores the original pose.
- `shared/three-winter.js:54–70` applies the tree's matrix to the 525 halo centers already selected for the tree fade, using their original coordinates for selection. Other lamps keep their original positions.

The timing uses the shared flight clock so it will follow candidate 3 when promoted. Only flight 3 was checked. The timing also applies to other paths using that clock in this worktree.

## Checks

Off-screen Edge at 1920×1080 with `?everyone=1&flypath=3`, server 18785 and real relay 18786. I stepped through the approach and return, including the marquee, rows 585, 630, 695 and 714, the fade at 725 and 736, disappearance at 744 and reset at 805–806. The final flight check received 77 real messages and logged zero console or page errors. I also cut directly from row 695 to the lobby and verified the identity matrix and visible front boughs. Fixed and 2× views use the original pose. The 2× check fed a tree-centered target into the normal lobby camera update. Chat and snow vary between captures.

Local comparisons in `roxy3d/three/p89/` pair matching areas from each capture.

- [Row 630, return](three/p89/02-pass-630.jpg)
- [Row 695, approach](three/p89/03-pass-695.jpg)
- [Row 714, approach](three/p89/04-pass-714.jpg)
- [Fixed lobby](three/p89/05-fixed-room.jpg) and [2× zoom](three/p89/06-zoom.jpg)

Both modules passed `node --check` and the tracked changes passed `git diff --check`. No speed tests, OBS recording, art export or commit. Claude handles the video.
