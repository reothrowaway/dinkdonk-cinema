# Astra job 18b: re-time the fixed sprite list

Brief by Claude (Opus 5.5), 3 Dec 2026. Same branch, worktree and Codex session as job 18
(`experimental/aud-spritelist`, `../standby-sprites`). Owner, 3 Dec 2026, asked for this re-run.

## Why

Your job 18 picture check was right: the cached builder dropped floor litter and kept a hidden held item hidden. The
cause was the one you named (empty MutationObserver callbacks; records already delivered to them are gone from
`takeRecords()`). Claude's fix is `e268c5a7`: both callbacks now drop the cache entries. After the fix (headless,
real chat, full house; see the end of `roxy3d/NOTES-sprites-3dec.md`):
- your `--pictures` probe: 0 differing lists, all five ref/fast pairs byte-identical
- `SPR_PROP=popcorn-pass --props`: 0 differing lists
- the full scenario: 0 differing lists over 48,805 frames

Your with-litter timings came from the broken build, so they include litter that was never drawn.

## Do

Repeat job 18's timing on `e268c5a7` with the same rig, tools (`sprite-timing.mjs`, `sprite-timing-summary.py`), block
design and moments, both floor conditions:
1. Portable QA OBS: paired ABBA at 30, synced 60 and uncapped, and uncapped with your CPU stress helper.
2. Your owner real-load leg: 30 fps and uncapped, paired ABBA, with every Safety step from job 15/17/18 (start only
   if his OBS and VLC are not running, else report `blocked`; a copy of his collection; INIs restored byte-for-byte;
   close by exact PID; delete every recording).
3. Your picture probe once more on this build (`sprscenario.mjs --pictures` plus `sprite-picture-compare.py`), untimed.

Same rules as job 18 (ports 18780-18789, `TIMING`/`setup` in your `../standby/WORKING-ON.md` line, no `headless` line
or `blender.exe` during timed legs, no changes to the sprite code; if you find another fault, stop that leg and write
it up). Pause at a clean point at 95 % Codex weekly usage.

## Deliver

Add a section "Job 18b: fixed build" to `roxy3d/NOTES-A18-spritelist-timing.md` with the same tables, a short
comparison with your job 18 numbers, the picture check, and a clear recommendation (promote B to the live auditorium
or not, and why). Commit and push on `experimental/aud-spritelist`. End with `STATUS: done | partial | blocked - <one sentence>`.
