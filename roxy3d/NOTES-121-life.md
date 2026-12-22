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
| Hall: somebody misses a step on the stairs with popcorn (at most one every 40 s, lights up) | `mayTrip`, `stumble` | `?seats=0` |
| Pigeons at the height of their perch, moving between billboards and roofs | `PERCHES`, `stepPigeons`, `three-scenery.js` | `?small=0` (movement), `?street2=0` |

Test read-outs: `__smallLife`, `__lobbyCart`; in the hall's frame `__seatLife`, `__cart`. Test pages need `&relay=<host:port>`, or chat reactions don't fire.

**After:** still area of the lobby 55 % -> 48 %. **Reviews:** code review (11 findings, all fixed), Astra jobs 120 and 122 (both PASS WITH FIXES, points taken; "livelier without overload: yes").
**Open:** owner's OK; GPU cost not measured; OBS. (A real donation set off a celebration on 22 Dec.)
