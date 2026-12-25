# Astra job 150: lighting drafts for the cataclysm, queue 148 (25 Dec 2026)

Read AGENTS.md. No servers, browsers, code or commits. Another session makes sound in `sound149/`: leave it alone.

Owner's words: "make a pass that specifically looks at the lighting of the lobby, also the auditorium, they look kinda washed out", then "take a screenshot of both the lobby and auditorium cataclysm, and prompt astra to make 5 drafts of each, imagegen, of how appropiate lighting for this cataclysm kinda mood would look, after that, you prompt it to choose the best one of those and you try to get the scenes close to that."

Input: `roxy3d/cataclysm140/light150/today-lobby.png` and `today-auditorium.png` (the wreck about 100 s after the start; ignore the one speech bubble).

1. Say in five lines at most what makes each room look washed out today: name the places (raised blacks, flat fill, snow too bright and even, same red everywhere, no direction, haze, whatever you see), with rough measurements of the darkest and brightest areas.
2. Look up a few real or film references for this light (earthquake at night, emergency lighting, fire and lava as the only light, power cut in a theater). Link them.
3. ImageGen: **five drafts of each room, only the light changes.** Same camera, crop, geometry, damage, people, signs and snow; no new objects, no dust layer (the owner just had one removed: it looked like snow), no fog that lifts the blacks. The five must be clearly different ideas (for example lava as the key light with deep shadows; pools of red emergency light in real darkness; cold moon against warm fire; the helicopter's searchlight and little else; a few surviving Christmas lights), and each lobby draft has an auditorium draft in the same spirit.
   It must be possible in the page: the light there is made of moonlight, red wall lamps, the lava's glow, fires, the marquee, the searchlight, the film screen, phone lights and an overall ambient level, all with falloff, contrast and color free to change. Say per draft which of these it uses and how.
   Faces and names must stay readable at stream size: that is what viewers look at.
4. **Pick the best pair** as a judge, not as its maker: mood first, then depth (real blacks, bright accents), then how well the people read. Say why it beats the other four and what you would borrow from one of them.

Deliver in `roxy3d/cataclysm140/light150/`: `L1-lobby.png` ... `L5-auditorium.png` at 1920x1080, `board.jpg` with today and all five pairs, labelled and named, and `target.md`: the numbers I should match for the pick, per room: sRGB of 12 named spots (floor by the counter, back wall between lamps, wall under a lamp, snow on the near roof, snow far, sidewalk, lava, marquee face, tree, seats, carpet, screen wall, and so on) today and in the pick, the darkest 5 % and brightest 1 %, and the share of each light. Notes in `roxy3d/NOTES-150-light.md`. Stop at a clean point at 90% weekly usage, STATUS line at the end.
