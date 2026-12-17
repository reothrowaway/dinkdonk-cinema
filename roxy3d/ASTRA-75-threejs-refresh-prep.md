# Astra job 75: three.js world: refresh promotion prep after the look jobs, regression check (17 Dec 2026)

Resume of the job 68-71 session (it wrote the promotion prep). Since job 69, jobs 70-74 changed the texture loader,
flight streaming, lights, winter snow, post (bloom/halos) and added runtime assets (`roxy3d/three/p72/` lenses.json,
practicals.png, rolls.bin, wrap.png; `roxy3d/three/p73/` rolls.bin, wrap.png; plus any other new maps they load).
**Don't download or install anything; don't commit art.**

1. Update the runtime art pack list and its SHA-256 manifest (`package/three-v1.sha256` or a v2) to exactly what the
   page loads now; update the builders and `PROMOTE.md` accordingly; report the new total size.
2. Rebuild the zip to `Y:\Angelthump-archive\standby-3d-scratch\job75\` and smoke-test it on a spare port (fresh room
   reaches the 3D lobby, the auditorium reaches its seats, speech visible, the night grade and the lights show); stop the
   test. Also re-run the hosted build test with the branch's `web/server.js` on a spare port (no deploy).
3. Regression check of jobs 70-74 (report and fix only real bugs, no look changes): texture retry/eviction still works
   with the streaming flight; WebGL loss recovery still restores the right room; the film hole alpha with bloom/halos;
   both fades; room switches and T1-T3; no per-frame uploads from the breathing spill or halos; console clean in a
   20-minute real-chat run (correctness only, no timing).
Notes `roxy3d/NOTES-75-threejs-refresh.md`. Ports 18785-18789; real chat only; no speed tests; live files untouched;
no commit; no PROGRESS edit; stop at 90% Codex weekly usage. End with the STATUS line.
