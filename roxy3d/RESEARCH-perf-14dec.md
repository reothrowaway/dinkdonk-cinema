# How similar projects made their pages run better (web research, 14 Dec 2026)

Claude (Opus 5.5), while Astra job 32 measured. Sources: OBS forum and KB, chat-avatar overlays (Evotars, hxAvatars,
VanHocGames' chat avatars), web.dev / Chrome docs, MDN, Khronos and engine docs (Phaser, Construct). Few hard
benchmarks exist; most advice is "measure on your own setup". Checked against our code so we don't redo what is there.

## Already in our pages

- Sprite batching with an atlas (auditorium `shared/gl-room.js`: one draw per run of sprites sharing a picture) and
  `createImageBitmap` from a blob (off-main-thread decode). This is what the avatar overlays and Phaser/Construct
  recommend.
- `img.decode()` before showing art (lobby slices, items, poll). The auditorium's note (line ~1211) already found it keeps
  decodes but not GPU uploads, so it does not cure the hidden-source warm-up on its own.
- Few, controlled layers (`will-change` removed from the poll strip on 12 Dec): the web.dev "manage layer count" advice.
- Ruled out before: WebGL lobby, WebGPU, PixiJS (owner), page-side CPU tricks of 13 Nov.

## Ideas worth measuring, most promising first

1. **Hidden-source warm-up = images thrown away.** Browsers drop decoded images in hidden tabs and redecode on return
   (long Firefox/Chromium history); OBS forum users fix scene-switch freezes by keeping sources loaded. Matches job 32's
   finding (lobby 340-380 ms on return). Options: Astra's native-pixel canvas copies of static props (in test now), or
   option 1 of LAG-OPTIONS-2DEC (keep the off room live).
2. **Compressed GPU textures (KTX2/Basis -> BC7 on desktop)** for the auditorium's WebGL plates and atlas: 4-8x less GPU
   memory and faster upload than PNG (GPU process peaks ~1.7-2.2 GB today; auditorium warm-up up to ~300 ms). Cost:
   transcode time on first load, an encode step in the art pipeline, quality check on the 2x plates.
3. **CSS containment** (`contain: layout paint style`) on self-contained lobby parts (each chatter, bubble layer, poll
   screen, marquee): style/layout changes stay inside the box. Cheap to try; the lobby's main thread is 11-17 ms/frame.
4. **OffscreenCanvas in a worker** for the auditorium's WebGL room: keeps drawing when the main thread is busy (chat
   bursts, transitions). Already noted as "not measured" in LAG-OPTIONS-2DEC; works in OBS's Chromium.
5. **Fewer animated images on the lobby's compositor**: canvas-drawn sprites beat many animated `<img>`s at high counts
   (emote-wall and avatar overlay authors). A lobby-only hybrid (HTML scenery, walkers' emotes in one canvas) differs from
   the ruled-out full WebGL lobby but overlaps it in risk; only worth it if job 32 shows emote raster as a top cost.
6. **ImageDecoder (WebCodecs) in a worker** for animated GIF/WebP emotes: decode frames once into the atlas instead of
   letting each `<img>` animate. Experimental API; depends on OBS's Chromium version.
