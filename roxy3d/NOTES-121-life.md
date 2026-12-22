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
| Pigeons at the height of their perch, moving between billboards and roofs | `PERCHES`, `stepPigeons`, `three-scenery.js` | `?street2=0` |

Test read-outs: `__smallLife`, `__lobbyCart`; in the hall's frame `__seatLife`, `__cart`. Test pages need `&relay=<host:port>`, or chat reactions don't fire.

**After:** still area of the lobby 55 % -> 48 %. **Reviews:** code review (11 findings, all fixed), Astra job 120 (PASS WITH FIXES, points taken).
**Open:** owner's OK; second Astra look at the changes since 68ee96e9; GPU cost not measured; a real sub event not seen yet; OBS.
