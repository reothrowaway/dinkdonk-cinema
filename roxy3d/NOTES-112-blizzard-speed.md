# Blizzard wind • queue 131 • 22 Dec 2026

Astra job 112 in `standby-bliz131`, branch `blizzard/131`, based on `065207dd39f9d467702cb02e2bda471897a4b380`. No commit or deployment.

## Change

Only [three-snow.js](../shared/three-snow.js) changes in the page. Blizzard holds 5.8 and eases down to 5.224 (90.07%) over four seconds and back over four seconds. The smoothstep has zero slope at both ends. One center per 66 seconds moves by up to 12 seconds either way, putting successive centers 42–90 seconds apart. Six centers span at least 306 seconds, so even a five-minute window catching parts of six lulls can contain at most 40 seconds below top speed.

The clock is the existing frame time. No random draws, timers, or start-on-selection state. The weather weight blends gusts through the existing three-second fade, including when a new choice interrupts it. Glass opacity still fades the effect separately. For a fresh page the rate comes from its own frame clock as before. There is no cross-page synchronization of particle positions.

- The same gust feeds the point flakes, Snowstorm haze, streak length and City snow strength. Streak direction and blur still use the velocity derived from the same wind rate.
- The same integrated distance moves the flakes, streak fronts, airborne mist, road ribbons, wheel powder and City snow. Full Blizzard has no separate Snowstorm haze. Its fog base stays fixed while the mist travels.
- Shader code, gain, vertical fall, draw ranges, seeds and geometry are unchanged. Still 16,500 point seeds per bank, 102,456 Blizzard instances. One sine and a clamped smoothstep in full Blizzard replace two sines. No GPU passes added. No timing runs.

## Numeric checks

[Plot](bliz131/wind.png) · [100 Hz samples](bliz131/wind.csv) · [Results](bliz131/checks.json) · [Check script](bliz131/check.cjs)

The script runs the baseline and working `snowfall().update()` with the vendored Three.js scene and page weather presets. No browser timing is involved.

| Full Blizzard, 0–300 s | Before | After |
|---|---:|---:|
| Minimum rate | 2.202794 | 5.224 |
| Maximum rate | 5.797207 | 5.800 |
| Time at 5.8 | 0% | 89.34% |
| Maximum absolute slope over 10 ms | 4.48541 | 0.21600 |
| Largest change across one second | 2.93488 | 0.21150 |

Maximum slope is 4.82% of the previous peak. The one-second change is 7.21% of its previous peak. The four minima are at 33.00, 110.90, 170.93 and 235.76 seconds.

Snow and Snowstorm matched exactly in separate runs of 9,001 frames each at 30 samples/s, including accumulated wind, gust, fall clock, visibility, weights and draw count. Another 581 updates covered preset changes and an interrupted fade. The integrated distance followed the blended rate with no reset. Seven fresh instances at matching timestamps, including mid-lull and partially through the glass, matched gust and both rates.

## Wide comparison and real chat

[A · previous peak](bliz131/A.png) · [B · new top](bliz131/B.png) · [Browser record](bliz131/browser.json) · [Pixel comparison](bliz131/pixels.json)

Muted headless Edge, 1920×1080 at 1×, `?everyone=1&morerain=6&relay=127.0.0.1:18785&events=0&ctl=0`. The owner relay was offline. The package relay on 18785 fed live DGG chat to the scratch room on 18784. The unmodified candidate page and the comparison each had 37 active non-staff figures, zero console errors, zero page exceptions and zero HTTP responses at 400 or above on the final run.

The first attempt at instrumenting the comparison through browser request interception blocked local chat access on that page. Discarded it and served the comparison from the scratch server at the normal loopback origin. No browser permission changes.

The comparison used a single frozen lobby frame. The test copy called either the original or new update at 248.52 s (the old sample maximum) with zero additional elapsed time, preserving the same integrated wind, fall phase, chat, lighting and camera. Rates were 5.797207 and 5.8. Mean absolute RGB channel change was 0.0207 on a 0–255 scale. Only 737 of 2,073,600 pixels changed by more than four levels in any channel. This isolates the peak-speed appearance. The two versions travel different distances over a whole storm.

`node --check shared/three-snow.js` and `git diff --check` passed. Test processes stopped, ports 18784–18786 clear, GPU lock released. The orchestrator's existing entry for this job is in the main checkout's work log. Its work log was left to the orchestrator. Independent visual review and shipping remain with Claude's workflow.

