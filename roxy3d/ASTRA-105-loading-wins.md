# Astra job 105: build the loading wins from job 104 (owner, 21 Dec 2026, queue 127)

Owner on job 104's ranked list (`roxy3d/three/p82/RESULTS-104-loading.md`, `roxy3d/NOTES-104-loading.md`): "dont like
the auditorium thing, the rest is fine". Continue your job 104 findings in this new job. Read AGENTS.md, the newest
PROGRESS entries and both job 104 files first. Branch `perf/loading-105` in worktree `../standby-city`; ports
18780-18784; real chat; muted browsers; no commits.

- **Do not build rank 1** (auditorium-first loading). Both rooms keep loading the way they do now.
- **Rank 2, City prime after reveal**: move the hidden City view preparation (mountCity, room.warm, warmCitySnow in
  `cinema-3d.html` mountCityView) to after the reveal, in small idle chunks, unless the page starts with `?city=1`. The
  first City view pull-out must stay as smooth as now (today: Blizzard switch-on worst frame ~21 ms, no shader compiles
  at the first pull). If someone flips City view before the background preparation finishes, finish it right away.
- **Rank 3**: prepare the fixed scenery images and fixture sprites in bounded batches during the shader warm-up.
- **Rank 4, native GPU-compressed textures (approved, changes art files)**: produce a staged alternative texture set
  (for example BC7/BC1 in KTX2 for this RTX 3050 / D3D11) in a separate folder with its own SHA-256 manifest; pick it only
  where the GPU supports it, keep the current KTX2/Basis and PNG paths for everything else. Same look (labelled
  before/after stills, wide and 4x in both rooms, Snow and Blizzard). Don't touch the current pack files; Claude backs
  up and promotes after review. Note the download and disk size change.
- **Ranks 6-12**: build the ones that measure a gain and are cheap; skip the rest with one line why.
- Measure every change cold and warm, Snow and Blizzard, lobby and auditorium, a few runs each because the machine's
  load varies (job 104 saw this); keep only changes with a repeatable gain. Free disk space is low (~11 GB): clean your
  own test profiles and temp files as you go.
- Deliverables: `roxy3d/three/p82/RESULTS-105-loading.md` (before/after per change), stills in
  `roxy3d/three/p82/out/job105/`, notes `roxy3d/NOTES-105-loading.md`, PROGRESS entry, winners uncommitted on the branch.
  STATUS line.
