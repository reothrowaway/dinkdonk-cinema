# Astra job 149: sound samples for the cataclysm, queue 147 (25 Dec 2026)

Read AGENTS.md and the table of seconds in docs/cataclysm.md. Worktree `standby-cataclysm`, branch `work/sound-25dec`. No servers, no browsers, no GPU.

Goal: samples the owner picks from by ear. Nothing goes into the cinema yet.
Owner's words: "the thing that's lacking rn, is ambient sound, i want you to task astra to make a few samples, the theme is ambient horror music, first one should be the sound that plays while the cataclysm is unfolding, something based on this: https://www.youtube.com/watch?v=vd3H-3c0gHQ the second one is a loop that plays when everything is settled, based on this: https://www.youtube.com/watch?v=V0l1KWyyb8A"

**Listen first** (owner, 25 Dec 2026: "astra should listen to those files, since it can 'listen'"). The owner puts both into `roxy3d/cataclysm140/sound149/ref/`. Listen to each from start to end before you make anything, and write in the notes what you hear: the build-up over time, registers, textures, space, density, loudness, what makes it frightening or mournful. The samples answer that, second by second where it helps. If the files are missing, stop and say so.

What they are: the first is the siren scene of Silent Hill (2006): a far, rising siren over an empty town, dread, metal, everything turning wrong. The second is the end credits of HBO's Chernobyl: mourning, slow and wide, low drones, the feeling after a catastrophe.

**Original work only.** Take the mood, never the material: no sample, melody, chord sequence, chant or siren recording from either. The two files are for your ears only: never process, cut or copy them into a sample. The owner streams this, so it must be free of any claim. Make every sound yourself (synthesis and your own processing in Python, in a venv inside the output folder). No online generators, no accounts, no sample packs.

**A. Unfolding, 3 different ideas (A1, A2, A3), each 100 s, once, not a loop.** It follows the event: 0-8 a tremor nobody trusts yet; 8 first jolt; 18-30 the street drops away from left to right, the lights fail section by section; 30-31 dark, almost silent; then red emergency light; 36, 41 and 47 the three heavy breaks, debris; 52-74 lava rises; 92 the shaking ends. The last 8 s must fade so that B can take over.
**B. Settled, 3 different ideas (B1, B2, B3), each 90-150 s, a seamless loop.** It may run for an hour under people talking and a film chat: sparse, no beat, no hook that annoys the tenth time, nothing that sounds like a voice saying words.
Make the three of each really different (for example siren-led, sub and metal, strings-like; drone, far choir-like tones, wind and creaking structure), and say in one line what each is.

Limits: **no real alert sound** (47 CFR 11.45): nothing like the EAS or WEA tones, no 853/960 Hz pair, no data bursts; a siren must be clearly musical and invented. No sudden peak that hurts on headphones. No screams, no crying, nobody dying. Stereo, 48 kHz. About -20 LUFS for A and -26 LUFS for B, true peak under -2 dBTP. Leave room around 1-4 kHz for a streamer's voice.

Check by measurement and by listening: loudness and true peak of each file; the loop's seam (play the end into the start twice, and compare the level and spectrum across it); that A's hits fall within 0.15 s of the event's seconds; that A3-into-B1 style handovers work for every pair at second 92-100.

Deliver in `roxy3d/cataclysm140/sound149/`: `A1.wav`...`B3.wav`, the same as `.mp3` (192 kbit/s; ffmpeg: C:/Users/maxsp/.stacher/ffmpeg.exe), for each B also `B1-seam.mp3` (last 10 s into the first 10 s), and the scripts. Notes in `roxy3d/NOTES-149-sound.md`: one line per sample, what you hear, the measurements, your own favorite of each with the reason, and what you are unsure about. No commits. Stop at a clean point at 90% weekly usage. End with a STATUS line.
