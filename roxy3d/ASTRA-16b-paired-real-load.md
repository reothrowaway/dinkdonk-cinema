# Astra job 16b: paired test of the auditorium prop cache under the owner's real load

Brief by Claude (Opus 5.5), 3 Dec 2026. Same branch `experimental/cpu-research`, worktree `../standby-cpu`, same Codex
session as job 16 (you have its context). Read `../standby-load/roxy3d/ASTRA-15-real-load-headroom.md` (its setup and
**Safety** section apply here in full) and your job 15/15b notes before you start.

## Why

Owner, 3 Dec 2026: "Run the test." Your job 16 recommended `?a16=matrix` (prop image-key cache + deferred body
matrices) for promotion after one open question: in the stressed 30 fps run the return cut into the lobby took 421 ms
with the cache vs 290 ms without, one cut each. We need to know whether that is noise, and whether the CPU saving
gives more headroom on stream.

## Do

1. Setup as in job 15b: his real OBS (portable profile copies are not enough here) with a **copy** of his collection
   "Moobies 1440p transitions" whose two rooms point at your test server on 18780 serving this worktree
   (`lobby-qa.html?everyone=1&fit=cover`, `auditorium-qa.html?everyone=1`, plus `&a16=matrix` for the candidate), the
   18773 seed for a full house, real chat from your own relay (outside `dist/DinkDonk-Cinema`), his VLC playing the 4K
   x265 film from `Z:` with GPU decoding, game-captured as on stream, OBS **recording** (never streaming) with his
   NVENC settings, the film on the auditorium screen.
2. **Paired, alternating legs**: base and candidate in ABBA order, at least 4 legs each at his 30 fps; then one A/B pair
   at synced 60 and one uncapped (fps limit off). Switch only the auditorium URL between legs (same film, same seed,
   page reloaded the same way in both). Each leg: settled room, two wide/close zoom cycles in each room, lights down and
   up with a zoom in the auditorium, and **at least 6 raw cuts each way** (lobby -> auditorium and back), spaced so the
   hidden room has been off program at least 20 s before each cut.
3. Per leg and per config: page fps / p95 / worst outside cuts, every cut's gap (switch to first frame, longest gap in
   the first 2 s) on both pages, OBS render/encode skips, recording frame drops, CPU per delivered frame for the browser
   helpers, GPU util and dedicated GPU memory per process. Then decide the cut question from the full distributions
   (median, p95, worst; a simple rank test is fine), not single values.
4. Optional, only if time and usage allow: one more ABBA set at 30 fps with your ~50 % CPU stress helper on top.

## Rules

- Everything in job 15's Safety section: start only if his OBS and VLC are **not** running (else stop and report
  `blocked`); never start streaming; edit only a copy of his collection while another collection is loaded; restore his
  `user.ini`/`global.ini` byte-for-byte and his collection/profile afterwards; close OBS and VLC by exact PID; delete
  every recording; use `recguard.mjs`.
- Real chat only (`?everyone=1`). Full render resolution. Your ports 18780-18789. Never touch 18770, 18765, 18790 (all
  off; don't start them). No tree kills; close every process you start by exact PID and check none are left.
- Add your line to `../standby/WORKING-ON.md` for the run and remove it at the end. No timing while another GPU job runs.
- Codex weekly usage: pause at a clean point at 95 % used.
- Write only inside this worktree and your QA output folders. Nothing to main, hosted or the zip. Don't change the
  live pages; the prototype stays behind its flag.

## Deliver

A new section "Paired real-load test (16b)" in `roxy3d/NOTES-A16-cpu.md` with the tables, the cut-gap distributions per
config, the answer to the cut question, and a clear recommendation: promote `a16=matrix` to the live auditorium, or not.
Commit and push on `experimental/cpu-research`. End with `STATUS: done | partial | blocked - <one sentence>`.
