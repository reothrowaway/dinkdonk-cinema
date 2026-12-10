# Job 29 · Christmas lobby poll screen and Screen 1 door

10 Dec 2026 · `experimental/xmas-visual` · diagnosis at `2733e678`

## Poll screen

- The three lines in the owner's zoomed still align with the seams at stage X 938, 995 and 1052 in [`out10x9poll/manifest.json`](out10x9poll/manifest.json). At one interior scanline, each adjacent 2× hold image pair switches directly from alpha `(255, 0)` to `(0, 255)` across its join. There is no native gap at those samples. [`shared/poll-screen.js`](../shared/poll-screen.js#L65) draws the cloth bands as separate CSS backgrounds and clips four separately blended copies of the picture at the same boundaries. Fractional-scale sampling of the cloth and picture is the leading explanation. A live director-zoom check is still needed to isolate their contributions.
- The lower garland sprig is a page depth-order issue. `winter_trim_1313_3` covers 88 sampled logical pixels of opaque `hold_02` to the left of X 1052. The trim draws at z 1313 and its two lamp layers at z 1314, above the cloth and picture at z 1297. Check those three layers together so hiding the foliage does not leave its lights. [Christmas base manifest](out10x9/manifest.json#L17021)
- The dark shape at the right is already visible in isolated `hold_03@2x.png` and in the final pose of `unroll_03@2x.png`. The page hides the standee image on deployment, but the surface renderer disables other objects' camera visibility while retaining their lighting effects. The isolated alpha and RGB show this is baked shading, consistent with the standee casting a shadow. Re-render the affected cloth captures with the off-screen caster excluded from those render rays. [Standee handling](../lobby-qa.html#L8781) · [Poll surface renderer](render_pollscreen_prod01.py#L174)

## Door under the ticker

The screenshot matches Screen 1, the corridor's first theater door. Its fully open pose 7 already contains the wreath, bulbs, and garland crossing the dark opening in the native 2× sheet. The closed plate also contains the decorations. The page plays the sheet above the closed plate using the existing door timing. A replacement needs the winter room's original door and lighting in each affected pose, with the wreath moving with the leaf or hidden during the swing, the opening kept clear and the jamb and wall decorations preserved. [Door playback](../lobby-qa.html#L2806) · [Screen 1 sheet](out10x9/doors/screen_1@2x.png)

## First investigation

The relay on `127.0.0.1:18765` returned `ECONNREFUSED` on repeated checks. The brief requires the wide and director-zoom reproductions with real chat before changes. The test server was staged on 18780 and no headless browser was launched. The owner's two stills were inspected along with the native assets. No before/after gallery, lobby edits, or asset replacements were made.

The winter poll manifest names `roxy3d/xmas/prod09/production.blend` and records its SHA-256 as `1d25fb0c7c750742530ef974a144465538fd225a90906dd01b4c4f20e8bfc385`. The master was absent from the two C: checkouts during the first investigation. The production scripts are on `experimental/christmas`.

## Follow-up · archived production inputs and offline QA

Claude located the Christmas worktree on the Y: archive and authorized empty-room captures with `?everyone=1` while the relay is offline. The local working copy of the archived master matches the full SHA-256 above. The original lighting configuration, production inputs and approved A03 poll geometry are available for the local renders.

Before any replacement, all 2,205 indexed files in `out10x9` and all 31 in `out10x9poll` matched their recorded sizes and SHA-256. A scan of the nearer static layers and the first frames of overlapping light loops found no samples above 24/255 inside Screen 1's projected opening at 1×. The open door reference contains the wreath and garland in its own pixels.

The local Blender comparison identified the caster as `09 | nutcracker 1`. Disabling shadow rays alone left its silhouette visible. Excluding that actor for the cloth pass cleared the lit face.

## Screen 1 fix and page check

The local Blender door render hides the wreath and attached lamps as the leaf moves. The lower strand ends at the two inside jamb edges. The replacement 1× and 2× sheets keep the brass push plates on the animated leaf, the lights on the jamb and the garland on the wall.

The open pose changes 3,954 pixels at 1× and 16,163 at 2×, all inside the target region. The transparent closed endpoints match the original exactly. The new closed-plate crops reproduce the decorated shut doorway. Compared with the deployed lit plate inside the aperture, mean absolute RGB differences are (2.00, 1.38, 0.55) at 1× and (2.23, 1.52, 0.69) at 2× on an 8-bit scale. The 95th percentile of the per-pixel maximum channel difference is 6 and 7 respectively. The room keeps its original closed plate to preserve the surrounding room and standing lights byte for byte. [Closed crop at 1×](xmasfix29/screen_1_closed.png) · [Closed crop at 2×](xmasfix29/screen_1_closed@2x.png)

The offline QA page played all 16 sheet offsets and closed normally. These matched 314×446 crops come from the same open pose at the fixed wide camera with DPR 2. They show the opening below the scrolling title and the intact lights on either side. [Before](xmasfix29/before-screen-1-open.png) · [After](xmasfix29/after-screen-1-open.png)

## Poll fix and verification

The winter poll helper samples neighboring cloth pixels into a narrow overlap at each cut. The four projected picture panes share a raster origin and keep their original walker depth order. The middle cut moves one logical pixel left to cover the tip of `winter_trim_1238_3`. While the screen is deployed, the lobby moves `winter_trim_1313_3` and its registered lamp layers behind the cloth. Rolling up or disabling the screen restores their normal depths. The canvases keep the pack's native 1× or 2× density. The hold stays cached and the moving cloth redraws on pose changes. [Poll renderer](../shared/poll-screen.js) · [QA lobby](../lobby-qa.html)

The corrected `hold_03` and all 16 poses of `unroll_03` preserve the original alpha at both densities. The hold changes 4,488 RGB pixels at 1× and 17,846 at 2×. The last unlit pose changes 4,948 and 19,827 pixels respectively. The signed branch packs passed independent readback of all 2,236 checksum entries and the 28 additional file records in the poll manifest.

The poll comparison uses a 1920×1080 headless browser at DPR 1 and the director's approximately 7.76× zoom. A DPR 2 diagnostic capture dropped compositor tiles at that zoom and was discarded. The open-door pair uses the same fixed-camera crop at DPR 2. The remaining stream check is to repeat both matched views and the wide shot with real walkers crossing when the DGG relay is running. The worktree also lacks the ignored Christmas fly-through camera asset, which produced a warning during offline QA.

At matched director zoom the three full-height lines, the mark through the first T, both garland tips and the nutcracker silhouette cleared. The poll picture lit after deployment, switched off and on with the panel, and rolled back up. The original trim depths returned. On close inspection of the wide still there are two faint single-pixel traces at the first two band positions. [Before at director zoom](xmasfix29/before-poll.png) · [After at director zoom](xmasfix29/after-poll.png) · [Wide lobby after](xmasfix29/after-wide.png)

## Revision 2 · Screen 1 door (Claude, 10 Dec 2026; owner: "opus can do it instead of astra")

Review of revision 1: the decorations popped off as the door started to move (gone from every moving pose while the
closed plate keeps them) and the wall garland ended abruptly at the doorway. Revision 2, from the same archived master:

- The door-leaf wreath (about 11 cm in front of the leaves) and the doorway stretch of the fascia garland (about 25 cm in
  front) slide along the camera's own view direction (-0.612, 0.612, -0.5) onto the leaf faces, so the closed picture
  keeps its pixels (only shading differs: the garland's shadow on the carpet and the bulbs' glow; 16% of the cell's
  pixels change by more than 8 of 255, no visible jump at frame 1). They are cut at the seam between the leaves; each
  half, with its mounted bulb lenses, turns with its own leaf. What lies past a hinge stays on the wall as the end of
  the wall garland.
- Scripts: `roxy3d/render_xmas29_door_rev2.py` (Blender, run from `roxy3d/xmasfix29/work/` with Sol's
  `winter_render26.py`, `production.json`, `manifest-input.json` and the local copy of the master) and
  `roxy3d/pack_xmas29_door_rev2.py` (patches main's sheets where the new poses differ from Sol's original renders).
  `out10x9/doors/screen_1(@2x).png` replaced; `out10x9/checksums.json` updated; all 2,205 entries verified.
- Independent Opus review at stream size: first PASS WITH FIXES (a garland tuft past the right hinge swung into the
  opening; fixed by keeping it on the wall), then PASS: no pop at frame 1, decorations leave with the door, the doorway
  is clear, the wall garland ends at the jambs. Optional polish left: the garland end overlaps the right jamb edge by a
  few pixels at 720p.

## Poll screen in the wide shot (Claude, 10 Dec 2026): fixed

Three faint one-pixel darker lines remained at the band joins in the wide shot. With the projected picture hidden the
cloth was seamless: each band's plus-lighter picture and cloth were cut by a hard `clip-path` at a join that falls
between device pixels (wide camera translate(-0.72px, -0.39px) scale(1.0007); 2560x1440 scales by 4/3), and the edge
pixel came out nearly black. `shared/poll-screen.js` now masks each finished band instead (`bandMask`): the front band
fades in over the 2 px where both bands hold the same cloth and picture, the band underneath fades out beyond them.
Column means down the screen (text skipped), darkest column vs the median: 1920x1080 before -6.1/-15.2/-13.9, after
within the grain (-2.0 or less); 2560x1440 before -3.3/-12.6/-7.5, after -2.7/-2.1/-0.5. The capture's checks (zoom,
unroll, lamp, trim depths, roll-up) pass. Independent Opus review of before/after crops at both sizes, the close zoom
and the wide lobby: PASS.
