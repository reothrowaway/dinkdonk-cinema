# More life in both rooms (owner, 22 Dec 2026) · branch life/lobby-cart, not live

Owner: "do QA on the sense of seeing what else you can add to give more life, more dynamicsm, to the scene".

**Measured first** (12 min of real chat, 751 messages, 193 chatters): two emote combos of three in a row, so laughs, claps and shocks of the
audience never fired; three chatters with the same mood within 20 s would have, about 20 times. 32 % of messages name another chatter: nothing
reacted. 55 % of the lobby picture and 73 % of the hall never moved in a minute. Awake guests sat frozen. Subs, gifts and donations reach the page and
nothing listened. The billboard pigeons had been hidden behind the building since the 3D switch.

| What | Where | Off |
|---|---|---|
| Waves: 3 chatters, same mood (or emote), 20 s; each mood rests 20 s | `core.js` `noteWave`, event `wave` | |
| Hall: eat, whisper, look, sit up; sleepers turn; reactions to waves; popcorn between guests who name each other | `three-aud-life.js` "life in the seats" | `?seats=0` |
| Hall: jannies push the cart along the front floor, sweep beside it (queue 135) | `takeCart`, `laneTo`; `three-aud.js` | `?cart=0` |
| Lobby: the same cart in the corridor of the screen doors | `cartTrip`, `stepCart`; `three-props.js` `lobby` | `?cart=0` |
| Lobby: breath, snow shaken off, snowballs/popcorn, waves, roof snow, alley arrivals, clerks at work, popcorn popping, sub celebration | "small life of the chatters", `three-crowd.js` `AIRBORNE` | `?small=0` |
| Slips on the icy sidewalk (one every 1-2 min), shivers while standing in the cold | `stepIce`, `slipPose` | `?small=0` |
| Pigeons at the height of their perch, moving between billboards and roofs | `PERCHES`, `stepPigeons`, `three-scenery.js` | `?small=0` (movement), `?street2=0` |

Test read-outs: `__smallLife`, `__lobbyCart`; in the hall's frame `__seatLife`, `__cart`. Test pages need `&relay=<host:port>`, or chat reactions don't fire.

**After:** still area of the lobby 55 % -> 48 %. **Reviews:** code review (11 findings, all fixed), Astra jobs 120 and 122 (both PASS WITH FIXES, points taken; "livelier without overload: yes").
**Open:** owner's OK; GPU cost not measured; OBS. (A real donation set off a celebration on 22 Dec.)

**Taken out (23 Dec 2026):** a guest stumbling on the stairs with popcorn. Astra job 124: nobody can tell who it was, the spot is the busiest in the hall. Limiting it to
open steps (four tries, stills) didn't help. The code is in commit e0b4db94.

**Third review (job 124, `NOTES-124-life-review.md`):** PASS WITH FIXES. The slip in the lobby lies above the pavement now and starts only away from the snowbank, the
entrance and a speech bubble.
**Clean-up after Everyone leaves:** 145 s, like live (143 s). Longer times (165-210 s) came from a test tab in the background. The hall cart stays parked during it.

**Hall motion, live and branch in turn (fixed wide shot, 135 seated, 100 s each, 23 Dec):** share of the seating area where nothing moves: live 32 %, branch 25 % and 15 %. One live run was thrown
out because the Reeducate event zoomed in. The whole picture: 82-84 % live, 75-82 % branch. Earlier figures taken with the automatic camera on (72.7 %, 25.2 %) don't count.

**Crash found and fixed by the soak test (23 Dec):** during the film the jannies only have the spots in the screen shot. While one pushed the cart past all of them, another found
no spot and `janNext` read `undefined.u`: the page reloaded (once in 9 minutes of soak). Forced on the old code: reload within 1 s. With the fix (the janny mops on and looks again after
2-4 s): 66 s in the same situation, no error. `retryWorld` in `cinema-3d.html` now logs where an error happened, not only its text.

**Long soak on 8b09a57c (23 Dec, 01:35-02:47):** 70 min of real chat, room changes every 35-70 s, film and seating phases, all twelve filters: no reload, longest wait 1.6 s,
62 cart trips in the lobby, 58 in the hall, heap 740 to 874 MB. `emote atlas full` twice (same code on main; it repacks).
**Builds:** `web/test` 8 of 8, zip and hosted build made in a scratch folder hold every changed file, the hosted build ran on a local port with its own room, no errors.
**Not checked:** OBS, 4K, GPU cost (Brief 123).
