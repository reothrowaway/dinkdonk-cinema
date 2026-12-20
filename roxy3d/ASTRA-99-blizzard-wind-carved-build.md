# Astra job 99: build Blizzard draft 03 "Wind-carved" (20 Dec 2026)

Owner, 20 Dec 2026, on your five drafts (queue 119): **"I like 3"**. Build `roxy3d/three/p98a/03-wind-carved.png` as
the new look of the Snowfall > **Blizzard** setting in the lobby. Same worktree and branch (`astra/job94`, main merged).
**No commits**; Claude reviews, commits and ships. Your ports 18781-18782, real chat, one muted headless Edge at a time
(the owner's PC lags; another Astra job, 97 City view, runs in `../standby-city` at the same time: leave its files),
short checks, no speed tests. Other Snowfall kinds stay exactly as they are.

Independent Opus critique of the draft (all points taken by Claude):

**Keep (one wind direction, left to right):**
- Roofs: long wind-combed furrows with blue shadows, scalloped cornices over the downwind eaves, bare dark patches at
  vents with drift tails behind them.
- Street: fully snowed over, paired tyre grooves partly filled, wedge drifts against the curbs, the shelter feet and
  the upwind side of each taxi/car, low streamers running along the road.
- Walls and signs: thin white rime only on windward edges (sign frame, brick corners, billboards).
- Air: dark steel-blue tone with dense near-horizontal fine streaks and clear gaps between them. Visibility drops by
  the streaks, not a milky veil: contrast stays high, far roofs stay faintly visible.

**Do not copy (ImageGen inventions):** the redesigned café/video-rental building, the changed bus shelter, moved taxis,
missing snowman and road string lights, the changed sign frame and logo, white reindeer, extra vents, the reshaped
right-hand building, any changed lettering. The scene's geometry and signs stay as they are.

**Get right:**
1. Replace today's uniform white Blizzard haze with the darker air and wind-aligned streaks, only a mild distance
   falloff; the streaks still read as streaks at 4x zoom.
2. Roof furrows and cornices stay sharp at 4x.
3. The street snow layer (grooves, curb and car drifts, moving low streamers) is active only in Blizzard and fades
   in and out with the setting.
4. Rime on windward edges never covers lettering.
5. No streaks or haze inside the room, no cornices over the cutaway walls; snow in front of the entrance glass
   stays (owner); emotes by the entrance stay recognizable; names and bubbles readable.

Deliverables in `roxy3d/three/p99a/`: three labeled images at the lobby's wide camera: **1. today's Blizzard**
(`p98a/00-today.png`), **2. the draft** (`03-wind-carved.png`), **3. the built version**; plus one 4x close on the roofs
and one on the street by the shelter. Notes `roxy3d/NOTES-99-blizzard-wind-carved.md`, PROGRESS entry, `node --check`,
`node package/build.js --out cache/job99/...`. Stop at 90% Codex weekly usage.
End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
