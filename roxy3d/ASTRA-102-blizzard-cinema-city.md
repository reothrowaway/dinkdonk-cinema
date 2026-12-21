# Astra job 102: the cinema blends into the Blizzard City view (owner, 21 Dec 2026, queue 125)

Owner, with a City view screenshot in Blizzard (`roxy3d/city109/owner/blizzard-cinema-out-of-place.webp`, copied into
this worktree): "on the blizzard mode the cinema still looks way out of place". In Blizzard the city whitens under the
snow cover and the veil, but the cinema block stays dark and warm and reads as a pasted patch: the City view roof and
brick facade (`shared/three-city.js`), the lobby GLB's dark neighbouring roofs and rear block around it, and the lobby
street and lots.

- In City view (zoom below ~0.6) and in Blizzard (also check Snowstorm), give the cinema block the same snow cover,
  roof whiteness, veil and haze as the city blocks next to it, so its value and colour match its neighbours; keep the
  DINK DONK sign and the warm street front readable through the snow, like the city's lit signs. Work on the city
  side (`shared/three-city.js`: the cinema roof, the capped rear block, the street pieces, and a cheap snow/veil cover
  over the lobby block that fades in with the pull-out). Don't change the lobby at its normal zoom (wide shot and
  zoom-ins stay pixel-identical) and don't edit `shared/three-snow.js` (Astra job 101 is changing the falling snow there
  in another worktree right now).
- Read AGENTS.md and the newest PROGRESS entries first. Branch `blizzard/125` in worktree `../standby-b125`.
- **Parallel job: no GPU timing.** Another Astra job and Claude's tests share the GPU, so do look checks only (no perf
  measurements); note anything that looks expensive. Your ports: 18785-18789 only (job 101 uses 18780-18784). Real chat
  (`?everyone=1`), muted headless browsers, stop them by PID.
- Deliverables in `roxy3d/city109/job102/`: before | after at 0.14 and 0.35 in Blizzard, one in Snowstorm and one in
  Snow (unchanged), the wide pixel-diff. Notes in `roxy3d/NOTES-102.md`, PROGRESS entry. No commits. STATUS line.
