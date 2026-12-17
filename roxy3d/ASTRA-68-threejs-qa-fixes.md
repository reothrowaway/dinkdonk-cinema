# Astra job 68: three.js world: fix the QA findings (17 Dec 2026)

New session. Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast. Read `roxy3d/three/p67/REPORT.md`
(job 67's report-only QA; Claude checked finding 1 against `three-materials.js:55-90`: the cache keeps the rejected
promise). Fix these in the 3D page code only (`cinema-3d.html`, `shared/three-*.js`), each with a repro test that
failed before and passes after (the report gives the repro):

- **1** texture/route load failures: evict rejected cache entries, retry with backoff, don't let a hard cut depend on
  the whole route loading (cut immediately; the flight is optional).
- **2** WebGL loss: restore the room that was on air (from the room record, incl. Film/Seating), and never fall back to
  the legacy lobby while the auditorium is on air (fall back to the matching legacy room instead).
- **3** seating layout: validate both layout responses before publishing, retry, and report readiness to the panel.
- **7** Run event in the hidden room: events run only in the room on air (or wait, like the live rule), and the panel
  status says which.
- **8** credits/outro block: clear `director.outro` when the camera settles wide.
- **9** shot readiness: one readiness result with a reason published to the panel, so a "ready" button never rejects.
- **10** hidden lobby backlog: expire tickets, reactions, marks and spills on their own clock, not only in the lobby draw.
- **11** full face atlases: rebuild/evict in the hall and on the route like the lobby; never throw at capacity.
- **12** per-session maps: delete obsolete walker phases, bound poster retention, evict failed images, scope suggestion IDs.
- **6, in-page part only**: the page must also react to the in-page cut commands (`/ctl/cmd`) the way it does today, and
  Fly's direction must match its label. Don't edit `control.html`, `obs-bridge.js` or the servers (live files): list
  the panel/bridge/server changes promotion needs.
Findings 4 and 5 (distribution builds, hosted auth) are promotion work for later: list exactly what's needed, change
nothing there.
Real chat; ports 18780-18789; no speed tests; live files untouched; no commit; no PROGRESS edit; stop at 90% Codex
weekly usage. Notes `roxy3d/NOTES-68-threejs-qa-fixes.md`. End with the STATUS line.
