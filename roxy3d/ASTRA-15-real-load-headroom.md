# Astra job 15: headroom under the owner's real stream load (his OBS recording + his VLC playing 4K)

Brief by Claude (Opus 5.5), 2 Dec 2026. Branch `experimental/stream-load`, worktree `../standby-load` (main merged in:
read the new rule "Test like the stream, judge by headroom" in `AGENTS.md`). Read your job 14 notes
(`roxy3d/NOTES-A14-stream-load.md`) and `../standby-webgl/roxy3d/LAG-OPTIONS-2DEC.md` first.

## Why

The owner still lags on stream. Capped 30 fps tests in a quiet rig miss it: on stream his PC runs **VLC (GPU
rendering) playing a 4K x265 movie, OBS game-capturing that VLC window, NVENC H.264 at 8000 kbps, his browser with
DGG, the lobby loaded and the auditorium loaded**, all on a laptop RTX 3050 (6 GB). He asked us to test that way:
his **real OBS**, **recording instead of streaming** (same encoder), **his real VLC** with a movie from `Z:`,
**no frame-rate limit** in comparisons, and optionally synthetic load. He is away from the PC now.

## His setup (read by Claude; do not print or commit secrets)

- OBS 32.2.2 `C:\Program Files\obs-studio\bin\64bit\obs64.exe`; profile **"Angelthump h264 1440p"**
  (`Angelthump_h264_1440p`): Advanced output, NVENC H.264 (`obs_nvenc_h264_tex`), recording uses the stream encoder
  (RecEncoder none), base 2560x1440, output 1920x1080, **OBS at 60 fps**; recordings go to `C:\Users\maxsp\Videos`.
- Collection **"Moobies 1440p transitions"** (`%APPDATA%\obs-studio\basic\scenes\Moobies_1440p_transitions.json`):
  scenes `DinkDonk Lobby` (nests `Lobby (src)` = browser `Browser`, `roxy.html?everyone=1&fit=cover`) and
  `DinkDonk Cinema` (browser `Browser 3`, `auditorium.html?everyone=1`, color key + shader filter), `Film fullscreen`
  and `Film screen (src)` (game capture of `VlC Media Player:SkinWindowClass:vlc.exe`), `moobie` (VLC game + window
  capture, text). Both browsers 2560x1440, custom fps (30), shutdown off (both stay loaded), each with an OBS
  **shader_filter**. obs-websocket on 4455 with a password (read it from
  `%APPDATA%\obs-studio\plugin_config\obs-websocket\config.json` at runtime; never print, log or commit it).
- VLC 3.0.21 `C:\Program Files\VideoLAN\VLC\vlc.exe` (his settings, skins window). Movies on `Z:\Torrent Downloads`:
  4K x265 encodes, e.g. `Z:\Torrent Downloads\Game.of.Thrones.S04.2160p.UHD.BluRay.x265-FLAME[rartv]\flame-game.of.thrones.s04e10.2160p.uhd.bluray.x265.mkv`
  (typical), and 4K HEVC Blu-ray remuxes in `Game.of.Thrones.S07.2160p.BluRay.REMUX...` (heaviest; one leg as a stress case).

## Safety (all required)

1. Start only if his OBS and VLC are **not** running; if they are, stop and report (never close his running apps).
2. Before anything, copy `%APPDATA%\obs-studio\user.ini` and `global.ini` to your temp folder. Never edit his profile or
   his collection files. Test changes go in a **copy** of the collection named `QA real load` (rule 5).
3. Launch his OBS with `--collection "QA real load" --profile "Angelthump h264 1440p" --minimize-to-tray
   --disable-shutdown-check --remote-debugging-port=9333`. **Never start streaming.** Only `StartRecord`/`StopRecord`.
4. VLC: launch it with the movie (looping, its audio muted or at 0 volume), close it by exact PID afterwards. Don't
   change his VLC preferences.
5. After the last leg: stop recording, close OBS gracefully (WM_CLOSE, e.g. `taskkill /PID <pid>` without /F; wait),
   then **restore `user.ini` and `global.ini` byte-for-byte** from your copies (OBS writes them on exit) and check his
   current collection/profile read "Moobies 1440p transitions" / "Angelthump h264 1440p" again. Delete every recording
   this job made (exact file names from `GetRecordStatus`/`RecordStateChanged`). Keep the `QA real load` collection file
   only if you name it in your notes.
6. Never touch 18770, 18765, 18790. Serve the candidate pages from your own server on 18780-18789: run it from
   `../standby-webgl` (it has the live `lobby.html` / `auditorium.html` from main plus the WebGL `auditorium-qa.html`), with
   a full-house seed copied into **that** worktree's `cache/` for your port (from `../standby-perf60/cache/room-state-18773.json`;
   remove your copy afterwards). Real chat via your relay. Point the copied collection's browser sources at your port.
7. One GPU: add a line to `../standby/WORKING-ON.md` for the whole run, remove it after. Codex weekly usage: pause at a
   clean point at 95%.

## What to measure

Real load in every leg: VLC playing the 4K x265 movie, OBS recording, the copied collection with both rooms loaded, a
real-chat crowd, the scenario steps of `stut60` (both rooms: zoom cycles; auditorium: fades and zooms during them),
a raw OBS cut lobby -> cinema and back, the film on screen in the auditorium like on stream. Per leg: page late
frames / worst gap per step, OBS `GetStats` deltas (render skips, output skips, average frame render time), GPU
util and **dedicated GPU memory total and per process** (OBS, obs-browser-page, VLC; Windows `GPU Process Memory` /
`GPU Engine` counters), CPU, and the cut freeze.

Legs (same order, one run each, more if noisy):
1. **Today's setup**, his browser fps (custom 30). The reference.
2. **Headroom: browser sources synced to OBS (60)** in the copy, same load. Then **uncapped**: the same candidate page in
   headless Edge without a frame-rate limit **while** OBS records and VLC plays (fps and p95/worst under contention).
3. **Candidates** at 2 (60 synced + uncapped): (a) the WebGL auditorium (`auditorium-qa.html?everyone=1&glroom=1`);
   (b) the off room kept live: in the copy, each room scene also holds the other room's source underneath, so neither
   is ever hidden; (c) the OBS **shader filters** on the browser sources disabled (the cinema looks are drawn in the
   page now, so these may be leftovers costing GPU; check whether they still change the picture and say so).
4. **Stress**: the remux movie instead of the x265 encode, and one leg with synthetic CPU load (~50% of the cores, a
   duty-cycled worker script you write) on top of the best candidate.

## Deliverable

`roxy3d/NOTES-A15-real-load.md`: per leg the page, OBS and GPU numbers; the GPU memory picture (how close to 6 GB);
which candidate leaves the most headroom; what you think the lag on stream is made of. Commit notes and tools on
`experimental/stream-load`. End with `STATUS: done | partial | blocked - <one sentence>`.
