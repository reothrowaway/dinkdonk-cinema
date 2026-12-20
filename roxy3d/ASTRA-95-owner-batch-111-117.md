# Astra job 95: owner batch, queue 111-117 (20 Dec 2026)

Owner, 20 Dec 2026, on a call while testing: "queue them all up and Astra does them all together". Read items 111-117
in `roxy3d/QUEUE-owner.md` (the exact wording is there). His screenshots are in `roxy3d/three/p94a/owner-*.png`
(roof Santa, tree branches, stall graffiti, hall-door dots, billboards owner-6 and owner-7, standee owner-8).
Same session and worktree as job 94 (`../standby-astra94`, branch `astra/job94`, main merged in). **No commits**;
Claude reviews, commits and ships. Your ports 18781-18782, real chat, one muted headless Edge at a time (the owner's
PC lags), short checks only, no speed tests. Stop your processes by PID when done.

1. **111 snow in front:** falling snow nearer the camera must cover what is behind it: the rooftop Santa, sleigh and
   reindeer, the street snowman, the lobby cat, every walker/emote and the other outdoor page-drawn actors (train,
   icicles). Names and bubbles stay readable. CORRECTION (owner, 20 Dec 2026): the flakes over the lobby carpet in owner-8 are
   fine: that snow falls outside, in front of the entrance glass. Do not hide it.
2. **112 Blizzard:** a new Snowfall choice "Blizzard": the Snowstorm he likes with about 3x its fog/haze, the haze
   everywhere outside including above the buildings, visibility down to a few feet; the room behind the glass stays
   readable. Panel label in `shared/settings.js` (new value, keep the old ones).
3. **113 tree:** the flat black branch shapes on the lobby tree's left side (owner-tree-dark-branches.png) must look
   like the rest of the tree at close zoom.
4. **114 stall graffiti** stays on the stall door and swings with it.
5. **115 hall doors:** every screen-hall door's decoration dots swing with their door (today only the leftmost).
6. **116 billboards:** remove the stray vertical lines on "IT'S JUST BUSINESS" and "NOTHING BURGERS"; same look.
7. **117 remove the lobby standee** by the queue ropes (silhouette, "MIDNIGHT"): no hole, no baked shadow (like 98).

Deliverables in `roxy3d/three/p95a/`: for each item a before/after pair at the owner's framing (labeled), plus one
wide lobby still with Blizzard. Notes in `roxy3d/NOTES-95-owner-batch.md` (what changed, files, switches, open
points), a PROGRESS entry, `node --check` every changed `.js`, `node package/build.js --out cache/job95/...` passes.
Stop at 90% Codex weekly usage. End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
