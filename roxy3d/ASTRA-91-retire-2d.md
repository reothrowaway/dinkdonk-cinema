# Astra job 91: delete the 2D cinema, the 3D world is the only one (20 Dec 2026)

Owner, 20 Dec 2026: "alright deprecate the 2d version, 3d version should be the only one". Asked whether to keep the
2D pages as a frozen reference or delete them, he chose **delete entirely** (git history keeps them). This replaces the
18 Dec "2D stays in the repo as a reference" line in `AGENTS.md`.

Read `AGENTS.md`, the last entries of `PROGRESS.md` and this brief. New Codex session, worktree `../standby-astra91`
(branch `astra/job91`, from main 39830a75). **No commits**: Claude reviews the diff, commits and ships.

## 1. Trace first

Find out exactly what the 3D world (`cinema-3d.html`) needs from the 2D side, before deleting anything:

- Code: every runtime read of a 2D file. Known so far: `shared/three-aud.js` fetches `auditorium.html` as its UI
  template; `cinema-3d.html` itself grew out of `lobby.html` and reads some old lobby layer packs (`out10tm`
  marquee.json, `out10tl` leader.json, `out10tpoll`, `out10bounds`, `out10titems`, …). Also check `control.html`,
  `standby-server.js`, `web/server.js`, `web/deploy/`, `package/build.js`, `package/art.js`,
  `package/cinema-release.js`, `package/START.bat`, `package/README.txt`, `lan-proxy.js`, `obs-bridge.js`,
  `start-*.bat`, and every `shared/*.js`.
- Network: load `cinema-3d.html?everyone=1` on your own server, let it fill with real chat, run the flight to the
  auditorium and back (panel command or the same route the control panel uses), and log every URL requested. Muted
  off-screen Edge (`--mute-audio`), headless is fine.
- The worktree has only tracked files. If the 3D page asks for a file that 404s here but exists in the main checkout
  (`../standby`, read only for you), it is untracked art the 3D world needs: list it, don't copy it.
- Write the list (file or folder, who loads it, needed by 3D yes/no) into the notes.

## 2. Untangle

- Move whatever the 3D world takes from a 2D page into a 3D-owned file (for example the auditorium UI template that
  `three-aud.js` fetches: a new `shared/three-aud-template.html` or inline, your choice). The rooms must look and behave
  exactly as today.
- Art: don't move, rename, re-save or re-encode any art file or manifest (byte-exact rule, SHA-256 manifests,
  `package/three-v1.sha256`). If a pack the 3D world loads lives under an old 2D name, it stays where it is.

## 3. Delete

- Pages: `lobby.html`, `auditorium.html`, `lobby-qa.html`, `auditorium-qa.html`, `roxy.html`, `roxy-qa.html`, and
  `control-qa.html` if it only drives the 2D QA pages.
- 2D-only code: `shared/*` files that nothing 3D, the control panel, the servers or the tools need any more (for
  example `shared/transition*.js`, `shared/aud-shots*.js`, `shared/gl-room.js`, `shared/cinema.js` if that holds).
  Check each one against the trace; when in doubt keep it and say why.
- 2D-only art: `git rm` the tracked art folders and files that the 3D world does not load (step 1 is the evidence).
  Leave untracked and git-ignored local folders on disk alone (e.g. `roxy3d/qa11/` contents that aren't tracked); list
  them in the notes so the owner can decide.
- Leave `concepts/`, `hall-*.html`, `cinema-*.html` other than `cinema-3d.html`, `0*-*.html` and `mrmouton/` alone
  (earlier concepts, not the live cinema), and anything under `local/` (private).
- Old links keep working: `standby-server.js` and `web/server.js` answer `/lobby.html`, `/roxy.html`,
  `/lobby-qa.html` with a redirect to `/cinema-3d.html` (query kept) and `/auditorium.html`, `/auditorium-qa.html` to
  `/cinema-3d.html` in the auditorium (same query plus whatever parameter the 3D page uses for that room). The site
  root and any default page point at `cinema-3d.html`.

## 4. Update everything that still points at 2D

- `cinema-3d.html`: remove the `?fallback=2d` jump and any other path that sends the viewer to a 2D page; the
  "cannot start" card stays for no-WebGL2 and similar. Leave the `?xmas=0` behavior as it is (no non-Christmas 3D
  yet) and note it.
- `control.html`: scene labels, titles, screen/OBS links and any page lists say the 3D world, no 2D pages.
- Servers, `lan-proxy.js` (its phone link), `package/build.js` + `package/art.js` + `package/README.txt` +
  `START.bat`, `web/` (KEYED/SHIMMED sets, deploy file list): ship only what the 3D world needs.
- Docs: `README.md`, `docs/*.md` (`lobby.md`, `auditorium.md`, `server-and-shared.md`, `owner-workflow.md`,
  `README.md`), `web/README.md`, and `AGENTS.md` (the scene table, rule 1 "Live vs QA copies", the "2D is retired"
  paragraph, the Map table): describe the 3D world as the only cinema and say the 2D pages were deleted on
  20 Dec 2026 (git history before this change has them). Keep the owner's dated rules; reword only what is no longer
  true, and keep their dates.
- Comments in shared code that only cite a 2D page as the origin of a constant may stay; fix ones that would mislead.
- Shared files: LF line endings, `node --check` every changed `.js`.

## 5. Check (no speed or OBS tests)

- Your ports: server 18781, test relay 18782 (the owner's 18765 relay is off; run the relay the zip ships, see
  `package/START.bat` / `chat-relay`, on 18782, real DGG chat). Never touch 18765, 18770, 18790. Stop your processes by
  PID and check none are left.
- `cinema-3d.html?everyone=1`: lobby fills from real chat, the flight to the auditorium runs, people reach their seats,
  back to the lobby. No console errors, no 404s. The old `/lobby.html` and `/auditorium.html` links land in the right
  room. Save numbered screenshots to `roxy3d/three/p91/` as you go (lobby, flight, seated auditorium, the redirects).
- `control.html` loads without errors and its scene switch drives the 3D page.
- Zip: `node package/build.js --out <fresh folder under cache/> --base-package ../dist/pkg-trim/DinkDonk-Cinema`
  (check `--help`/the header for the right flags), list what it contains, then smoke-test it on 18783/18784: a fresh
  room's auditorium reaches its seats, no requests for missing files. Say how much smaller it got.
- Don't deploy the hosted edition (Claude does, after review), but run whatever local dry-run/diff `web/deploy` offers
  and report what would be removed.

## Deliverables

- The changes in `../standby-astra91`, uncommitted, plus `roxy3d/NOTES-91-retire-2d.md`: the trace table, what moved,
  what was deleted (file count and size), what was kept and why, the untracked local 2D folders left on disk, the
  checks with their results, open points.
- Screenshots in `roxy3d/three/p91/`.
- Stop at 90% Codex weekly usage at a clean point.
- End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
