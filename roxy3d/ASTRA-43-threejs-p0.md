# Astra job 43: three.js world, P0 (sources, capability probe, one test bake) (16 Dec 2026)

Owner, 16 Dec 2026: move the lobby and the auditorium into three.js as **one 3D world**, like the Anything Else club
(`../mrmouton/club/3d-test.js`): "both scenes would be on the same scene ... the camera just moves to them", lobby
first, "we need to be really careful with this whole port". The research and the plan are in
`roxy3d/reports/Threejs port of both rooms.md` (read it all, especially "Decisions taken", the P0 row of the phased
plan, the risk register and the unknowns). The notes behind it are in `roxy3d/research_notes/Threejs port of both rooms/`.

Branch `experimental/threejs-world`, worktree `standby-3d` (from main ca3507ec). New Codex session: read `AGENTS.md`,
the newest entries of `roxy3d/PROGRESS.md` (16 Dec: research and owner decisions 1-7), the report and this brief.

## The owner's decisions that shape P0

1. At the normal room views the stream picture stays the **approved Cycles plates**, projected onto real 3D geometry
   at each room camera. Baked textures only show while the camera moves (the fly route, the live T1/T2/T3 shots). Director and poll
   zooms are orthographic zooms of the room camera and keep the projected plate.
2. **Christmas rooms only**: lobby `roxy3d/out10x9*` packs, auditorium draft 16. The normal look is not ported now.
3. The 3D version is a separate page; nothing live changes. P0 changes no live file at all.
4. The move between rooms replays the approved route (the Christmas variant of route 97b) live.
5. In OBS it will be one browser source in one scene over the film capture.
6. T1/T2/T3 are rebuilt as live camera moves later.
7. **One local test bake** (one sheet) is allowed in this job, to measure time; local vs RunPod is decided from it.

## Do

1. **Find and secure the sources (read the NAS, never change it).** The Christmas scenes live in the
   `experimental/christmas` worktree on the NAS: `//NAS-3TB-1TB/1TB/Angelthump-archive/standby-xmas/roxy3d/`
   (candidates: `xmas/prod09/production.blend` for the lobby, `xmas/final26/`, `xmas/a26/`, `xmas/a27/`,
   `xmas/styled_xmas_aud03.blend` for the auditorium, `fly/v12-xmas/production_A.blend`, `production_B.blend`,
   `round02/`, `round03/`, `route-donor.blend` for the route). Normal-look sources, only if a Christmas file links to
   them: `Y:\Angelthump-archive\standby\roxy3d\{lobby104,aud-moody,rerender96}`. Use PROGRESS.md, the NOTES files and
   the pack scripts/manifests to work out **exactly which file and settings produced** the live `out10x9` lobby pack,
   the auditorium draft 16 pack and the Christmas fly-through (`fly/transition-xmas/`). Copy (don't move) those files,
   plus any linked libraries and textures they need, into `roxy3d/three/src/` and write a SHA-256 manifest
   (`roxy3d/three/src/MANIFEST.sha256`). Open them only with Blender 5.2.3 in background mode (`-b`, no window).
2. **Check the sources against the live packs.** For each room, render the room camera at a cheap preview setting
   (a small resolution and low samples is fine: this is a check, not a full render) and compare it to the live plate
   scaled to the same size (per-region error numbers plus one side-by-side image per room). A source passes when the
   geometry and lighting line up; say what differs (for example a layer pack drawn on top of the plate by the page).
3. **Inventory the scenes** into `roxy3d/three/p0/inventory.json` and a readable summary in the notes: collections,
   object counts, triangles, materials, image textures (sizes), lights and light-linking sets, emitters, animated
   objects, the room cameras (type, ortho scale, shift, sensor fit, resolution) and their match to the page cameras
   (the report has the numbers). For the route: confirm `production_A/B` contain the full route geometry (street,
   hallway, bus and car paths), compare their cameras frame by frame with `fly/v12-xmas` and `fly/v11/camera_path.json`
   (Godot route is authoritative there), and confirm the hard cut in darkness at A1100 -> B1 for the Christmas variant.
   Note the world transform that would place both rooms in one world frame.
4. **Capability probe of OBS's browser.** Write `roxy3d/three/probe/probe.html` (WebGL2 only, no three.js needed) that
   reports as JSON: renderer string, `MAX_TEXTURE_SIZE`, `MAX_ARRAY_TEXTURE_LAYERS`, compressed texture extensions
   (`WEBGL_compressed_texture_s3tc`, `_s3tc_srgb`, `EXT_texture_compression_bptc`, `_rgtc`, `WEBGL_compressed_texture_etc`,
   `_astc`), `KHR_parallel_shader_compile`, `EXT_disjoint_timer_query_webgl2`, `EXT_color_buffer_float`,
   `OES_texture_float_linear`, `WEBGL_lose_context`, `ImageDecoder` (and whether it decodes a DGG GIF and WebP from the
   emote cache), `createImageBitmap` options, `OffscreenCanvas`, `navigator.gpu` and `requestAdapter()`, `navigator.userAgent`.
   Run it (a) in the **portable QA OBS** (`roxy3d/qa-night/obs-portable`, its established executable path, a browser
   source on a run-specific copy of a QA collection, the page served by your own test server on 18780-18789) and (b) in
   headless Edge with the GPU on. Save both JSON results in `roxy3d/three/p0/`. Never touch the owner's live OBS, VLC or
   collection; keep run configs separate from the binaries; no Windows network prompts.
5. **One test bake (local, owner-approved for one sheet).** First check `WORKING-ON.md` and `nvidia-smi` (no other
   `blender.exe`, GPU free). Bake **one 4096x4096 sheet** of surfaces the camera sees during the route (for example the
   lobby street front or the auditorium corridor walls): a lightmap or combined bake on a second UV set, Cycles with the
   production's samples and OptiX denoise, saved linear (EXR). Measure wall time, GPU time, peak VRAM. Keep the bake and a
   preview PNG. Then **estimate** how many such sheets the route and the zoom views need for both rooms (decision 1 means
   the room views use the plates), and what a full pass would take locally and on a RunPod 5090 (the 5 Nov 2026 reading
   was 423 s vs 48 s per 4K lobby frame). Mark it as an estimate. No second bake, no RunPod.
6. **Notes**: `roxy3d/NOTES-43-threejs-p0.md` with what you did, every check, each source file chosen and why, the probe
   results, the bake numbers and estimate, what blocks P1 and your recommendations for the P1 export brief.

## Keep

- No live file changes: not `lobby.html`, `auditorium.html`, `shared/*`, `control.html`, `standby-server.js`,
  `obs-bridge.js`, `web/`, `package/`. Nothing is shipped. Never edit the NAS or Y: copies.
- Real chat only if a page with people is opened (rule 2); the probe needs no chatters.
- Byte-exact files (rule 8). Copies of the sources keep their bytes; verify by SHA-256.
- Ports 18780-18789 only; stop your servers, OBS and headless browsers by exact PID; check none are left.
- One Blender job on the GPU at a time. No full renders besides the one bake sheet; preview checks are small and cheap.
- Stop at a clean point if Codex weekly usage reaches 90%.
- Write only inside this worktree's `roxy3d/` (sources under `roxy3d/three/src/`, outputs under `roxy3d/three/p0/`,
  the probe under `roxy3d/three/probe/`, notes at `roxy3d/NOTES-43-threejs-p0.md`). Don't commit: Claude commits.

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
