# Astra job 46: three.js world: auditorium and route export, moving-camera bakes on RunPod (16 Dec 2026)

Branch `experimental/threejs-world`, worktree `standby-3d`. New Codex session (Fast tier until 31 Dec 2026, owner
rule): read `AGENTS.md` (note the new rule "Measure the finished version, not the drafts"), the newest 16 Dec entries
of `roxy3d/PROGRESS.md`, `roxy3d/reports/Threejs port of both rooms.md` ("Decisions taken" 1-8, the move section,
P5/P6), `roxy3d/NOTES-43-threejs-p0.md` (sources, route checks, world transform, the RunPod test bake) and
`roxy3d/NOTES-44-threejs-p1.md` (the lobby export and page). The owner said to keep going without asking at every step.

## Goal

Everything the camera sees **while moving** between the rooms becomes real, textured 3D in the same world as the
lobby export, so the page can later replay the approved Christmas route live (decision 4) instead of the video, and
the auditorium has its own registered room export (decision 1: plates projected at the room view, like the lobby).
**No speed, load or OBS performance tests** in this job (owner rule): QA and look checks only.

## Do

1. **Auditorium room export** from `roxy3d/three/src/xmas/styled_xmas_aud03.blend` (draft 16), like job 44's lobby:
   `roxy3d/three/aud/aud.glb` (meshopt, merged per material, named nodes for what moves or changes: screen, curtains,
   doors, house lights, seats as data if useful), `camera.json`, `landmarks.json` (>= 9, gate 0.5 px against
   `cinema_layout_16.json`), lights-up and lights-down as named states, not two geometries.
2. **Route exports**: from `fly/v12-xmas/round03/production_A.blend` and `round02/production_B.blend`, export the
   geometry the route cameras actually see (frustum and visibility from all 1,600 poses; drop what is never seen),
   keeping traffic, snow fields, toggled walls, doors, curtains and the pre-show screen as named, separately addressable
   nodes. Place both parts in the lobby export's world frame (lobby root identity; auditorium/part B root offset as
   NOTES-43 computed); both rooms stay resident and the page toggles them at the dark cut.
3. **Camera path**: `roxy3d/three/route/camera.bin` (+ JSON header) with per-frame camera for A1-A1100 and B1-B500 in
   that world frame (position, orientation, projection incl. the ortho/perspective blend and exposure as the
   production drives them), plus the bus/car tables (round03 for both). Verify against `fly/v11/camera_path.json` and
   the installed `transition-xmas` view/projection arrays (max error as in NOTES-43).
4. **Moving-camera bakes on RunPod** (owner: RunPod, budget EUR 10 for the whole three.js job, Claude caps it at $10;
   spent so far $0.07; balance ~$3.63, so stay under **$3.00** in this job and tell Claude if more is needed). Bake the
   route-visible surfaces (UV2 lightmap or combined bake, production samples, OptiX denoise on the pod, raw EXR kept
   first, fail closed on any Cycles error, as job 43b). Texel density from NOTES-43's estimate, more near the lens;
   pack into sheets; several Blender workers per GPU (aim ~100% GPU), the data center with the best availability. First
   a canary of 2 sheets, check them, then the rest. Delete pods and volumes and confirm $0/h; note the spend.
   Convert the results to web textures the page can load: BC7/KTX2 only with locally verified tools, else
   high-quality WebP/PNG, with a SHA-256 manifest. Report the decoded GPU memory.
5. **Look check, not a speed check**: in Blender (cheap Eevee or Cycles preview) and/or a minimal three.js viewer page in
   `roxy3d/three/route/viewer.html`, render the textured route at 8 frames spread over A and B (include A1, ~A550,
   A1000, A1100, B1, ~B250, B470, B500) and compare each with the matching frame of the shipped Christmas fly-through
   video (decode frames from `roxy3d/fly/transition-xmas/`; copy that ignored pack into this worktree if missing):
   one side-by-side image per frame and region errors. It should read as the same place and light.
6. Notes `roxy3d/NOTES-46-threejs-route.md`: sources, what was exported and dropped, sizes, every check, the bake
   spend and memory, the look comparison, and what the page job (live route replay and the auditorium in the world)
   needs from this.

## Amendment (owner, 16 Dec 2026, decision 9: zoom-ins use the 3D model)

Read decision 9 in the report. This changes step 4 and adds the lobby interior:

- **Bake lighting separately from surface color**: bake diffuse lighting into lightmaps (UV2, smooth, modest texel
  density) and export the surface colors from Blender's materials as their own high-resolution textures (albedo/base
  color on UV1, tiling textures kept tiling, procedural materials baked to albedo at high density). Glossy/emissive
  where it matters as separate maps. No combined (color x light) bakes except where a material can't be split; list those.
- **Scope adds the lobby and auditorium interiors and fronts** as seen in director, peek and poll zooms (not only
  the route): extra albedo detail (LOD) for the zoom targets: poll screen and projector, ticket counter, snack bar,
  posters, the tree, the claw machine, the peek spots in `shared/room.js` (wcat, eatfresh, sign, cashiers, snack, usher,
  poster1-3, cat, shelter) and the auditorium screen, seats and corridor.
- **Look check** adds two lobby zoom views at 4x and 8x (wide-view camera, orthographic, poll target and the counter):
  3D model render vs the live plate upscaled, to show the 3D stays sharp where the plate pixelates.
- Budget for this job is now **$5.00** of RunPod (total job cap $10; spent $0.07). Same canary-first rule.

## Amendment 2 (owner, 16 Dec 2026, decision 10: full 3D everywhere; replaces decisions 1 and 9)

Read decision 10 in the report. The page will show the 3D model at every view, like a game camera that can move and
zoom anywhere; no plates are projected. So the bake scope is **every surface a free camera can see** in the lobby, the
street and nearby buildings, the corridor and the auditorium (not only route- or zoom-visible surfaces), with the
same split as Amendment 1 (lightmaps separate from high-resolution material textures; emissive maps for neon, signs,
lights; LOD detail for close-up areas). Keep the room exports, the camera path and the look checks; the look check now
also renders the wide lobby and auditorium views from the 3D model and compares them with the approved plates (they
should read as the same rooms; report region errors). Budget for this job **$6.00** of RunPod (total cap $10).

## Keep

- Nothing live changes; nothing shipped; no commit (Claude commits); no PROGRESS edit.
- Real chat only if a page with people is opened; full render resolution; byte-exact art (new files only).
- Ports 18780-18789; stop your servers, browsers and pods by exact ID; check nothing is left.
- One Blender job on the local GPU at a time; local Blender only for exports and cheap checks; bakes on RunPod.
- Stop at a clean point at 90% Codex weekly usage.
- Write only inside this worktree (`roxy3d/three/aud/`, `roxy3d/three/route/`, notes).

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
