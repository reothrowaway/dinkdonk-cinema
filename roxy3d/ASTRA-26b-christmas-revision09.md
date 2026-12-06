# Astra job 26, revision 09: the viewer's list, with their concept as the target (lobby)

Same Codex session as job 26 (you keep its scene, receivers and pipeline). Start only after the final launch of
revision 08 has ended with `STATUS: DONE-PACKS`: those packs (`out10x`, `out10xm`, `out10xl`, `out10xitems`) stay as
they are and are the fallback. Revision 09 is staged beside them.

## Owner direction, 6 Dec 2026 ~01:10

The owner forwarded a viewer's feedback list with two pictures, and then said: "Yes, you can take this whole list into
one more revision with this concept as the target." On the light: the concept "is kind of a little bit more cozy,
because it has this kind of the outside that it's cold and blue, and the inside which is orange and warm. Maybe just
keep that in mind."

- Concept (the design target): `roxy3d/xmas/feedback/user-concept-6dec.png`
- Marks (drawn on a stream screenshot of an OLDER still, before tree06 and revision 08; the small tree and the flat
  slab of snow on the marquee in it are already redone): `roxy3d/xmas/feedback/user-marks-6dec.png`
- Today: `roxy3d/xmas/fixes08/lobby-fixes08.png` (revision 08)

The auditorium does not change in this revision.

## Independent critique of revision 08 against the concept (Opus, 6 Dec ~01:30): points taken

Coordinates are 1280x720 pixels of `lobby-fixes08.png`.

- **The warm inside is what's missing; the cold outside is mostly there.** Roof snow already reads cold (keep it, at
  most a touch less saturated). The interior is mauve/teal under pink and cyan tubes: carpet (600-800, 420-540) hue
  ~333 at 0.20 saturation, against the concept's burgundy/amber (hue 16-25, 0.50-0.60, ~25% brighter). Interior amber
  share 11% today vs 39% in the concept, concessions 15% vs 54%.
- **Warm spill out through the front** is what makes the inside read warm from the cold street: glass front, ticket
  windows, marquee underside and the sidewalk in front (480-640, 600-680) glow amber in the concept.
- **Road:** neutral to cool charcoal slush with small amber pools under the lamps only. Do NOT copy the concept's warm
  brown road (it would warm the outside). The strongest magenta/cyan streaks today are in (0-480, 440-690).
- **Fewer, larger, warmer decorations:** thinner garland runs with spaced red bows, warm white bulbs (the street
  strings too, instead of multicolor), a wreath on each door instead of the heavy garland frames round the doors.
  Tiny ornaments vanish at stream size.
- **Marquee:** keep revision 08's shape; optionally let the bulbs warm the cap's lower lip, as in the concept.
- **The regrade touches everything drawn to match the base:** the light loop, mist maps, door sheets, street states,
  and the jukebox/TV (`out10tps`), marquee and poll (`out10tpoll`) packs. Re-render or check each one against the
  new base. The page adds its own magenta/cyan (wet-street light L4, scene light L6): Claude tones those down in the
  page, so give the target colors in the notes. Judge the grade with the page's cinema filters off.
- **Don't copy:** the concept's changed architecture and text ("CA DENTAL", rewritten billboards, a different stall
  layout), its 70%-of-door nutcrackers (the owner asked door height), its Santa and reindeer at 1.5-2x human scale
  (keep them at walker and door scale), human staff (staff are emotes; the hats exist), the warm road, or every light
  turned warm (keep the cyan DINK DONK sign and a few small neon accents).

## The list, and how each piece is made

Baked into the lobby render (Blender):

1. **Light: cold blue outside, warm orange inside.** Street, snow, roofs and the outside of the buildings read cold
   blue (shop and flat windows may stay warm, as in the concept). The lobby interior reads warm amber: warm white
   bulbs, the carpet reads red, not purple. Tone down the ground light, the wet reflections and the saturation on the
   road (the orange dashes on the marks): no magenta/cyan smear down the street. Keep the DINK DONK sign's cyan neon
   and the signs' own neon; drop the general magenta/cyan wash over the interior.
2. **Restroom:** remove the garland along the restroom's near upper wall (240-470, 150-260, bows at ~(265, 245) and
   ~(395, 180)); the concept keeps that run only from about x 400 to the corner. Remove the garland on top of the
   partition (535-610, 285-335, above the Dear Leader poster).
3. **Right end:** no decorations above the exit and the garage door (1120-1280, 325-425, from the last bow at
   ~(1135, 350) to the right edge).
4. **Nutcrackers:** the two brown-marked figures are the cardboard standees `corridor_standee_1` and `_2` ("Crescent
   Nine", "The Last Train") at (715-745, 250-315) and (860-890, 322-385). They become two red-and-gold nutcrackers,
   door height (about twice the standee's 86 px), bases inside the standees' floor spots (clear of the walking band
   and the door approaches). Keep the second one narrow: it is ~20 px from screen 2's open-door animation. Re-cut both
   front cutouts (the pieces drawn over walkers). The poll screen hangs in front of the first one, and the page hides
   that standee's cutout while the screen is down: say in the notes what the page must do for the tall nutcracker.
5. **Corridor:** keep the theater-door wreaths (doors at (760-837, 229-350), (894-974, 297-418), (1016-1093, 357-478));
   hang glowing stars and snowflakes at different heights between them; less greenery overall.
6. **Concessions:** red and gold baubles with warm white lights along the top of the back bar (650-1000, 320-480),
   less greenery (concept).
7. **Gifts under the tree:** wrapped gifts in the tree layer (`christmas_tree` slice) round the skirt; the tree base is
   at about (850, 615), and gifts fit in (815-915, 575-635), between the claw machine (760-810, 560-640) and the bench.
8. **Toy train track:** a small ring or oval of track round the skirt and the gifts, on the floor (baked); the train
   may run under the low branches. The concept's ring (~2.5 tiles across) would cover the bench end, the gap at the
   counter's end and the front of the claw machine: keep it to about 1.2 tiles or as small as the skirt allows. The
   train itself moves in the page (below).
9. **Snow globe** on the box-office counter right of the TICKETS sign, about (530-565, 365-400), as in the concept.
10. **Static icicles** on the left building's ledge, from about (40, 195) to (205, 305) (marks at (68, 208-220),
    (106, 239-254), (161, 269-301)), and along the eaves where the concept has them. The few that fall (below) are NOT
    baked.
11. **Marquee snow:** the owner approved revision 08's cap ("I like it"). Keep its shape; it only gets the new light.

Separate animated layers the page draws (Claude writes the page code; you deliver the art and the contract):

12. **Toy train:** an engine, one or two coaches and a caboose that run round the baked track. Preferred contract,
    like the street `vehicles`: per car, 16 directions round the ring (`file`, `file_2x`, `anchor`, `w`, `h`, lit by the
    room), plus `xmas.train.path` = `{ "center": [u, v], "radius": r, "height_px": h }` in tile units, `speed_tiles_s`
    and `gap_tiles`. The train is drawn on the floor, below the walkers; give the tree slice a front cutout so the
    train can pass behind the trunk and skirt. If a pre-rendered loop reads clearly better, say why and give
    back/front layers with depth instead.
13. **Santa, reindeer, sleigh and gift sack on the roof**, right of the sign where the green drawing is, at walker
    and door scale. Reindeer in the open snow at about (1010-1110, 15-105), where footprints already are; Santa, sleigh
    and sack at about (1135-1225, 60-155), clear of the vent boxes at (1110-1180, 5-50) and (1205-1245, 85-145). (A
    small blue box in the marks at about (940-990, 8-55) is not in the key; it may be the sack.) Sleigh and sack can be
    baked. Reindeer: a short idle loop (head bob, ear flick, a stamp) as a sprite sheet at fixed stage px. Santa: walk
    sheets for the directions of a short path on the roof (path in stage px, since the roof is outside the tile grid),
    a rummage-in-the-sack loop and an idle pose.
14. **Snowman in the road** with the gag that a car runs it over: in the lane next to the cinema-side curb, about
    (345-425, 495-600), on a lane cars actually drive (the page's `LANES`; road v 10.6-13.5, far lane v ~12.75), not in
    the bus bay, the boarding gap in the snow bank or the jaywalk crossing. Deliver: `intact` sprite, a `hit` sheet
    (burst, about 8-12 frames, carrot and hat flying are welcome), and a `flat` sprite (the remains on the road). The
    car is one of the existing `vehicles` sprites; the page times the hit.
15. **Falling icicles:** 3-5 hanging icicle sprites at the blue-marked spots (stage px), each with the point where it
    lands on the sidewalk and a short `shatter` sheet. The page lets one fall now and then (a walker below flinches)
    and lets it grow back later.
16. **Santa hats on staff and janitors:** already done (`cap_santa`, `cap_santa_usher`, `janny_hat`); no change unless
    the new interior light makes them read wrong.

## Steps (the art workflow, AGENTS.md "Model assignments for art")

1. **Research online, every part**, starting with a Google Images search of the owner's words for each new piece:
   red-and-gold nutcracker statue (cinema or mall size), toy train set round a Christmas tree, Santa with reindeer
   and sleigh on a roof, snowman in a street, icicles on a brownstone window ledge, snow globe on a counter, hanging
   glowing star and snowflake decorations, red and gold baubles with warm white lights. Link the sources in the notes.
2. **ImageGen:** one camera-matched edit of `lobby-fixes08.png` toward the viewer's concept (light split and every
   baked item above), plus one concept per new piece (nutcracker, train, roof group, snowman intact and hit, icicle,
   snow globe, stars and snowflakes, concession baubles).
3. **Blender draft:** ONE 1280x720 still from the fixed lobby camera with one snowfall weather frame, from the
   revision 08 scene, plus the sprites from the room's camera and light. Render locally if the GPU is free (no
   `TIMING`/`headless` line in `..\standby\WORKING-ON.md`, no other `blender.exe`), otherwise one small pod.
4. **Sheets**, readable on a phone, labeled **1. Revision 08**, **2. ImageGen draft**, **3. Blender render**, with
   the viewer's concept small in a corner as the reference: `roxy3d/xmas/rev09/compare-lobby09.jpg`, and one sheet per
   new piece (`compare-item-<name>09.jpg`).
5. **Wiring section in the notes** (`roxy3d/NOTES-A26-rev09.md`): every new file, its placement (stage px or tile
   u, v), depth, 1x/2x, and the manifest keys. The train ring and the nutcrackers change where walkers can go: give
   the new obstacles (add to `xmas.tree.obstacles`, 24 boxes at most in all), and check again that the look spot,
   Santa's gift spot, the gift spots, the claw way in, the doors and the bench end stay reachable (the same
   both-ways checks as tree06). Say which page-drawn gift spots move or go now that gifts are baked.
6. End with `STATUS: REVIEW`. Claude runs the independent review and shows the owner the draft before production.

## Production (only after Claude's "go production")

- Same checks as before (motion, flash, snow, seams) and one consolidated RunPod run (canary on the same pod).
- Stage `roxy3d/out10x9/` (a full copy of `out10x` plus every re-rendered file, fresh manifest, checksums and copy list
  NEW/CHG) and new folders only for the layer packs the new light changes (`out10x9m`, `out10x9l`, `out10x9items`,
  and `out10x9ps` / `out10x9poll` if the jukebox/TV or poll pieces no longer match the warm base); name them in
  `brief104.layer_packs` and `xmas.items_pack` as before. Unchanged files stay byte-identical.
- New manifest keys under `xmas`: `train`, `roof`, `snowman`, `icicles` (shapes as above, or what you settled on in the
  notes), and the updated `tree` (gifts, obstacles, moves).

## Limits

- **RunPod:** the owner's cap is $12 for the whole makeover; the account balance is the tighter limit (the helper
  refuses to launch below $5). Draft locally when you can, keep revision 09's paid render to one run, and if it
  cannot fit, stop with `STATUS: BLOCKED runpod` and the numbers. Ledger in the notes; delete pods and volumes and
  confirm $0/h. Never write API keys into files.
- **Codex usage** was 85% at 00:17 on 6 Dec. Check it before each long step; at 95% or more stop at a clean point
  with `STATUS: PAUSED-USAGE`.
- Write only inside `roxy3d/`. Never modify `out10t*`, the revision 08 packs (`out10x*` without the 9), `qa11/`
  files that exist, the pages or existing `.blend` files. Commit your text and scripts in clean steps (your files
  only; `PROGRESS.md` only your entry). Don't push, merge, deploy or build the zip.
- Disk: under 3 GB free on C:, stop with `STATUS: BLOCKED disk`.

Every stop ends with a short summary, the paths, Codex usage, RunPod spend so far and the STATUS line.
