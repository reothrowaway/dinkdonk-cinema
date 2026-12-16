# Astra job 55: three.js world: T1/T2/T3 as live camera moves, and the one-scene OBS setup (16 Dec 2026)

Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast, new session. Read decisions 5, 6 and 10 in the
report, `NOTES-50` (live flight), `NOTES-54` (auditorium in the page, film hole) and this brief. No speed tests.

## Part A: T1/T2/T3 live (decision 6)

Today the screen shots T1/T2/T3 are rendered videos played by `shared/aud-shots.js` (with live chatters composited)
and OBS cuts (`obs-bridge.js`, AGENTS "Auditorium screen transitions"). Rebuild each as a **live camera move in the 3D
world** with the real seated chatters, the film hole kept transparent all the way (so OBS's film shows through), and
the same timing, framing and endpoints as the approved shots. Find the approved shots' camera data (their Blender
sources or exported paths under `roxy3d/`; trace them like job 43 did for the flight). If a shot has no camera data,
rebuild its move fresh in Blender from the rendered video's framing (club rule: camera moves are rebuilt, not
patched), export it like the flight's `camera.bin`, and check it per frame for speed and turn-rate jumps. Trigger them
from the same panel/bridge signals as today; T1 still cuts OBS to "Film fullscreen" at its end (decision 5).
Record each shot with real chat from a headless capture to a short clip, next to the old video, for the owner.

## Part B: one browser source in one OBS scene (decision 5)

In the **portable QA OBS** (`roxy3d/qa-night/obs-portable`, its established executable, a run-specific copy of the QA
collection; never the owner's OBS or collection), build the target setup: the film capture at the bottom, one browser
source with `cinema-3d.html?everyone=1` over it (transparent canvas), only the T1 cut to "Film fullscreen". A test
video stands in for the film. Check the film shows exactly in the screen hole in the auditorium, during lights down,
in the shots, and never in the lobby; and that the page's `{glow}` path works with a worktree copy of the bridge on
your own port if needed. Record one 60 s clip (lobby -> fly-through -> auditorium lights down -> T2) for the owner.

## Keep

Job 52 runs in parallel on the lobby look: **don't edit `shared/three-materials.js`, `shared/three-post.js`,
`shared/three-model.js`**; write hooks you need there into your notes for Claude. New code in new files
(`shared/three-shots.js`, ...) and `cinema-3d.html`. Ports 18785-18789 only. Real chat only; live files untouched; no
commit; no PROGRESS edit; stop processes by PID; stop at 90% Codex weekly usage. Notes
`roxy3d/NOTES-55-threejs-shots-obs.md`; numbered pictures `roxy3d/three/progress/55-<n>-<what>.png`. End with the
STATUS line.
