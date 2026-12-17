# Runtime of a multi-room three.js world for an OBS overlay (lobby + auditorium, ~150 animated 2D walkers)

Research date: 16 Dec 2026. Web research only; nothing in the local project was touched.
Source legend: links marked "(fetched)" were read in this session; links marked "(doc, not re-fetched)" point to
official three.js / Khronos / MDN pages whose content is cited from known documentation and should be re-checked
against the three.js revision actually pinned in the project (APIs below changed often between r150 and r18x).

## 1. Scene organization, room switching and camera transitions

### Takeaway
Keep both rooms in one scene graph as two top-level `Group`s, toggle `visible` per room (and hide the other room
entirely except during the fly-through), and pre-warm everything (shaders, textures, geometry) with a forced,
invisible warm-up render before the room is ever shown: `compileAsync()` alone only compiles shaders and does not
remove first-show hitches. Drive the room-to-room fly with an exported Blender camera path or a spline, not a free
controls library; use camera-controls only for director zoom-ins.

### Cited Findings
- `renderer.compileAsync()` compiles the materials (shaders) of a scene; textures and geometry are uploaded only
  during the first `renderer.render()` that draws them. The fix that actually removed a multi-second stutter in a
  2025 forum case was a warm-up render with every mesh forced `visible = true` and `frustumCulled = false`, then
  restoring the flags. — [three.js forum, "compileAsync is not doing anything", Aug 2025 (fetched)](https://discourse.threejs.org/t/reduce-first-render-lag-renderer-compileasync-is-not-doing-anything/86191)
- Same thread: much of what people attribute to shader compiles is first-time texture/geometry upload; a 4096x4096
  PNG of ~1 MB occupies ~88 MB of video memory once uploaded (uncompressed RGBA + mipmaps); KTX2/Basis reduces both
  memory and upload time. `renderer.initTexture()` and `renderer.initRenderTarget()` pre-upload textures and render
  targets. — [three.js forum (fetched)](https://discourse.threejs.org/t/reduce-first-render-lag-renderer-compileasync-is-not-doing-anything/86191)
- `initTexture()`'s underlying `texImage2D` is synchronous: when the call returns, the upload is done (so it can be
  spread across frames, one texture per frame). Stalls usually come from adding all textures/meshes/materials in a
  single frame; queue uploads across frames instead. — [three.js forum, "await initTexture"](https://discourse.threejs.org/t/is-there-a-way-to-await-webglrenderer-inittexture/26503); [forum, hiccup when object first becomes visible](https://discourse.threejs.org/t/noticeable-hiccup-freeze-when-not-visible-object-gets-visible-for-the-first-time/64940)
- `compileAsync` relies on the `KHR_parallel_shader_compile` WebGL extension to poll program status without blocking;
  where it is absent the compile is effectively synchronous (reported "not async on Firefox"). Chromium exposes the
  extension. — [forum thread on initTexture/compileAsync search summary](https://discourse.threejs.org/t/is-there-a-way-to-await-webglrenderer-inittexture/26503); [Khronos KHR_parallel_shader_compile (doc, not re-fetched)](https://registry.khronos.org/webgl/extensions/KHR_parallel_shader_compile/)
- A `getProgramParameter` freeze is the classic symptom of the synchronous link-status check on first draw. — [three.js forum, getProgramParameter freezes app](https://discourse.threejs.org/t/webgl2renderingcontext-getprogramparameter-freezes-app/88368)
- camera-controls (yomotsu, v3.1.2 current on npm): `setLookAt(px,py,pz, tx,ty,tz, true)` animates when the last
  argument (`enableTransition`) is true; speed is set by `smoothTime` (default 0.25 s, approximate time to reach the
  target) and `restThreshold`; `dampingFactor` was replaced by `smoothTime`. Methods return promises that resolve on
  rest; fit-to-rect / fit-to-sphere examples exist. — [camera-controls README v3.1.2](https://cdn.jsdelivr.net/npm/camera-controls@3.1.2/readme.md); [API docs](https://yomotsu.github.io/camera-controls/classes/CameraControls)
- three.js `Layers` (32 bits per object, camera renders only objects sharing an enabled layer) and per-object
  `visible` both cull at traversal time; `Object3D.frustumCulled` (default true) uses the geometry bounding sphere.
  — [three.js docs, Layers (doc, not re-fetched)](https://threejs.org/docs/#api/en/core/Layers)

### Inferences
- Recommended structure: `scene -> {lobbyRoot, auditoriumRoot, walkersRoot, fxRoot}`. Each room is a separate glTF;
  set `room.visible = false` for the room the camera cannot see. During the fly, both are visible only for the
  seconds of overlap (the corridor). Visibility toggling is cheaper and simpler than portal culling for two rooms; a
  real portal system is not worth it at this scale.
- Load both rooms up front (they are small baked scenes, and the stream must never hitch), but make the auditorium
  "warm" before first use: at load, render each room once into a 1x1 or offscreen render target with all its
  objects visible and `frustumCulled=false` (that compiles programs and uploads geometry/textures), then hide it.
  Run `await renderer.compileAsync(scene, camera)` first so the warm-up render does not block on links.
- Never create materials, textures or render targets during the switch; precreate and reuse. Changing material
  "defines" (e.g. toggling fog, `transparent`, number of lights, `alphaTest` from 0 to >0) creates a new program
  and hitches; keep those constant per material and animate uniforms instead (opacity, house-light dimmer).
- GPU memory: budget with KTX2 (UASTC for UI/emote-quality, ETC1S for big baked lightmaps) so both rooms fit well
  under the 6 GB card shared with NVENC and a 4K decoder; at most a few hundred MB for the overlay is a sensible
  target. Compute VRAM as w*h*4*1.33 for uncompressed mipmapped RGBA.
- Room-to-room fly: export the camera animation from Blender in the glTF (the existing fly-through is already
  authored there) and play it with `AnimationMixer` scrubbing `mixer.setTime(t)` from the paced clock, so the
  path is identical to the art. For director zooms inside a room, camera-controls `setLookAt(..., true)` or a
  hand-written ease (cubic in-out on position + target) is enough; disable all user input on the controls.

### Gaps
- No source measured the cost of `visible=false` vs Layers vs separate scenes at this size; expected to be
  negligible (traversal of a few hundred objects).
- No official three.js guide documents the full warm-up recipe; it is forum consensus.

## 2. Draw-call reduction and partial / on-demand redraw

### Takeaway
Bake and merge each room's static geometry by material (target well under 100 draw calls per room), use one
instanced draw for all walkers, and accept that a moving 3D camera must redraw the full frame. The HTML lobby won
(313 vs 78 fps) because Chrome's compositor re-used cached layers; the three.js equivalent is to cache the static
room into a render target only while the camera is still, and to keep the per-frame dynamic work small.

### Cited Findings
- three.js has no automatic batching; applications must merge or instance themselves (`BufferGeometryUtils.mergeGeometries`,
  `InstancedMesh`, `BatchedMesh`). `BatchedMesh` (added r159) draws many geometries sharing one material in one
  call using `WEBGL_multi_draw`, with per-instance matrices, visibility, colors and sorting/culling per instance. — [three.js forum, sprite or mesh batching](https://discourse.threejs.org/t/what-is-the-recommended-way-to-do-sprite-or-mesh-batching/11110); [forum, DataTexture for BatchedMesh per-instance data (uses multidraw)](https://discourse.threejs.org/t/how-can-i-use-datatexture-for-batchedmesh-to-access-per-instance-data-in-shader/72996); [Codrops, BatchedMesh and WebGPURenderer, Oct 2024](https://tympanus.net/codrops/2024/10/30/interactive-3d-with-three-js-batchedmesh-and-webgpurenderer/)
- Per-instance extra data for BatchedMesh/InstancedMesh is usually passed in a `DataTexture`; keep it square
  (width = height) because a N x 1 texture can exceed max texture size. — [forum (fetched via search)](https://discourse.threejs.org/t/how-can-i-use-datatexture-for-batchedmesh-to-access-per-instance-data-in-shader/72996)
- InstancedMesh2 (three.ez) adds per-instance frustum culling, BVH, sorting, visibility and LOD on top of
  InstancedMesh. — [three.js forum, InstancedMesh2](https://discourse.threejs.org/t/three-ez-instancedmesh2-enhanced-instancedmesh-with-frustum-culling-fast-raycasting-bvh-sorting-visibility-management-lod-skinning-and-more/69344)
- `renderer.info.render.calls / triangles` and `renderer.info.memory.geometries / textures` report per-frame draw
  calls and live GPU objects (set `renderer.info.autoReset = false` and reset manually if rendering several passes).
  THREE.DrawCallInspector visualizes the cost of individual draw calls. — [three.js docs WebGLRenderer.info (doc, not re-fetched)](https://threejs.org/docs/#api/en/renderers/WebGLRenderer.info); [DrawCallInspector](https://www.github.com/Fyrestar/THREE.DrawCallInspector)
- three.js manual "Rendering on demand": render only when something changes (controls change event, resize) instead
  of a constant loop. — [three.js manual (doc, not re-fetched)](https://threejs.org/manual/#en/rendering-on-demand)

### Inferences
- With 150 animated walkers, rain and neon flicker, the scene is never truly static, so pure render-on-demand does
  not apply. The useful version is a **two-layer cache**: when the camera is at rest (home view or a held close-up),
  render all opaque static room geometry once into a full-resolution `WebGLRenderTarget` with a depth texture
  (`DepthTexture`), then each frame: blit color + copy depth (fullscreen quad writing `gl_FragDepth`, or
  `blitFramebuffer` color+depth), then draw only dynamic items (walkers, rain, flicker overlays, glass) depth-tested
  against the cached depth. Invalidate on any camera move, resize, or change of baked lighting state (house lights).
  During camera moves, draw everything normally. This keeps occlusion of walkers behind props correct.
- Limits: costs one extra full-res color+depth target (~16 MB at 1080p, ~64 MB at 4K); MSAA does not survive a
  plain blit; any effect that depends on the static scene each frame (wet reflections showing walkers, fog that
  moves) must be in the dynamic layer. The gain only matters if the static room costs many draws/fragments; with a
  merged, unlit, baked room (one texture lookup per pixel) the cached path may save little. Measure before building.
- For baked rooms use `MeshBasicMaterial` (lightmap already in the albedo) instead of `MeshStandardMaterial`: no
  lights, no PBR, cheapest fragment shader; merge by material/atlas so a room is a handful of draws.
- The earlier hand-written WebGL lobby losing to HTML is consistent with full-frame overdraw of many large
  translucent layers every frame; in three.js the same layered-PNG approach would lose the same way. Rebuild the
  translucent layers as few real meshes, bake what never changes into the opaque base.

### Gaps
- No source quantified the "cached background render target" approach in three.js; it is a known game technique
  (impostor/backdrop caching) but no public benchmark was found.

## 3. Many animated 2D characters (walkers, bubbles, name tags)

### Takeaway
Draw all walkers with one `InstancedMesh` (or InstancedSpriteMesh-style shader) of camera-facing quads that sample a
`DataArrayTexture` (one layer per emote frame, fixed cell size such as 128x128 at 2x), with per-instance attributes
for position, scale, layer index, flip and tint. Decode GIF/WebP frames with WebCodecs `ImageDecoder` (VideoFrame
out, works in workers) and upload them with `texSubImage3D` once per new emote. Use `alphaTest` (or alpha-to-coverage
with MSAA) for crisp cut-out emotes so depth works and sorting is unnecessary. Labels and bubbles: avoid
CSS2DRenderer for 150 items; use an SDF text system (troika, capped and culled) or a canvas-drawn label atlas.

### Cited Findings
- `ImageDecoder.decode({frameIndex})` resolves to `{image, complete}` where `image` is a **VideoFrame** (not an
  ImageBitmap); `completeFramesOnly` defaults to true; available in dedicated workers; secure context required;
  "Limited availability" (Chromium-based browsers ship it; not Baseline). — [MDN ImageDecoder.decode (fetched)](https://developer.mozilla.org/en-US/docs/Web/API/ImageDecoder/decode)
- The WebCodecs ImageDecoder proposal explicitly targets drawing decoded frames to canvas or WebGL and use in
  workers; frame count is read from `decoder.tracks.selectedTrack.frameCount` and per-frame `duration` from the
  VideoFrame (microseconds). — [Chromium Intent to Prototype](https://groups.google.com/a/chromium.org/g/blink-dev/c/w1F8UGwTjZo); [Skia ImageDecoder notes](https://skia.googlesource.com/skia/+/main/modules/canvaskit/future_apis/ImageDecoder.md)
- Decoded GIF frames can go into a WebGL2 `sampler2DArray`; the WebGL2 spec guarantees at least 256 array layers
  (`MAX_ARRAY_TEXTURE_LAYERS`). — [Babylon.js forum, animated GIF texture](https://forum.babylonjs.com/t/animated-gif-texture/57900)
- InstancedSpriteMesh (@threejs-kit/instanced-sprite-mesh) renders "tens of thousands" of individually animated
  sprites in one draw call on low/medium devices; its maps are combined into a `DataArrayTexture` or
  `CompressedArrayTexture` (KTX2 recommended); animation advances by per-sprite FPS and a timer. — [InstancedSpriteMesh demo](https://three-kit-1kry-eh212j6tw-jerzakms-projects.vercel.app/instancedsprite/01-instanced-sprite-mesh); [Threlte InstancedSprite types](https://unpkg.com/@threlte/extras@9.1.4/dist/components/InstancedSprite/types.d.ts)
- Instanced billboards: an `InstancedBufferGeometry` quad turned toward the camera in the vertex shader draws all
  sprites in one call, unlike `THREE.Sprite`, which is one draw call per sprite. — [three.js forum, InstancedMesh + billboard](https://discourse.threejs.org/t/instancedmesh-implement-billboard/29354); [forum, InstancedMesh and Sprite](https://discourse.threejs.org/t/instancedmesh-and-sprite/68091)
- three.js `DataArrayTexture` + `texture.layerUpdates` / `addLayerUpdate(i)` (r165+) uploads only changed layers
  instead of the whole array. — [three.js docs, DataArrayTexture (doc, not re-fetched)](https://threejs.org/docs/#api/en/textures/DataArrayTexture); [example webgl_texture2darray_layerupdate (doc, not re-fetched)](https://threejs.org/examples/#webgl_texture2darray_layerupdate)
- `Material.alphaToCoverage` (needs an MSAA target / `antialias:true`) gives smooth cut-out edges while keeping
  depth writes; `alphaTest` gives hard edges at no MSAA cost. — [three.js docs, Material (doc, not re-fetched)](https://threejs.org/docs/#api/en/materials/Material.alphaToCoverage)
- Labels: drei `<Html>` (CSS-based) labels dropped Chrome below 5 fps past ~50 elements in one report; troika is the
  usual recommendation, but each troika `Text` is its own draw call, so cap and cull (only labels in view, pool of
  ~100). ultra-text and three-blocks claim many labels per draw call (vendor-style numbers: first frame of 200
  labels 22-25 ms on an M3 Max). — [forum, Html labels low fps](https://discourse.threejs.org/t/many-html-elements-from-three-js-fiber-drei-causes-low-framerate-in-chrome/28540); [forum, instanced troika labels](https://discourse.threejs.org/t/instanced-labels-with-troika-three-text/72117); [forum, 100+ troika labels updating every second](https://discourse.threejs.org/t/100-dynamic-troika-three-text-labels-with-1s-updates/90287); [forum, lots of optimized 2D labels](https://discourse.threejs.org/t/how-to-create-lots-of-optimized-2d-text-labels/66927); [Codrops ultra-text](https://tympanus.net/codrops/discover/ultra-text/)
- Drawing labels on a 2D `<canvas>` overlay is another proposed route for many labels. — [forum, canvas overlay labels](https://discourse.threejs.org/t/drawing-many-text-labels-using-html-canvas-overlay/60598)

### Inferences
- Pipeline per new chatter emote: fetch bytes once -> `new ImageDecoder({data, type:'image/gif'|'image/webp'})` in
  a worker -> for each frame `decode({frameIndex})` -> draw the VideoFrame into an `OffscreenCanvas` at the atlas
  cell size (resize + premultiply once) -> `transferToImageBitmap()` -> post to main thread -> `texSubImage3D` into a
  free layer of the shared array (or `addLayerUpdate`). Always `videoFrame.close()` after use or the decoder stalls
  (VideoFrames hold decoder memory). Cache by emote name; 150 chatters share far fewer distinct emotes.
- Layer budget: 128x128 RGBA = 64 KB per layer; 2,048 layers = 128 MB. Use two or three array textures (by size
  class) if frame counts are large, and evict least-recently-used emotes. Long GIFs: subsample to the 30 fps cap and
  cap frames per emote (e.g. 64).
- Per-instance attributes (`InstancedBufferAttribute`, `setUsage(DynamicDrawUsage)`): vec3 position, vec2 size,
  float baseLayer, float frameCount, float fps/phase, float flip, float tint/alpha. The vertex shader computes the
  frame index from a global time uniform, so the CPU updates only positions each frame (150 x 12 bytes), not frames.
- Use cylindrical (Y-axis) billboards so walkers stay upright in the isometric view; they are then genuinely
  depth-tested against seats and props, which gives occlusion for free. With `alphaTest ~0.5` + depthWrite there is
  no sort problem; soft edges via alpha-to-coverage if MSAA is on, otherwise keep the 2x art and alphaTest.
- Name tags and bubbles change rarely: render each tag/bubble text once into a canvas, pack into a label atlas
  (or a second array texture), and draw them in a second instanced quad batch above the walkers (screen-aligned,
  constant pixel size via vertex-shader scaling). That is 1-2 draw calls total and stays sharp at director zooms if
  the label atlas is drawn at 2x. troika is the fallback if dynamic text layout is needed; CSS2DRenderer only for a
  handful of elements.

### Gaps
- No public benchmark of ImageDecoder + texSubImage3D throughput in CEF; no source confirms ImageDecoder is enabled
  in OBS 32's CEF build (it is a Chromium feature, CEF 127+ should have it, unverified).

## 4. Transparency: glass, layered translucency, rain, mist, wet street

### Takeaway
Most transparency here should be baked or faked: bake glass reflections and wet-street reflections into textures,
render the few real translucent layers with `transparent:true, depthWrite:false` and explicit `renderOrder` (sorted
by hand, because three.js sorts per object by center distance), and draw rain as one instanced/shader layer. True OIT
exists (WebGPU node `OITPassNode`, community WBOIT for WebGL) but is not worth its cost here.

### Cited Findings
- three.js now documents `OITPassNode`, a render pass implementing Weighted Blended OIT (McGuire and Bavoil); it is
  a node/TSL pass for the WebGPURenderer stack. For WebGLRenderer, the community `three-wboit` pass (WebGL1-compatible)
  exists; a depth-peeling OIT demo was posted in 2025. — [three.js docs OITPassNode](https://threejs.org/docs/pages/OITPassNode.html); [stevinz/three-wboit](https://www.github.com/stevinz/three-wboit); [forum, depth-peeling OIT demo](https://discourse.threejs.org/t/demo-order-independent-transparency-with-depth-peeling/88044)
- WBOIT is an approximation (weighting by depth/alpha) that needs extra float render targets and a compositing pass.
  — [MJP, Weighted Blended OIT](https://therealmjp.github.io/posts/weighted-blended-oit); [JCGT paper](https://www.jcgt.org/published/0002/02/09/paper.pdf)
- three.js sorts transparent objects back to front by object position (not per triangle); overlapping, off-centred
  translucent objects sort wrongly; fixes are `renderOrder`, splitting meshes, or `depthWrite:false`. — [forum, overlapping off-centred translucent objects](https://discourse.threejs.org/t/overlapping-off-centred-translucent-objects/5038); [forum, the transparent problem](https://discourse.threejs.org/t/threejs-and-the-transparent-problem/11553/50)
- Mirror-style planar reflection (`Reflector`, examples/jsm/objects) re-renders the scene from a mirrored camera into a
  render target every frame (a second full scene render). — [three.js example webgl_mirror (doc, not re-fetched)](https://threejs.org/examples/#webgl_mirror)

### Inferences
- Wet street: bake the reflection of the static facade/marquee into the street texture in Blender (already the
  approach), and add a cheap animated layer on top: a scrolling normal-map ripple distorting a pre-rendered
  "reflection" texture, plus additive neon smear quads that flicker with the marquee. Avoid `Reflector` (doubles
  the scene cost) and SSR (needs depth/normal buffers and is expensive on an RTX 3050 at 4K).
- Reflections of walkers on the street: a flipped, darkened, blurred copy of the walker instance batch (same
  instanced mesh drawn a second time with y mirrored and a gradient fade) is one extra draw call.
- Glass doors/windows: opaque baked interior seen through + one translucent glass quad with baked reflections
  (`transparent`, `depthWrite:false`, fixed `renderOrder`). Walkers behind glass draw before glass (lower
  renderOrder) so they are tinted correctly.
- Rain: one `InstancedMesh` of thin quads (or a full-screen shader layer with procedural streaks) whose positions
  are animated in the vertex shader from a time uniform (no CPU updates), additive or premultiplied blending, depth
  test on, depth write off. Mist: 2-4 large scrolling noise-textured quads, additive, low resolution textures. Keep
  total full-screen translucent layers low: overdraw is the main GPU cost at 4K.

### Gaps
- No sourced measurement of OITPassNode cost; no source on whether OITPassNode works on the WebGL2 fallback.

## 5. Keyed screen hole and post-processing (alpha preservation, bloom, film look)

### Takeaway
Use `new WebGLRenderer({alpha:true, premultipliedAlpha:true})`, `setClearColor(0x000000, 0)`, and draw the
auditorium screen as a mesh that writes alpha 0 (color 0, `blending: NoBlending` or a custom blend that zeroes
destination alpha) so OBS composites the film behind it. Every post pass must carry alpha: RGBA half-float targets,
effects that pass alpha through, and the film-look shader must not overwrite alpha with 1. Simplest robust path:
one custom fullscreen pass that does tone mapping + color grade + grain + scanlines + vignette and keeps `alpha`,
with bloom only on a low-res mip chain and masked out of the hole.

### Cited Findings
- Old EffectComposer created RGB render targets, which lose alpha; passing an RGBA render target fixes it (old
  answer, verify against current revision). — [EffectComposer destroying transparent background (Stack Overflow mirror)](https://kaweah.freedombox.rocks/kiwix/content/stackoverflow.com_en_all_2023-11/questions/20899326/how-do-i-stop-effectcomposer-from-destroying-my-transparent-background)
- Transparent materials blend differently once any pass besides RenderPass is active; adding `OutputPass` is one of
  the factors discussed. — [forum, transparency blending with/without EffectComposer (2025)](https://discourse.threejs.org/t/transparency-blending-difference-with-without-effectcomposer/84823); [forum, wrong colors with EffectComposer](https://discourse.threejs.org/t/wrong-colors-in-transparent-materials-when-using-effectcomposer-post-processing/70895/16)
- `UnrealBloomPass` and `OutlinePass` turn a transparent background black; generally not fixable in-pass because the
  shader cannot see what is behind the canvas. `ShaderPass` effects can drop the alpha of scene objects. — [forum, UnrealBloomPass makes background black](https://discourse.threejs.org/t/unrealbloompass-makes-background-black/38994); [forum, ShaderPass removes alpha](https://discourse.threejs.org/t/shaderpass-post-processing-in-effectcomposer-removes-alpha-channel-of-objects-in-the-scene/9481); [forum, background always black with postprocessing](https://discourse.threejs.org/t/canvas-background-is-always-black-when-using-postprocessing/5232)
- `premultipliedAlpha` matters: with `premultipliedAlpha:false` the compositor multiplies RGB by alpha itself, which
  changes how semi-transparent pixels look; one reply reports `premultipliedAlpha:false` + clear alpha 0 did not work
  for them. — [forum, keep transparency with Effect Composer](https://discourse.threejs.org/t/effect-composer-keep-transparency/4447); [forum, MultiplyBlending affecting canvas alpha](https://discourse.threejs.org/t/multiplyblending-is-affecting-my-canvas-alpha-channel/42094)
- Same question for WebGPURenderer post-processing had no confirmed solution (2025). — [forum, transparent background with WebGPU post-processing](https://discourse.threejs.org/t/how-to-use-transparent-background-when-adding-post-processing-after-using-webgpu/78323)
- pmndrs/postprocessing (current manual, the v7 API with `RenderPipeline`, `ClearPass`, `GeometryPass`, `EffectPass`):
  recommends `WebGLRenderer({powerPreference:'high-performance', antialias:false, stencil:false, depth:false})`,
  HalfFloatType buffers by default (UnsignedByteType sRGB buffers clamp to [0,1] and band in dark scenes), linear
  workflow with built-in output conversion, `pipeline.compile()` to precompile and avoid first-render stutter,
  and anti-aliasing in a separate EffectPass. When alpha is disabled it switches to the compact `R11F_G11F_B10F`
  format, i.e. alpha needs the RGBA16F format explicitly. — [pmndrs postprocessing getting started (fetched)](https://pmndrs.github.io/postprocessing/manual/getting-started)
- pmndrs (v6) merges multiple effects into a single `EffectPass` shader (one fullscreen pass for many effects);
  tone mapping goes in a `ToneMappingEffect` at the end with renderer `toneMapping = NoToneMapping`; the clear color is
  not tone mapped by the renderer alone, but is once it passes through post (issue #678 "ToneMappingEffect affects
  the background color"). — [pmndrs/postprocessing README](https://github.com/pmndrs/postprocessing); [postprocessing 6.39.6 README](https://cdn.jsdelivr.net/npm/postprocessing@6.39.6/README.md)
- A third-party viewer keeps a transparent background with pmndrs by having the RenderPass ignore the background,
  clearing the FBO to transparent and alpha-blending the EffectPass output onto a pre-cleared canvas. — [three-cad-viewer studio-composer.d.ts](https://cdn.jsdelivr.net/npm/three-cad-viewer@4.3.9/dist/rendering/studio-composer.d.ts)
- Bloom can produce moving black patches (NaN/negative values in half-float buffers), a known pitfall. — [forum, bloom moving black patches](https://discourse.threejs.org/t/bloom-produces-moving-black-patches/93028)
- three.js `OutputPass` (r154+) applies tone mapping and sRGB output conversion at the end of an EffectComposer chain;
  with a composer, renderer tone mapping is not applied to intermediate targets. — [forum, color management differences with EffectComposer r152](https://discourse.threejs.org/t/color-management-slight-color-differences-when-using-effectcomposer-r152/51549); [forum, tone mapping and postprocessing](https://discourse.threejs.org/t/tone-mapping-and-postprocessing/9868.md)

### Inferences
- Since the rooms are baked in Blender (already tone-mapped, display-referred), the cheapest correct setup is
  `toneMapping = NoToneMapping`, textures as sRGB, `MeshBasicMaterial`, and no HDR chain at all; neon glow can be
  baked into the art plus a cheap additive "glow sprite" flicker, avoiding a bloom pass entirely. If bloom is wanted,
  use pmndrs `SelectiveBloom`/mipmap blur at half resolution, luminance threshold high, and multiply bloom by the
  scene alpha so it never fills the screen hole (or mask it with the hole's alpha).
- Film looks (13 page-side "cinema filters"): implement all as one uber-shader fullscreen pass with uniforms
  (grain, scanlines, LUT via a 3D texture / `LUTCubeLoader`/`LUT3dlLoader`, vignette, chroma shift), switching
  looks by uniforms not by recompiling (precompile any variant that needs different defines). Output
  `vec4(color, alpha)` with alpha taken from the scene target; the auditorium's keyed film cutout depends on it.
- Pitfall list for the hole: (a) anti-aliasing passes (FXAA/SMAA) can smear alpha; (b) grain/scanlines added to
  RGB in the hole make OBS show noise over the film unless multiplied by alpha (premultiplied output); (c) OBS
  browser sources composite premultiplied output correctly when the canvas is `premultipliedAlpha:true` and the
  page background is transparent (OBS's default custom CSS sets `background-color: rgba(0,0,0,0)`).
- Cost at 1080p on an RTX 3050: one fullscreen uber-pass is cheap (~1080p x 1 texture fetch + math); each extra
  pass adds a full read/write of a 1080p RGBA16F target (~16 MB traffic each way); 4K quadruples it. Keep to
  scene -> one post pass where possible.

### Gaps
- No official three.js or pmndrs statement on alpha preservation through `ToneMappingEffect`/`BloomEffect`; needs a
  test. No source specific to OBS's handling of premultiplied canvases beyond the default transparent CSS.

## 6. Frame pacing at a 30 fps cap, OBS/CEF specifics, OffscreenCanvas, WebGPU status

### Takeaway
Keep WebGL2 (`WebGLRenderer`) as the target. WebGPU in OBS browser sources on Windows only works when the WebGPU
DLLs are shipped (OBS PR #13910, Sep 2026; OBS 32.1.2 with CEF 127 returns a null adapter without them), so it
cannot be assumed on OBS 32.2.2. Pace inside `requestAnimationFrame`/`setAnimationLoop` by skipping frames on whole
display intervals (as the existing `fps-cap.js` does), keep the render loop allocation-free, and handle
`webglcontextlost`/`restored`.

### Cited Findings
- OBS PR #13910 "cmake: Copy WebGPU DLLs for obs-browser" (opened 18 Sep 2026 by WizardCM, merged ~Nov 2026): WebGPU
  support exists in CEF but needed DLLs shipped on Windows; works with CEF 6533 and 7871 builds, not 5060; adds
  25.8 MB. A commenter: OBS 32.1.2 uses CEF 127, `navigator.gpu` exists but `requestAdapter()` returns null; manually
  copying `dxcompiler.dll`/`dxil.dll` made WebGPU work on 32.1.2 and on 33.0.1 (CEF 150). The page does not state
  which OBS release ships the fix. — [obs-versions.com mirror of PR #13910 (fetched)](https://obs-versions.com/community/pulls/13910)
- On Linux with NVIDIA, obs-browser disables hardware acceleration when GL_VERSION contains "NVIDIA" (OBS 32.0,
  CEF 127), so WebGPU shows as disabled there. — [OBS forum](https://obsproject.com/forum/threads/linux-nvidia-obs-browser-always-disables-hw-acceleration-when-gl_version-contains-nvidia.190787)
- OBS browser source settings (official KB): custom frame rate (default off; 30 fps when on), Custom CSS (transparent
  background, no margins, hidden scrollbar by default), "Shutdown source when not visible" (unloads the page when
  hidden or not in the active scene; default off), "Refresh browser source when scene becomes active" (reload on
  scene switch; default off), page permissions, CEF flags such as `--enable-gpu` passable on the OBS shortcut. — [OBS KB Browser Source (fetched)](https://obsproject.com/kb/browser-source)
- Background-tab style timer throttling can affect JS timing in browser sources; a forum poster notes "refresh when
  scene becomes active" can cause other problems for continuously animated pages. — [OBS forum, Browser Source background tabs and JS timing](https://obsproject.com/forum/threads/browser-source-background-tabs-and-javascript-timing.85359)
- Browser sources can be CPU heavy; reports of high CPU from obs-browser in OBS 31+. — [OBS forum, Browser Source very slow and CPU heavy](https://obsproject.com/forum/threads/browser-source-very-slow-and-cpu-heavy.133655/); [OBS forum, high CPU v31](https://obsproject.com/forum/threads/abnormally-high-cpu-usage-for-recent-obs-versions-v31-0-0-caused-by-obs-browser.181332/post-675620)
- OffscreenCanvas + worker: a busy main thread no longer affects the animation running in the worker; three.js
  expects `canvas.style.width/height`, so a fake element proxy is needed; the GPU work itself is not reduced, and a
  forum case still saw main-thread jank with a heavy scene. — [web.dev OffscreenCanvas](https://web.dev/articles/offscreen-canvas); [three.js manual OffscreenCanvas](https://threejs.org/manual/en/offscreencanvas); [forum, OffscreenCanvas still janks main thread](https://discourse.threejs.org/t/offscreencanvas-still-janks-main-thread/52148); [Evil Martians](https://evilmartians.com:443/chronicles/faster-webgl-three-js-3d-graphics-with-offscreencanvas-and-web-workers)
- three.js `WebGPURenderer` uses WebGPU by default with an automatic WebGL2 backend fallback (`forceWebGL:true` forces
  it); forum posts still call the WebGL fallback experimental and note differences from `WebGLRenderer`; it requires
  TSL/node materials rather than `ShaderMaterial`/`onBeforeCompile`. — [three.js manual WebGPURenderer](https://threejs.org/manual/en/webgpurenderer); [forum, WebGPURenderer forceWebGL vs WebGLRenderer](https://discourse.threejs.org/t/webgpurenderer-forcewebgl-true-vs-webglrenderer/87805/2); [forum, R3F WebGPU/WebGL2 fallback](https://discourse.threejs.org/t/r3f-webgpu-webgl2-fallback-tree-shaking/87188); [utsubo migration guide 2026](https://www.utsubo.com/blog/webgpu-threejs-migration-guide)

### Inferences
- OBS 32.2.2 most likely still ships CEF 127 (as 32.1.2 does) without the WebGPU DLLs, so plan on WebGL2 only;
  if WebGPURenderer is ever used, its WebGL2 backend would be the one running inside OBS, so use plain
  `WebGLRenderer` (most mature, supports `ShaderMaterial`, pmndrs postprocessing, existing tooling). Verify by
  logging `navigator.gpu && await navigator.gpu.requestAdapter()` in the browser source.
- Pacing: OBS's own browser-source frame rate (30, as the owner wants) already throttles CEF's begin-frame. Inside
  the page, pace with rAF and render only when `now - last >= interval - 1 ms`, carrying the remainder, so frames
  land on whole display intervals; animate from a fixed clock (`clock.getElapsedTime`) not from frame count.
  Decode emotes and do chat parsing off the render path (worker or idle callback).
- GC: preallocate `Vector3`/`Matrix4` scratch objects, never create objects in the loop, update instanced attributes
  in place with `needsUpdate` + `updateRanges` (r159+ `addUpdateRange`) for only the changed slice.
- Context loss (driver reset, GPU memory pressure from NVENC/4K decode): listen for `webglcontextlost` (call
  `event.preventDefault()`, stop the loop) and `webglcontextrestored` (three.js re-initializes its state; reupload
  array textures and rebuild render targets your code made manually, since raw GL uploads like a custom
  `texSubImage3D` path are not restored by three.js). Test with `WEBGL_lose_context.loseContext()`.
- OffscreenCanvas in a worker is supported by Chromium/CEF generally, but it does not cut GPU cost (the bottleneck
  in the owner's stream tests) and complicates DOM-driven parts; consider it only if main-thread chat/DOM work
  shows up as frame-time spikes in traces.
- OBS settings: leave "Shutdown when not visible" OFF for the cinema (reload would rebuild GPU state and hitch on
  scene switch) unless the source is never shown again that night; use OBS's `window.obsstudio` visibility events
  to pause the loop when hidden instead of unloading.

### Gaps
- Exact CEF version in OBS 32.2.2 not found (32.1.2 = CEF 127 per a user comment). No official doc found for
  `window.obsstudio.onVisibilityChange`/`onActiveChange` in this session (they exist in the obs-browser README,
  not re-fetched). No source tested OffscreenCanvas inside an OBS browser source specifically.

## 7. Profiling tools

### Takeaway
Use stats-gl (patches `renderer.render`, shows CPU and GPU ms via `EXT_disjoint_timer_query_webgl2`),
`renderer.info` for draw calls and memory, Spector.js for a frame capture of draw order and state, and Chrome
performance traces (with the GPU track) for frame pacing; repeat runs uncapped (`?fps=0`) under the owner's real
OBS/VLC load, as AGENTS.md already requires.

### Cited Findings
- stats-gl: WebGL/WebGPU performance monitor; GPU timing requires `EXT_disjoint_timer_query_webgl2` (or WebGPU
  timestamp queries); `stats.init(renderer)` patches three.js rendering so begin/end calls are not needed. — [stats-gl GitHub](https://github.com/RenaudRohlinger/stats-gl); [stats-gl npm](https://npmjs.com/package/stats-gl)
- `EXT_disjoint_timer_query_webgl2`: `TIME_ELAPSED_EXT` queries around draw calls; read results only when available
  and when `GPU_DISJOINT_EXT` is false. Firefox exposes only the WebGL1-named extension. — [Khronos EXT_disjoint_timer_query_webgl2](https://registry.khronos.org/webgl/extensions/EXT_disjoint_timer_query_webgl2/); [Mozilla bug 1328882](https://bugzilla.mozilla.org/show_bug.cgi?id=1328882)
- Timer query results can be inconsistent across drivers. — [webgl-dev-list, inconsistency in disjoint timer queries](https://groups.google.com/g/webgl-dev-list/c/rWXtjit_Lsg)
- Figma's webgl-profiler wraps timer queries for per-section GPU timing; stats-webgl reports draw calls with GPU
  cost; THREE.DrawCallInspector colors objects by draw cost. — [figma/webgl-profiler](https://github.com/figma/webgl-profiler); [stats-webgl](https://www.npmjs.org/package/stats-webgl); [DrawCallInspector](https://www.github.com/Fyrestar/THREE.DrawCallInspector)

### Inferences
- A cheap in-page HUD for every QA run: stats-gl GPU ms + `renderer.info.render.calls` + instance count + array
  texture layers used + VRAM estimate, logged to the existing room-state endpoint so OBS runs can be compared
  without a visible overlay.
- Wrap each logical stage (room, walkers, rain/glass, post) in its own timer query to get a per-stage GPU breakdown;
  this answers the "cached background vs full redraw" question with data.

### Gaps
- Spector.js and Chrome-trace-in-CEF usage inside OBS were not researched here (OBS supports `--remote-debugging-port`
  on the shortcut per common practice, not verified in this session). No source on whether timer queries are
  exposed in OBS's CEF build (Chromium generally exposes them only when not disabled for privacy; verify with
  `gl.getExtension('EXT_disjoint_timer_query_webgl2')`).
