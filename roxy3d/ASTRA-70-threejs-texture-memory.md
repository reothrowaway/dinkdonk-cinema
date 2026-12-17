# Astra job 70: three.js world: cut texture memory without new tools (17 Dec 2026)

Resume of the job 68/69 session. The decoded textures need ~2.8 GB of GPU memory (lobby ~1.94 GB, auditorium ~0.82 GB),
too much on the owner's 6 GB card next to OBS recording and a 4K VLC decode. KTX2 compression waits for the owner's OK
to download an encoder: **don't download or install anything**. Cut memory with what's here, keeping the look:

1. Measure the current decoded GPU texture memory per room and per map type (base, light, gloss, emit, prints) and
   which textures are resident at the same time (lobby view, auditorium view, during the flight).
2. Candidates (each one measured, each one visually checked):
   - lower resolution for low-frequency maps (light, gloss, maybe emit) where a side-by-side at the wide view, a director
     close-up, the poll zoom and over the counter shows no visible difference (report per-region error vs the current
     page, not vs the plate; threshold: no visible change, < 0.5 mean error);
   - no mipmaps where never minified; RGB-only formats where alpha is unused (if three.js/WebGL keeps them smaller);
   - deduplicate identical maps; free textures of the room that isn't visible (keep a warm path so the flight and room
     switches don't stall, using what's already in the page);
   - keep base color at full resolution (rule 3: sharp close-ups).
3. Apply the winners, and report decoded memory before/after per view, plus the side-by-side pictures
   (`roxy3d/three/p70/`). New files are new texture files (byte-exact rule: don't overwrite existing art).
This is a memory and look check, not a speed test: no fps or frame-time measurements. Real chat for the page views.
Ports 18780-18789; no commit; no PROGRESS edit; stop at 90% Codex weekly usage. Notes
`roxy3d/NOTES-70-threejs-texture-memory.md`. End with the STATUS line.
