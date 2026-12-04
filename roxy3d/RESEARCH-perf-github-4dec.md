# Performance research: what GitHub projects suggest for both rooms (4 Dec 2026)

Owner, 4 Dec 2026: "Investigate on GitHub projects what we could do to optimise or rewrite to gain perf." Claude (Opus 5.5)
ran four read-only research agents (WebGL renderers and retained drawing; off-main-thread and DOM-free rewrite; GPU
memory, bandwidth and texture compression; OBS browser source internals and Chromium compositor tuning), then checked
their claims against our code and GitHub. Nothing was changed or measured; every gain below is unproven until an A/B.

## Facts checked first

- Owner's OBS is **32.2.2** (CEF 127.145.7, Chromium 127). The GPU is an **RTX 3050 6GB Laptop GPU** (96-bit bus,
  ~144-168 GB/s, shared with NVENC, NVDEC of the 4K x265 movie and game capture) next to Intel UHD (hybrid laptop).
- OBS logs (owner's of 4 Dec and the portable QA OBS): D3D11 on adapter 0 = the NVIDIA GPU, no "Blacklisted device"
  line, so browser-source hardware acceleration is on (obs-browser turns it off only for an Intel/Microsoft adapter).
  QA logs show WebGL as `ANGLE (NVIDIA ... RTX 3050 6GB Laptop GPU ... Direct3D11)`.
- Already true in `shared/gl-room.js`, so dropped: the canvas is the size of the output (stage scale x dpr) with the
  camera zoom in the shader (not a zoom-sized canvas); `antialias: false, depth: false, stencil: false`; plates have
  mipmaps with LINEAR_MIPMAP_LINEAR.
- Not yet done: the full-screen plate (lit + dim mixed per pixel) is redrawn every frame even when camera and lights
  are still; plates and atlas are uncompressed RGBA8.
- Verified on GitHub (`gh api`): **OBS 33.0.0 (23 Oct 2026) updated CEF from 127 to 150** (obs-studio#13900, "from the
  July 2024 release to September 2026"); 33.0.2 (20 Nov) enabled WebGPU for browser sources on Windows (#13910);
  latest 33.0.3 (22 Nov). obs-browser#468 (CEF 127 shared textures hang 250 ms, repeating) was closed 3 Mar 2025 by
  obs-browser 2.24.5 (obs-studio#11910).

## Ranked avenues

| # | Avenue | Room | Effort | Expected gain | Who |
|---|---|---|---|---|---|
| 1 | **Test OBS 33.0.3 (Chromium 150) in a portable QA OBS** vs 32.2.2, same pages, uncapped + real load | both | low | unknown, possibly large: two years of Chromium compositor/GPU work, one install | Astra (QA rig) |
| 2 | **Measure inside OBS's own CEF** under real load: `--remote-debugging-port` + `--remote-allow-origins`, CDP trace by script (no GUI): main thread vs GPU per frame, lobby layer list with compositing reasons, tile memory and re-raster during zooms | both | low | decides 3-9 | Astra |
| 3 | **Cache the room picture while camera and lights are still** (draw plate once into a framebuffer at canvas size, then blit + sprites; rebuild only while fading or moving) | auditorium | low | ~half the plate texture reads in settled moments; nothing during fades | Claude |
| 4 | **BC7 compressed plates** (lit, dim; offline encode with bc7enc_rdo / KTX-Software, `EXT_texture_compression_bptc`, PNG fallback) | auditorium | medium | 4x less VRAM and texture bandwidth (33 MB -> 8.3 MB per 2x plate); hits the GPU-bound fades directly | Astra (derived art, visual A/B at 2.6x, own manifests) |
| 5 | **Raise Chromium's tile memory budget**: `--force-gpu-mem-available-mb=1024` on the OBS shortcut (default ~512 MiB, decoded-image cache 256 MiB, lobby art ~575 MiB) | lobby | tiny | unknown; only if #2 shows tile OOM / re-raster | owner's shortcut, QA first |
| 6 | **Walkers and animated emotes in one canvas per depth band** in the lobby (each GIF/WebP frame re-rasters the tiles under it; static layers stay in the compositor; not the redraw-everything GL lobby that lost) | lobby | medium | unknown; if #2 shows raster from emotes | Astra |
| 7 | **Lobby compositor hygiene**: count render passes (group opacity, filters, masks), overlap-driven layer promotion (why merging PNGs kept the layer count), `isolation: isolate` / `contain: paint` per static band, animated elements painted last | lobby | medium | unknown; guided by #2 | Astra |
| 8 | **DOM-free auditorium**: walker state in typed arrays (no hidden walker DOM, no style read-back), names/bubbles/Zzz rasterized once into a label atlas and drawn in GL (rainbow names in the shader), then optionally the canvas in a worker (OffscreenCanvas) | auditorium | high | CPU only; the walker memo already took the cheap part; worth it only if #2 shows main-thread time on stream | Claude (page code) |
| 9 | **Emote decoding in a worker** (ImageDecoder + createImageBitmap there, upload on the main thread) | auditorium | low-medium | removes the 3.5 ms/frame packing budget while new emotes arrive | Claude |
| 10 | **Retained "slab" GL lobby**: static layers baked into a few art-space textures split by depth, only animated parts drawn per frame | lobby | large | the only GL-lobby design with a chance against the compositor; only after #2/#6 | Astra |

Cheap owner-side checks (no code):
- Keep the room that is not on screen out of Multiview, projectors and the Studio Mode preview: a source counts as
  showing there and keeps rendering.
- Windows Settings > System > Display > Graphics: "High performance" for both `obs64.exe` and `obs-browser-page.exe`
  (the NVIDIA panel alone may not be enough on hybrid laptops; OBS laptop wiki).
- One A/B with Hardware-accelerated GPU scheduling (HAGS) off (OBS KB recommends it for encoder/render issues; needs a
  reboot). Anecdotal.

## Dropped (and why)

- Zoom-sized canvas fix, MSAA, mipmaps: already done (see facts).
- WebGPU: blocked in OBS 32 (`requestAdapter()` null); enabled in 33.0.2, but render bundles save CPU and our fades
  are GPU-bound. Revisit only after an OBS upgrade.
- Sprite batching tricks (instancing, WEBGL_multi_draw, buffer orphaning): ~140 sprites is far below where they pay;
  multi-draw is a loop on ANGLE D3D11.
- `--enable-gpu-rasterization`, `--enable-zero-copy`, `--disable-gpu-vsync`, `--disable-frame-rate-limit`: GPU raster
  is already default; frames come from `windowless_frame_rate` (no external begin frame on Windows).
- `content-visibility`, `contain: strict`: everything is on screen. "Shutdown source when not visible": reloading the
  lobby's art is worse.
- Static art as OBS image sources with the browser drawing only live parts: breaks "depend on OBS as little as
  possible", the hosted edition and the zip; last resort.
- ECS libraries (bitECS etc.): no gain at 140 walkers over hand-rolled typed arrays.
- Dim plate as lit x low-res multiplier: art approximation risk; BC7 (#4) gets the bandwidth with less risk.

## Sources (main ones)

- obs-browser: [browser-client.cpp](https://github.com/obsproject/obs-browser/blob/master/browser-client.cpp),
  [obs-browser-source.cpp](https://github.com/obsproject/obs-browser/blob/master/obs-browser-source.cpp),
  [browser-app.cpp](https://github.com/obsproject/obs-browser/blob/master/browser-app.cpp),
  [obs-browser-plugin.cpp](https://github.com/obsproject/obs-browser/blob/master/obs-browser-plugin.cpp),
  [obs-browser#468](https://github.com/obsproject/obs-browser/issues/468),
  [OBS 33.0 notes](https://github.com/obsproject/obs-studio/releases/tag/33.0.0),
  [obs-studio#13910](https://github.com/obsproject/obs-studio/pull/13910),
  [browser source debugging wiki](https://github.com/obsproject/obs-studio/wiki/Browser-source-development-and-debugging),
  [laptop troubleshooting wiki](https://github.com/obsproject/obs-studio/wiki/laptop-troubleshooting),
  [OBS KB: HAGS](https://obsproject.com/kb/hags)
- Chromium: [how cc works](https://chromium.googlesource.com/chromium/src/+/main/docs/how_cc_works.md),
  [layer_tree_settings.cc](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/third_party/blink/renderer/platform/widget/compositing/layer_tree_settings.cc),
  [image_decode_cache_utils.cc](https://chromium.googlesource.com/chromium/src/+/refs/heads/main/cc/tiles/image_decode_cache_utils.cc),
  [GPU compositing design doc](https://www.chromium.org/developers/design-documents/gpu-accelerated-compositing-in-chrome/)
- Textures: [EXT_texture_compression_bptc](https://registry.khronos.org/webgl/extensions/EXT_texture_compression_bptc/),
  [web3dsurvey BPTC](https://web3dsurvey.com/webgl2/extensions/EXT_texture_compression_bptc),
  [bc7enc_rdo](https://github.com/richgel999/bc7enc_rdo_devel/), [KTX-Software](https://github.com/KhronosGroup/KTX-Software),
  [basis_universal](https://github.com/BinomialLLC/basis_universal), [MDN WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)
- Retained drawing / sprites: [PixiJS cacheAsTexture](https://pixijs.com/8.x/guides/advanced/cache-as-texture),
  [render groups](https://pixijs.com/8.x/guides/concepts/render-groups), [ParticleContainer v8](https://pixijs.com/blog/particlecontainer-v8),
  [Phaser 4 SpriteGPULayer](https://phaser.io/news/2026/05/phaser4-spritegpulayer-performance)
- Off main thread / DOM-free: [web.dev OffscreenCanvas](https://web.dev/articles/offscreen-canvas),
  [three.js OffscreenCanvas](https://threejs.org/manual/en/offscreencanvas.html), [bitECS](https://github.com/NateTheGreatt/bitECS),
  [tiny-sdf](https://github.com/mapbox/tiny-sdf), [troika-three-text](https://github.com/protectwise/troika),
  [potpack](https://github.com/mapbox/potpack), [gifuct-js](https://github.com/matt-way/gifuct-js)

No published benchmark matches our case (a 2x pre-rendered room + ~140 sprites in CEF off-screen rendering beside
NVENC/NVDEC on a laptop GPU), so #1 and #2 come first: they measure before anything is built.
