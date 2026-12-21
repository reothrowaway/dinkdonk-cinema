# Job 96 · Auditorium panel shimmer · 20 Dec 2026

[Queue 118](QUEUE-owner.md) · [Owner screenshot](three/p94a/owner-aud-wall-lines.png) · `astra/job94` at `8c5260c1`

## Fix 1 · 20 Dec 2026

Both Opus points taken. In `shared/three-post.js` the projected grooves now have a deeper shadow, particularly around five to six pixels per panel. A small lift on the flat faces preserves the wall brightness. The original 60–280 ms return is superseded by a one-second blend with zero velocity and acceleration at both ends. The fade blends two shaded results in square-root light space. Each keeps its own fixed shadow normal and sampling radius. Only the settling wall evaluates both contact shadows. Full render resolution and the original stationary shading remain in place.

### Real camera stops

The QA helper let `DD_AUD.camera` accept a destination in the test browser. The auditorium's normal timed camera handled the interpolation, projection and final lock. No production camera changes. The horizontal pan went from (690, 315) to (510, 315) at 1.92×. The zoom held that center from 1.92× to 3.84×. The filenames use nominal times. The table gives observed times after arrival.

| Stage | Pan | Zoom |
|---|---|---|
| Moving | [12](three/p96a/12-pan-moving-fix1.png) · 1.92× | [19](three/p96a/19-zoom-moving-fix1.png) · 3.69× |
| First frame at destination | [13](three/p96a/13-pan-stop-fix1.png) · 0 ms | [20](three/p96a/20-zoom-stop-fix1.png) · 0 ms |
| About 0.2 s | [14](three/p96a/14-pan-200ms-fix1.png) · 232 ms | [21](three/p96a/21-zoom-200ms-fix1.png) · 185 ms |
| About 0.4 s | [15](three/p96a/15-pan-400ms-fix1.png) · 423 ms | [22](three/p96a/22-zoom-400ms-fix1.png) · 420 ms |
| About 0.6 s | [16](three/p96a/16-pan-600ms-fix1.png) · 609 ms | [23](three/p96a/23-zoom-600ms-fix1.png) · 614 ms |
| About 0.8 s | [17](three/p96a/17-pan-800ms-fix1.png) · 803 ms | [24](three/p96a/24-zoom-800ms-fix1.png) · 800 ms |
| Settled | [18](three/p96a/18-pan-rest-fix1.png) · 1121 ms | [25](three/p96a/25-zoom-rest-fix1.png) · 1129 ms |

For each stop, compared the first frame at the destination, still at full motion filtering, with the settled frame. In the 1060 × 730 crops the wall rectangles were (416, 321, 78, 72) and (195, 253, 182, 120), just left of the sconce. Averaged luma down each column. The strongest adjacent-column edge retained **42%** of its final contrast on the pan (25.19 / 59.52) and **52%** on the zoom (35.45 / 67.95). Across the whole patch the 5th–95th percentile span after removing the lamp gradient retained 65% and 73% respectively. The lines stay visible. Over 26 consecutive samples per stop, mean absolute luma error to the settled image decreased monotonically to zero. The largest mean absolute frame step was 0.58 / 255 on the pan and 0.55 / 255 on the zoom. No visible pop.

### Repeat of the first comparison

- [Wide rest](three/p96a/01-rest-wide-fix1.png) · [4× rest](three/p96a/11-rest-close-fix1.png)
- 1.055× [02](three/p96a/02-wide-fix1.png) · [03](three/p96a/03-wide-fix1.png) · [04](three/p96a/04-wide-fix1.png)
- 1.92× [05](three/p96a/05-medium-fix1.png) · [06](three/p96a/06-medium-fix1.png) · [07](three/p96a/07-medium-fix1.png)
- 3.84× [08](three/p96a/08-close-fix1.png) · [09](three/p96a/09-close-fix1.png) · [10](three/p96a/10-close-fix1.png)

Repeated the subpixel checks below. The one-pixel aligned luma differences were 0.11, 0.08 and 0.13 at wide, medium and close. Half-pixel differences were 2.05, 2.30 and 1.64. The medium contrast span rose from 23.58 to 30.11 and close from 39.91 to 42.98. Comparing the original rest views to fix 1, the wide wall crop matched and the peak close luma difference was 0.6 / 255.

One muted headless Edge at 1920 × 1080 with `everyone=1&fps=20&room=aud&bridge=0`, 120 real auditorium figures, ports 18781 and 18782. No page or console errors. The server logged a failed film refresh. Lights up only. No OBS, speed tests, flight or separate ZIP launch. `node --check shared/three-post.js`, `git diff --check` and `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job96/fix1/DinkDonk-Cinema` passed. The 373-file world built and the script in the ZIP matched by SHA-256. QA processes closed. No commit or deployment.

## Initial camera move

One repeatable move starts at the wide view and ends at 4× on the wall behind the garland. The camera moves through three zoom levels with short horizontal pans. Each triple samples a half-pixel and a full pixel of screen travel relative to its first frame. Compare the vertical seams by the warm sconce just left of center. Frame 01 is the full page. The remaining frames are native pixel crops from the 1920 × 1080 canvas. The helper supplied camera coordinates through the hall's existing state reader. It left the lights, real chat, movement of the audience and rendering intact.

| Frame | Camera | Baseline | Updated |
|---|---|---|---|
| 01 | 1× rest | [Before](three/p96a/01-rest-wide-before.png) | [After](three/p96a/01-rest-wide-after.png) |
| 02 | 1.055×, +0 px | [Before](three/p96a/02-wide-before.png) | [After](three/p96a/02-wide-after.png) |
| 03 | 1.055×, +0.5 px | [Before](three/p96a/03-wide-before.png) | [After](three/p96a/03-wide-after.png) |
| 04 | 1.055×, +1 px | [Before](three/p96a/04-wide-before.png) | [After](three/p96a/04-wide-after.png) |
| 05 | 1.92×, +0 px | [Before](three/p96a/05-medium-before.png) | [After](three/p96a/05-medium-after.png) |
| 06 | 1.92×, +0.5 px | [Before](three/p96a/06-medium-before.png) | [After](three/p96a/06-medium-after.png) |
| 07 | 1.92×, +1 px | [Before](three/p96a/07-medium-before.png) | [After](three/p96a/07-medium-after.png) |
| 08 | 3.84×, +0 px | [Before](three/p96a/08-close-before.png) | [After](three/p96a/08-close-after.png) |
| 09 | 3.84×, +0.5 px | [Before](three/p96a/09-close-before.png) | [After](three/p96a/09-close-after.png) |
| 10 | 3.84×, +1 px | [Before](three/p96a/10-close-before.png) | [After](three/p96a/10-close-after.png) |
| 11 | 4× rest | [Before](three/p96a/11-rest-close-before.png) | [After](three/p96a/11-rest-close-after.png) |

## Initial cause and change

The current 3D auditorium renders the same GLB at rest and in motion. The side wall has 210 beveled cloth panels over 14.9 room units. At 1× their pitch is about three pixels. A single pixel of camera travel changes which bevel falls into a 2 × 2 block used for the contact shadow normal. Even after aligning the pictures, the same groove could go from bright to dark.

Only `shared/three-post.js` changed. The auditorium pass checks the camera and projection matrices, so a pan or change of zoom triggers the correction. It intersects the view ray with the cloth fronts, interpolates the light between adjacent panel centers at the same wall height and shades each groove based on the projected panel width. The shadow calculation uses the wall's plane normal and pixel footprint while retaining nearby occluders. Each sample checks its depth footprint to avoid dragging the garland and lamp colors onto the wall. The mask excludes the stepped backing and the flush fire door. The correction eases out 60–280 ms after the last camera change. No new texture, art change, extra render target, panel setting or resolution change. Extra work during moves includes depth checks and two color samples on the panels. The mask and pitch depend on the current GLB geometry.

## Initial image checks

The comparison uses wall-only rectangles left of the same sconce. Coordinates are x, y, width, height within each crop. For a one-pixel pan, shift the first picture right one pixel and take the mean absolute difference in luma (0.3 R + 0.6 G + 0.1 B on an 8-bit scale) over the overlap. For a half-pixel pan, average the neighboring columns as the reference. The latter also measures unavoidable resampling of narrow lines. Smaller numbers mean less brightness change on the moving wall.

| Frames | Wall rectangle | One pixel before → after | Half pixel before → after |
|---|---|---|---|
| 02–04 | 236, 255, 54, 46 | 3.34 → 0.11 | 6.57 → 1.63 |
| 05–07 | 337, 311, 83, 78 | 7.14 → 0.08 | 8.58 → 1.81 |
| 08–10 | 247, 297, 210, 111 | 5.07 → 0.12 | 4.18 → 1.53 |

Frame 01 uses the wall region (240, 30, 632, 345), clear of the changing audience. Frame 11 uses the entire 1140 × 820 crop. The peak absolute RGB differences at rest were 2 and 1 levels respectively. The shader weight returned to zero at rest. The lines remain visible. Reviewed the door, steps, garland, lamp and wreath edges after tightening the mask and allowing a one-pixel margin around the samples. A narrow strip beside occluders keeps the original shading to avoid color streaks.

## Initial handoff

- One muted headless Edge at a time. Local QA server on 18781 and the real DGG relay from the public package on 18782. Used `cinema-3d.html?everyone=1&room=aud&bridge=0&director=0&phase=seating&fps=10&relay=127.0.0.1:18782`. The real auditorium had 120 figures in both captures. No page or console errors. The baseline logged existing shader compiler warnings for `decodeMap`. The helper filtered that warning on later runs. The server logged a failed dinkdonk.mov refresh.
- `node --check shared/three-post.js` and `git diff --check` passed. `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job96/final/DinkDonk-Cinema` passed with 373 world files. The packaged JS matched the tested source by SHA-256.
- Lights up, normal auditorium camera only. No OBS, speed tests, flight, film shots, dim-room run or separate ZIP launch. All QA processes stopped. No commit or deployment.
