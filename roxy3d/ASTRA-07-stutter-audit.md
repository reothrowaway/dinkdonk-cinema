# Astra job 07: 60 fps stutter audit, both rooms (29 Nov 2026)

Read `AGENTS.md`, the newest entries of `roxy3d/PROGRESS.md` (from "28 Nov 2026 (Astra) — Page-rendered cinema
filters" to the end) and `docs/lobby.md`, `docs/auditorium.md`, `docs/server-and-shared.md` first. Branch
`perf/stutter-60fps-29nov`, worktree `../standby-perf60` (from main fd5ea09a). Code job, no art.

## The problem (owner, 29 Nov 2026)

"Research really thoroughly any performance fixes and any stutters at 60 FPS specifically. Every little stutter that
you see when running either the auditorium or the lobby at 60 FPS is something to look at and fix." The owner also
suspects OBS keeps both the auditorium and the lobby loaded and active even when only one scene is shown.

Claude (Opus 5.5) runs this session and owns every timing run on the one GPU (RTX 3050 laptop, 16 threads) tonight:
headless Edge and the portable QA OBS at 60, 30 and uncapped. Your phase 1 is the part that needs no GPU: read the code
and find every mechanism that can make a frame miss a 16.7 ms budget, and research the OBS question. Claude will
verify your suspects with traces and send you fixes to build in phase 2 (same Codex session).

## Phase 1 deliverable: `roxy3d/NOTES-A07-stutter-audit.md`

### A. Ranked suspects in `lobby.html`, `auditorium.html` and the `shared/*.js` they load

For each suspect: file:line, what runs, how often (every frame / every N ms / per chat message / per arrival / at a
look change / on a camera step...), why it can cost a 60 fps frame (forced sync layout, style recalc over many elements,
big paint/raster, canvas resize or re-allocation, image decode on the main thread, GC from per-frame allocations,
JSON stringify/parse of the room record, synchronous XHR, layer/compositor churn, will-change misuse...), the Chrome
trace event names Claude should look for to confirm it, a proposed fix, its risk to the look (fidelity must not drop:
full 1920x1080 layout, 2x art, canvases at devicePixelRatio x zoom stay), and a URL flag name to switch the fix off for
A/B on one page load (`?<name>=0`). Rank by (likely cost x frequency at 60 fps). Be concrete; skip anything you cannot
tie to a line.

Look at least at: the main rAF loop(s) of each page and everything they call; every `setInterval`/`setTimeout` chain
(what runs periodically, and whether several line up on the same frame); the chat path (message -> walker creation,
emote picture load/decode, animated GIF/WebP emotes, bubbles, name tags); room sync with the server (`shared/room.js`,
`/ctl/` polling, record saves); camera moves and director zooms (anything resized, re-rasterised or re-laid-out per
zoom step); the auditorium fades (PROGRESS 29 Nov: at 60 fps synced the GPU is saturated during any fade, ~85 late
frames per fade); depth slices, dim twins and item tiles; rain/weather/mist canvases; the in-page cinema looks
(`shared/page-look.js`, filter director changing the look every 30 s); poll screen, marquee, jukebox, lobby items;
`shared/transition.js` while idle. Note the things that are cheap too, in one line each, so Claude doesn't re-check
them.

### B. OBS: what a browser source costs when its scene is not on program

The owner's collection "Moobies 1440p transitions" has two browser sources at 2560x1440, custom 30 fps, "Shutdown
source when not visible" OFF, "Refresh when scene becomes active" off: `Browser` (lobby, in scene `Lobby (src)` nested in
`DinkDonk Lobby`) and `Browser 3` (auditorium, in `DinkDonk Cinema`, with a Color Key). Canvas 2560x1440 @ 60, output
1920x1080, browser hardware acceleration on, Studio Mode off. A test on 29 Nov (`roxy3d/qa-night/tools/offair.mjs`)
saw the off-air page's rAF at 0/s.

Research from the obs-browser source code (github.com/obsproject/obs-browser, the version that ships with the
installed OBS: check `C:\Program Files\obs-studio` for the version) and Chromium/CEF docs, with links to exact lines:
what happens to a hidden source (WasHidden, `ENABLE_WASHIDDEN`, visibility message to the renderer, the
`obsSourceVisibleChanged` event); whether timers, WebSocket messages, image decodes and style/layout still run in the
hidden page and how Chrome throttles them (and whether obs-browser or CEF switches throttling off); whether GPU tile
memory is released; what "shutdown when not visible" and "refresh when active" would cost (reload time, losing the room
state, the fly-through cut needing the auditorium ready); and whether a 30 fps custom source in a 60 fps canvas can
judder. Then list what the pages themselves could do while hidden (`document.visibilityState`,
`obsSourceVisibleChanged`) to cost nothing, and what must keep running (room record, chat roster) so the room is right
the moment it is shown. Don't measure; Claude measures.

## Rules for this job

- Phase 1 is reading and research only: no headless browsers, no OBS, no servers, no Blender, no GPU work. `node
  --check` and text tools are fine. Web search is fine.
- Write only inside this worktree: the notes file and a PROGRESS.md entry on the branch. Commit on the branch only (no
  merge, push, deploy or zip). Don't edit the main checkout (`../standby`): its pages and shared files are live.
- End with `STATUS: done | <commit>` or `STATUS: blocked | <reason>`.
