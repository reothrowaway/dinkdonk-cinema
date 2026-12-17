# Astra job 76: three.js world: what the owner hit when testing (17 Dec 2026)

Resume of the job 68-75 session. The owner opened the 3D world himself:
`http://127.0.0.1:18771/cinema-3d.html?everyone=1&relay=127.0.0.1:18772` (Claude's test server from this worktree,
`STANDBY_PORT=18771 node standby-server.js`, and a test relay from `dist/DinkDonk-Cinema/chat-relay` with
`DGG_OBS_PORT=18772`; both are still running, leave them alone). He reported: "couldn't Alt+C to open control panel,
didn't see any chatters". Claude reproduced in a normal (non-headless) browser window at 1024x768: the loading card
stays up for over a minute ("Drawing crowd 90%" then "Checking artwork 93%"), no page errors (only the known ANGLE
f_decodeMap warning), the relay delivers chat (5 walkers exist behind the card). Your headless tests revealed at ~8 s.

1. Find why the reveal hangs in a normal browser / with this server and relay setup (the artwork check, a
   visibility/rAF dependency, a waiting promise, the auditorium child, the 1024x768 size ...) and fix it so the room
   always reveals; add a timeout fallback that reveals with whatever is ready and logs what was missing.
2. Alt+C: the live lobby opens the control panel with Alt+C (and shows the hint); make it work in `cinema-3d.html`
   (check the game camera's key guards don't swallow it).
3. Test exactly the owner's way: start your own server from this worktree on 18785 and a relay on 18786 the same way,
   open the page in Edge with a separate profile, headful but **positioned off-screen** (`--window-position=-32000,-32000`, AGENTS: never flash windows on the owner's screen; never use his own browser) at 1920x1080 and 1024x768, without headless flags (Claude saw the hang only outside headless), confirm the reveal, real
   chatters walking in, Alt+C opening the panel; then stop your processes by PID.
Keep it lean (the owner asked to watch usage). No speed tests, live files untouched, no commit, no PROGRESS edit, stop
at 90% Codex weekly usage. Notes `roxy3d/NOTES-76-threejs-owner-test.md`. End with the STATUS line.
