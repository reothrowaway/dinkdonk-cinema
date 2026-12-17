# Astra 76 | Owner test fixes

17 Dec 2026 · `standby-3d` · `experimental/threejs-world` at `4b33c2b5` · local changes only

[1024×768](three/p76/owner-compact.jpg) · [1920×1080](three/p76/owner-wide.jpg) · [Shortcut hint](three/p76/owner-wide-hint.jpg) · [Forced artwork stall](three/p76/stage-stall.log)

## Findings and changes

- **Missing chatters.** The original 1024×768 run received 15 real MSG frames over the two page sockets. The shared lobby reported zero people. The five DOM figures were staff. The query points the browser to the test relay, while `standby-server.js` still connects to its default 18765 unless launched with DGG_RELAY. That port was offline. The server still sends a snapshot, so Cinema marks the room live and disables its local walk-ins.
- `cinema-3d.html` now gives the server 2.5 seconds to deliver walk-ins. Only local everyone links with an explicit alternate loopback relay qualify. The page checks the shared room before admitting a bounded batch of real messages. A tag setting blocks local admission. A populated roster or a server walk ends this fallback. The branch-only `shared/three-aud-life.js` exposes its existing message handler to the world so the same arrivals can enter the hall. These local arrivals are page-local and do not populate the server roster. Shared multi-screen seating still needs the server and page to use the same working relay. No server edits.
- **Cover.** The model path was waiting for poster requests and legacy street sheets in addition to its own GL assets. At 93% the shared loading code waits for every image decode, font readiness and another animation frame, then inventories the changing DOM again. One unresolved promise prevents completion even as the scene draws underneath. Its two-minute warning leaves the cover up. The original headful baseline here did eventually reveal, with 119 images decoded. I could reproduce the stuck condition by withholding one decode. I could not identify which specific request or paint callback stalled in the owner's session.
- The model now uses its sign placeholders while posters load and skips the redundant plate street preload. The normal artwork check and fade remain. A timer independent of animation frames reveals a drawn world if still covered five seconds after first draw, logs readiness details and clears the loading gate for controls and flights. If no world draws in 90 seconds, the existing legacy fallback handles that case. The staged 93% test held one image decode pending with the hall ready and rendering continuing. The timer logged the unfinished artwork batch and revealed three real chatters. The no-draw redirect was not forced.
- **Alt+C.** The hosted shim provided the shortcut. Local pages lacked it. The local world now catches Alt+C before camera controls, opens the named control tab and shows a clickable ten-second hint after reveal outside OBS. The hall also forwards the shortcut when its frame has focus. The hosted parent retains the keyed shim. No live loader, legacy page or control panel changed.

## Checks

Used the worktree server with only `STANDBY_PORT=18785` and the existing packaged relay with `DGG_OBS_PORT=18786`. Opened `http://127.0.0.1:18785/cinema-3d.html?everyone=1&relay=127.0.0.1:18786` in headful Edge, with a separate temporary profile per run and `--window-position=-32000,-32000`. The first sandboxed automation connection timed out before navigation. Subsequent runs used the isolated Edge profile through Playwright. Edge reported negative screen coordinates for both the page and the control panel, a visible focused document and no headless user-agent marker.

| Applied page | Reveal | Walkers | Alt+C |
| --- | --- | --- | --- |
| [1024×768](three/p76/owner-compact.log) | Normal, 45 images decoded | 2 real chatters, 73 position changes | Opened /control.html |
| [1920×1080](three/p76/owner-wide.log) | Normal, 42 images decoded | 2 real chatters, 65 position changes | Opened /control.html |

Movement checks matched incoming chat names against changing 3D coordinates, excluding staff and riders. Both runs showed the hint, needed no timeout and reported no page exceptions or GL errors. The test logger filters the known ANGLE f_decodeMap warning. No performance tests, simulated chat, hosted or OBS checks. Parsed inline scripts, checked the staged and applied hall script with Node and ran `git diff --check`.

The stopped job had no remaining matching processes or listeners. Closed the isolated Edge sessions and stopped the new server and relay by PID. Verified no matching processes or listeners remained, removed the temporary profiles and confirmed Claude's 18771 and 18772 listeners retained PIDs 21112 and 33864. Weekly usage was 50%. No commit, live file changes or PROGRESS edit.

STATUS: COMPLETE — Astra 76 applied locally. Both off-screen Edge checks and the stalled-artwork fallback passed.
