# Astra job 126: judge the new and remade street vehicles, in motion (owner, 23 Dec 2026)
Read AGENTS.md and docs/workflows/review-and-qa.md ("Visual review"). Report only: no edits, no commits. You did not build this.
Worktree standby-vehicles, branch life/vehicles. Your ports 18780-18789. Muted headless browser. Real chat only: your own copy of the relay
(`../dist/pkg-trim/DinkDonk-Cinema/chat-relay`) on a port of yours, the server with DGG_RELAY, and open
`/cinema-3d.html?everyone=1&relay=127.0.0.1:<relay port>`. Stop your own processes by PID.
**The GPU is shared** with a session that measures frame times. Take `../standby/cache/gpu.lock` for each recording: when it has been gone for 10 seconds, `mkdir` it (that fails if someone
else has it), touch it every few seconds, close your cinema page and remove the folder when done, 2 minutes at most. Never keep a cinema page open without holding it.

Owner's words: "Can we also get more vehicles that go though the road in front of the cinema", then of the twelve concepts
(`../standby-fixes/roxy3d/vehicles119/sheet.jpg`): "start all", and "I also want you to rework the current vehicles".

What is new: all seventeen vehicles. Twelve specials (snowplow, gifttruck, treewagon, pickup, pocketcar, lastcone, limo, snowtow, burgers, mailvan, courier,
garbage), and new models for sedan_a, sedan_b, taxi, patrol (police car) and bus. `?specials=1` sends only specials.
In the console: `__street.send('limo')` sends one, `__street.names` lists them, `__street.add('bus','+u',{stopAt:.16,dwell:4.5,cruise:3.2})` a bus that stops,
`__street.hold=true` stops the normal traffic, `__street.traffic` holds what is on the road (`v.u` is the place along the street, `v.cruise` the speed).
To compare with today's cars: main is served by `../standby-fixes` (use it read-only).

Moving parts to check: wheels turn with the road; plow blade, salt spinner, amber lamps; bus doors; flags on the limo; fir on the wagon; scarf on the snowman; steam from
the burger hatch; fairy lights on the ice-cream van and the garbage truck; scooter leaning; small car bobbing; the cone and the snowman face the viewer in both directions.

Look at: wide shot at 1920x1080, and a sharp close look (device scale 2, crop of the street). Both directions. Also once with the Blizzard, once with a police chase
(WEEWOO combo or `patrol` through the panel's event) and once the flight to the auditorium, where a bus and a car stand on the route.

Done when (yes or no, with where):
1. Each vehicle is recognized at once in the wide shot, in both directions. Name any that isn't.
2. They look like they belong to this street: size next to people, the bus shelter and each other, brightness, color, snow.
3. The remade sedans, taxi, police car and bus are clearly better than today's, and nothing of the old ones is missed.
4. Nothing jerks, flickers, floats, sinks into the snow or passes through people, snowbanks, the snowman or other cars.
5. Lettering is spelled right and readable up close: DEAR LEADER, NOTHING BURGERS, d.gg MAIL, d.gg TRANSIT, 05 DINK DONK, TAXI, POLICE.

Under 400 words: PASS, PASS WITH FIXES or FIX, then at most 10 points, most important first, each with what to change. Write it to
`roxy3d/NOTES-126-vehicles-review.md`, stills to `roxy3d/vehicles126/`. End with a STATUS line. Stop at a clean point at 90% weekly usage.
