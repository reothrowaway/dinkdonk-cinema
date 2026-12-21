# Astra job 107: lighter lobby and auditorium geometry for the wide shot (owner's overnight performance goal, 21 Dec 2026)

Read AGENTS.md, docs/workflows/performance.md, roxy3d/NOTES-106-overnight-perf.md, shared/three-cut.js and
roxy3d/tools/room-cut.mjs first.
Worktree ../standby-lod, branch perf/lod-107, ports 18785 (relay), 18786 (server), 18787 (browser debug port).

Goal: at the wide shot the rooms still draw 2.48 million (lobby) and 0.57 million (auditorium) triangles that really are in front,
most of them covering far less than a pixel. Give the wide shot simplified indexes, and full detail before a zoom can show it.
What there is to win, measured with ?fps=0 at 1440p on the RTX 3050 (lobby wide 9.7 ms GPU per frame):
all cut lobby meshes together 3.3 ms, about 1.3 of it per-triangle work; the ten linked roof and sign drifts alone about 1 ms.

Change: a further index per mesh (same vertex buffers, like the view cut) used only while the room camera is near z = 1, picked in
three-model.js next to the existing cuts. The room camera never turns, so error can be measured on screen: how far silhouettes, UV
seams and lightmap detail move in pixels at the largest zoom the light index is used for. Start with the drifts, then Static, Claw,
Tree. Offline tool plus a data file, checked per mesh at load like room-cut.bin, falling back to today's index on any difference.
Must stay the same: the picture at the wide shot and in every zoom, the flight, free camera and City view (they use other indexes), the
Blizzard displacement (snowRelief moves vertices), load time, files under roxy3d/three/. No new visible switch while zooming.
Write only in: shared/three-cut.js, shared/three-model.js, shared/room-cut.bin or one new .bin in shared/, roxy3d/tools/, your notes,
package/cinema-release.js if you add a file.
No downloads or installs without the owner. Write the simplifier yourself or use what is on this PC (Blender's Python has numpy).

Done when:
1. Lobby wide in Snow and in Blizzard and the auditorium wide each cost measurably less GPU per frame in alternating windows (A/B/A/B in
   one page, at least two pairs), or the notes say why it can't be had.
2. On frozen frames (same time, same camera, light index against today's) at z = 1 and at the last zoom before the switch: no difference a
   viewer could see. Give the counts of pixels over 4 and over 16 levels, and a labelled difference picture.
3. No pop at the switch: frames just before and after it, at the switch zoom, compared the same way.
4. Flight both ways, City view, free camera, all three snowfalls: no holes, no console errors.
5. Index and file sizes, load cost and VRAM written down.

Deliver: numbered stills and difference pictures in roxy3d/three/p107/, results and what didn't work in roxy3d/NOTES-107-wide-lod.md.
Limits: another session has the GPU until about 00:30 on 22 Dec. Before that do code and offline work only, no timing and no long
browser runs. Then one timed page at a time, real chat, muted. Stop at a clean point by 07:00 on 22 Dec 2026 or at 90 % weekly
usage. No commits, no shipping. End with a STATUS line.
