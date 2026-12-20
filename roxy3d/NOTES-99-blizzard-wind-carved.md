# Job 99 · Wind-carved Blizzard · 20 Dec 2026

[Compare the five stills](three/p99a/index.html) · [Queue 119](QUEUE-owner.md) · [Build brief](ASTRA-99-blizzard-wind-carved-build.md) · [Draft references](NOTES-98-blizzard-drafts.md#photo-references)

## Wide camera

1. [Today’s Blizzard](three/p99a/01-today.png) · Live reference from job 98.
2. [Selected draft](three/p99a/02-draft.png) · The owner's choice, ImageGen 03.
3. [Built version](three/p99a/03-built.png) · Lobby, real DGG chat, Blizzard selected.

## Director zooms

4. [Roof and billboard at 4×](three/p99a/04-roofs.png) · Look at the vent bases, snow tails, long furrows and the left frame edge.
5. [Shelter and road at 4×](three/p99a/05-shelter.png) · Look at the drifts against the posts and the interrupted wheel grooves.

The gallery labels all five pictures. The first two retain the original PNGs byte for byte, including the old capture label. The draft is 1672 × 941. The page captures are 1920 × 1080. Traffic and chat advance between shots.

## What changed

I took the four parts of the Opus critique. Left-to-right wind ties them together.

- **Air.** In `shared/three-snow.js`, thin instanced strips travel through a seeded outdoor volume. The strips use the camera projection and remain elongated at 4×. The world position of each particle determines whether it is outdoors. The upper flow clears the cutaway, with foreground snow still crossing the view through the entrance glass. A light steel-blue distance tint replaces the whiteout. `shared/three-crowd.js` limits the tint on the front walk to 7.5%. Names and bubbles keep their own passes.
- **Roofs.** `shared/three-materials.js` and `shared/three-winter.js` share the snow shader. Long blue troughs carry finer comb lines, with dark scoured spots and tapered deposits by existing vents. The exposed shelter lip extends on the downwind end. The garland cornices grow vertically inside their original footprint. The marquee snow follows the existing fade.
- **Street.** The raised road snow uses the scene's lane centers, existing shelter supports and the live positions of up to eight vehicles. The road receives the existing lamp and vehicle lighting. The packed tracks, wedges and moving powder appear only during Blizzard. The original wet street and walk heights stay intact. `shared/three-lights.js` covers exposed plow bank faces with fresh snow. `shared/three-model.js` passes the shared Blizzard weight and traffic lighting to the snow.
- **Rime.** Thin, irregular frost is confined to the windward outside edges of the billboard frames, cinema sign and brick corners. The original logo, sign lettering, café, rental shop, shelter, vehicles, snowman, strings of lights, reindeer and adjacent buildings remain in the scene.

The street snow is a visual approximation. Vehicle wedges follow moving traffic, and the tracks fill procedurally. There is no persistent simulation of tire history. The road grid is allocated on first use and hidden at zero weight. No new art files are required by the package.

## Checks and handoff

- One muted headless Edge at a time on 18781 with the real relay on 18782, `?everyone=1`. The final run showed 55 on the lobby roster. No browser console errors, page exceptions or HTTP errors were reported. The temporary capture page pinned the camera while chat and vehicles ran normally.
- Inspected the wide view and both 4× stills. Also checked the entrance at 4× with the marquee cleared. The upper room and right-hand posters stayed clear. Foreground streaks remained visible over the entrance carpet. At close zoom a passing gust can cross a sign or emote, and rime stays on the frames. Some vehicle wedges have a pointed crest at 4×.
- Changed from Blizzard to Snowstorm and back through the normal fade. Sampled Blizzard weights of 1, 0.786, 0 and 1. The road stayed visible during the fade and hid at zero. Checked light, steady, wet, Snowstorm, automatic and off separately. Each had weight zero and the Blizzard road hidden. These were state checks, not pixel comparisons of the six presets.
- `node --check` passed on all six changed modules. `git diff --check` passed. Built with `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job99/DinkDonk-Cinema`. All 373 art files passed. The six scripts in the 578 MB ZIP matched the working files by SHA-256. Checked the five gallery links, image dimensions and reference hashes.
- Edge closed, the temporary page was removed and both assigned listeners stopped. No speed tests, OBS, flight, release smoke test, commit or deployment. Ready for independent review on `astra/job94` at `e860ffb6`.

## Fix 1 · 20 Dec 2026

[Compare the revised build with the original and the draft](three/p99a/index-fix1.html) · [Wide](three/p99a/03-built-fix1.png) · [Roof 4×](three/p99a/04-roofs-fix1.png) · [Shelter 4×](three/p99a/05-shelter-fix1.png)

Took all four Opus points in `shared/three-snow.js`. The first build and its gallery remain available above.

- **Wakes and drifts.** Rounded the upwind bumper and tire footprints. Their highest point sets the combined height, so the two crests cannot stack into a spike. The raised portion scatters cool white-gray light. Loose powder is two soft, animated translucent patches per vehicle with no depth writes. Warm pools still reach the road in front of headlights.
- **Roof.** Added narrow, irregular crests with adjacent blue shadow grooves across the broad drifts. Exposed wider patches of dark roof around the existing vents. The two vent bases at the left and upper center of the close-up have separate tapering tails to the right.
- **Air.** Reduced the source count from 66,000 to 51,480. A second selection gradually thins the higher flakes. A calculation on the initial seeded field gives about 31% less weighted streak density overall and 35% less in the upper layer, before depth and wind modulation. These numbers describe the distribution, not a count of visible pixels. The gaps open more over the roofs. The glass, cutaway and indoor exclusion rules are unchanged.
- **Billboard.** Replaced the speckled rime with a continuous white leading edge that softens across the side of the leg. The width varies slowly with height. The frost stops before the printed face.

### Fix 1 checks

- Used the same wide and 4× framing as the first build. One muted headless Edge at a time, real DGG relay on 18782, QA page on 18781 with `?everyone=1`. The lobby roster showed 55. Checked the normal Blizzard fade to Snowstorm and back. The road and its powder stayed active through the partial fade, hid at zero and returned at full weight. No page, HTTP or browser console errors reported.
- The shelter capture caught a sedan and a bus. The snow at the sedan’s rear is translucent and rounded. The headlights still cast a warm pool on the road ahead. Vehicle positions differ from the original because traffic ran normally.
- All three new captures opened at 1920 × 1080. All five gallery image links resolved. `node --check` passed on all six job modules. `git diff --check` passed. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job99/fix1/DinkDonk-Cinema` verified 373 art files and produced a 578 MB ZIP. The six packaged scripts matched the working files by SHA-256.
- Edge closed, the temporary page was removed and both assigned ports were clear after stopping the QA server and relay. No speed tests, flight, OBS, commit or deployment. Ready for independent re-review.

## Fix 2 · 20 Dec 2026

[Draft and build side by side](three/p99a/side-by-side-fix2.png) · [Gallery](three/p99a/index-fix2.html) · [Wide](three/p99a/03-built-fix2.png) · [Roofs 4×](three/p99a/04-roofs-fix2.png) · [Shelter 4×](three/p99a/05-shelter-fix2.png)

I took all five review points. This round changes the Blizzard paths in `shared/three-snow.js`, `shared/three-materials.js`, `shared/three-lights.js` and `shared/three-winter.js`. No new art files or scene replacements.

- Raised the reflectance of snow on roofs, paving and plow banks. The windward crests catch white light. Blue shadow collects in the hollows and the partly filled tire grooves. The steel-blue air has less influence over bright deposits.
- Reduced the streak field from 51,480 to 30,888 instances, down 40% from fix 1. Doubled their length at a given size, speed and gust. Reduced the opacity and tapered each streak along the wind. Fine airborne powder breaks up the light over the distant buildings. The streak count is the source count before depth testing and thinning.
- Bent several scales of fine grooves along the same surface contour and tapered each narrow lip. Dark patches expose the vent bases. Each tail splits at the vent and narrows downwind.
- Swept the existing solid winter strips into scalloped overhangs with bright curled lips and shadow beneath. The marquee keeps its normal fade. Frost follows the exposed upper and windward frame edges in world space. Kept the original signs, bulbs and printed faces.
- Changed how the road scatters the headlights and reduced the height and area of the two soft white spray patches. Each patch has a maximum opacity of 0.15. The shallow raised snow still follows the moving tires and bumper.

### Stream-size judgment

I compared the 1920 × 1080 wide capture with draft 03 and checked both again at equal width side by side. I judge the weather a close match at stream size. The bright eaves, deep blue furrows, steel air and low road snow read together. The live room stays clear, and the sign and billboard frost stops at the frame. The draft has more irregular ice on the posts and a softer, more continuous drift on the far roofs. The build has more distinct individual flutes and a cleaner, thinner frame edge. I kept the original buildings, logo, snowman, strings of lights and moving traffic. The red sedan and bus in this frame replace the draft’s two taxis through normal traffic.

At 4× both exposed vent bases have trailing white ridges. The shelter shot catches the sedan in the near lane. The wake is white and low, with no brown plume or opaque layer over the car. I also clamped the minimum brightness of snow along the wheel grooves after spotting black flecks at 4×.

### Fix 2 checks

- One muted headless Edge at a time, QA server on 18781 and real DGG relay on 18782 with `?everyone=1`. The final lobby roster showed 55. No browser console errors, page exceptions or HTTP errors reported. Blizzard → Snowstorm → Blizzard showed weights 1, 0.788, 0 and 1. The snow road stayed visible through the fade, hid at zero and came back. Other presets were not separately recaptured this round.
- All three captures are 1920 × 1080. The comparison is 3850 × 1120 including labels. Verified the gallery links and matched the draft copy to `p98a/03-wind-carved.png` by SHA-256.
- All six job modules passed `node --check`. `git diff --check` passed. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job99/fix2/DinkDonk-Cinema` verified 373 art files and produced a 578 MB ZIP. All six packaged JS files matched the workspace by SHA-256.
- Edge closed, the temporary capture page was removed and the two QA listeners stopped. No speed tests, flight, OBS, commits or deployment. Ready for Claude’s independent re-review and shipping decision on `astra/job94`.

## Fix 3 · 20 Dec 2026

[Draft and build side by side](three/p99a/side-by-side-fix3.png) · [Gallery](three/p99a/index-fix3.html) · [Wide](three/p99a/03-built-fix3.png) · [Roofs 4×](three/p99a/04-roofs-fix3.png) · [Shelter 4×](three/p99a/05-shelter-fix3.png)

Took all four Opus points and Claude’s sidewalk correction. Changed `shared/three-snow.js`, `shared/three-materials.js`, `shared/three-winter.js` and `shared/three-crowd.js`. Kept the fix 2 road, plow banks and car wake code.

- Every roof now starts with the same white-gray snow. Removed the distance multiplier that cut the far roofs’ highlights to 21%. The shadows follow the carved hollows. The separate air pass still provides steel-blue distance falloff.
- The broad white curves in fix 2 were painted highlights on the roof. Removed that pattern. The airborne streaks are straight, narrower and closer to horizontal. The seeded field has 66,000 candidate streaks before the outdoor, depth and height checks. Width in world units varies from 0.009 to 0.021 with a minimum screen footprint and corresponding opacity compensation. Kept the gaps between gusts.
- Displaced the roof vertices with a continuous height field in world space. The fragment shader samples that same field to shade the slopes and add fine wind-combed cuts. The vent bases have dark scoured patches with split, tapered tails and a narrow shadow on the lee side.
- The billboard, cinema sign and wall cornices use matte shading. The billboard snow shares a continuous shade across the overlapping sections. Removed the extra frost pass on the upper lip that traced bright rings around them. Kept the leading edge frosted and lettering clear.
- The emote and accessory cards keep their Snowstorm colors and normal alpha. The Blizzard color mix still applies to scenery. Outdoor flakes can pass in front, and the normal arrival, departure, shelter occlusion and doorway behavior still apply.

### Fix 3 visual judgment

Compared the 1920 × 1080 camera view to draft 03 at stream size and at equal width side by side. I judge the snow treatment close. On the right and foreground roofs I followed the review’s request for bright white-gray coverage. Those areas are lighter than the corresponding dark blue expanses in the draft. The blue cuts read more distinctly, and the flying snow shows less against the bright roofs. The matte cornices are more regular than the draft’s torn edges. The warm room, lettering, snowman and actual building silhouettes remain intact.

At 4× the roof still shows two dark vent bases with tails running right and continuous matte snow on the billboard. Changed the shading at steep edges to keep the roof pattern from stretching down the sides. The shelter still caught a fully opaque green emote beside the post. The same walker is visible farther along the sidewalk in the wide still. Traffic and speech ran normally. No car crossed this crop during the final shelter capture.

### Fix 3 checks

- One muted headless Edge at a time, `?everyone=1`, real DGG relay on 18782 and QA server on 18781. The last run showed 55 on the lobby roster. No browser errors, exceptions or HTTP errors reported. Blizzard → Snowstorm → Blizzard showed weights 1, 0.790, 0 and 1. The road stayed visible through the fade, hid at zero and came back. Other presets were not separately captured in this round.
- All three new captures are 1920 × 1080. The comparison is 3850 × 1120 including labels. Verified the six gallery links and matched the draft copy to `p98a/03-wind-carved.png` by SHA-256.
- All six job modules passed `node --check`. `git diff --check` passed. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job99/fix3/DinkDonk-Cinema` verified 373 art files and produced a 578 MB ZIP. All six packaged JS files matched the workspace by SHA-256.
- Edge closed, the temporary page was removed and both assigned ports were clear after stopping the server and relay. No speed tests, flight, OBS, commits or deployment. Ready for independent re-review on `astra/job94`.

## Fix 4 · 20 Dec 2026

[Draft and build side by side](three/p99a/side-by-side-fix4.png) · [Gallery](three/p99a/index-fix4.html) · [Wide](three/p99a/03-built-fix4.png) · [Roofs 4×](three/p99a/04-roofs-fix4.png) · [Shelter 4×](three/p99a/05-shelter-fix4.png)

Took both review points. This round touched only the Blizzard streaks and exterior air in `shared/three-snow.js`. Kept the fix 3 surface shaders, geometry, frost, car wakes and crowd rendering.

- **Wind.** The same 66,000 candidate streaks now occupy a volume that reaches both foreground roofs. Removed the extra high-altitude thinning, tilted the streaks down to the right and gave each a bright leading grain and a fine straight trail. The minimum projected width gives a visible core at stream size. Physical width takes over at close zoom. Outdoor position, depth testing and cutaway clearance still gate the snow. The walk gets a lighter foreground layer so faces stay readable.
- **Air.** Added a darker steel-blue tint with more coverage toward the distant roofs. The lit frames and near eaves get less intervening air. The veil draws behind the emote cards. The interior mask and the existing feather at the glass are unchanged.

### Fix 4 comparison

I compared the wide frame at 1920 × 1080 and the equal-width side-by-side against `p98a/03-wind-carved.png`. My judgment is that the air now reads as a dense left-to-right blizzard at stream size, close to the selected draft. Streaks reach the foreground corners and remain separate over the dark sky. The build has sharper individual streaks and a slightly lighter foreground roof than the draft. The 4× roof view retains the vent tails and matte billboard cap. The shelter view shows the taxi, bus and full-color sidewalk emotes. Traffic, chat and the live buildings differ from the generated scene.

Compared with `03-built-fix3.png`, the five exterior snow samples averaged 16.4% darker, with a larger blue-minus-red difference in all five. I sampled every third pixel in the same rectangles in both wide PNGs and compared mean display luma (0.2126 R + 0.7152 G + 0.0722 B). This is a still comparison. Moving streaks, people and traffic vary between frames.

| Wide sample | Pixels, top left to bottom right | Change |
| --- | --- | ---: |
| West roof | (110, 125) to (365, 227) | −19.6% |
| Far right roof | (1710, 181) to (1912, 439) | −19.3% |
| Lower right roof | (1660, 846) to (1900, 912) | −13.8% |
| Foreground roof | (10, 970) to (260, 1070) | −13.6% |
| Street | (40, 687) to (201, 761) | −15.8% |
| Interior control | (678, 282) to (876, 411) | under 0.1% |
| Interior control | (924, 189) to (1112, 301) | −0.1% |

### Fix 4 checks

- One muted headless Edge at a time, `?everyone=1`, real DGG relay on 18782 and QA server on 18781. The final roster showed 55. No browser errors, exceptions or HTTP errors reported. Blizzard → Snowstorm → Blizzard showed weights 1, 0.787, 0 and 1. The snow road hid at zero and came back. Other presets were not separately captured this round.
- All three captures are 1920 × 1080. The comparison is 3850 × 1120 including labels. Verified all six gallery links, the reference SHA-256 and the air-only diff against the pre-round copy.
- All six job modules passed `node --check`. `git diff --check` passed. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job99/fix4/DinkDonk-Cinema` verified 373 art files and produced a 578 MB ZIP. The six packaged JS files matched the workspace by SHA-256.
- Edge closed, the temporary capture page was removed and both assigned ports were clear after stopping the server and relay. No speed tests, flight, OBS, commits or deployment. Ready for independent re-review on `astra/job94`.

## Fix 5 · 20 Dec 2026

[Draft and build side by side](three/p99a/side-by-side-fix5.png) · [Gallery](three/p99a/index-fix5.html) · [Wide](three/p99a/03-built-fix5.png) · [Roofs 4×](three/p99a/04-roofs-fix5.png) · [Shelter 4×](three/p99a/05-shelter-fix5.png)

Only the Blizzard air and frost pass in `shared/three-snow.js` changed this round. More of the underlying scene comes through the veil. The exposed roofs and street catch bluer light. Behind the DINK DONK truss, blue was already above target, so I reduced the red cast there and kept blue close to the reference. The west roof gets 1,152 additional seed positions, each driving two straight streaks in the same wind. Their strength tapers off at the edges. Other snow modes retain the previous particle set.

The frost follows the narrow exposed top rails of DINK DONK and both billboards above the artwork. At 4× the white edge is visible under the cap, clear of the type. The stream-size comparison shows a cooler exterior around the warm lobby. The real scene retains its own traffic, lettering and chat. No edits to surfaces, cornices, room, lighting or emote rendering.

### Fix 5 measurements

The handoff supplied means without crop coordinates. Before capturing fix 5 I reconstructed these rectangles from the draft and fix 4. They reproduce all 24 rounded reference values. Bounds are percentages in left, top, right, bottom order, floored at each image's native size with right and bottom exclusive. RGB is the mean of all pixels per channel on the 0–255 scale. Contrast uses the population standard deviation of display luma (0.2126 R + 0.7152 G + 0.0722 B).

| Exterior | Bounds (%) | Draft RGB | Fix 4 RGB | Fix 5 RGB | Luma SD, draft / 4 / 5 |
|---|---|---|---|---|---|
| Top-right roofs | 82, 2, 98, 26 | 79, 101, 132 | 93, 108, 135 | 81.44, 101.61, 133.10 | 42.5 / 38.4 / 40.5 |
| Right roofs | 78, 70, 99, 95 | 88, 110, 143 | 86, 100, 124 | 87.54, 108.61, 141.60 | 45.0 / 48.3 / 51.6 |
| Lower-left street | 2, 70, 30, 95 | 109, 128, 158 | 105, 120, 142 | 110.47, 129.67, 159.40 | 43.9 / 38.7 / 41.8 |
| Upper-left roofs | 2, 5, 25, 25 | 98, 120, 152 | 95, 111, 136 | 97.78, 118.40, 152.07 | 49.2 / 41.6 / 45.5 |

The largest difference from the supplied targets is 2.44 levels in top-right red, down 11.58 levels from fix 4. Across 29 plausible rectangles matching the original rounded readings, no channel missed by more than 3.1 levels. Equal-weight mean luma SD went from 41.75 to 44.85 (+7.5%, draft 45.15). The right roofs already had more contrast than the draft. I kept the overall result close to the draft. These are single frames with moving traffic, chat and snow. Both fix 4 interior control crops showed less than 0.10 level mean absolute change per channel.

### Fix 5 checks

- One muted headless Edge at a time with `?everyone=1` and real DGG, roster 55. No reported browser exceptions, console errors or HTTP errors. Blizzard → Snowstorm → Blizzard weights went from 1 through 0.790 to 0 and back to 1. Snow cover hid and returned. No walker occupied the shelter target during the final close-up.
- Verified three 1920 × 1080 captures, the 3850 × 1120 comparison, all six gallery links and the draft hash. Inspected the comparison at stream size and the roof and shelter details.
- All six job modules passed `node --check` and `git diff --check` passed. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job99/fix5/DinkDonk-Cinema` verified 373 art files and produced a 578 MB ZIP. All six packaged JS hashes matched the workspace.
- Edge closed, temporary capture page removed, QA server and relay stopped and ports 18781–18782 clear. No speed tests, commits or deployment.
