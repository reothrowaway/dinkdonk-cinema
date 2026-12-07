# Job 28, follow-up 3 (Claude, 7 Dec 2026 ~03:35): polish Phone Check after the second stream-size review

Claude recorded `abd86d52` in the portable QA OBS (`../standby/roxy3d/qa-night/rec/2026-12-07 03-25-35.mp4`, 720p copy
`phone-check-qaobs-2-720p.mp4`; Run event at ~13 s). Independent review at 720p: **PASS WITH FIXES**. It now reads as
"usher with a flashlight silences phones one by one"; the push-in is smooth and well framed, the beam lands, the 📵
floats read, bubbles stay clear, no relights or leftovers, steady pacing. Reviewer frames:
`C:\Users\maxsp\AppData\Local\Temp\claude\s\801516806939\scratchpad\review28b\`. Timeline seen: start 19.9 s (all three
phones + push-in at once), usher on the upper walkway 24-25 s, detours right to the top of the aisle (26 s), comes down
26-34 s mostly hidden, phones dark at 36.2 / 39.6 / 41.6 s, dip 41.6-42.7 s, eased back by 47.5 s.

Fix, in the QA copies only, most important first:

1. **Cut the dead time** (24-35 s: three static glows while the usher walks, mostly hidden). Route the usher straight
   to the cast without the detour, and start the push-in (and light the phones) only when he is about to reach the
   first row of the cast, so the staged part is the 14-18 s we aimed for. Also shorten the ~7 s from Run event to the
   start where safe.
2. **Phone-sized glows**: halve the halo, blue-white tint, a small screen shape, and keep the holder's face visible, lit
   from below. They read as lamps / flare blobs now and hide the faces (24-41 s).
3. **Silence in the order the usher reaches them**: the aisle seat beside him first (at 34-38 s he passed the lit
   aisle-seat phone at about 720p (478,405) and pointed the beam away from it).
4. **Usher above the seat backs on the stairs too** (26-33 s he reads as a moving orange dot).
5. **A visible dip**: pick as last guest one whose head clears the seat back, or a bigger lift (41.6-42.7 s it was hidden
   behind the seat back and the beam at about (690,515)).
6. Minor: lower or dim the torch on the walk away (45 s); soften the push-in's first frames (first-frame motion ~20% of
   peak).

Then image 3 again, a headless recording `roxy3d/phonecheck/phone-check-event-3.mp4` checked by decoding frames at 720p,
perf (settled dim vs event incl. push-in; 60, 30, uncapped) only when no `blender.exe` runs, notes, PROGRESS line,
commit on the branch. Ports 18774-18775 only. Stop your processes by PID. Pause at 95% Codex weekly usage. End with
`STATUS: REVIEW`.
