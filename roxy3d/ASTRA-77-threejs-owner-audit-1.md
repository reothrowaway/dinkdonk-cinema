# Astra job 77: three.js world: owner parity audit, round 1 (17 Dec 2026)

Resume of the job 68-76 session. The owner is auditing parity himself from labeled 4K side-by-sides (regular live
page vs `cinema-3d.html`, same server, same room, real chat). They are in `roxy3d/three/p77/out/pairs/`
(`lobby-00-wide.jpg`, `lobby-crop-*`, `lobby-zoom-*`, `aud-*`); the raw 4K shots are next to them in
`roxy3d/three/p77/out/`, and `roxy3d/three/p77/shots.mjs` + `crop.ps1` + `pair.ps1` make them. More findings may follow
in this session (`codex exec resume`).

His first findings, in his words:

1. **Road reflections:** "look at the reflections on the road, they look either tamer or not there". Compare the wet
   street in `lobby-crop-4-entrance`, `lobby-crop-5-street-left` and the bottom of `lobby-00-wide`: the regular road
   carries strong warm/colored reflections of the marquee, shop lights, string lights and car lights. Bring the 3D
   street's reflections up to that (baked reflection/gloss maps, planar or screen-space reflection, emissive mirror
   pass, whatever reads like the regular one at stream size and at zoom). Keep the colder, darker outside direction
   (the moonlit snow), but the reflections of the warm sources must be there.
2. **Vehicles:** "the bus looks really plain, as if it didn't have any reflections, shadows, lighting, same thing with
   the other vehicles". The bus and the cars in 3D read flat. Find how the regular page draws them (pre-rendered
   sprites lit in Blender, with headlight cones, body reflections, contact shadows, lit windows) and give the 3D
   vehicles the same: proper lit materials (gloss/clearcoat, environment reflection), contact shadows on the road,
   headlight/taillight glow and the light they throw on the road, lit bus windows/interior. Check the bus, every car
   type and both directions.
3. **DINK DONK sign emote:** "the dink donk sign emote looks kinda glitchy compared to the previous one". This is the
   neon emote outline at the left of the DINK DONK CINEMAS sign (`lobby-crop-1-sign`, `lobby-zoom-1-sign`). Compare it
   with the regular one (shape, line continuity, glow, animation/flicker); fix whatever makes it glitchy (alpha or
   mip artifacts, z-fighting, broken tube segments, bloom flicker, animation frame mismatch) so it matches the regular
   neon at wide and at zoom.

Also check, from Claude's capture run: the lobby director's test spot `__doors.look(x, y, z)` frames the same spot
differently in the two pages (the 3D centre lands up-left of the regular one; see the `lobby-zoom-*` pairs). Director
follows and peeks on stream should frame like the regular page; fix the 3D mapping if it is off.

Save numbered progress pictures in `roxy3d/three/p77/astra/` as you go (owner: progress pictures at milestones), and at
the end the same framings as Claude's pairs (run `shots.mjs` against your own server, then `crop.ps1`/`pair.ps1`) for
the items you changed. Your own server from this worktree on 18785 (`DGG_RELAY=127.0.0.1:18786`) and a relay on 18786
(`dist/DinkDonk-Cinema/chat-relay`, `DGG_OBS_PORT=18786`); off-screen headful Edge only (`--window-position=-32000,-32000`).
Stop your processes by PID at the end. Blender bakes run locally on the RTX 3050 (check `nvidia-smi` first).

Keep it lean (the owner asked to watch usage). No speed tests, live files untouched, no commit, no PROGRESS edit, stop
at 90% Codex weekly usage. Notes `roxy3d/NOTES-77-threejs-owner-audit-1.md`. End with the STATUS line.
