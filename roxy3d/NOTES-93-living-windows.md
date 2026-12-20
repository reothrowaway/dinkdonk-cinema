# Job 93 · Living windows · 20 Dec 2026

Queue 100, approved [Job 92 design and references](NOTES-92-standee-and-windows.md). Built in `standby-astra92` on `astra/job92` at `0aea392469087a0a1be65766e6b8ef520c89a700`. Local and unstaged for Claude. No commit, deployment, paid render or speed tests.

## Pictures

1. [Today, window events off](three/p93a/01-today.png)
2. [Approved draft, unchanged](three/p93a/02-approved-draft.png)
3. [Fix 1, simultaneous preview](three/p93a/03-built-fix1.png) · [West block at 1×](three/p93a/03-west-1x-fix1.png) · [Bottom-right windows at 1×](three/p93a/03-bottom-right-1x-fix1.png)
4. [Fix 1, walker and cat at 5×](three/p93a/04-close-fix1.png)
5. [Fix 1, normal play after ten minutes](three/p93a/05-normal-fix1.png)

The wide captures use the native 1920 × 1080 camera. The design is the original 1280 × 720 still. Labels are for QA only.

## Fix 1 · 20 Dec 2026

The [independent Opus review](REVIEW-93-opus.md) of [03](three/p93a/03-built.png), [04](three/p93a/04-close.png) and [05](three/p93a/05-normal.png) passed with fixes. The original stills are unchanged.

1. Increased the warm backlight behind the walker and cat and varied it across the fabric folds. The TV now swings further between cyan and blue-violet. Pane dimensions are unchanged.
2. Moved the party from east-047 to east-057, one floor higher and about 54 pixels farther from the bottom edge. The heads move below the existing blinds. Increased the color separation and sped up the main sweep from 1.1 to 3.2 radians per second. Moved the smoker slightly inward behind the same glass. The ember has a soft orange halo and a 3 × 2 pixel hot core at the preview peak.
3. The gray squares were flat D3 lampshades on top of the original glazing. At load, `shared/three-lights.js` drops eight triangles in `doors-15-solid`, covering the two reported shades and their counterparts on the TV and smoker panes. The GLB is unchanged.
4. In `shared/three-windows.js`, a five-sample mask softens the passing shadow through the drape. The shadow is dark brown so the frame stays darker.

Kept points 5 and 6. The reveals, mullions, snow, garland and camera projection stay in place. The scheduling code is byte-identical to the first build. Only the party pane ID changed in the list of visits. The atlas and manifest did not change in this pass.

Both crops match every pixel of the updated 03. The west crop starts at (48, 216) and measures 260 × 288. The bottom-right crop starts at (1560, 882) and measures 360 × 198. No scaling or sharpening. The stills show a single moment of each effect. Motion remains outside the independent still review.

## What plays

- The six L9 apartment switches keep their shader slots and 1.8 s fades. One clock replaces the six hidden page switches. It uses the settings server time with the local clock as a fallback, the shared room key on the web and a common seed in the single local room. Each lamp changes every 6–18 minutes. A screen joining mid-fade derives the same starting level and elapsed time.
- An absolute 108 s slot selects at most one moving scene across the street. Jitter leaves quiet gaps. The order varies within groups of three so each pane gets a long rest. The TV changes color independently. Its original scenery sheet runs only until the replacement atlas loads. The sign dips and the binoculars above the TV keep their existing controls.
- The west apartments have the walker behind the drape, the cat with a twitching tail, shifting curtains and intermittent bulbs. The TV stays in the existing bottom-right bay, one bay right of the sketch. On the right, the party is above the blue front pane, the neighboring curtain moves and the smoker uses the visible side bay. The ember brightens on three unevenly spaced draws. The right edge of the frame and the mullions limit the detail at stream size.
- The café gets a passing worker and CABGE a flickering light. The noodle-shop glass had only 15 of 1,656 projected samples clear of the static geometry. Its cue moved to an apartment. Seven tiny B95 panes get switches only. The P8B panes are behind the roof and sign. A local projection check against the lobby GLB replaced three occluded skyline choices and found exposed samples on all 24 selected panes.
- [Blender source](three/p93a/windows.blend) and [generator](three/p93a/paint.py) are editable locally. Blender 5.2.3 Cycles rendered the orthographic silhouettes, curtain folds and light fields together into a [480 × 480 RGBA atlas](three/p93a/panes.png). The PNG is 214,986 bytes and the texture is 900 KiB without mipmaps. The lobby camera projects one indexed mesh inside the glass reveals. Existing geometry masks it in depth. Offscreen panes are skipped. The mesh hides when no active pane is in view, during the flight and in the auditorium. No new scene lights, GLB changes or resolution changes.

## Reproduce

Use the lobby with `?everyone=1`. Append a switch with `&`.

| Switch | Result |
|---|---|
| `life=0` | L9 off, even with a preview specified |
| `lifetest=1` | Alignment check with all switches changed and the old six-second sign test |
| `lifetest=all` | Fixed wide composition for picture 3 |
| `lifetest=cat&pane=west-013&at=3` | Pin three seconds into the cat pose |
| `lifetest=walk&pane=west-023&at=6.4` | Walker clear of the vertical frame |
| `lifetest=smoker&pane=east-076&at=3` | Bright ember |
| `lifetest=party&pane=east-057&at=5.7` | Party lights |
| `lifetest=curtain&pane=east-048&at=1` | Moving fabric sampled at one second |
| `lifetest=bulb&pane=cabge&at=2.1` | Brief dip |

Other effect names are `tv`, `warm` and `dark`. The glass table in `shared/three-windows.js` lists IDs. Remove the preview parameters for live scheduling.

## Integration and checks

- Runtime changes are `cinema-3d.html`, `shared/three-lights.js`, new `shared/three-windows.js`, `package/cinema-release.js`, `package/art.js` and `package/three-v1.sha256`. **Force-add only `roxy3d/three/p93a/panes.png` from the ignored art folder.** The source blend, paint script, QA scripts, pictures and logs stay local. Keep this note and the Job 93 entry in `PROGRESS.md`.
- The atlas SHA-256 is `7ae33b86f9720fc4a0503535315cb36726be3931ec846d9078ed78a50b5e1bad`. The manifest now has 373 files. The old 372 count in the repository overview predates this addition.
- `node --check` passed on all four changed JavaScript files. The local scheduler check sampled a day at one-second intervals in three seeds, including fresh joins. All twelve locations appeared with no overlap. Observed gaps were 37–119 s, repeat visits 1,060–1,532 s apart and lamp holds 374–1,075 s.
- `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job93/DinkDonk-Cinema` made a 578 MB ZIP. The extracted page, both modules and atlas matched the worktree by SHA-256. The local `web/build.js` build under `cache/job93/web` also matched both modules and the atlas. Neither build was published.
- Muted offscreen Edge on 18781 and the package's real relay on 18782. A first preview exposed a lost searchlight easing callback. Restored it before the clean checks. Two separate browser contexts ran the window controller at seven common timestamps, one on the real page and one in an isolated module harness. The levels and attributes matched, including a fresh join. A different seed changed the result. The cat pin, six-switch test and master off switch passed.
- The first extracted ZIP supplied the original pictures 3–5. The wide preview made one window draw per rendered frame. The batch hid at 5× over the center, on departure and in the auditorium, then returned in the lobby. Normal play ran 605 s after reveal to picture 5 with 38 real chatters at capture. This was a quiet gap with the TV and changed lights. The fresh room reached 117 seated after starting the flight and cutting to the auditorium. Zero browser console or page errors in the ZIP run. Test processes stopped and both ports clear.
- Rebuilt the ZIP and the local web edition under `cache/job93/fix1/`. The extracted page, both modules and atlas matched the worktree by SHA-256. The web modules and atlas also matched. All four JS syntax checks passed again. The new ZIP supplied the fix1 preview and close shot, with one window draw at wide and none at 5× over the lobby center.
- The fix1 ZIP passed `life=0`, two-client, fresh-join and pinned-preview checks. The unpinned still came 605 s after reveal with 32 real chatters, changed lamps and a violet TV during a quiet gap. The batch hid on departure and after the cut to the auditorium with 117 seated, then reappeared on return. No browser console or page errors. The server still used cached film data during refresh failures. Both QA ports were clear after shutdown.

## Open for review

- The film refresh at dinkdonk.mov failed on the test server. An early cold load also missed an external image. QA used cached public film data and images including the archived poll logo. Live film refresh and cold CDN access remain unverified. Chat was real throughout.
- The first Opus review is complete. The revised stills and 1× crops are ready for a second look by Claude. The local Claude CLI still reports it is signed out.
