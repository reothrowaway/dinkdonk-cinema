# Astra job 24: keep the lobby shown and quiet, so the cut back to it doesn't stall

Brief by Claude (Opus 5.5), 5 Dec 2026. Branch `experimental/lobby-keep`, worktree `../standby-keep` (`82e03df6`).
Owner, 5 Dec 2026, after your job 23: "Yes, return cut". Read `AGENTS.md` ("Test like the stream, judge by
headroom", the zoom rule, the 30 fps rule), your job 17 notes (`../standby-return/roxy3d/NOTES-A17-lobby-return.md`)
and job 23 notes (`../standby-layers/roxy3d/NOTES-A23-lobby-walkers.md`), and their tools.

## Why

Your jobs 17 and 23 traced the stall on the cut back to the lobby (~200-450 ms at his 30 fps, worse uncapped and
under stress) to Chromium rebuilding the lobby's decoded images and tiles. obs-browser calls `WasHidden(true)` when a
browser source leaves every shown scene (`SetShowing(false)` -> `SendBrowserVisibility`), and a hidden renderer drops
those resources. The panel's warm-up only moves the rebuild into the outgoing auditorium (its gap 36 -> 102-206 ms, up
to 486 ms under stress), and an OBS hotkey or scene click skips it.

The prototype never lets OBS hide the lobby, and makes the shown lobby nearly free while it is off program:

- **Bridge keeper** (`obs-bridge.js`, `keepLobby`): when the lobby source's URL has `keep=1`, the bridge places the same
  lobby source off-canvas (base width + 800, distinct from the warm-up's +400) in `DinkDonk Cinema` and
  `Film fullscreen` (env `OBS_KEEP_SCENES`). It does this on connect and on a collection change. Without `keep=1` it
  removes its keepers.
- **Quiet lobby** (`lobby-qa.html?keep=1`): on `obsSceneChanged` to one of those scenes (OBS sends it to every browser
  source at the default page permission), the page goes quiet after `quietdelay` (3 s, so an outgoing transition
  finishes first). Quiet means: no frame loop, interval steppers, item loop, CSS or script animations, videos, or
  filter-director changes, and animated emotes are hidden. Any other scene wakes it at once. Chat still arrives, and
  the room record keeps posting. Small `window.DD_QUIET` guards were added in `shared/lobby-items.js` and
  `shared/page-look.js`; they do nothing when the flag is unset.

Headless Edge, real chat, 36-41 walkers (`roxy3d/tools/lobby-quiet.mjs`), per second:

| | Frames drawn | Raster tasks | Main thread |
|---|---:|---:|---:|
| Awake | 311 | 1,473 | 346 ms |
| Quiet | 0.8 | 0.3 | 14 ms |
| Woken | 309 | 1,323 | 314 ms |

Walkers were frozen while quiet and moving after waking. Animations and videos resumed, with 0 page errors. Headless
can't show what matters: OBS, retention of the decoded art over minutes, and the auditorium's headroom.

## Arms

A: today, `lobby-qa.html?everyone=1&fit=cover` with no keeper. B: the same plus `&keep=1`, with this worktree's bridge
running, so the keepers are in place. The auditorium source is `auditorium-qa.html?everyone=1` in both arms. Use
**portable OBS 32.2.2**, a fresh copy of `OwnerCopy2` per arm with your ports, and browser sources at 30 fps as he has
them. The return in both arms is a **raw OBS cut** (scene switch), which is how a hotkey or scene click returns. Also
run a few B returns through the panel's **Cut to lobby**, to show that the warm-up path still works with a keeper.

## Do

1. **Bridge check.** Keepers appear once in both scenes with `keep=1` and disappear without it. A bridge restart, an
   OBS reconnect and a collection reload don't duplicate them. Warm-ups, the fly-through cut, T1/T2/T3 and
   `cleanupLeftovers` still behave.
2. **Quiet portable A/B**, paired ABBA, at least 8 visits per arm, at 30 fps and uncapped, plus a short synced-60 leg.
   - **Returns:** after 20 s off program, and at least 2 per arm after 10 minutes or more off program (does the art
     stay decoded?). Report the longest callback gap (median / p95 / worst), and a CEF trace on some returns with
     image decodes and raster tasks inside the gap.
   - **Auditorium while the lobby is off program**, B (shown but quiet) vs A (hidden): settled, lights down and up
     with zooms, T1/T2/T3. Report fps and worst interval, CEF GPU-process and renderer CPU, GPU 3D, and dedicated plus
     local-resident VRAM. This is the cost of keeping the lobby decoded.
   - **Lobby after the return:** settled, wide to 2.6x zooms, fly-through.
   - Record the walker counts, and pair like with like as in job 23.
3. **Real load** as in job 23: recording in the portable OBS with a copy of only his NVENC recording settings, his VLC
   playing a 4K x265 film from `Z:` with GPU decoding via game capture, and Edge on DGG chat. ABBA, at least 4 visits
   per arm, at 30 fps and uncapped. Report the board VRAM peak against 6 GB, and any sign of paging.
4. **Behavior and picture.**
   - **Cut back:** decode the recording around it. Check that no frozen lobby reaches program, that walkers resume,
     that emotes reappear and animate, and check bubbles, the rain and loop videos, and the filter director catching up.
   - **Never quiet on program:** quiet never triggers while the lobby is on program, including during the fly-through
     and with his usual transition.
   - **Reload with the auditorium on program:** a lobby reloaded then stays awake until the next scene change (known
     limitation). Measure what that costs.
   - **Code review:** read-only second opinion on the diff (`git diff main...82e03df6`). If you find a bug in the keep
     code (in `lobby-qa.html`, `obs-bridge.js`, or the `DD_QUIET` guards), fix it and say exactly what changed.
5. **Recommendation:** promote (keeper plus quiet lobby, default on or opt-in) or not, with the evidence. If it only
   helps uncapped and is equal at his 30 fps, say so plainly.

## Rules

- **Real chat and resolution:** real chat only (`?everyone=1`), full render resolution. Browser sources stay at
  30 fps; the uncapped legs are measurements.
- **Ports:** yours are 18780-18789, debug port included, loopback only. Never touch 18770, 18765, 18790, the owner's
  installed OBS or its config. His installed OBS stays closed. Start the real-load leg only if his OBS and VLC are not
  running; otherwise report `blocked`.
- **Processes:** no Windows network prompts, no tree kills. Close everything you start by exact PID and check that
  none are left. The keepers live only in your disposable collection copies.
- **Claims:** keep your line in `../standby/WORKING-ON.md` for the whole job, marked `TIMING` while a timed leg runs.
  Before each timed leg, check that there is no other `headless` or `TIMING` line and no `blender.exe` in
  `nvidia-smi`. Claude stays off the GPU during this job.
- **Disk:** stop and report if C: drops below 10 GB free (it had 14 GB on 5 Dec). Delete each recording once measured.
- **Files:** don't change `lobby.html`, `auditorium*.html`, `control.html` or `standby-server.js`. Nothing goes to
  main, hosted or the zip. Write only inside this worktree, `roxy3d/qa-night/a24/`, the portable OBS config, and the
  files the safety steps allow.
- **Codex weekly usage:** pause at a clean point at 95% used.

## Deliver

`roxy3d/NOTES-A24-lobby-keeper.md`:

- one table per leg and moment (A vs B)
- the return-gap traces
- the VRAM cost
- the behavior and picture checks (with crops or frames)
- the code-review findings
- the recommendation

Commit the notes and tools on `experimental/lobby-keep` and push. End with
`STATUS: done | partial | blocked - <one sentence>`.
