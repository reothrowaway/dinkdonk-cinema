# Art pipeline: the 3D pack, RunPod and the intro video

How art is designed, reviewed and approved: [workflows/design.md](workflows/design.md). How the old 2D packs were made:
[archive/art-pipeline-2d.md](archive/art-pipeline-2d.md).

## The 3D pack

`cinema-3d.html` uses the 388 files in `package/three-v1.sha256`, plus BC7 copies of its textures in
`package/native-bc7.sha256` (180 files in `roxy3d/native105/`). The lobby GLB is in Git LFS. Both builds verify those files
plus the support paths listed by `package/art.js`: sprite sheets, camera tracks and layout files that came from the 2D
packs. Keep all of them byte-exact and under their original names.

When a KTX2 file changes, make new BC7 copies: in a worktree, move `roxy3d/native105/` aside, run
`node roxy3d/tools/stage-bc7-105.cjs` (it always writes to `roxy3d/native105/` and stops if that folder exists), then
update `package/native-bc7.sha256` from the new `SHA256SUMS`. Check it before it goes to the live folder.

Blender 5.2.3 is used everywhere. Locally it lives in `tools/blender-5.2.3-windows-x64/` (not in git). The cloud bundle
downloads the same release and checks its official SHA-256.

| Path | What | In git |
|---|---|---|
| `roxy3d/ASTRA-NN-*.md`, `BRIEF*.md` | Job briefs (Astra since 28 Nov 2026, older ones for Codex and Fable) | yes |
| `roxy3d/NOTES-*.md` | What each job delivered | yes |
| `roxy3d/PROGRESS.md`, `QUEUE-owner.md` | Log and owner requests | yes |
| `roxy3d/*.py`, `*.blend` | Builders and source scenes | yes (`*.blend1` no) |
| `roxy3d/three/` | The 3D pack, plus local test output and stills | only the packed files |
| `roxy3d/cloud/` | RunPod helper and bundles | yes, except archives |
| `roxy3d/qa*/`, `out*/`, `cache/`, `reviews/`, `qa-night/` | Drafts, QA, old packs, caches | no, except the packs named in `.gitignore` |

## Cloud rendering on RunPod

### Pieces

| Piece | Where | Role |
|---|---|---|
| Bundle | `cloud/brief57/upload/bundle/` (Brief 57) or `cloud/bundle/` (Brief 27, local only) | `run.sh`, `pipeline.py`, `watchdog.sh`, scene and scripts, `BUNDLE-SHA256SUMS`, `blender-5.2.3.sha256`. |
| Archive | `cloud/roxy-cloud-bundle-56.tar.gz` (160 MiB), `cloud/roxy-cloud-bundle.tar.gz` | The sealed bundle, all members under `bundle/`. Local only (`*.tar.gz` is ignored). |
| Helper | `cloud/cloud-render.sh` | Runs on the PC (Git Bash): rents the pod, uploads, watches, downloads, cleans up. |
| Build/seal | `cloud/brief57/build57.py` (`prepare`, `seal`, `extract`, `preservation`), `deliver57.py`, `local57.ps1` (local `preflight`/`smoke`) | Builds and verifies the archive. |

### Bundle side (`run.sh`)

- Modes: `preflight`, `smoke`, `full`, `validate-only`. Linux x86_64 with an NVIDIA GPU only.
- Takes a run lock (`flock`), checks `BUNDLE-SHA256SUMS`, downloads Blender 5.2.3 from download.blender.org and
  checks the pinned SHA-256, then runs `pipeline.py` in Blender. Caches go inside the bundle (`work/`).
- Writes `progress.log`, `DONE` or `FAILED`, and on success `SUCCESS mode=full archive=out10.tar.gz`.
- Render cache with SHA-256 receipts: a repaired relaunch on the same pod reuses finished captures.
- `watchdog.sh` is detached when the pod's id is known: it stops (never deletes) the pod 3 h after the run ends or
  8 h after launch, whichever is first.
- Brief 57 stages, each in its own Blender process: backgrounds, weather, foreground, doors/WC, mist,
  composition/ads, videos; then contract validation, checksums and `out10.tar.gz` with every member hash read back.
  The result holds the `out10/` payload, the eight mist maps at its root and `_work/cloud57/` QA evidence (not web
  payload). EXRs stay on the pod; their hashes are verified there.

### Helper side (`cloud-render.sh`)

Start it from a terminal of its own (for example the Terminal panel), not inside a Claude session, so it outlives
the session. It needs `runpodctl` at `tools/runpodctl/runpodctl.exe` with the owner's API key configured, and the
SSH key named in the script. No keys are stored in the repo.

```bash
cd standby
bash roxy3d/cloud/cloud-render.sh smoke     # tiny end-to-end check, a few cents
ARCHIVE="$PWD/roxy3d/cloud/roxy-cloud-bundle-56.tar.gz" OUTDIR=roxy3d/out10i.cloud \
  bash roxy3d/cloud/cloud-render.sh full    # the production run (Brief 57 command)
OUTDIR=roxy3d/out10i.cloud bash roxy3d/cloud/cloud-render.sh fetch   # collect a finished run later
```

What `full` does:

1. **Credit guard:** refuses to start when the account credit is below `MIN_BALANCE` (RunPod needs at least $5 on
   the account to create a network volume, and a pod that runs out of credit stops mid-render).
2. **GPU and volume:** picks the first in-stock pair of data center and GPU from `GPUS` (RTX 5090, RTX 4090, L40S),
   creates a 10 GB network volume there, then the pod (SECURE cloud, `runpod/base` image, volume at `/vol`). Every
   5th round with nothing listed it sweeps all data centers; it keeps trying for `WAIT_GPU_MIN` (30) minutes.
   Unused volumes are deleted at once.
3. **Upload and start:** uploads the archive, installs the GL/EGL libraries Blender needs, writes a pod-side
   `launch.sh` (exports the pod id so the watchdog arms, copies `progress.log` to `/vol/results` every 5 min, writes
   the real exit code), unpacks and starts `run.sh`.
4. **Watch:** prints the last progress line every minute; gives up after `MAX_HOURS` (6 for full).
5. **Results survive a lost PC or pod:** at the end the pod copies the archive, its `.sha256` and logs to
   `/vol/results` and stops itself 20 minutes after a success. The helper downloads the archive, checks the SHA-256,
   unpacks it into `OUTDIR` (default `roxy3d/out10.new`), then deletes the pod and the volume.
6. **Failure:** a failed full run whose watchdog is armed keeps its pod (render cache intact) for repair:
   fix the bundle, then `ADOPT_POD=<id> bash cloud-render.sh full` (old `out10` moved aside). `KEEP_ON_FAIL=0` deletes
   it instead. A pod that stops answering SSH is never deleted: the helper waits until it has stopped, then reads
   `/vol/results` with a small pod in the same data center (`fetch`, cheapest GPUs first, CPU last, retries up to
   `FETCH_WAIT_MIN` = 360 min). A volume is deleted only once the result is home (a kept volume costs about
   $0.70/month).

Environment overrides:

| Variable | Default | Meaning |
|---|---|---|
| `ARCHIVE` | `cloud/roxy-cloud-bundle.tar.gz` | Bundle archive to upload (added in Brief 57) |
| `OUTDIR` | `roxy3d/out10.new` | Full-mode unpack folder; the payload lands in `OUTDIR/out10/`. It is cleared first. |
| `GPUS` | RTX 5090, RTX 4090, L40S | GPU preference list |
| `CLOUD`, `IMAGE` | `SECURE`, `runpod/base:0.7.0-ubuntu2004` | Cloud type and base image |
| `MAX_HOURS` | 6 (full), 0.75 (smoke) | Helper time limit |
| `MIN_BALANCE` | set per mode in the script | Credit guard threshold |
| `WAIT_GPU_MIN`, `BOOT_MIN`, `LOST_MIN` | 30, 20, 20 | Wait for a GPU, for SSH, before treating the pod as lost |
| `PIN_DC` | - | Only use this data center |
| `KEEP_ON_FAIL`, `ADOPT_POD` | 1, - | Keep a failed pod; reuse a kept pod |
| `FETCH_MODE`, `FETCH_GPUS`, `FETCH_WAIT_MIN` | full, cheap GPU list + CPU, 360 | `fetch` options |
| `TEST_FETCH=1` | - | Test the lost-pod path (delete the GPU pod, fetch via a second pod) |

### Runs so far

| Run | Date | GPU | Bundle | Time | Cost (approx.) | Outcome |
|---|---|---|---|---|---|---|
| 1-2 | 2-3 Nov 2026 | RTX 5090 | Brief 26 (draft 13) | ~5.5 h | not recorded | Failed in the last packaging step (over-strict black check on the 4K loop); pod deleted, all renders lost. Fixes: per-frame codec tolerance, keep pod on failure, real exit code, armed watchdog. |
| 3 | 3 Nov 2026 | RTX 4090 | Brief 26 | ~35 min | small | Stopped by the owner to get a faster pipeline first (Brief 27). |
| 4 | 3 Nov 2026 | L40S | Brief 27 | ~6.4 h billed | ~$7 | Pod became unreachable; result lived only on the container disk and was lost. Led to the network-volume / `fetch` rewrite. |
| 5 | 3 Nov 2026 | RTX 5090 | Brief 27, 24 wet frames | 2 h 45 min | ~$3.30 | Success: first live `out10`. |
| 6 | 5 Nov 2026 | RTX 4090 | Brief 57 (Brief 56 sign production) | 3 h 02 min wall (pipeline 2.91 h) | ~$2.75 | Success: promoted into `out10`/`out10mist` the same evening. |

Run 6 stage times: backgrounds 3454 s, weather 878 s, foreground 5031 s, doors 609 s, mist 99 s, package 28 s,
videos 203 s. Rates noted at the time: RTX 4090 $0.89/h, RTX 5090 $1.19/h, L40S $1.09/h. Plan on **about 3-4 billed
hours and $3-5** for a full lobby production run.

## Intro video (`intro-dinkdonk/`)

A 1998-style cinema curtain-raiser snipe re-branded as DINK DONK for the cinema scene (3 Nov 2026, polished 4 Nov):
the neon DinkDonk emote replaces the logo letter, the ring text reads DINK DONK / CINEMAS, and the dome signs are
replaced. Original audio is kept. No BRIEF covers it; it was built directly with Blender scripts. All scripts run
as `blender -b --factory-startup --python <script> -- <args>` (no FFmpeg needed).

| Script | Does |
|---|---|
| `neon_emote.py` | Turns `dinkdonk-emote-128.png` into neon tubes + halos (module) |
| `build_logo.py` | Renders the logo card, source frames 1109-1386, over `plate_1108.png` (`dd_NNNNN.png`) |
| `track_sign.py` | Tracks the dome sign panels in the original frames (`gNNNNN.png`, 1920 px) -> track JSON |
| `make_sign_face.py` | Renders `sign_face.png` (flat neon emote) |
| `sign_replace.py` | Warps the face onto the tracked panels, keeps bulbs in front (`sg_NNNNN.png`) |
| `compose.py` | Lays the frames over the original video and writes H.264/AAC MP4 with the original audio |

Drafts were 720p (`draft01..03_dinkdonk_720p.mp4`); the final is
`DinkDonk Cinemas Neon Curtain Raiser and Coming Attractions (1080p).mp4`. The original source video and its frame
dumps are not in the repo. `dinkdonk_logo.blend` is the saved logo scene.
