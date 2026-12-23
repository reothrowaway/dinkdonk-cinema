# Astra job 138: judge four fixes the owner asked for (23 Dec 2026)
Report only: no edits, no commits. You did not build this. Worktree standby-vehicles, branch snow/steady. Ports 18780-18789, muted headless browser, real chat through
your own relay (`../dist/pkg-trim/DinkDonk-Cinema/chat-relay`), page `/cinema-3d.html?everyone=1&relay=127.0.0.1:<port>`.
**GPU: one turn of at most 2 minutes**, only while you hold `../standby/cache/gpu.lock` (mkdir it once it has been gone for 10 seconds, touch it, remove it at the end). No second turn: judge from what you have.

1. "i still don't like how the blizzard and snowstorm snow kinda fluctuates in speed". Both should now blow at one steady speed and still look like a snowstorm and a Blizzard.
   Setting `morerain` 4 = Snowstorm, 6 = Blizzard, 2 = Snow (POST /ctl/cmd {cmd:'setting',page:'lobby',key:'morerain',value:6}). About 15 s of each.
2. "some of the reflections on the vehicles windows and stuff kinda stutter and dont look right". A soft row of the street's bulbs should glide over the glass.
   `__street.send('limo')`, `__street.send('mailvan')`, `__street.add('sedan_a','-u')`.
3. "emotes go back and forth like 200 times a second if they are near other emotes". Nobody should flip to and fro; people still step round each other.
4. "don't like how they look on an user, try to remake it using pictures of the original plushie": the carried Buddy. `__smallLife.buddies(8)` hands some out. Photos of the real one are
   linked in `concepts/buddy-claw/README.md`; the new picture is `roxy3d/buddy138/buddy@2x.png`. Recognizable in the wide shot, right size next to the emotes, clean edge, no shimmer?

Each point yes or no with where, under 200 words in all, PASS / PASS WITH FIXES / FIX, to `roxy3d/NOTES-138-review.md`, stills to `roxy3d/review138/`. STATUS line at the end.
