# Astra job 104: research and measure how to load the rooms faster (owner, 21 Dec 2026)

Owner, after job 103 halved the Blizzard start-up: "anything else that can be done to speed up loading? make astra
research". Read AGENTS.md, the newest PROGRESS entries (job 103) and `roxy3d/NOTES-103-blizzard-perf.md` first.
Branch `perf/loading-104` in worktree `../standby-city`; ports 18780-18784; real chat; muted browsers; no commits.

## 1. Measure where the load time goes

On main as it is now, with a **cold** browser profile (like a fresh OBS source / CEF cache) and a **warm** one, in Snow
and in Blizzard, lobby and auditorium (`?room=aud`): a timeline from navigation to reveal, split into network/download
(373 art files, ~636 MB in `roxy3d/three/`, the 121 MB lobby GLB), image and texture decode, GPU texture upload,
geometry/GLB parse, shader compile/link, room set-up (snapshot, roster, posters) and anything else on
`shared/room-loading.js`'s steps. Note what runs in sequence that could run in parallel. Also check what the server
sends: caching headers (ETag/Last-Modified/Cache-Control), compression, HTTP/1.1 connection limits, range handling, for
the local server (`standby-server.js`) and the hosted one (`web/server.js` behind Caddy).

## 2. Research

Look online and on GitHub for current ways to load a heavy three.js scene faster, and judge each for this page:
KTX2/Basis texture compression (GPU-ready, smaller), meshopt/Draco geometry compression, `ImageBitmap` / worker decode,
`KHR_parallel_shader_compile` and fewer shader variants, streaming the GLB, loading what is on screen first and the
rest after reveal (auditorium, far detail, City view), a service worker or Cache Storage, HTTP caching and compression,
HTTP/2 on the hosted edition, texture atlasing, lower-mip first then full. Link the sources in the notes.

## 3. Deliver

- `roxy3d/three/p82/RESULTS-104-loading.md`: the measured timelines, and a ranked list of opportunities, each with the
  estimated saving (cold and warm), the cost to build, the risk, and whether it changes the art files.
- **Build and measure only the safe, code-only wins** (no change to how anything looks, no re-encoding or replacing art
  files: art packs are byte-exact with SHA-256 manifests, AGENTS.md rule 8; anything that re-encodes art, like KTX2, goes
  in the list as a proposal for the owner). Before/after timings for each, uncommitted on the branch, plus a wide
  still of each room after to show the look is unchanged.
- Notes in `roxy3d/NOTES-104-loading.md`, PROGRESS entry, STATUS line.
