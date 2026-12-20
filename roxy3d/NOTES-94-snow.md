# Lobby snowfall and road snow · Job 94 · 20 Dec 2026

Queue 105 and 108. Local `standby-astra94`, branch `astra/job94` from `48c52f0c`. Uncommitted for Claude's control-panel check, independent Opus review, merge and shipping.

## Review pictures

Open [the labeled gallery](three/p94a/index.html) in this worktree. The close middle panel crops the single ImageGen still. The other close views use the actual 4× camera at stage (295, 731). All page images are 1920 × 1080 with real chat, so people and passing traffic vary.

| Road | Fixed wide | Bus stop |
|---|---|---|
| 1. Today | [Original](three/p94a/01-today.png) | [4×](three/p94a/01b-today-curb.png) |
| 2. ImageGen draft | [Concept](three/p94a/02-imagegen.png) | Crop in gallery |
| 3. Built version | [Off](three/p94a/03-built-off.png) | [4×](three/p94a/03b-built-curb.png) |

| Weather → Snowfall | `morerain` | Picture |
|---|---|---|
| Follows the weather (default) | 5 | [Wide](three/p94a/04-weather.png) |
| Off | 0 | [Wide](three/p94a/03-built-off.png) |
| Light flurries | 1 | [Wide](three/p94a/05-light-flurries.png) |
| Steady snow | 2 | [Wide](three/p94a/06-steady-snow.png) |
| Big wet flakes | 3 | [Wide](three/p94a/07-big-wet-flakes.png) |
| Snowstorm | 4 | [Wide](three/p94a/08-snowstorm.png) · [4×](three/p94a/09-snowstorm-curb.png) |

Use `cinema-3d.html?everyone=1&morerain=4` for a storm on a fresh room. As before, a saved panel value takes precedence over URL defaults. Clearing the setting returns each screen to its URL. The shared choice travels through the existing lobby settings broadcast. Automatic weather keeps the original odds, clock, five mixes and per-screen random sequence. Individual flakes and gust phases are local.

## References and decisions

Started with Google Images for [types of snowfall](https://www.google.com/search?tbm=isch&q=types+of+snowfall), [heavy snow](https://www.google.com/search?tbm=isch&q=heavy+snow), [snowstorm city street night](https://www.google.com/search?tbm=isch&q=snowstorm+city+street+night) and [blizzard street lights](https://www.google.com/search?tbm=isch&q=blizzard+street+lights). Direct results were inaccessible and image search was rate limited. Used public footage frames and street references for the visual checks.

- [Isolated flurries](https://www.pexels.com/video/snow-falling-down-by-street-lamp-at-night-10225517/), [steady flakes under a lamp](https://www.pexels.com/video/snowy-night-street-scene-with-falling-snow-35502214/) and [street depth](https://www.pexels.com/video/blizzard-of-snow-in-a-deserted-road-6527125/) show how much dark space remains between the bright flakes.
- [Large flakes at night](https://www.youtube.com/watch?v=msE3MiiIH9s), [Manhattan snowfall](https://www.youtube.com/watch?v=eu3yNRPZfBI), [Toronto night walk](https://www.youtube.com/watch?v=INKxOh0S8hc) and [West Side blizzard](https://www.youtube.com/watch?v=YmLj6Hez_Ao) informed the range from soft large flakes to slanted tracks and reduced contrast behind the lamps.
- [Plowed street and wheel paths](https://npgallery.nps.gov/GetAsset/8ba6cc4e-990c-4c46-8ba0-f4ef5c04646b/#page=59), [dirty curb snow](https://trojmiasto.wyborcza.pl/trojmiasto/7%2C35612%2C32576979%2Clodowe-gory-na-miejscach-parkingowych-w-gdansku-mieszkancy.html) and [gritty slush](https://www.alamy.com/stock-photo/gritty-slush.html) suggested low broken strips between wet tracks and a darker crushed layer beneath cleaner tops. Kept the existing pavement marks and gaps at the stop and doors.

## Implementation and handoff

- `cinema-3d.html` changes the snow presets and mixing only. A fixed mode or Off interpolates over three seconds from the current mix, even mid-fade. Explicit `morerain=5` now selects the automatic cycle. `shared/settings.js` keeps the saved values and relabels snowfall, brightness and fall speed. Other legacy rain controls are outside this change.
- `shared/three-snow.js` uses one point batch, with drift, wind displacement, varying streak lengths and lamp tint. The street haze is one transparent depth-tested plane visible only during storms and fades. The cutaway mask follows the fixed isometric sightline. Free-camera angles can differ.
- `shared/three-model.js` uses the existing export's pile locations to build two indexed meshes once. Broader fractured banks and low slush replace scallops and 394 caps. `shared/three-lights.js` changes only the drift material. Shelter, dirty melt edges, reduced glitter, existing lamp spill and traffic shadows keep the snow grounded. The original ground-height lookup and asphalt remain intact. The draft's taller jagged peaks and golden pools are more pronounced than the built version. No Blender or art-pack changes.
- Documentation in `roxy3d/NOTES-94-snow.md` and `roxy3d/PROGRESS.md`. No new runtime files or force-adds. Keep `roxy3d/three/p94a/`, `cache/job94/` (QA helpers, previews, temporary copies and packages), server cache and the temporary local `WORKING-ON.md` claim out of Git. The supplied brief is unchanged.
- No speed tests. Storm raises the point range from 16,500 to 33,000 and increases overdraw. The grid uses more vertex storage than instanced caps. No full-screen pass or reduction in render resolution.

## Verification

- All four changed JS files passed `node --check`. The inline script parse, all 36 start/end pairs with interrupted fades, numeric panel settings, automatic advance and `git diff --check` passed. Two simultaneous lobby SSE listeners received matching changes and URL resets. One rendered Edge screen was checked at a time.
- Muted off-screen Edge with `everyone=1`, QA server 18781 and the public package's real relay on 18782. Initial cold baseline logged a 404 for the external logo and 502 for film data. Reused cached public film data and external artwork from QA 92. The replacement original and both final checks had no page or console errors. Existing shader compiler warnings on the original were outside the snow work. Cold external refresh remains unverified.
- A fresh packaged room reached 86 seated after a cut. Then tightened the projected mask at the right side and ticket wall and reduced relief on small chips. The final worktree run checked URL 4, every panel choice, interrupted storm fade, Off, reset and the cut. The lobby hid in the auditorium with 117 seated. Final lobby stills had 40–52 real chatters. A few chips by the stop remain pointed in the 4× view. Review those against the concept. The latest ZIP was verified against this worktree. The earlier package smoke preceded the last two visual adjustments.
- `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job94/final/DinkDonk-Cinema` passed with 373 world files. Used the public release as the relay and OBS template source because the default overlay directory was absent. ZIP SHA-256 `2845BE3FB34220B1D95CC8B93A08F3E41701A134F296094FB7D170C82828A8ED`. All five runtime files in the ZIP matched this checkout by SHA-256. Use the build under `final/` for review.
- QA server, relay and muted Edge closed. Ports clear. Weekly usage last checked at 10% used. No commit, deployment, live service or OBS change.

## Fix 1 · 20 Dec 2026

Applied all five points of [the independent Opus review](REVIEW-94-opus.md). This round supersedes the first build for review. [First build and fix 1 side by side](three/p94a/fix1.html) · [Wide road](three/p94a/03-built-off-fix1.png) · [Bus stop at 4×](three/p94a/03b-built-curb-fix1.png) · [Light flurries](three/p94a/05-light-flurries-fix1.png) · [Snowstorm](three/p94a/08-snowstorm-fix1.png) · [Snowstorm at 4×](three/p94a/09-snowstorm-curb-fix1.png)

1. Darkened the asphalt and separated the wet wheel paths around both traffic lanes. Local pools catch the lamp, shop and vehicle lights. Broke up an overly continuous amber reflection after the first capture. The decoded export has 4,451 small flecks. The new scatter retains 1,361 locations (69.4% fewer) away from the wheel paths.
2. Used two sizes of Voronoi cells to break the banks into broad blocks and smaller fractures. Smoothed the tops and seams in both axes.
3. Added a gray-brown road-facing gradient, darker compressed bottom band and stronger shading in the recesses.
4. Small curb chips use a rounded profile capped at 0.061 scene units before smoothing. They are exempt from the tall bank displacement. Checked both marked areas at 4×. The teeth have gone, and each sampled exposed vertex in those rectangles had at least one adjacent vertex at or above its height minus 0.02 scene units.
5. Replaced hexagonal flecks with uneven outlines and varied the width, offset and breaks of the slush strips. Storm streak lengths and angles now vary independently, with tapered tails and smaller drifting flakes among them. Increased the density and size of light flurries while keeping their slower fall.

### Checks and handoff

- Changed only the snow preset in `cinema-3d.html`, the geometry in `shared/three-model.js`, the street and bank shaders in `shared/three-lights.js`, and the point shader in `shared/three-snow.js`. The first round's `shared/settings.js` remains unchanged. Updated these notes and `roxy3d/PROGRESS.md`. Local only are the five suffixed stills, `fix1.html`, helpers and builds under `cache/job94/`, test server caches and the temporary work claim. No new runtime files or force-adds.
- All four job JS files passed `node --check`. The inline script parse, all 36 setting transitions with interruptions, automatic weather advance and diff checks passed. Decoded the GLB and checked finite positions and normals on the generated geometry. No change to the GLB, traffic paths, ground lookup, resolution or draw count. Cellular sampling is a one-time geometry cost. Storm point sprites can reach 64 pixels at close zoom. No speed tests.
- Muted headless Edge on 18781 with the real relay on 18782 and `everyone=1`. Reused the previous public film and artwork cache. One earlier screenshot timed out. The complete retry waited for reveal and captured five 1920 × 1080 frames with 40–45 real chatters. No console or page errors. Both close views use (295, 731) at 4×. The cut hid the lobby and reached 117 seated. QA processes closed and both ports clear.
- `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job94/fix1-final/DinkDonk-Cinema` passed, 373 world files. Final ZIP SHA-256 `8DDEE7D173401636F1B1D323EF922A6872048C699C96084B5E4CAE119D26A44A`. All five runtime files matched the tested worktree by SHA-256. The final run used the worktree. No separate extracted ZIP run.
- Ready for Claude's follow-up Opus review. The built banks retain smoother tops than the concept. Passing traffic changes the highlights between captures. No commit, merge or deployment.

## Fix 2 · 20 Dec 2026

Both items from the [Opus re-review of fix 1](REVIEW-94-opus.md) are ready for another look. [Wide road](three/p94a/03-built-off-fix2.png) · [Bus stop at 4×](three/p94a/03b-built-curb-fix2.png)

- In `shared/three-model.js` the local crest height now sets the scale of the grime band. Packed, tilted slabs of different lengths break up the smaller fragments. The existing snow footprint limits each slab, preserving the boarding and doorway gaps. The two previously marked chip areas still had zero isolated spikes in the geometry check.
- In `shared/three-lights.js` the compressed lower third is darker, with gray-brown spray higher on the road-facing sides and clean tops. The first close check exposed stretched grain on steep faces. The final shader samples the finer face grain there. The band is visible in the wide view and the larger slabs have much broader tops than in fix 1.
- The two files above are the only runtime edits this round. No new pass or draw call. One extra float per snow vertex carries the relative height. Documentation changes in these notes and `roxy3d/PROGRESS.md`. Keep the two stills, helpers under `cache/job94/`, test cache and temporary work claim local.
- Two short sequential checks, one muted headless Edge at a time, with real chat on 18781 and 18782. Used `everyone=1&fps=10&morerain=0` to keep load down at 1920 × 1080. The final stills had 55 real chatters at 1× and 4× (295, 731). No page or console errors. Reused the cached film data and artwork. Closed the browser and stopped the QA server and relay before packaging.
- All four job JS files passed `node --check`. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job94/fix2/DinkDonk-Cinema` passed with 373 world files. All five job runtime files in the ZIP matched the tested worktree by SHA-256. No extra ZIP launch, speed tests, commits or shipping. Claude's follow-up Opus review remains open.

## Fix 3 · 20 Dec 2026 · queue 110

[Owner reference](three/p94a/owner-road-closeup.webp) · [Same street detail](three/p94a/road-closeup-fix3.png) · [Bus stop at 4×](three/p94a/03b-built-curb-fix3.png)

- In `shared/three-lights.js`, the wide shot keeps the existing wet wheel tracks and warm light returns. On zoom, three scales of smoothly interpolated ground-space grain replace the elongated rectangular samples that broke up those reflections. Small pits and bright grains vary the wet surface independently of the broad pools. The fine sampling fades in between about 1.15× and 2.3×.
- In `shared/three-model.js`, lifted the dragged slush above the street and added an uneven shoulder around each of the 1,361 small chips. Kept their positions, outlines and wheel gaps. The shader measures height above the asphalt to soften and soil the contact edge separately for each size. The curb banks are unchanged.
- Geometry check passed with finite positions and normals. StreetDrifts increased from 40,591 to 65,089 triangles (+12,249 vertices and +24,498 triangles). CurbBanks stayed at 124,292. The extra geometry and zoomed shader work are unmeasured. No additional pass, draw call or texture.
- One short muted headless Edge run with real chat on 18781/18782 at 1920 × 1080, `everyone=1&fps=10&morerain=0`. The 4× view used the fix 2 center (295, 731) and showed 47 in the roster. Matched the owner's crop by the curb and slush pattern at about 3.52× (829, 988), captured at 856 × 399 without resizing. Falling snow was off to expose the road. Compared 1× against fix 2 and checked both close shots. No visible rectangular streaks, and the slush has rounded, shaded sides. No page or browser console errors. The server could not refresh dinkdonk.mov and used cached film data.
- Closed Edge and stopped both QA processes. Both JS files passed `node --check`. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job94/fix3/DinkDonk-Cinema` passed with 373 world files. Both JS files in the ZIP matched the worktree by SHA-256. No ZIP launch, speed tests, commits or deployment. Stills and QA helpers stay local. Ready for review.
