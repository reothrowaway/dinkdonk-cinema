# Astra job 101: Blizzard falling snow stronger, wind-carved ripples softer (owner, 21 Dec 2026)

Queue 122 and 123. Read AGENTS.md, the newest `roxy3d/PROGRESS.md` entries (queue 121, job 100), `NOTES-99-*` (the
Blizzard build) and `shared/three-snow.js` first. Work on a branch from main in your worktree; no commits; write only
inside the worktree. Real chat (`?everyone=1`), your ports 18780-18789, muted headless browsers; stop them by PID.

## 1. Falling snow: back, then about 50% more intense (queue 123)

Owner: "ah so the snow falling did change? can it be switched back, made 50% more instense? That does not just mean
making it 50% more but also adding the streak or blur effect that it has, turbulence, etc".

- **Back**: queue 121 (e80bf924) halved the falling streaks with `FALL='.5'` in `shared/three-snow.js`. Put the falling
  snow back to its original brightness (`FALL` to 1). Keep the rest of 121 as it is: the roofs, the street snow
  (`LIT`) and the air/whiteout (`AIR`) stay dimmed, the owner liked that.
- **Then about 50% more intense, in every way the falling snow reads**: about 50% more flakes and streaks
  (`BlizzardStreaks` instance count and the flake mix), longer and softer motion-blur streaks (lengthwise stretch,
  tapered ends, slight blur/alpha falloff), more turbulence (gusty swirls, eddies, changing direction and speed in
  waves rather than one steady slant), and stronger gusts sweeping across the frame now and then. Research blizzard
  footage and photos (Google Images of the owner's words, real blizzards at night under street lights) and link them.
- Stays readable: the lobby and chatters still read through it at the wide shot; it is weather, not a white wall.

## 2. Wind-carved ripples: softer light/dark (queue 122)

Owner, with a crop of the roof/ground snow by the DINK DONK sign (`roxy3d/three/p82/out/perf100/owner/blizzard-streaks.png`
in the city worktree, copy it): "the snow streaks look kinda way too much, any way to tone them down via like just
making the difference between the dark and light part less prominent instea of doing an expensive remodel?"
- In `windCarving` (`carved()`: the `lit`, ridge and shadow terms around line 80-131), pull the bright ridges and dark
  grooves toward their average, about 40-50% less contrast, with one blend factor. Same shapes, same geometry, no
  extra cost. Check roofs, street and drifts; the ground stays as bright on average as now.

## Checks and deliverables

- Before/after stills of the Blizzard wide shot (2560x1440, like the OBS source) and a 4x close-up by the sign, a
  3-frame strip (0.25 s apart) of the falling snow to show motion and turbulence, and the City view at 0.14 in
  Blizzard (the city uses the same weather).
- One short uncapped GPU measurement of the Blizzard wide shot before and after (`roxy3d/three/p82/tour.mjs`, with
  `EXTRA` for Blizzard like in job 100), GPU ms per frame and the share at 30/60 fps. Today's Blizzard wide shot:
  17.5 ms. More snow costs something: report it, keep it reasonable (aim for no more than ~2 ms extra).
- Snow and Snowstorm settings unchanged (pixel check).
- Numbered pictures in `roxy3d/three/p82/out/job101/`, notes in `roxy3d/NOTES-101-blizzard.md`, PROGRESS entry.
  End with the STATUS line.
