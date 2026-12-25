# Cataclysm sound auditions · 25 Dec 2026

## Listening log before the second drafts

I listened to both supplied WAVs from beginning to end, in order, at normal speed. I heard audio through the model's audio input. FFmpeg streamed short consecutive 96 kb/s MP3 previews from the WAVs in memory. I didn't listen on the owner's speakers or headphones. These are listening impressions with approximate times. The earlier attempts in `before-listening/` predate that listen. No reference audio goes into the drafts.

### unfolding-silent-hill-siren.wav · 2:54.45

| Time | What I hear |
|---|---|
| 0:00–0:19 | Thin, very soft high haze with a string quality, then a close whisper and individual breaths in a lot of empty space. It gets quieter before anything threatening arrives. |
| 0:19–0:41 | Steps with little hard edges. A low hollow pressure arrives underneath, with a much more distant metallic groan that keeps returning. The near sounds make the depth obvious. |
| 0:41–1:04 | Little scrapes and taps. A narrow, higher ringing sound lifts out of the low murk, passes behind the footsteps and thins away. |
| 1:04–1:23 | Breathing and small footfalls again. The high sound hangs on until almost everything has drained away. The wait feels long. |
| 1:23–1:33 | A low, unstable, almost liquid moan rolls in from far away. A loud human call cuts across it. |
| 1:33–1:55 | A hard metallic slam changes the scale. Calls and a smaller distant voice, then a very conspicuous repeating sequence of hollow knocks, backward-sounding scrapes and clattering. It feels as though the surroundings have jammed. |
| 1:55–2:23 | The pattern drops away. Isolated steps, another big metal punctuation about 2:03, a call getting softer and smaller, then a pocket of nearly dead air. |
| 2:23–2:54 | Only now does the big siren take over. Each swell reaches out over the empty space and leaves a ragged, wavering wash behind. The low roar grows under the last pass, the top frays and the whole thing sinks away. The wait and the growing distance between near and far sounds do much of the frightening work. |

### settled-chernobyl-credits.wav · 2:37.34

| Time | What I hear |
|---|---|
| 0:00–0:13 | A low hollow tail, then a thin scratchy flutter in irregular little bunches, almost like something catching on a wheel. Much more exposed than I expected. |
| 0:13–0:34 | The rattling gets bigger and coarser. There is a faint high edge and a very low vibration growing beneath it. Lots of movement with very little forward speed. |
| 0:34–0:56 | A dark, wide, sustained sound wells up until the rattle seems much farther back. The lower register feels enormous by comparison. |
| 0:56–1:14 | Very distinct dry little metallic snaps against that space. A finer ticking or trickling layer comes in. The wash briefly falls out around 1:13. |
| 1:14–1:40 | The sound opens out again. A higher, almost choral or bowed quality slowly comes through the machinery. I hear no words. The rise feels heavy and sad. |
| 1:40–2:04 | Fairly full and loud now, with a rough, shimmering upper edge and a deep continuous floor. A few close ticks still cut through. The scale changes much more slowly than the surface. |
| 2:04–2:37 | The metallic texture swells, thins and briefly catches again. A particularly clear snap and drop around 2:22, then the rattle recedes into a long hollow tail. The machinery seems to go on after everything else is gone. |

For these local, nonmusical effects I want to keep the empty foreground, depth, rough surfaces and long changes in pressure. I am leaving out the voices, alarm, score and conspicuous repeating pattern. The goal for the loops is to keep some of that weight without a recognizable event announcing each repeat.

## What to play

**My pick is [A1 into B2](cataclysm140/sound149/audition/A1-B2.mp3).** The air seems to come from farther away as the street goes. After the last break, that same space sounds empty. B1 would be my alternate for a talk-heavy hour.

| Sample | What I heard and how close it comes |
|---|---|
| [A1 · The shaft](cataclysm140/sound149/A1.mp3) | Small close clicks, a deep impact and a distant rising rush. Closest to the last 31 seconds of the first reference in scale and dread, with a more hollow, watery wobble in place of its unmistakable siren. |
| [A2 · Buckling steel](cataclysm140/sound149/A2.mp3) | Groaning metal catches against a very low rumble. Fairly close to the jammed machinery around 1:33, less lonely than the ending. The repeated starts can sound like an engine. |
| [A3 · Loose glass](cataclysm140/sound149/A3.mp3) | Little pieces skitter over a thin, cold draft, then the steam takes over. Closer to the early footsteps and high haze than to the final threat. The most active foreground. |
| [B1 · Below the floor](cataclysm140/sound149/B1.mp3) | Distant ventilation, low vibration and a few soft catches. Good match for the weight under the rattle at 0:34–0:56, less of the sadness. Least distracting. |
| [B2 · Broken seals](cataclysm140/sound149/B2.mp3) | Air moving through an empty hall with a higher, wavering edge and occasional grit. Closest to the mournful breadth after 1:14, though much thinner and more even than the credits at their loudest. |
| [B3 · Loose shutter](cataclysm140/sound149/B3.mp3) | A wind-driven rattle, pauses and a few isolated snaps. Closest to the opening mechanism and the ticks around 0:56. Feels abandoned more than mournful. The rattle could become familiar on a long run. |

I heard all six final WAVs in consecutive audio previews, the same way I heard the two references. I compared the sounds by ear against those listens. I heard each delivered seam MP3 twice in full and all nine 12-second handover MP3s. I measured both exports of each sample. I didn't listen to the six full-length MP3 encodes separately. No verdict here came from a spectrogram. A separate Astra reviewer heard excerpts of all six MP3s and each seam twice, passed them for selection and also picked A1 and B2.

## Levels and timing

All six masters are stereo 48 kHz, 24-bit PCM. MP3s are stereo 48 kHz, 192 kb/s. Durations match after gapless decoding. Each loudness cell gives integrated LUFS / true peak in dBTP from FFmpeg loudnorm input measurements. Seam previews run 20 seconds each.

| File | Seconds | WAV | MP3 | Seam MP3 |
|---|---:|---:|---:|---:|
| A1 | 100 | −20.01 / −12.31 | −20.26 / −12.56 | — |
| A2 | 100 | −19.99 / −11.27 | −20.26 / −11.46 | — |
| A3 | 100 | −19.99 / −11.55 | −20.26 / −11.81 | — |
| B1 | 120 | −26.00 / −16.83 | −26.27 / −17.09 | [−25.96 / −17.65](cataclysm140/sound149/B1-seam.mp3) |
| B2 | 113 | −26.00 / −16.42 | −26.26 / −16.68 | [−25.89 / −16.73](cataclysm140/sound149/B2-seam.mp3) |
| B3 | 137 | −26.00 / −15.49 | −26.26 / −15.76 | [−26.35 / −16.22](cataclysm140/sound149/B3-seam.mp3) |

I checked the impact attacks in the finished WAVs using the largest 20 ms rise in 500–2400 Hz energy within 200 ms either side of each cue, in 5 ms steps. Entries are milliseconds after the cue. All are within 150 ms. The page starts its last heavy jolt at 46.5 s. A short strain leads into the requested 47 s break.

| File | 8 s | 18 s | 36 s | 41 s | 47 s | 30–31 s RMS dBFS |
|---|---:|---:|---:|---:|---:|---:|
| A1 | 5 | 15 | 10 | 10 | 5 | −70.4 |
| A2 | 15 | 10 | 10 | 10 | 15 | −68.1 |
| A3 | 10 | 15 | 15 | 15 | 10 | −71.0 |

The street moved from 1.2–2.4 dB louder on the left at 18–21 s to 3.4–4.2 dB louder on the right at 27–30 s. The power cuts out at 30, the relay snaps at 31.2, and the steam builds from 52 through the lava rise. I heard no speech, scream, real alert or abrupt painful spike. The effects use filtered noise with notches at 853 and 960 Hz, no warning signal or data sequence. The strongest one-second Hann-windowed bins at those frequencies across the masters were −52.6 and −61.5 dBFS respectively. The 1–4 kHz band accounted for at least 20 dB less power than the full measured 25–4000 Hz range on each file.

## Joins and handovers

The last ten seconds run into the first ten in each seam preview. I heard no click, dropout or change of place at ten seconds on either pass. The small tick early in B1's preview precedes the join. The shutter is already moving when B3 wraps. Below are differences in dB, first two seconds minus last two, using stereo RMS and Welch band power.

| Loop | RMS | 25–110 Hz | 110–300 Hz | 300–1000 Hz | 1–4 kHz |
|---|---:|---:|---:|---:|---:|
| B1 | +0.15 | +0.31 | +0.22 | −0.18 | −0.01 |
| B2 | +0.03 | −0.25 | +0.46 | −0.02 | −0.35 |
| B3 | −0.17 | −0.13 | −0.12 | +0.03 | +0.36 |

The [nine previews](cataclysm140/sound149/audition/) cover seconds 90–102. A already has its cosine fade. B starts at 92 with an eight-second sine fade up to full level at 100. Only the first entrance of B needs that fade. Loop the plain WAV thereafter.

| From | Into B1 | Into B2 | Into B3 |
|---|---|---|---|
| A1 | Air recedes into the floor | Most natural continuation of the hollow sound | Wind slowly takes over |
| A2 | Brief hush, then a low return | Clearest change from machinery to open space | Steam gives way to wind |
| A3 | High edge falls away cleanly | Two airy textures overlap smoothly | Wind outlasts the glass |

All nine stayed continuous. A2 loses about 6.5 dB RMS from second 91 to 92 as its shaking stops. I replayed A2 into B2 and kept that audible release. The other two tails are gentler. The highest sample peak across the nine mixes was −13.4 dBFS. Per-second levels are in [measurements.json](cataclysm140/sound149/measurements.json).

## Scope and reproduction

I reused the earlier draft's noise, debris, reflection and export tools, rebuilt the foreground and backgrounds after listening and changed the random seeds. These are environmental effects only. I couldn't compose a music score directly in Python, and the brief excludes online generation. No source recording, reference extract, instrument sample or generated music enters the render. Original synthesis can't guarantee that a platform will never flag a stream.

I haven't tested an hour of repetition, headphones, small speakers, OBS or a live voice mix. B1 may disappear on small speakers. These are local auditions only. No cinema wiring or commit.

From `roxy3d/cataclysm140/sound149/`, run `.venv\Scripts\python.exe effects.py` and then `.venv\Scripts\python.exe check.py` to recreate the exports, measurements and previews. This run used Python 3.12.14, NumPy 2.3.5, SciPy 1.18.1 and the specified local FFmpeg. Neither script reads the references or earlier drafts.

STATUS · Six environmental samples checked and ready for the owner's pick. No music score or live changes.

## Round 2 · Job 151 · 25 Dec 2026

### Looking for the bass fall

**My pick is 2:52.30–2:53.25**, just before the end of the supplied Silent Hill WAV. I replayed the whole 2:54.45 in order, by ear first, then checked the low band. I replayed the last 14.45 seconds again at higher bitrate. I heard a rush over a much cleaner sound that suddenly pulls the floor away. The siren itself is already retreating when this happens.

I tracked local peaks in Hann windows across the mono sum, first across the whole file, then more closely through the candidates. These are approximate frequencies of audible layers in a mixed soundtrack. They need not all be harmonics of one source.

| Time in WAV | What I heard and what the low band shows |
|---|---|
| 0:20.7–0:21.6 | A short, soft-edged bass impact under a high ring and steps. Its body stays near 42 Hz. The level drops much more than the pitch. The distant groans through 1:22 likewise come and go over fairly steady peaks near 41 and 58–62 Hz. |
| 1:22.9–1:25.2 | A very exposed, liquid wobble. A strand slips from about 210 toward 190 Hz in the first second, with another around 270 and an uneven 50–60 Hz floor. The higher strand fades as lower ones take over. |
| 1:25.5–1:32.7 | Another low roll under the call, with smaller falls around 1:26–1:29 and 1:30.5–1:32. Overlapping ridges near 255, 190 and 145 Hz trade places. The bottom flutters rather than sliding steadily down. A good match for the unease, a weaker match for the bass motion. |
| 1:32.8–1:55 | The metallic slam and its repeated mechanical catches hit hard, then decay. The bottom keeps returning to about 42 Hz with a second broad peak around 54. The upper clank hangs near 197 and 310 Hz. No long, clean descent. |
| 2:02.9–2:04.7 | A second sharp slam. A brief slip from about 54 toward 45 Hz in the first 0.15 s over a separate rumble near 29 Hz. The longer tail holds near 46–47. |
| 2:26.6–2:32 and 2:37.7–2:42 | Two obvious high wind-downs from about 385 Hz toward 200–270 over four to five seconds. The high reflection stays behind and beats against the falling sound. The low layer near 48 Hz mostly holds. |
| 2:42–2:52 | The last rise gets much thicker. A rough low wash fills in from about 2:43. The high edge comes down from roughly 370 toward 310 Hz around 2:50–2:52 while the low rumble churns. |
| **2:52.30–2:53.25** | **The unmistakable sub drop.** In 140 ms windows stepped every 50 ms the descending peak goes from about 138 through 108 at 2:52.60, 72 at 2:52.90 and 41 at 2:53.10 to roughly 27 Hz. It falls faster through the middle and lower part, then eases out. It's strongest near the bottom. The pitch itself is smooth with weak moving overtones. A coarse rush, a ring near 160 and thinner remnants near 250 and 385 stay higher. After the bottom disappears a faint 61 Hz vibration and a wide, hollow tail remain. |

The listening script only reports spectral peaks to the console. No audio or pitch data from it feeds the effects. I chose the sense of increasing weight and the empty tail as the things to keep, with independent sound sources, timings and descents.

### Round 2 auditions

**I'd pick [M3](cataclysm140/sound149/round2/M3.mp3) into [BG](cataclysm140/sound149/round2/BG.mp3).** Listen from 0:46. The wall hits at 0:47, the bass holds up for a moment, then it gives way. That last acceleration feels closest to the drop at 2:52.3 in the film. The effects are deliberately longer to follow the picture. The references were for listening and analysis only.

| Version | What I heard against the reference |
|---|---|
| [M1 · Motor coast](cataclysm140/sound149/round2/M1.mp3) | Smooth early slide, then a grille rattling as the motor runs down. Closest to the extended sinking sensation under the siren, especially the space before the lava fall. Less abrupt than the final plunge. |
| [M2 · Steel under load](cataclysm140/sound149/round2/M2.mp3) | The street makes the longest, most prominent groan. The metal sticks, slips and catches again. Closest to the rough wavering sound behind the plunge, more physical and less clean than the bass itself. |
| [M3 · Loss of pressure](cataclysm140/sound149/round2/M3.mp3) | The cleanest sub fall with a thin sheet of metal still vibrating above it. The last wall is the standout. The lava descent is subtler under the rush, particularly on a bass-limited system. |
| [A1-loop · 2:41](cataclysm140/sound149/round2/A1-loop.mp3) | A1's shaft air and rising rush rebuilt from its noise sources. No event hits, blackout, switches or debris. |
| [BG · 5:22](cataclysm140/sound149/round2/BG.mp3) | The shaft opens into B2's hollow hall twice, at different depths and offsets, then comes back. The little dry ticks are from the original B2. The last 13 seconds and first 22 are pure shaft air. |

Two independent listeners had different favorites. The first preferred M2 for the strain at 47 s and found the lava hard to separate. I lowered the masking rush and brought the early part of the lava fall forward in all three, then rechecked the mixes. A fresh reviewer passed the revised 46–76 s section and preferred M1 for the space and long, gritty descent. I still favor M3 for the specific sub drop.

### Round 2 checks

I listened to all five finished WAVs through consecutive, normal-speed audio previews, compared the wall falls directly with the supplied ending, heard both seam MP3s twice and played all three final handovers. I checked the wall falls in mono with two 155 Hz high-pass filters in series. The upper vibration still carries the fall, especially on M2. This was a filtered listening check. I didn't test physical speakers, a live mix, an hour of repetition or the picture. I measured all exports and didn't separately audition the five full-length MP3 encodes.

All masters are 24-bit stereo PCM, 48 kHz. All MP3s are stereo 48 kHz, 192 kb/s, with decoded lengths checked. Each cell gives integrated LUFS / true peak in dBTP. The last column links the 20-second handover or seam.

| File | Seconds | WAV | MP3 | Preview MP3 |
|---|---:|---:|---:|---:|
| M1 | 100 | −20.00 / −9.79 | −20.27 / −10.05 | [−24.80 / −14.15](cataclysm140/sound149/round2/M1-BG.mp3) |
| M2 | 100 | −20.00 / −9.78 | −20.26 / −10.04 | [−25.20 / −14.81](cataclysm140/sound149/round2/M2-BG.mp3) |
| M3 | 100 | −20.00 / −8.75 | −20.27 / −9.02 | [−24.42 / −13.59](cataclysm140/sound149/round2/M3-BG.mp3) |
| A1-loop | 161 | −26.00 / −16.23 | −26.26 / −16.50 | [−26.54 / −17.28](cataclysm140/sound149/round2/A1-loop-seam.mp3) |
| BG | 322 | −26.00 / −15.46 | −26.26 / −15.73 | [−26.63 / −17.36](cataclysm140/sound149/round2/BG-seam.mp3) |

Each M uses the original A1 master for the small sounds, failures and closing air. The 8, 18, 36, 41 and 47 s attacks measured +5, +15, +10, +10 and +5 ms respectively in each final file, using the round 1 detector. At 18–21 s the left leads by 1.1–1.7 dB. At 27–30 s the right leads by 2.2–4.0 dB. The blackout at 30–31 s measures below −70 dBFS RMS in each. The 1–4 kHz band is over 26 dB below the 25–4000 Hz total on every master. I heard no alert, words or sharp overload.

The five falls start at 18, 36, 41, 47 and 52 s. Below are the strongest 23–178 Hz peaks at 25% and 90% of each fall in the finished WAVs. M2's lava reading follows a stronger upper vibration. The shaking ends at 92. Each handover covers 86–106 s with BG fading in from 92 to 100 over the existing M fade. I heard the rush recede smoothly into the shaft on all three.

| File | Street | First break | Second break | Last break | Lava |
|---|---:|---:|---:|---:|---:|
| M1 | 93 → 42 | 86 → 53 | 103 → 50 | 112 → 39 | 75 → 42 |
| M2 | 101 → 39 | 127 → 64 | 90 → 45 | 117 → 40 | 161 → 91 |
| M3 | 131 → 38 | 104 → 44 | 117 → 36 | 154 → 33 | 91 → 32 |

No click, pause or obvious reset at either seam on either pass. Both wrap on the same air, so the two-second RMS difference is +0.32 dB in each. The four band changes, in the round 1 order, are +0.22, +0.27, −0.25 and −0.01 dB. The sample steps across the wraps measured −55.34 and −55.43 dBFS respectively, smaller than nearby 99th-percentile steps.

From `sound149/`, run `.venv\Scripts\python.exe -B round2\round2.py`, then `.venv\Scripts\python.exe -B round2\verify.py`. The latter recreates the previews and [measurements](cataclysm140/sound149/round2/measurements.json). The separate `round2\listen.py 172.1 173.5 .05 .14` prints the reference peaks around the drop. Keep the original A1 and B2 WAVs and the round 1 scripts alongside the folder for reproduction.

STATUS · Round 2 ready for selection. Five masters, five full MP3s and five previews checked. No integration or commit.
