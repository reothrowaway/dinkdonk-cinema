# Astra job 94: snowfall kinds (with a snowstorm) and natural road snow (20 Dec 2026)

Owner, 20 Dec 2026, queue items **105** and **108** in `roxy3d/QUEUE-owner.md` (read both entries). Worktree
`../standby-astra94` on branch `astra/job94`, made from main. **No commits**; Claude reviews, commits and ships.
Write only inside this worktree. Claude works on other queue items in the live folder at the same time
(`cinema-3d.html` director/names/emotes/pathing code, `shared/three-aud-*.js`); keep your edits to the snow code so
the merge stays clean, and list every file you touched in the notes.

## 105: kinds of snowfall, a snowstorm among them

Today the control panel's Weather > **Extra rain** dropdown (`shared/settings.js` line ~81, key `morerain`: Follows
the weather / Off / Steady / Downpour / Curtains / Deluge) does nothing you can see in the 3D world: it drives the old
page rain pass in `cinema-3d.html` (~6456-6840), while the 3D snow is `shared/three-snow.js` (`snowfall()`, fed by the
weather weights in `shared/three-model.js` ~650). Owner: "ideally it should have several options for the different
types of snowing, a heavy snow one like a snowstorm one should be there".

- Research first: Google Images of the owner's words ("types of snowfall", "heavy snow", "snowstorm city street
  night", "blizzard street lights"), plus real footage stills of light flurries, steady snow, big wet flakes and a
  blizzard under street lamps. Link the sources in the notes.
- Replace the setting with snow kinds (same key `morerain` so saved panels keep working, or a new key with a
  migration; your call, say which): **Follows the weather** (default, today's behaviour), **Off**, and about four
  kinds from light to a **Snowstorm** (dense, fast, slanted wind-driven flakes, gusts, the far street softened by the
  snow haze, flakes streaking past the lamps). Each kind must read clearly different at stream size in the lobby's
  wide camera, and still look right zoomed in (director close-ups go to ~4x).
- Changes fade in and out (a few seconds), no pop. A shared room shows the same kind on every screen (the panel's
  setting already travels to every screen; keep that path). `?morerain=<n>` (or your key) still fixes one kind for
  checks.
- Panel: update the dropdown's labels and values in `shared/settings.js`; Claude checks `control.html` afterwards.
- Lobby only (the auditorium has no outdoor view). Keep the render resolution; no new full-screen passes beyond one
  cheap haze layer if the storm needs it.

## 108: the snow clumps on the road look fake

Owner: "the snow clumps on the road look a lil bit fake, need to look better, more natural". They are the
`StreetDrifts` (instanced half-spheres, `SphereGeometry` caps) and `CurbBanks` built in `shared/three-model.js`
(~100-135) with `driftMaterial()`. Smooth identical domes are the giveaway.

- Research photos of real snow on a city street at night: plowed piles along the curb, slush in the tyre tracks,
  grey/dirty edges, footprints, uneven lumpy shapes with sharp breaks, wet dark asphalt between them.
- Design workflow (AGENTS.md): research, one ImageGen draft framed like the lobby's fixed wide camera, then build it
  (Blender meshes/atlas baked into the room's look, or better procedural geometry and material in the page, whichever
  looks best at stream size) and render from the lobby camera.
- Three labeled images: **1. today**, **2. the ImageGen draft**, **3. the built version** (lobby wide camera, plus
  one close zoom on the curb so the shapes can be judged). Claude gets the independent Opus review.

## Checks and deliverables

- Your ports: server 18781, relay 18782 (real chat). Muted off-screen Edge. Stop your processes by PID afterwards.
- Stills: one wide lobby still per snow kind (labeled), the snowstorm also at a close zoom; the three road-snow
  images above. Numbered progress pictures in `roxy3d/three/p94a/`.
- No console errors; `node --check` every changed `.js`; `node package/build.js --out cache/job94/...` passes.
- No speed tests (owner: measure finished versions only); note anything that may cost frames.
- Notes in `roxy3d/NOTES-94-snow.md` (sources, what was built, files, switches, new files to force-add, open points).
- Stop at 90% Codex weekly usage. End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
