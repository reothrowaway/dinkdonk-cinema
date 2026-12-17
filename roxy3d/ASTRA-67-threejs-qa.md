# Astra job 67: three.js world: full QA pass, report only (17 Dec 2026)

New session (QA passes run on GPT-6.3 Astra, AGENTS). **Report only: change no code.** Branch
`experimental/threejs-world`, worktree `standby-3d`. The 3D page (`cinema-3d.html` + `shared/three-*.js`) is feature
complete for now (checklist: 20 same, 22 accepted 3D-look differences, 4 deliberate staging choices, 0 missing). Before
the owner's final measurement round, find what would break on a real stream night:

1. Code review of `cinema-3d.html` (diff vs `lobby.html` and `auditorium.html`) and every `shared/three-*.js`: bugs, error
   paths, WebGL context loss and fallback, resource leaks over hours (textures, canvases, geometries, render targets,
   occlusion queries, event listeners, timers, arrays that grow), per-frame allocations and uploads, anything that
   depends on test-only flags.
2. Integration: both rooms from one page with the control panel (`control.html`): every room card command, Auto event,
   Run event, filters director per room, `/ctl/state`, shared rooms (`DD_ROOM_*`), hosted edition assumptions
   (`web/server.js` paths, MIME types, art loading), the zip (`package/art.js` needs the new art). List what promotion
   would need (files to ship, server changes).
3. A 30-minute real-chat run of the page (headless Edge, your ports) to catch errors and visible breakage over time
   (console errors, stuck walkers, missing bubbles, room switches, the fly-through both ways, T1-T3): a correctness soak,
   not a speed test (don't time frames or compare fps).
Report `roxy3d/three/p67/REPORT.md`: findings ranked (severity, file:line, how to reproduce, suggested fix). Ports
18780-18789; stop processes by PID; no commit; no PROGRESS edit; stop at 90% Codex weekly usage. End with the STATUS line.
