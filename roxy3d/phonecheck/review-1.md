# Job 28 Stage 1: independent review (Claude Opus 5.5, read-only), 7 Dec 2026

Verdict: PASS WITH FIXES. The draft matches the shipped room and camera; the trigger and timing need rework.

Claude took all twelve points for the Stage 2 brief:
1. The event lights 2-3 phones itself (Auto and Run event): ambient phones are too rare (30% carriers, on 8-18 s / off 15-45 s; auditorium.html:2269, 2467, 4108-4113).
2. The timed beat starts when the usher reaches the row (patrol 0.95 tiles/s flat, 0.6 on stairs; 1046-1047, 3571); the walk is the setup.
3. Sweep up the aisle across those rows; the beam stops on each phone and it goes dark under the beam (the draft's beam ends on empty seats at ~(650,650)).
4. About 14-18 s, 1.5-2 s per phone, a small float per phone ("📵"/"shh", like the shush at 3038-3053); a 9 px tile turning off alone does not read at 720p.
5. Block a mid-event usher recall (spotlight -> usherRecall, 3631-3640, 3665-3672).
6. The event owns the cast's phones for its whole run (phoneT, shushCool reset; 4108-4113, 3050-3051).
7. Its own ready('phone-check') branch (the default rejects dim, 5639), in `allowed` (5661), out of the 3-6 min random pool like interval-ices (house-events.js:163, 237), once per dim.
8. Start only after the lights-down fade finishes (`dim-done`, 592), so it never overlaps the GPU-bound fade.
9. No CSS blur/filter/box-shadow glow: a pre-baked glow sprite and the existing beam SVG (3696-3755).
10. No Blender torch: the lens dot (3702) and beam already read as a flashlight at ~25 px.
11. Panel "What it needs": "Lights down before the film, the usher in the room and free, a wide shot, and two or more seated guests who carry a phone. Once per dim."
12. Interval ices uses a separate crew walker (interval-ices.js:68), not the patrol usher: no clash.
Also noted: the usher only enters the room ~4 s after lights-down and walks the corridor first (3547-3549, 3656-3657); an auto dim can be ~10 s (661).
