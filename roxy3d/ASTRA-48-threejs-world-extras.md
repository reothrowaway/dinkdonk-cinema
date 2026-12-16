# Astra job 48: three.js world: everything into world space, game camera, bake-ready materials (16 Dec 2026)

Same page session as jobs 44 and 47. Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast. Read
decision 10, your `NOTES-47`, and this brief. An independent Opus review of job 47 (commit 0e94b557) found the core
sound (floor mapping exact, walkers 0.68 m, director mapping exact) and listed what follows; Claude checked it.
**No speed tests** (owner rule); look checks with real chat; save numbered progress pictures to
`roxy3d/three/progress/48-<n>-<what>.png` as you go (the owner checks direction through them).

## Fix first

1. **Marquee/glass zoom fade is dead**: `three-model.js:262-266` flips `m.transparent` without `needsUpdate`; in r187
   `transparent` is a program define (OPAQUE), so the roof never fades. Build fade materials transparent from the start
   and animate only `opacity`/`depthWrite` (no mid-zoom recompiles).
2. **Layer-2 overlays draw over everything** (`three-crowd.js:50`, depth -1, sorted last :510): Christmas actors, TV
   picture, LEDs, posters, street overlays, WC sign. Move every one into **world space with real depth** (textured
   quads or named nodes of the model at their real positions; dynamic textures from the page's canvases updated only
   when they change). The same for the marquee text (both board lines), the poll picture and cloth, the snow (3D
   particles in the street volume, the page's weather state drives density), reactions (`#gl-reactions` / floatText
   lives in the hidden `#cam`), event actors (SVG -> textures or simple 3D), and the remaining Christmas actors
   (nutcrackers, gifts under the tree, Santa, snowman, train). Retire layer 2.
3. **Real 3D vehicles**: use the vehicle models from the Christmas route scenes (`roxy3d/three/src/fly/v12-xmas/...`
   or job 46's route export in `roxy3d/three/route/`, read only; ask Claude through your notes if a separate export is
   needed) driven by the page's traffic logic, with brake/indicator lights as emissive parts. Retire layer 3.
   Stopgap until then: `axis=normalize(mix(...))` and slope `*(1.-lens)` (`:45-46`).

## Walkers and labels

4. Card depth: give the whole card its anchor's clip depth with a small bias toward the camera
   (`gl_Position.z = (anchorClip.z/anchorClip.w - bias)*gl_Position.w`) so walkers near walls/counters aren't cut.
5. Pitch: tilt cards toward the camera above ~45° pitch (or clamp the orbit pitch) so they never become slivers.
6. Floor height: sample a height (snowbanks, steps, stage) so feet stand on the surface, like the club's height map.
7. Sharp close-ups: higher-resolution emote frames when the camera is close (bigger atlas cells or a second atlas
   level; DGG originals where available), keeping job 42's timing.
8. Names: `visible()` false until the first occlusion result (`:427`); refresh the cloned `w.nm` when the name changes
   (`:471-474`); cap label scale in perspective and keep labels under the card; free view must not hide `#bubbles`
   (`cinema-3d.html:343`).
9. Per frame: allocate the vertex buffer once (`bufferSubData`, `:553`), pool occlusion queries (`:443`), reuse
   Vector3/Vector4 in `floor()`/`project()`, no `actors.filter` per frame (`:540`).

## Camera

10. **Game camera** in `?view=free`: WASD/arrow movement, mouse look/orbit, wheel = dolly (move, not FOV), Shift
    faster, Q/E up/down, smooth damping; a key to snap back to the director. The director's own camera API (fly to a
    pose, orbit, ortho/perspective blend) stays for scripted moves.

## Bake-ready materials (job 46 is baking now)

11. Lightmaps: read their color space from the material/scene extras (job 46 will state it; EXR/HDR linear expected;
    8-bit sRGB only if the extras say so). Add `KTX2Loader` (vendor the basis transcoder from three 0.187.0 into
    `vendor/three/` only if you can get the exact files from the npm package with a verified checksum; otherwise
    PNG/WebP/EXR paths only, and note it). Set anisotropy on base-color maps. A mesh without UV2 or without a lightmap
    must warn and fall back to an emissive/basic material, never throw or render black, and check every mesh, not
    only the first using a material. Glass/marquee transparency from the material data, not names.

## Deliver

`roxy3d/NOTES-48-threejs-extras.md`, progress pictures, and a short look check: wide, director close-up, poll zoom,
street level, entrance, over the counter, a free-camera flight path (a few frames), real chat. Keep everything in
`cinema-3d.html` / `shared/three-*.js` / new files; live files untouched; nothing shipped; no commit, no PROGRESS edit;
ports 18780-18789, stop processes by PID; stop at 90% Codex weekly usage. Don't touch `roxy3d/three/aud/`,
`roxy3d/three/route/` (job 46 writes there).

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
