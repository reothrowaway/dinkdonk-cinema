# Job 28, follow-up 2 (Claude, 7 Dec 2026 ~03:00): make Phone Check read at stream size

Claude recorded your build in the portable QA OBS with real chat (`../standby/roxy3d/qa-night/rec/2026-12-07 02-50-41.mp4`,
720p copy `phone-check-qaobs-720p.mp4` next to it; Run event at ~13 s, event 25-40 s). An independent reviewer watched
it at 1280x720: **PASS WITH FIXES**. The choreography is right and nothing broke (all three phones went dark under the
beam at 33.0 / 37.3 / 39.3 s with floats, no relight, nothing left behind, steady pacing). But it does not read at stream
size in a full room (~250 seated): phones are 3-4 px glows, the usher ~8 px and mostly hidden by seat backs, the beam a
faint ~45 px cone, the 📵 floats ~12 px (the only cue that reads), the dip ~4 px. Reviewer frames:
`C:\Users\maxsp\AppData\Local\Temp\claude\s\801516806939\scratchpad\review28\` (full_26.png, full_37.6.png, w_31.png,
w_39.6.png, w_42.png, dA/dB/dC.png).

Fix, in the QA copies only:

1. **Camera (the strongest fix):** during the staged part, the auditorium director pushes in on the cast area (a gentle
   push to a framing where the three phones, the usher and the beam fill a good part of the frame), holds, then eases
   back to the wide shot after the last phone. Use the director's existing shot/follow mechanics (see how other events
   or `director.follow` frame people); keep the full render resolution (canvases already scale with zoom).
2. **Phone glow** 2-3x larger and brighter (at least ~8 px at 720p in the pushed-in framing and still visible wide), a
   slight flicker is fine. Pre-baked sprite, no CSS blur/filter.
3. **Beam** longer and brighter, reaching down the row like the draft; a clear hotspot where it lands on each phone.
4. **Usher readable** in the aisle: keep him drawn above the seat backs he stands behind while staged (or a clear torch
   hotspot at his hand), so viewers see who holds the light.
5. **📵 float** about 1.5x larger.
6. **The dip** bigger: about 10 px lift and ~12° tilt at 1080p.
7. **Bubbles keep clear** of the cast and the usher's walk, including the walk back.
8. **Start delay:** Run event to start took ~12 s while the usher finished his patrol leg. Start sooner if it is safe
   (he can turn back from where he is), and let the panel status say "waiting for the usher" meanwhile.
9. Small: after the event the ordinary patrol beam pointed back into the same rows (46 s), which looks like the check
   continues; send him on along his route first.

Then: image 3 again, a new headless recording `roxy3d/phonecheck/phone-check-event-2.mp4` (check by decoding frames at
720p), perf (settled dim vs event incl. the push-in) at 60, 30 and uncapped only when no `blender.exe` runs, notes and
your PROGRESS line, commit on the branch. Ports 18774-18775 only (Claude's own test server holds 18771-18772). Stop your
processes by PID. Pause at 95% Codex weekly usage. End with `STATUS: REVIEW`.
