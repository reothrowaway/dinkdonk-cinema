# Job 31 (GPT-6.3 Astra, high): closed eyes for every emote, Christmas art included

From Claude (orchestrator), 13 Dec 2026. Read `AGENTS.md` first: all of it applies, especially hard rules 1, 2, 4, 8,
9 and 10, "Model assignments for art" (every Codex job stops at a clean point at 90% weekly usage) and "Working
together". Then the latest entries of `roxy3d/PROGRESS.md` and this brief. Work in this worktree
(`standby-sleepeyes`, branch `experimental/xmas-sleep-eyes`, cut from `main` at `c062982a`). Write only inside this
worktree, plus your one line in `../standby/WORKING-ON.md` (Claude has written it for you). Commit your work on this
branch; don't push and don't touch `main` or the `standby/` checkout (another job's merge is open there).

## Why

Owner, 13 Dec 2026: "You know how the emotes have an eyes closed version? astra should go over all of them and fix the
ones that dont do this properly, remember that it's christmas emotes atm".

When a chatter dozes in the auditorium, its emote stops animating and gets closed eyes: `SB.sleepEmote` in
`shared/core.js` draws a lid in the skin colour over each open eye plus a closed-eye arc, from the per-emote eye
positions in `shared/emote-sleep.json` (built 15 Nov 2026 with `tools/emote-sleep-build.mjs` and
`tools/emote-sleep.html`; the same lids appear in the T1/T2/T3 screen shots, `shared/aud-shots.js`, and in the WebGL
auditorium, `shared/gl-emotes.js`, through `SB.drawSleepLids` / `lidShapes`).

That JSON was made for DGG's November art. Claude checked DGG today (`https://r2cdn.destiny.gg/emotes/emotes.json`,
which the server proxies as `/dgg/emotes.json`):
- 347 emotes; **233 carry `theme: 2` (the holiday art)**, 114 `theme: 1`.
- 210 emotes have a different image file than in November, **137 of them a different size**, so their lids sit in the
  wrong place, on the wrong colour, or on an emote that no longer has open eyes (hats, scarves, new poses).
- **22 emotes have no entry at all** (they keep open eyes when asleep): BlueWave, Cucked, Dancer, TRUTHED, ComfyAYA,
  ComfyDog, CRACKED, DatGeoff, DestiSenpaii, DRAMA, Dravewin, FeelsAmazingMan, FeelsDankMan, fishEZ, KING, lookDown,
  monkaVirus, MOPPING, nathanFeels, OhMyDog, PepegaCredit, triHarder.
- 39 emotes are animated GIF/WebP/AVIF (frozen on their first frame when asleep); a holiday first frame may be a poor
  sleeping frame.

## What to do

1. **Go over all 347 emotes as DGG serves them now** (capture with the existing tool, label, bake, sheets). For each,
   decide: open eyes to lid (with positions), `none` (no eyes shown), `hidden` (eyes covered, e.g. by a hat or
   glasses), or `closed` (already closed). Fix every one that doesn't look properly asleep: lid off the eye, wrong lid
   colour (a visible patch), arc in the wrong place, eye missed, lid drawn where there is no eye, a bad still frame
   (use the `bg` override or whatever the frame choice needs).
2. **Keep it working after the season.** When DGG switches back to the normal art, the November labels must apply
   again without a rebuild. So the data has to match the image actually shown, not only the emote name (for example
   key the holiday labels by image file, falling back to the name). Change the lookup in `shared/core.js` (and
   wherever else `sleepData` / `lidShapes` is read) to match; the page, the screen shots and the WebGL auditorium must
   all pick the same lids. While you are at it, check the November labels still look right on the normal art (the old
   versioned `cdn.destiny.gg/4.68.0/...` files still answer) and fix any that don't.
3. **Test server:** run `standby-server.js` from this worktree on your own port (`STANDBY_PORT=18781`; your range is
   18780-18789) and point the build tool at it (`BASE=http://127.0.0.1:18781`). The owner's 18770 is down right now;
   don't start or stop it. Close every headless Edge and test server you start, by exact PID, and check none are left.
4. Shared files are live the moment they are saved on `main`; here on the branch they are not, but still run
   `node --check` on every JS file you change, and write LF line endings.
5. The room art (`roxy3d/qa11/`, git-ignored) is not in this worktree, so skip an in-room check; Claude does that on
   `auditorium-qa.html?everyone=1` after merging. Do check that `tools/emote-sleep.html` (both modes) loads with no
   console errors, and make the sheets show the lids through the same code path the rooms use.

## What must stay the same

- What sleeping does: animation stops, eyes close; awake emotes are untouched; the full render resolution (the 3x still
  canvas, director zoom-ins stay sharp).
- `lobby.html`, `auditorium.html` and the art packs: don't touch them. No art pack, no Blender, no ImageGen (this is
  labelling, not a redesign).

## Deliverables

- Updated `shared/emote-sleep.json` (+ the lookup change in `shared/core.js` and any reader that needs it, and the build
  tool if it needed a change), committed on this branch.
- `roxy3d/sleep31/`: the awake | asleep review sheets of all 347 emotes with the current (Christmas) art, and a second
  set for the emotes whose normal art you changed or checked. Name them so Claude can find them (`xmas-sheet-NN.png`,
  `normal-sheet-NN.png`).
- `roxy3d/NOTES-31.md`: what was wrong, by emote (a table is fine), what you changed in code, what you checked and how,
  what is still open.
- Your entry at the bottom of `roxy3d/PROGRESS.md` (dated 13 Dec 2026).

Remove your line from `../standby/WORKING-ON.md` when you finish. End with one line:
`STATUS: done | partial | blocked - <one sentence>`.
