# Astra job 38: the GL lobby candidate in the owner's real OBS, under his real load (15 Dec 2026)

Same Codex session as jobs 33-37. Branch `experimental/lobby-rewrite`, worktree `../standby-rewrite`.
Owner, 15 Dec 2026, after job 37: "Test in my real OBS". This is the stream-load verdict on `lobby-gl-candidate.html`
before he decides on a live trial. Read first: [NOTES-37](NOTES-37-lobby-rewrite.md) part C, and how the earlier
real-load legs were run (`NOTES-A16-cpu.md` "Paired real-load test (16b)", `NOTES-A20-walker-timing.md`,
`NOTES-A24-lobby-keeper.md`; they are on other branches, `git show <branch>:roxy3d/<file>`).

## What the owner allowed (AGENTS.md "Test like the stream, judge by headroom", 2 Dec 2026)

His installed OBS (not the portable) **recording, never streaming**, with his NVENC settings; his own VLC playing a 4K
x265 movie from his `Z:` drive with GPU decoding, captured by OBS with **game capture** as on stream; both rooms loaded
with real chat and transitions; a browser open (Edge on destiny.gg chat). Optional synthetic CPU load ~45-50% as an extra
leg. This overrides "never touch the owner's live OBS" for this test only.

## Setup (state at Claude's check, 08:40)

OBS, VLC and Blender are not running; 18770, 18765 and 18790 are down (leave them down; never start, stop or use those
ports). C: has **11.8 GB free**, so recordings must not go to C:.

- **Collection:** a copy of his stream collection ("Moobies 1440p transitions", check the exact name in
  `%APPDATA%\obs-studio\basic\scenes`), edited only while OBS is closed (rule 5). In the copy, point the lobby source at
  your QA server (this worktree, one of 18780-18789) and the auditorium source at the same server, so transitions and
  the room record work in one place. Arm A: `lobby.html?everyone=1` (today's HTML); arm B:
  `lobby-gl-candidate.html?everyone=1` (GL default). Same auditorium in both. Real DGG chat from your packaged relay on
  your own port, never `?demo=1`.
- **Profile:** a copy of his profile with the recording path on Z: (a new temp folder) and his encoder settings
  unchanged. Do not copy `service.json` (no stream service in the copy, so nothing can go live). Launch OBS with the
  copies (`--collection`, `--profile`); afterwards put his last-used collection and profile back in `user.ini`
  (compare by hash with a backup you take first) and delete both copies and the temp folder.
- **VLC:** his VLC, a 4K x265 file from Z: (pick one, write its name in the notes), GPU decoding, looping, fullscreen or
  windowed as game capture needs. Back up and restore `vlcrc` by hash. The VLC web port watcher (18767) is his; leave it.
- If the film-pin bridge is needed for game capture on the auditorium screen, run a worktree copy on your own port, not
  18790.
- Your line in `../standby/WORKING-ON.md` first; `nvidia-smi` must show no `blender.exe` before timing.

## The test

ABBA, crowds matched within 15% (wait for real chat to fill both rooms), 1440p canvas as in his collection.

- **At his 30 fps** (his browser sources' setting): 4 visits per arm. Each visit: settled lobby, the poll zoom in, hold,
  out, recovery, three cycles; the director on for one minute; one fly-through to the auditorium and the cut back.
- **Uncapped** (browser source fps limit off in the copy): 4 visits per arm, same tour.
- **60:** one visit per arm.
- Measure per window (settled, zoom in, hold, out, recovery, fly-through, return cut): OBS render-skipped and
  encoder-skipped/lagged frames from the OBS log and stats, the browser source's presented frames and longest gaps
  (CEF trace or the job 37 PipelineReporter method), renderer and GPU-process CPU per frame, board VRAM peak (6 GB card:
  report how close it gets with the recording and the 4K decode), missing-content presentations.
- **Startup:** for each arm, one fresh OBS launch timed through the first 60 s (the job 37 first-wide concern: GL
  presented 0.52x HTML in one uncapped run). Also one switch of a running HTML source to GL by changing its URL, timed.
- Picture check: decode a few frames from one recording per arm at wide and close; the room must look the same.

## Deliver

`roxy3d/NOTES-38-real-obs.md` with the tables (30, uncapped, 60, startup, switch), VRAM, skips, the film file used, and
a clear verdict: does the GL candidate give more headroom and fewer hitches than today's lobby under his real load,
with no new problem? Commit and push the notes (numbers and a few frames only; recordings and traces stay out of git).

## Rules

No edits to `lobby.html`, `lobby-gl-candidate.html` beyond a bug fix you explain, `auditorium*.html`, existing shared
files, `control.html`, the server or art packs. Don't open the private files in the parent folder
(`../service.json`, `../streamEncoder.json`, scene collections there, admin or password files). Public repo: no
secrets, no stream key, no websocket password in notes or code. Never stream. Exact-PID stops, no tree kills. At the end:
his OBS and VLC closed, `user.ini` and `vlcrc` restored by hash, collection and profile copies and the Z: temp folder
deleted, no recordings left, no listeners on 18780-18789, WORKING-ON line removed. Keep C: above 10 GB free. **Stop at a
clean point at 75% Codex weekly usage.**

End with a STATUS line (done / partial / blocked) and the verdict.
