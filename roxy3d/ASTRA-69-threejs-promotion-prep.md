# Astra job 69: three.js world: promotion prep on the branch (17 Dec 2026)

Resume of the job 68 session. Promotion itself is the owner's call; this job prepares everything **on the branch only**
so it's ready when he says go. The worktree is its own checkout: editing its `control.html`, `obs-bridge.js`,
`package/`, `web/` changes nothing live (the live files are in `../standby`). Never touch `../standby`, the hosted server
or the owner's OBS. Do the promotion checklist from `roxy3d/three/p67/REPORT.md` and your `NOTES-68`:

1. **Runtime art pack**: list exactly the files the 3D page loads (`artFiles()`-style), give them a SHA-256 manifest, and
   make them committable (paths outside the ignored folders or an allow-list), without committing (Claude commits);
   report the total size.
2. **Builders**: `package/build.js`, `package/art.js` and `web/build.js` include `cinema-3d.html`, `vendor/three/` and the
   art pack. Build the zip to a folder on `Y:\Angelthump-archive\standby-3d-scratch` (C: space) and smoke-test it on a
   spare port (18785-18789): a fresh room reaches the 3D lobby and the auditorium reaches its seats; stop the test.
3. **Hosted**: in the branch's `web/server.js`/`web/shim.js`: the world page in both page lists, the room key passed to
   the auditorium template fetch and kept on fallback navigation; test with the branch's `web/server.js` on a spare
   port (no deploy).
4. **Panel and bridge**: in the branch's `control.html` and `obs-bridge.js`: hard cuts drive the in-page camera in a
   one-source scene; discovery finds `cinema-3d.html`; the hosted panel shows what it should. Test against your branch
   server and a test relay (no owner services).
5. Write `roxy3d/three/p69/PROMOTE.md`: the exact steps to promote (files, order, backups, the OBS collection copy, the
   four copies per AGENTS "Shipping"), what to verify, and how to roll back.
Real chat only; no speed tests; ports 18785-18789; no commit; no PROGRESS edit; stop at 90% Codex weekly usage. Notes
`roxy3d/NOTES-69-threejs-promotion-prep.md`. End with the STATUS line.
