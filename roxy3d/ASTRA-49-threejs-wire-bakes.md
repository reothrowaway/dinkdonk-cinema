# Astra job 49: three.js world: wire in job 46's baked lighting, fix job 48 review points (16 Dec 2026)

Same page session as jobs 44, 47 and 48. Branch `experimental/threejs-world`, worktree `standby-3d`, Codex Fast.
Start only when job 46 is finished (its `NOTES-46-threejs-route.md` final, the decorated `route/lobby.glb`, `aud/aud.glb`
and the final `maps.json`). Read decision 10, `NOTES-46`, your `NOTES-48`, and this brief. An independent Opus review
of job 48 (commit b3a59952) found it largely done and listed what follows; Claude checked it and committed the missing
vendor loaders (30b8926d). **No speed tests** (owner rule); look checks with real chat; numbered progress pictures to
`roxy3d/three/progress/49-<n>-<what>.png` as you go.

## Wire in the bakes (lobby first, then the auditorium in the same world)

1. Texture paths: resolve every decorated path with `new URL(path, glbUrl)` (paths are relative to each GLB's folder:
   `maps/...` from `route/`, `../route/maps/...` from `aud/`); no hardcoded `lobby/` root.
2. Load the decorated lobby from job 46 instead of the P1 export; keep the P1 export only as `?model=p1`.
3. Node names: map the page's rigs to the baked names (doors `Screen{n}L/R` -> `Door1L`..., poll `PollScreen` ->
   `Poll`; see `three-model.js:200,243,302`); re-register the poll picture planes on the baked Poll node; recheck the
   nutcracker clearance.
4. Height: walkable surfaces must not depend on material-name regexes (baked materials are named `doors-N-solid`);
   use job 46's walkable flags or height data if present, else build the height field once from the P1 export and ship
   it as a small file.
5. Canopy snow belongs under `Marquee` so it fades with the roof; decide (and say) which `Glass` panes fade on zoom.
6. Auditorium: load `aud/aud.glb` into the same world (root offset from NOTES-43/46, both rooms resident, visibility
   toggled), with the lights `up`/`down` states mixed by a uniform (port `down`, the THEATER/`finish` tints and the
   gain/glossGain/emitGain uniforms from job 46's `surfaces.mjs`), mixed before tone mapping. The auditorium page
   logic is not ported yet: a `?room=aud` view that shows the baked hall from its room camera with lights up/down is
   enough here.
7. Tone mapping: AgX is on for the whole renderer but the raw-GL walker cards aren't tone-mapped; set exposure and make
   cards, labels and world-space overlays match (or exclude them consistently).
8. Video memory: ~13 lobby sheets x (4096² base + 3 x 2048² maps) RGBA8 is ~1.5 GB on the 6 GB card. Use KTX2 (the
   loader is vendored now) if job 46's maps can be transcoded locally with verified tools; else lower the resident set
   (load only the room in view plus the route when a move starts) and report the decoded total. No speed tests, but
   do report the memory number.
9. `extras.glb` must be optional (not inside a `Promise.all` that fails the room).

## Job 48 review fixes

10. Poll: the strip scroll redraws/uploads a 2360x1260 canvas and calls `getComputedStyle` every frame
    (`three-poll.js:84`): throttle to ~10 Hz or draw the scroll as a UV offset.
11. Event SVGs: attribute animation re-serializes/decodes/uploads up to 3072 px nearly every frame
    (`three-events.js:93,106-123`) plus per-actor `querySelectorAll`/`getCTM`/`actors.find`: rate-limit redraws, cache
    per-actor lists.
12. Marquee board version check is array identity (`three-scenery.js:210`): compare contents.
13. Decal planes: posters, street overlays, poll and WC each sit on one measured plane per group; give each item its
    own plane, ideally from its model node, so nothing slides in free view.
14. Vehicles: blink the indicators (`three-traffic.js:121`, e.g. `Math.floor(t/400)%2`); place them on `groundHeight`.
15. Cards under the faded canopy show hard cuts (48-42, 48-49): non-fading parts still occlude; make the faded
    canopy pieces stop writing depth for cards, or bias cards against them.
16. Labels draw over geometry when their card is hidden (48-45): hide or dim a label while its card is occluded.
17. Stray vertical streaks in the corridor sky (48-47): find and drop the leftover rain/runoff geometry.
18. Per frame: no spread `push(...)` in `cinema-3d.html:47` and no new object per scenery `sprite()` call.
19. Small emotes still blur up close (48-45, 48-46): sharper sampling for small originals (nearest/pixel-art filtering
    above a magnification threshold, or upscale small originals once at load).

## Deliver

`roxy3d/NOTES-49-threejs-bakes.md`; progress pictures; a look check with real chat at the wide lobby, a director
close-up, poll zoom, street level, entrance, over the counter, the auditorium wide with lights up and down, and three
free-camera angles; each wide view next to the approved plate (it should read as the same room; region errors). Live
files untouched; nothing shipped; no commit, no PROGRESS edit; ports 18780-18789; stop processes by PID; stop at 90%
Codex weekly usage. Don't change job 46's outputs; ask in your notes if they need a change.

End with one line: `STATUS: DONE` (or `STATUS: PARTIAL - <why>` / `STATUS: BLOCKED - <why>`).
