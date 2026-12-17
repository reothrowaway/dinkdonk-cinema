# Astra job 80: three.js world: the WIN A BUDDY claw machine redesign goes in (17 Dec 2026)

Resume of the job 68-79 session. The owner approved putting the 28 Nov Buddy claw redesign into the 3D lobby ("Yes,
use the redesign"). It was a finished, independently reviewed study that was never promoted:
`../standby/concepts/buddy-claw/` (README, `buddy-claw.blend` in Blender 5.2.3 with the cabinet scene and the
**Buddy plush | model studio** collection used by all nine prizes, `three-stage-review.jpg`, `machine-detail.png`,
`lobby-draft.png`; builder `roxy3d/build_buddy_claw_study.py`, PROGRESS lines 3684-3691). It was built on draft 34 (the
retired normal look), so it has to be fitted to the Christmas 3D lobby, not pasted.

1. Replace the claw machine in the 3D lobby model with the redesign: warm cabinet treatment, dark display liner, the
   two amber tubes, the nine seated Buddy plushies (fringe, pink cheeks, red heart) with the forward-facing target
   prize under the gripper, the WIN A BUDDY header with its bulbs and chase, the claw, carriage and cable as approved in
   the 28 Nov re-review. Keep the cabinet's footprint, position and the page's claw interactions (walkers playing it,
   the claw win roll, the chase naming the page drives). Match the room's Christmas look and lighting (baked light /
   gloss / emissive like the rest of the lobby; re-bake only the cabinet area locally on the RTX 3050, check
   `nvidia-smi` first), KTX2 for the new maps (job 78 tools at `C:\Users\maxsp\tools\ktx-4.4.2\bin`), and the job 78
   zoom-detail treatment so it holds at close zoom. This removes the old round plushies and their dotted weave.
2. It must show the same in the room and in the fly-through (job 79 flies through the real lobby).
3. Compare with the approved render (`machine-detail.png`, panel 3 of `three-stage-review.jpg`) at lobby wide, at the
   director's 3x zoom and in a free-camera close-up; fix material or shape differences until it reads like the approved
   design.

Deliverables: numbered progress pictures in `roxy3d/three/p80/`; labelled pairs in `roxy3d/three/p80/pairs/` with
`BEFORE | old cabinet` / `AFTER | Buddy redesign` at lobby wide, 3x zoom and close-up, plus one three-way image
(approved 28 Nov render | 3D before | 3D after) and the fly-through frame where the machine is in view. Your own server on
18785 (`DGG_RELAY=127.0.0.1:18786`), relay on 18786, off-screen headful Edge only, stop your processes by PID. Keep
manifests byte-exact (regenerate `package/three-v1.sha256`, list new or removed files). Don't change
`../standby/concepts/buddy-claw/` (read only). No speed or OBS tests, live files untouched, no commit, no PROGRESS
edit, stop at 90% Codex weekly usage. Notes `roxy3d/NOTES-80-threejs-buddy-claw.md`. End with the STATUS line.
