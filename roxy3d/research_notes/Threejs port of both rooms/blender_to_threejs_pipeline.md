# Blender Cycles stills to a real-time three.js world: pipeline notes (researched 16 Dec 2026)

Scope: the Blender-to-three.js step for rebuilding the lobby and the auditorium as one WebGL2 three.js world
(OBS browser source + desktop browsers, RTX 3050 6 GB shared with OBS NVENC recording and a 4K video player).
Web research only; nothing in the project was touched. Search budget was about 15 tool calls, so some points
rest on forum-level sources or on background knowledge; those are marked as inferences or gaps.

Version notes: gltf-transform CLI 4.5.0 is the current documented CLI; the Blender glTF exporter docs (glTF-Blender-IO
main branch, Blender 4.x/5.x line) list KHR_meshopt_compression, KHR_animation_pointer and KHR_node_visibility
export, i.e. a recent exporter; three.js `texture.channel` needs r151+, `colorSpace` replaced `encoding` in r152,
physically based light units became the default in r155.

## 1. Lighting: bake vs. live lights, lightmaps, glossy/wet surfaces, neon and bloom

### Takeaway
For a "keep the Cycles look" port on a tight GPU, bake the lighting in Cycles and render it unlit or near-unlit in
three.js: either fully baked color (albedo x light in one texture, the Three.js Journey "portal scene" method) or
albedo + a separate lightmap on a second UV set (needed for the two-state auditorium and for tiling textures).
Keep live three.js lights only for the dynamic parts (walkers, flicker accents). Wet/glossy surfaces need a
separate, cheap reflection trick (planar Reflector at low resolution for the one street/floor plane, or baked
reflections), and neon is emissive meshes + bloom.

### Cited Findings
- Blender bake workflow (Cycles only; the Bake panel does not exist under EEVEE): add an Image Texture node with a
  blank image to each material, make it the active node, then bake from Render Properties > Bake; "Clear Image"
  erases the image on each bake, so untick it to accumulate several objects/passes into one atlas —
  [Three.js Journey: Creating a scene in Blender](https://threejs-journey.com/lessons/creating-a-scene-in-blender);
  [Blender Workflow and Baking guide](https://better-design.com/principles/three-js/blender-workflow-and-baking)
- Three.js Journey's portal scene splits emissive objects from the baked mesh: one object for the baked geometry and
  one per emission light (lamps, portal), so emissive parts stay live/adjustable and can be re-baked later —
  [Three.js Journey course index](https://threejs-journey.com/);
  [Importing and optimizing the scene](https://www.threejs-journey.com/lessons/importing-and-optimizing-the-scene)
- A manually loaded baked texture needs `texture.flipY = false` and `texture.colorSpace = THREE.SRGBColorSpace`
  (for a color bake); GLTFLoader already sets flipY=false for textures inside a glTF. Since three.js r152,
  `encoding` was replaced by `colorSpace` —
  [Importing and optimizing the scene (Three.js Journey)](https://www.threejs-journey.com/lessons/importing-and-optimizing-the-scene);
  [Blender Workflow and Baking guide](https://better-design.com/principles/three-js/blender-workflow-and-baking)
- three.js lightMap and aoMap use the second UV set (attribute `uv1`); other maps use the first. Since r151,
  `texture.channel` selects which UV set a texture reads; if a mesh has only one UV set you need to add/duplicate
  one — [Why do AO and LightMap need a second set of UVs?](https://discourse.threejs.org/t/why-do-ao-and-lightmap-need-a-second-set-of-uvs/4178);
  [Lightmap uses wrong uv in loaded gltf model](https://discourse.threejs.org/t/lightmap-uses-wrong-uv-in-loaded-gltf-model/57434);
  [How to access UV maps after gltf exports from blender](https://discourse.threejs.org/t/how-to-access-uv-maps-after-gltf-exports-from-blender-in-threejs/69255/10)
- glTF has no lightmap slot. Common workaround: wire the lightmap into the glTF occlusion slot in Blender and move it
  to `material.lightMap` in three.js after load; but glTF occlusion is a single (red) channel, while lightMap is RGB,
  so color in a lightmap is lost through the AO slot —
  [Will light map that store as ao map in blender cause any lighting data loss?](https://discourse.threejs.org/t/will-light-map-that-store-as-ao-map-in-blender-cause-any-lighting-data-loss/25030);
  [Help with aoMap of GLTF/GLB model](https://discourse.threejs.org/t/help-with-aomap-of-gltf-glb-model/14265)
- The Blender exporter's occlusion goes through a custom node group named "glTF Material Output" with an
  "Occlusion" input (red channel); a second UV map is wired with a UV Map node; the docs warn not all readers
  support multiple UV maps; lightmaps are not covered by the exporter docs —
  [glTF-Blender-IO exporter docs](https://raw.githubusercontent.com/KhronosGroup/glTF-Blender-IO/main/docs/blender_docs/scene_gltf2.rst)
- Reported pitfall: Blender exported the AO texture on UV1 even when the node graph assigned UV2; using a different
  texture/setup fixed it — [Lightmap uses wrong uv in loaded gltf model](https://discourse.threejs.org/t/lightmap-uses-wrong-uv-in-loaded-gltf-model/57434)
- Open report (no resolution in thread): a lightMap on MeshStandardMaterial did not map to uv1 even though a custom
  ShaderMaterial sampling uv1 worked — [Lightmap not using UV1/UV2 in MeshStandardMaterial](https://discourse.threejs.org/t/lightmap-not-using-uv1-uv2-in-meshstandardmaterial-but-works-perfectly-in-shadermaterial/88564)
- three.js docs: lightMap holds pre-baked illuminance, "most" lightmaps should be linear (`LinearSRGBColorSpace`),
  ideally float (.exr/.hdr); community guides say an 8-bit PNG bake is sRGB-encoded and should be tagged sRGB —
  [MeshStandardMaterial docs](https://threejs.org/docs/pages/MeshStandardMaterial.html);
  [Blender for Web 3D (threejsresources)](https://threejsresources.com/3d-software/blender-for-web)
- Lightmaps look too dark in three.js by a factor of about π versus an irradiance bake; workaround
  `material.lightMapIntensity = Math.PI` (or scale in the bake) — [three.js issue #21121](https://github.com/mrdoob/three.js/issues/21121)
- A lightmap adds indirect light on top of whatever environment/ambient light is in the three.js scene; turn those
  down or the room washes out — [Blender for Web 3D (threejsresources)](https://threejsresources.com/3d-software/blender-for-web)
- The Lightmapper add-on (Naxela, latest listed v0.3): automated baked-GI lightmaps for Cycles, does its own
  lightmap UV unwrapping to a separate channel (e.g. "UVMap_Lightmap", channel 2), built-in denoising plus external
  OIDN (CPU) or OptiX (GPU, NVIDIA/Windows), targets external engines including three.js; no 2025-2026 release found
  — [The_Lightmapper GitHub](https://github.com/Naxela/The_Lightmapper);
  [Wiki](https://github.com/Naxela/The_Lightmapper/wiki);
  [Blender Artists thread](https://blenderartists.org/t/the-lightmapper-v0-3/1247359)
- three.js itself has an in-browser progressive lightmapper (`examples/jsm/misc/ProgressiveLightMap.js`) and an
  open PR adding a LightMapDenoiser for WebGPU baking — [ProgressiveLightMap.js r166](https://unpkg.com/browse/three@0.166.1/examples/jsm/misc/ProgressiveLightMap.js);
  [PR #35318](https://github.com/mrdoob/three.js/pull/35318)
- Reflections: three.js `Reflector` renders the scene a second time from a mirrored camera per reflector; lower its
  texture resolution for speed — [Reflector docs](https://threejs.org/docs/pages/Reflector.html);
  [Three.js Reflections: Reflector, SSR, Wet Ground & Puddles at Night](https://threejsresources.com/guides/reflections)
- drei's MeshReflectorMaterial (R3F) adds blur, roughness-map-driven reflection strength and a `resolution` knob;
  blur adds passes; it is intended for ground planes only; SSR is the suggested option for other surfaces —
  [drei MeshReflectorMaterial](http://drei.docs.pmnd.rs/shaders/mesh-reflector-material);
  [DeepWiki MeshReflectorMaterial](https://deepwiki.com/pmndrs/drei/2.2.2-meshreflectormaterial);
  [Blurred reflections thread](https://discourse.threejs.org/t/blurred-reflections/33296)
- Reflector + post-processing dropped frame rate sharply in one report; proposed fix was rendering the reflector only
  when needed — [Blurred reflections, page 2](https://discourse.threejs.org/t/blurred-reflections/33296?page=2)
- Using a baked texture as the base of a reflecting material is a known forum question (bake diffuse, add reflection
  live) — [Create reflecting material using a baked texture](https://discourse.threejs.org/t/create-reflecting-material-using-a-baked-texture/48182)

### Inferences
- For this project: the camera is mostly fixed-ish/isometric and moves along known paths, so view-dependent effects
  (wet-street reflections of neon, glass doors) can be faked cheaply: (a) bake a "reflection-only" layer from the
  main camera and project it, or (b) one low-res `Reflector` (e.g. 1/4 res) for the wet street plane only, masked by
  a baked roughness/puddle mask. Avoid SSR on the RTX 3050 budget (full-screen depth/normal passes on top of OBS).
- Prefer bake type "Combined" (or Diffuse with Direct+Indirect+Color) into a fully baked color texture for static
  props that never change light; use Diffuse Direct+Indirect without Color (= lightmap) only where two lighting
  states or tiling albedo are needed. Glossy should NOT be baked into the main bake for surfaces seen from a moving
  camera (view-dependent highlights would stick to the surface); for a fixed camera it can be baked.
- Bake to 32-bit float (EXR) in Blender's linear scene space, denoise (Blender's bake has no built-in denoiser in
  older versions; The Lightmapper or a compositor/OIDN pass does it), then convert to 8-bit sRGB/KTX2 at the end.
  This keeps the "bake in linear, encode once" rule (section 3).
- Neon: export emissive meshes with KHR_materials_emissive_strength, render with UnrealBloomPass (or pmndrs
  postprocessing's selective bloom) at reduced resolution; bloom threshold above 1.0 so only HDR emissives bloom.
  Needs a HalfFloat render target before tone mapping (see section 3).
- Merge/atlas: one baked atlas per room region with all static geometry joined per material keeps draw calls low
  (the club port's 2,500 pieces problem); see section 3 tools (`gltf-transform join`/`flatten`, gltfpack).

### Gaps
- No current (2025-2026) confirmation whether Blender 4.x/5.x added a built-in denoise option to texture baking;
  not verified this session.
- No UVPackmaster 3 pricing/version or texel-density figures were researched; texel density guidance for lightmaps
  (e.g. px per meter) was not found in a citable source.
- No verified source for SSR cost in three.js WebGL2 (only an anecdote); three.js's WebGPU/TSL SSR node was not
  researched.

## 2. Two lighting states (auditorium lights down/up)

### Takeaway
No ready-made three.js example for blending two baked lightmaps was found; the standard technique is two lightmaps
(same lightmap UV layout) mixed in the shader by a uniform, via `onBeforeCompile` on MeshStandardMaterial/
MeshBasicMaterial or a small custom ShaderMaterial.

### Cited Findings
- No three.js example blending two baked lightmaps for a day/night switch was found; the suggested pattern is a
  `onBeforeCompile` hook that receives vertex/fragment source and uniforms, adding a second sampler and a mix uniform
  — [webgl2fundamentals day/night Q&A](https://webgl2fundamentals.org/webgl/lessons/webgl-qna-show-a-night-view-vs-a-day-view-on-a-3d-earth-sphere.html);
  [CodePen: ShaderMaterial with blend uniform](https://codepen.io/mjurczyk/pen/gONjKrE)
- Lightmap and AO use the second UV set; a second lightmap on another UV set needs custom UV handling —
  [GLTF: multiple UVs for mixing/blending](https://discourse.threejs.org/t/gltf-multiple-uvs-for-mixing-blending-multiple-color-textures/62490)
- Two objects sharing one material but needing different lightmaps is a known issue (materials must be cloned or
  the lightmap swapped per mesh) — [How to apply 2 lightmap for two different objects that share same material](https://discourse.threejs.org/t/how-to-apply-2-lightmap-for-two-different-objects-that-share-same-material/1739)
- Unreal users do the same (bake several lightmaps, blend/animate between them) —
  [Unreal forum](https://forums.unrealengine.com/t/is-there-a-way-to-render-multiple-lightmaps-and-blend-animate-between-them/278964/2)

### Inferences
- Bake both states with the identical lightmap UV layout (same object set, same atlas) so one `uv1` serves both;
  in the fragment shader `lm = mix(texture(lightMapDown, vUv1), texture(lightMapUp, vUv1), uLights)`.
  Better than blending in 8-bit sRGB: decode both to linear first (sampling sRGB-tagged textures does this in
  hardware) and mix in linear, so the fade matches a physical dimmer.
- Alternative that saves VRAM: bake "lights-up minus lights-down" as a single additive "house lights" layer, and keep
  the screen/aisle/exit lighting as the base; intensity = base + uLights * houseLayer. This also lets the screen glow
  layer (film light on the seats) be a third additive layer driven by the film's average color.
- The current page already does the down/up fade; a lightmap mix uniform per material keeps draw calls the same.
  Changing a uniform does not recompile; changing `material.lightMap` to another texture does not either, but adding
  a define would.
- Fully baked color (albedo x light in one texture) means two full color textures per state; separating albedo and
  lightmap means the lightmaps can be lower resolution (lighting is low-frequency) and shared.

### Gaps
- No public case study of a two-state lightmap blend in three.js with measured cost was found.

## 3. glTF export, KHR extensions, gltf-transform and gltfpack

### Takeaway
Export from Blender to .glb with "Lighting Mode: Standard" (not Raw) and apply modifiers; then post-process with
gltf-transform (dedup, instance, flatten/join per material, resize, KTX2) or gltfpack, and load in three.js with
GLTFLoader + KTX2Loader + MeshoptDecoder. The light watts problem from the club port is a known unit mismatch.

### Cited Findings
- Blender exporter Lighting Mode: **Standard** = physically based glTF units (cd, lx, nt); **Unitless** = non-physical;
  **Raw (deprecated)** = Blender strengths with no conversion —
  [glTF-Blender-IO exporter docs](https://raw.githubusercontent.com/KhronosGroup/glTF-Blender-IO/main/docs/blender_docs/scene_gltf2.rst)
- Historic exporter bug: point-light watts were written straight into glTF as candela (100 W in Blender -> 100 cd);
  a later commit "Export lights using correct units" added W->lm conversion —
  [Blender addons issue #91035](https://projects.blender.org/blender/blender-addons/issues/91035);
  [commit 9d903a9](https://developer.blender.org/rBA9d903a93f03b11ede3abaef14052869f50d650d3);
  [glTF-Blender-IO issue #564](https://github.com/KhronosGroup/glTF-Blender-IO/issues/564)
- Community conversion: W x 683 = lm; lm / 4π = cd, i.e. divide W by about 54.35 for point lights (community math,
  not spec); a user saw exported intensities around 55-80 that looked right at 1 —
  [Why are intensities of lights in GLTF Blender export not the same in Threejs?](https://discourse.threejs.org/t/why-are-intensities-of-lights-in-gltf-blender-export-not-the-same-in-threejs/33254);
  [What's the conversion formula for three.js lights?](https://discourse.threejs.org/t/whats-the-conversion-formula-for-three-js-lights/6184)
- three.js r155 made physically correct lighting the default: point/spot intensity is in candela and usually needs
  much higher values than before (the old `physicallyCorrectLights` flag is gone) —
  [Updates to lighting in three.js r155](https://discourse.threejs.org/t/updates-to-lighting-in-three-js-r155/53733.md)
- Babylon users report the same "extremely overexposed" Blender lights in GLB, so it is an exporter/units issue,
  not three.js specific — [Babylon forum](https://forum.babylonjs.com/t/blender-to-babylon-js-glb-export-extremely-overexposed-lights-seeking-solutions/56410)
- Exporter extensions (export side): KHR_draco_mesh_compression, KHR_lights_punctual, KHR_materials_emissive_strength
  (plus clearcoat, transmission, unlit, volume, sheen, specular, anisotropy, dispersion, ior, variants),
  KHR_texture_transform, EXT_mesh_gpu_instancing, EXT_meshopt_compression, KHR_meshopt_compression,
  KHR_animation_pointer, EXT_texture_webp, KHR_texture_basisu, KHR_node_visibility —
  [glTF-Blender-IO exporter docs](https://raw.githubusercontent.com/KhronosGroup/glTF-Blender-IO/main/docs/blender_docs/scene_gltf2.rst)
- Emission: KHR_materials_emissive_strength is written when any emissive component exceeds 1.0 (i.e. Blender
  Emission Strength > 1) — same source
- KHR_unlit is exported (Blender "Background"-style unlit materials) — same source; three.js maps it to
  MeshBasicMaterial (background knowledge, see inferences)
- Other exporter options: "Use GPU Instances" (EXT_mesh_gpu_instancing; instances must be child-less meshes sharing
  one parent, no per-instance material), Apply Modifiers, image format PNG/JPEG/WebP/None with "Create Compressed
  Images (WebP or KTX)" and fallback, Draco level and quantization bits, "Flatten Object Hierarchy", animation
  Sampling Rate and interpolation fallback, "Optimize Animation Size", "Bake All Objects Animations" (for
  constrained objects), experimental Animation Pointer for some camera/light/material properties — same source
- KHR_texture_transform comes from a Mapping node (Point type recommended; location X/Y, rotation Z, scale X/Y) —
  same source
- gltf-transform CLI 4.5.0 commands: inspect, validate, copy, optimize, merge, partition, dedup, prune, gzip, xmp,
  center, instance, flatten, join, draco, meshopt, quantize, dequantize, weld, unweld, tangents, unwrap, reorder,
  simplify, metalrough, palette, unlit, resize, etc1s, uastc, ktxdecompress, ktxfix, avif, webp, png, jpeg,
  resample, sequence, sparse; example `gltf-transform optimize in.glb out.glb --compress draco --texture-compress webp`;
  per-command options via `gltf-transform help <command>` — [gltf-transform CLI](https://gltf-transform.dev/cli)
- gltf-transform has an `unwrap` command (generates UVs; relevant for a lightmap UV set) — [gltf-transform CLI](https://gltf-transform.dev/cli)
- gltfpack: `-cc` = EXT_meshopt_compression with extra compression (serve with gzip), `-tc` = KTX2/BasisU textures
  (KHR_texture_basisu), `-mi` = EXT_mesh_gpu_instancing, `-si R` = simplify to ratio R, `-kn` keep named nodes (so
  code can move them), `-km` keep named materials (disables merging them); texture compression needs the native
  build, not npm; flags change between releases — check `gltfpack -h` —
  [gltfpack README](https://raw.githubusercontent.com/zeux/meshoptimizer/master/gltf/README.md);
  [gltfpack man page](https://manpages.debian.org/testing/gltfpack/gltfpack.1)

### Inferences
- Concrete recipe (to verify per tool version):
  1. Blender: Apply Modifiers on, Lighting Mode Standard, +Y up, export UVMap and the lightmap UV (second UV map
     name e.g. "LightmapUV"), Images: PNG for color (lossless intermediate; compression happens later), Flatten
     Object Hierarchy off if code needs named nodes, custom properties on (extras) for tagging "emissive",
     "reflective", "walkable", "screen".
  2. `gltf-transform dedup` -> `instance` (repeated seats, lamps) -> `flatten` -> `join` (merge static meshes per
     material; keep named interactive nodes out via naming) -> `weld` -> `resize --width 4096 --height 4096` (cap)
     -> `etc1s`/`uastc` -> `meshopt` (or `optimize` with those flags). Auditorium seats are the best instancing
     candidate (one InstancedMesh per seat type).
  3. three.js: GLTFLoader with `setKTX2Loader(new KTX2Loader().setTranscoderPath(...).detectSupport(renderer))`
     and `setMeshoptDecoder(MeshoptDecoder)`; Draco only if meshopt is not used (meshopt decodes faster and
     gzip-friendly; Draco needs a WASM decoder).
- Do not trust exported KHR_lights_punctual for a baked look: if the scene is baked, drop most lights from export
  (or export them only as positions/colors for live accents) and set three.js intensities by eye against the
  Cycles still. For emissive meshes, keep KHR_materials_emissive_strength but expect to rescale (the club port had
  to scale down), because with tone mapping and bloom the visible brightness differs from Cycles + AgX.
- Lightmap path through glTF: since glTF has no lightmap slot and the occlusion route loses color, put the lightmap
  texture in a separate KTX2 file (or mark it in `extras`) and assign `material.lightMap` + `lightMap.channel = 1`
  in code after load. Make sure the second UV set survives `join`/`weld` (gltf-transform keeps TEXCOORD_1).
- `-km`/`-kn` (gltfpack) or naming conventions matter so materials that need runtime changes (screen, marquee, neon
  flicker, lights-down mix) are not merged into others.

### Gaps
- Exact gltf-transform `optimize` flag defaults (`--texture-size`, `--join`, `--instance`, `--flatten`,
  `--simplify`) were not on the fetched page; run `gltf-transform optimize -h`.
- Which Blender release first shipped the W->candela conversion was not confirmed.

## 4. Color management (AgX/Filmic/Standard vs. three.js)

### Takeaway
Bake in linear, apply the view transform exactly once. Either (a) bake linear data and let three.js apply
`AgXToneMapping` (close to, but not identical to, Blender's AgX) with `outputColorSpace = SRGBColorSpace`, or
(b) bake the final look into the texture (Blender view transform "Standard") and render with
`toneMapping = NoToneMapping` / unlit materials so nothing is tone-mapped twice.

### Cited Findings
- three.js AgX is "not 100% identical to Blender's, but more than close enough" (three.js dev); Blender AgX "Looks"
  (contrast presets) were not available in three.js at the time —
  [Is AGX tonemapping implemented correctly?](https://discourse.threejs.org/t/is-agx-tonemapping-implemented-correctly/60609)
- A PR added gamut mapping (Rec.2020 -> Rec.709) to three.js AgX — [three.js PR #27413](https://github.com/mrdoob/three.js/pull/27413)
- Matching lighting conditions is far harder than matching the tone mapper; a mismatch was traced to rendering into
  a render target; rendering to linear images and skipping Blender's view transform was suggested —
  [Matching Blender with ThreeJS colors](https://discourse.threejs.org/t/matching-blender-with-threejs-colors/60716)
- Blender got a Khronos PBR Neutral view transform proposal/PR (matching three.js `NeutralToneMapping`) —
  [Blender PR #118936](https://projects.blender.org/blender/blender/pulls/118936);
  [Proposal #118824](https://projects.blender.org/blender/blender/issues/118824)
- Blender color management manual (4.2-4.5): view transforms Standard, Khronos PBR Neutral, AgX, Filmic, False
  Color, Raw; Looks; exposure/gamma —
  [Blender 4.5 Color Management](https://docs.blender.org/manual/en/4.5/render/color_management.html)
- Since r152 `texture.colorSpace` replaced `encoding`; color textures `SRGBColorSpace`; GLTFLoader sets color spaces
  for textures inside the glTF; lightMap docs recommend linear (float) data —
  [Importing and optimizing the scene](https://www.threejs-journey.com/lessons/importing-and-optimizing-the-scene);
  [MeshStandardMaterial docs](https://threejs.org/docs/pages/MeshStandardMaterial.html)

### Inferences
- Important for bakes: Blender's Bake writes scene-linear values; the view transform (AgX/Filmic) is NOT applied to
  baked images. Saving the bake as 8-bit PNG applies only the sRGB OETF (the image's color space setting), so a
  baked texture viewed in three.js with NoToneMapping looks like Blender "Standard", not like the AgX still. To get
  the AgX look, set `renderer.toneMapping = THREE.AgXToneMapping` and tune `toneMappingExposure` to the scene's
  Blender Exposure (2^exposure).
- Tone mapping only applies to materials with `toneMapped = true` and only on the final output (or in `OutputPass`
  when using EffectComposer). With post-processing (bloom), render to a HalfFloat target with
  `toneMapping` applied once in OutputPass at the end — otherwise you get double tone mapping or clipping before bloom.
- If baked textures are stored as 8-bit sRGB and then tone-mapped by AgX, highlights above 1.0 are already clipped
  at bake save time; neon and lamp hot spots lose the AgX roll-off. Options: store lightmaps as HDR (RGBM/RGBE in
  8-bit, or half-float EXR -> limited KTX2 HDR support, see section 6), or bake with the AgX look "pre-applied"
  (render-view bake via projection) and use NoToneMapping for those materials.
- Practical match test: put the Cycles still and the three.js frame side by side at the same camera; compare a gray
  card and the brightest neon; adjust exposure first, then emissive strength.

### Gaps
- No source verified the exact r-number of three.js AgXToneMapping (believed r160) and NeutralToneMapping (believed
  r162); not confirmed this session.
- Whether Blender's Khronos PBR Neutral view transform shipped (and in which release) was not confirmed from the
  release notes.

## 5. Camera export (ortho vs perspective, sensor fit, lens shift, camera paths)

### Takeaway
The glTF camera does not carry lens shift or sensor fit, so export a camera.json with focal length, sensor size,
sensor fit, shift_x/shift_y, clip range, ortho scale and the render resolution, and rebuild the projection in
three.js (via `setViewOffset` or a hand-built projection matrix). Use Blender's `calc_matrix_camera()` as the
reference to validate.

### Cited Findings
- The Blender glTF exporter docs say cameras are exported but say nothing about sensor fit, orthographic details or
  lens shift — [glTF-Blender-IO exporter docs](https://raw.githubusercontent.com/KhronosGroup/glTF-Blender-IO/main/docs/blender_docs/scene_gltf2.rst)
- Blender exposes shift as `bpy.data.cameras[name].shift_x/shift_y`; `camera.calc_matrix_camera()` returns the
  projection matrix and is the reliable reference; `world_to_camera_view` is broken for off-axis (shifted)
  projection — [Blender bug T74577](https://developer.blender.org/T74577)
- three.js `setViewOffset` changes only the projection matrix (no clipping like setViewport); a forum lens-shift
  implementation uses `camera.setViewOffset(aspect*2, 2, xOffset*aspect, -yOffset, aspect*2, 2)` —
  [Vertical Lens Shift](https://discourse.threejs.org/t/vertical-lens-shift/52599);
  [PerspectiveCamera docs](https://threejs.org/docs/pages/PerspectiveCamera.html)
- Setting a principal point offset directly in PerspectiveCamera is a recurring question; the answers are
  setViewOffset or a custom projection matrix —
  [Is there a direct way to set the principal point offset?](https://discourse.threejs.org/t/is-there-a-direct-way-to-set-the-principal-point-offset-in-a-three-js-perspectivecamera/20570);
  [I need an offset on my frustum](https://discourse.threejs.org/t/i-need-an-offset-on-my-frustum/55661.md)
- Exporter animation options (sampling rate, "Bake All Objects Animations", experimental Animation Pointer for camera
  properties such as focal length) — [glTF-Blender-IO exporter docs](https://raw.githubusercontent.com/KhronosGroup/glTF-Blender-IO/main/docs/blender_docs/scene_gltf2.rst)

### Inferences (math from background knowledge; verify against `calc_matrix_camera()`)
- Blender convention: with sensor fit AUTO, the sensor width applies to the larger image dimension; shift_x/shift_y
  are in units of that larger dimension (a shift of 1.0 moves the image by one full frame width for a landscape
  frame). For a 1920x1080 frame with fit AUTO/HORIZONTAL: `fovY = 2*atan((sensor_width/2)/focal * (1080/1920))`;
  three.js `camera.fov = fovY in degrees`, `camera.aspect = 1920/1080`.
- Shift -> setViewOffset: full size (W,H) = (1920,1080); offset x = `shift_x * 1920`, offset y = `-shift_y * 1920`
  (both scaled by the larger dimension; y sign flips because three.js view offset y grows downward); view size =
  (1920,1080). Equivalent: in the projection matrix, `m[0][2] = 2*shift_x` and `m[1][2] = 2*shift_y*aspect`
  (landscape, AUTO). Check with a corner-marker render.
- Orthographic: Blender `ortho_scale` = width of the view for landscape AUTO fit; three.js
  `OrthographicCamera(-s/2, s/2, s/(2*aspect), -s/(2*aspect))`; shift adds `shift_x*s` to left/right and
  `shift_y*s` to top/bottom.
- Camera paths between rooms: export as a glTF animation on the camera node (sampled, e.g. at frame rate, linear
  interpolation) or as a JSON of sampled keyframes; play with AnimationMixer or a CatmullRomCurve3 plus look-at
  target. Keep focal length/shift animation in the camera.json (Animation Pointer is experimental).
- Blender camera looks down -Z with +Y up; glTF/three.js also -Z forward, and the exporter's +Y-up conversion handles
  axes; do not apply an extra 90 deg rotation if exporting with "+Y Up" on.

### Gaps
- No source verified the exact shift-to-setViewOffset formula for each sensor fit (HORIZONTAL/VERTICAL/AUTO with
  portrait frames); background-knowledge math above needs a test render.

## 6. Texture memory budgeting (KTX2 vs PNG/JPEG, mipmaps, 2x detail)

### Takeaway
PNG/JPEG/WebP decode to uncompressed RGBA on the GPU (4 bytes/px + 33% mips), so file size says nothing about VRAM;
KTX2/Basis stays GPU-compressed (4-8x less VRAM, 4-8x faster upload). On a 6 GB card shared with OBS and a 4K
player, KTX2 is the only way to keep 2x-detail textures.

### Cited Findings
- Decoded memory = width x height x 4 x 1.333; a 4096x4096 image with mips is about 90 MB; decompression and
  upload can drop frames — [Don McCurdy, Choosing texture formats (11 Feb 2024)](https://www.donmccurdy.com/2024/02/11/web-texture-formats/)
- GPU formats (BC/ETC/ASTC) stay compressed in VRAM: 4-8x less memory and 4-8x faster upload — same source
- Basis Universal in KTX2: **ETC1S** (BasisLZ) = low/medium quality, file size like JPEG, default choice, good for
  color, weaker for normal maps; **UASTC** = BC7-like quality, fine for normal/data maps, files 1-2x JPEG size with
  Zstandard supercompression — same source
- Basis Universal has no HDR; KTX2 HDR means uncompressed RGBA16F/32F or BC6H (only some devices); limit HDR
  texture resolution — same source
- Upload textures before first render with `renderer.initTexture()`; `ImageBitmapLoader` moves decode off the main
  thread — same source
- glTF support: KTX2 needs KHR_texture_basisu, WebP needs EXT_texture_webp; GLTFLoader implements both — same source

### Inferences (figures from background knowledge on block-compressed formats; verify)
- On desktop NVIDIA, KTX2Loader transcodes ETC1S to BC1 (no alpha, 4 bits/px = 0.5 B/px) or BC3/BC7 (with alpha,
  8 bits/px = 1 B/px); UASTC transcodes to BC7 (1 B/px). So per 4096x4096 with mips: RGBA8 ~ 90 MB, BC7 ~ 22 MB,
  BC1 ~ 11 MB.
- Budget example (to adapt): if each room needs, at "2x" detail, one 8192x4096 equivalent of baked color (two
  4096x4096 atlases) plus 2048x2048 lightmaps for two states, then: color 2 x 22 MB (UASTC/BC7) or 2 x 11 MB (ETC1S/
  BC1); lightmaps 2 x 2048^2 x 1 B x 1.33 ~ 11 MB; two rooms ~ 70-110 MB total. The same set as PNG would be
  ~ 450 MB. Plus render targets: 1920x1080 at devicePixelRatio x zoom (e.g. 2x = 3840x2160) HalfFloat RGBA = 66 MB
  per target; bloom chain adds ~1.3x that. Render targets, not textures, may dominate VRAM at 2x.
- "2x detail for zoom-ins": prefer more texels only where the director zooms (posters, marquee, jukebox, screen
  frame) via separate higher-res atlases for hero props, and moderate texel density elsewhere; lightmaps can stay
  low-res (lighting is smooth) when albedo carries detail, another argument for albedo + lightmap over a single
  fully baked texture.
- Max texture size on WebGL2 desktop is typically 16384, but 4096-8192 atlases are safer for transcoding time and
  mip generation; KTX2 should carry pre-generated mips (gltf-transform/toktx generate them).
- Use UASTC (+zstd) for the baked color of hero props and for lightmaps where banding shows (dark moody gradients
  band badly in ETC1S); ETC1S for large low-detail surfaces. Dark magenta/cyan gradients in a night scene are
  exactly where BC1/ETC1S banding appears, so test both.

### Gaps
- No source measured KTX2 transcode time in Chromium/OBS CEF on a desktop CPU; OBS's browser source Chromium version
  and its KTX2/WebGL2 extension support (EXT_texture_compression_bptc for BC7) were not researched.

## 7. Known pitfalls and case studies

### Takeaway
The recurring problems are: light units (watts vs candela), lightmaps on the wrong UV set or through the
single-channel AO slot, π darkening of lightmaps, sRGB/linear tagging, double tone mapping with post-processing,
flipY on manually loaded textures, too many draw calls from unmerged objects, and per-Reflector extra renders.

### Cited Findings
- Watts exported as candela -> lights far too bright (Blender issue #91035, three.js forum, Babylon forum) —
  [#91035](https://projects.blender.org/blender/blender-addons/issues/91035);
  [three.js forum](https://discourse.threejs.org/t/why-are-intensities-of-lights-in-gltf-blender-export-not-the-same-in-threejs/33254)
- Lightmap reads wrong UV / exporter puts AO on UV1 —
  [Lightmap uses wrong uv](https://discourse.threejs.org/t/lightmap-uses-wrong-uv-in-loaded-gltf-model/57434);
  [Lightmap not applying correctly](https://discourse.threejs.org/t/lightmap-not-applying-correctly/58398)
- Lightmap darkening by π — [three.js #21121](https://github.com/mrdoob/three.js/issues/21121)
- Lightmap color lost via AO slot — [AO-as-lightmap thread](https://discourse.threejs.org/t/will-light-map-that-store-as-ao-map-in-blender-cause-any-lighting-data-loss/25030)
- Color mismatch traced to render target / post path —
  [Matching Blender with ThreeJS colors](https://discourse.threejs.org/t/matching-blender-with-threejs-colors/60716)
- Reflector cost (extra scene render each) and post-processing interaction —
  [Reflector docs](https://threejs.org/docs/pages/Reflector.html);
  [Blurred reflections p.2](https://discourse.threejs.org/t/blurred-reflections/33296?page=2)
- Case study: Three.js Journey portal scene (baked single texture, emissive objects separate, merged baked mesh,
  flipY/colorSpace) — [Three.js Journey](https://threejs-journey.com/);
  [example deployed portal scene](https://christian-3d-portal.vercel.app/)
- Case study: a Blender spaceship baked into React Three Fiber (π/lightmap handling discussed) —
  [Jake Berg, Building Spacevolution](https://jakeberg.xyz/blog/building-spacevolution-blender-to-react-three-fiber)
- gltfpack native build needed for texture compression; flags vary by release —
  [gltfpack README](https://raw.githubusercontent.com/zeux/meshoptimizer/master/gltf/README.md)

### Inferences
- Pitfall list specific to this port:
  1. Export emissive neon/marquee/TV/screen as separate named meshes and materials (never joined), so code can
     flicker, swap the film texture onto the screen and drive bloom.
  2. Keep a "static baked" collection (joined per atlas) apart from "dynamic" objects (doors, curtain, poll screen,
     projector beam) in Blender, matching how the layer packs are split today.
  3. Rain, mist and walkers stay live (sprites/particles) on top of the baked world; the baked world must not
     contain rain streaks or people.
  4. Check `renderer.info.render.calls` and `renderer.info.memory` after load; target low hundreds of draw calls.
  5. Validate the export with `gltf-transform validate` and `inspect` (texture VRAM column) before wiring it in.
  6. Set `renderer.setPixelRatio()` deliberately; the project rule keeps devicePixelRatio x zoom canvases for sharp
     zooms, so render-target memory (section 6) is the real budget, not textures.
- Bruno Simon's portfolio and the Three.js Journey baking chapter are the best-known references for the
  "fully baked, unlit" style; pmndrs (drei `MeshReflectorMaterial`, `useKTX2`, `useGLTF` with meshopt) for an R3F
  path. The project is plain three.js, so only the techniques carry over.

### Gaps
- Bruno Simon's 2025 portfolio rewrite (reportedly WebGPU/TSL) was not researched in this session; no talk or
  write-up of it was fetched.
- No public case study combining OBS browser source + three.js + KTX2 on a shared GPU was found.
