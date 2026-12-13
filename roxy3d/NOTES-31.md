# Job 31 | Sleeping emotes | 13 Dec 2026

Reviewed all 347 [current emotes](https://r2cdn.destiny.gg/emotes/emotes.json) including 233 holiday designs, and all 325 [November emotes](https://cdn.destiny.gg/4.68.0/emotes/emotes.json). Of the 325 returning names, 210 have a different file. Hats, scarves, new poses and recolored faces moved or covered the eyes. Other old labels painted over shut eyes or left pupils visible. Before the line colour pass I changed 194 current results against the original map, including the 22 missing entries, and corrected 74 November results. The counts overlap.

| Catalog | Faces needing lids | Lids | Already closed | Covered | No eyes | Frozen canvases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Christmas | 264 | 519 | 22 | 35 | 26 | 65 |
| November | 245 | 480 | 24 | 31 | 25 | 54 |

## Matching the face

- The page, T1/T2/T3 and WebGL read the computed CSS background. They look up `Name@filename.ext` first and the plain name second. Query strings, fragments and CDN paths do not change the choice. The same geometry drives the SVG and canvas arcs. The two shot readers are byte-identical.
- The 325 November defaults survive a switch back without a rebuild. BlueWave, Cucked and TRUTHED add three ordinary defaults. There are 183 current file matches, including 19 new holiday names with no November reference. Matching labels reuse the default. Two extra file entries fit the cinema's Halloween coMMMMfy and local 36 x 32 MOPPING. Awake rendering is unchanged, including the existing local MOPPING shortcut in the awake atlases.
- Listening begins with its face offscreen. The still now shows frame 108 of the current GIF or 89 of the November APNG, counting from zero. The decoder shares a cached still per source and frame. On a missing decoder or a failed selection the fallback freezes frame zero without drawing lids in empty space. Frame zero also explicitly freezes animated PNGs. The page keeps its 3x canvas. BINGQILIN, Clap and Klappa use the first visible sprite cell instead of a blank resting position.
- The build tool merges labels so baking one catalog preserves the other. It preserves frame numbers and handles the two case-sensitive monkaVirus / monkaVIRUS names on Windows. The sheet mounts each emote before calling SB.sleepEmote. Both sides use the same pose, with the original eyes on the left and the sleeping result on the right. This keeps moving sprites from disappearing mid-capture.

## Checks and handoff

1. Used this worktree's server on port 18781 and headless Edge. Saved the current proxy catalog and version 4.68.0 with their CSS and original image files locally. Rewrote image paths to local copies for repeatable comparison. Ran capture, labeled against native and magnified stills, baked and inspected the paired sheets. Adjusted individual colors, angles and coverage on further passes.
2. To regenerate from the local snapshots set `BASE=http://127.0.0.1:18781` and `CATALOG=/roxy3d/sleep31/xmas` or `/roxy3d/sleep31/normal`. Run `node tools/emote-sleep-build.mjs sheets roxy3d/sleep31/<catalog>` with that catalog name. The copied review sets in this worktree are `roxy3d/sleep31/xmas-sheet-00.png` through `-21.png` and `normal-sheet-00.png` through `-20.png`. All 43 copies matched their source hashes. The ignored folder stays local.
3. No console errors in capture or sheet mode. Also checked the current /dgg endpoint in both modes. All 672 catalog entries matched the intended labels. Checked CSS animation stop, 3x still size, restoration on wake, one nonblank frame from each shot and WebGL frame reader, eye centers over opaque art, and SVG vs canvas ellipse coordinates and sizes. Tested Listening with the decoder disabled too. Neither half of any review pair was blank. Checked JS syntax and LF. Closed the isolated Edge sessions and port 18781 server and verified cleanup.
4. Claude still needs the in-room check on auditorium-qa.html?everyone=1 after integration. The room pack is absent here and the relay was down at the start. The checks exercised frame sampling and canvas drawing in isolation. They do not cover a full GPU room, an OBS recording, the actual shot transitions or in-room local overrides. Fine texture on photos can still show the edge of a flat lid at high zoom. New art with an unseen filename can only use an existing plain default until reviewed.

## Decisions by emote

This table covers the initial fit and review-01. See [Line colour](#line-colour) for the later stroke changes. The two sheet numbers refer to Christmas and November respectively. Bold entries show changes from the pre-job label, including changes to the still alone. Other entries show the retained result. Hidden means covered or obscured eyes, closed means already shut, and none means no visible eyes to close.

| Emote | Sheets | Christmas | November |
| --- | --- | --- | --- |
| Abathur | 00 / 00 | hidden | **hidden to 1 lid** |
| AbaW | 00 / 00 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| ACKSHUALLY | 00 / 00 | 2 lids | 2 lids |
| ALARMA | 00 / 00 | 2 lids | 2 lids |
| AlienPls | 00 / 00 | 2 lids | 2 lids |
| ALO | 00 / 00 | **moved, resized, recolored** | 2 lids |
| AMAZIN | 00 / 00 | none | none |
| AMOGUS | 00 / 00 | none | none |
| AngelThump | 00 / 00 | **2 lids to closed, froze APNG** | 2 lids |
| ApeHands | 00 / 00 | none | none |
| ARRIVE | 00 / 00 | 2 lids | 2 lids |
| Askers | 00 / 00 | 2 lids | 2 lids |
| ASLAN | 00 / 00 | **moved, resized, tilted, recolored** | 2 lids |
| Aware | 00 / 00 | **moved, resized, recolored** | **moved, resized, tilted, recolored** |
| AWAWA | 00 / 00 | **moved, resized, recolored, fitted fill** | **moved, resized, recolored, fitted fill** |
| AwShoot | 00 / 00 | **froze APNG** | 2 lids |
| AYAYA | 01 / 01 | closed | closed |
| AYYYLMAO | 01 / 01 | **closed to 2 lids** | closed |
| BasedGod | 01 / 01 | hidden | hidden |
| BasedWatM8 | 01 / 01 | 2 lids | 2 lids |
| BEARSLEEP | 01 / 01 | **2 lids to closed** | **2 lids to closed** |
| BERN | 01 / 01 | **closed to 2 lids** | closed |
| BibleThump | 01 / 01 | **closed to 2 lids, fitted fill** | closed |
| BINGQILIN | 01 / 01 | **moved, resized, recolored, fixed blank sprite** | 2 lids |
| BlackGuyLaptop | 01 / 01 | hidden | hidden |
| BLADE | 01 / 01 | none | none |
| BLESSTINY | 01 / 01 | hidden | hidden |
| BLICKY | 01 / 01 | hidden | hidden |
| BLUBSTINY | 01 / 01 | **2 lids to 4 lids** | 2 lids |
| BlueWave | 01 / - | **Added 2 lids** | Absent |
| BOGGED | 01 / 01 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| BONK | 01 / 01 | 1 lid | 1 lid |
| BOOMER | 02 / 01 | hidden | hidden |
| BoomerSippy | 02 / 02 | none | none |
| buddy-nutcheck | 02 / 02 | **2 lids to 3 lids** | **2 lids to 3 lids** |
| BUTTSTINY | 02 / 02 | 2 lids | 2 lids |
| Cabge | 02 / 02 | none | none |
| CamOnIngerland | 02 / 02 | hidden | hidden |
| catJAM | 02 / 02 | **froze APNG** | none |
| CAUGHT | 02 / 02 | hidden | hidden |
| Chatting | 02 / 02 | none | none |
| CheckEm | 02 / 02 | 2 lids | 2 lids |
| CHEERSTINY | 02 / 02 | closed | closed |
| ChibiDesti | 02 / 02 | 2 lids | 2 lids |
| CHILLS | 02 / 02 | **froze APNG** | **froze APNG** |
| ChokeDank | 02 / 02 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| Chud | 02 / 02 | **moved, resized, recolored** | **moved, resized, recolored** |
| CINEMA | 02 / 02 | 2 lids | 2 lids |
| Clap | 03 / 02 | **fixed blank sprite** | none |
| Classic | 03 / 03 | **moved, resized, recolored** | 2 lids |
| Clueless | 03 / 03 | **moved, resized, tilted, recolored** | **moved, resized, recolored** |
| COGGERS | 03 / 03 | **moved, resized, recolored** | 2 lids |
| COKEJAW | 03 / 03 | 2 lids | 2 lids |
| ComfyAYA | 03 / - | **Added closed** | Absent |
| ComfyBuddy | 03 / 03 | closed | closed |
| ComfyCat | 03 / 03 | 2 lids | 2 lids |
| ComfyDog | 03 / - | **Added 2 lids** | Absent |
| ComfYEE | 03 / 03 | **moved, resized, recolored** | **moved, resized, recolored** |
| ComfyFerret | 03 / 03 | **moved, resized, recolored** | 2 lids |
| coMMMMfy | 03 / 03 | **moved, resized, recolored** | 1 lid |
| Concerned | 03 / 03 | 2 lids | 2 lids |
| Cooked | 03 / 03 | 1 lid | 1 lid |
| COOMER | 03 / 03 | **moved, resized, recolored** | 2 lids |
| COPIUM | 03 / 03 | **froze APNG** | hidden |
| CORNPOP | 04 / 03 | 2 lids | 2 lids |
| CRACKED | 04 / - | **Added 2 lids** | Absent |
| CROPSTINY | 04 / 03 | 2 lids | 2 lids |
| CuckCrab | 04 / 03 | hidden | hidden |
| Cucked | 04 / - | **Added 2 lids** | Absent |
| CUTESTINY | 04 / 04 | closed | closed |
| CUX | 04 / 04 | 2 lids | 2 lids |
| DaFeels | 04 / 04 | **moved, resized, recolored** | 2 lids |
| DAFUK | 04 / 04 | **moved, resized, recolored** | **moved, resized, recolored** |
| Dancer | 04 / - | **Added 2 lids** | Absent |
| DANKMEMES | 04 / 04 | 2 lids | 2 lids |
| DankWave | 04 / 04 | **moved, resized, tilted, recolored** | **froze APNG** |
| DatGeoff | 04 / - | **Added 2 lids** | Absent |
| DCOLON | 04 / 04 | **moved, resized, recolored** | 2 lids |
| DEATH | 04 / 04 | none | none |
| DEPRESSTINY | 04 / 04 | hidden | hidden |
| DERPSTINY | 05 / 04 | **moved, recolored** | 2 lids |
| DestiSenpaii | 05 / - | **Added 2 lids** | Absent |
| dggL | 05 / 04 | **moved, resized, recolored** | 2 lids |
| DinkDonk | 05 / 04 | **moved, resized, recolored, froze APNG** | **froze APNG** |
| diNoThanks | 05 / 04 | 2 lids | 2 lids |
| diNOWAY | 05 / 04 | **moved, resized, recolored** | **moved, resized, recolored** |
| DISGUSTINY | 05 / 04 | closed | closed |
| DITCHSTINY | 05 / 04 | hidden | hidden |
| DonoWall | 05 / 05 | hidden | hidden |
| DONTSAYIT | 05 / 05 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| DOUBT | 05 / 05 | 2 lids | 2 lids |
| DRAMA | 05 / - | **Added 2 lids** | Absent |
| Dravewin | 05 / - | **Added 2 lids** | Absent |
| DuckerZ | 05 / 05 | **recolored** | 1 lid |
| DURRSTINY | 05 / 05 | **moved, resized, recolored** | **resized, recolored** |
| EatFresh | 05 / 05 | **froze APNG** | **froze APNG** |
| ECH | 06 / 05 | **moved, resized, tilted, recolored** | 1 lid |
| EVIL | 06 / 05 | **moved, resized, tilted, recolored** | 2 lids |
| FeedNathan | 06 / 05 | **moved, recolored** | 2 lids |
| FeelsAmazingMan | 06 / - | **Added 2 lids** | Absent |
| FeelsBadMan | 06 / 05 | 2 lids | 2 lids |
| FeelsBirthdayMan | 06 / 05 | **moved, resized, recolored** | **moved, resized, recolored** |
| FeelsDankMan | 06 / - | **Added 2 lids** | Absent |
| FeelsGimiMan | 06 / 05 | 2 lids | 2 lids |
| FeelsGoodMan | 06 / 05 | **moved, resized, recolored** | 2 lids |
| FeelsOkayMan | 06 / 05 | **moved, resized, recolored** | 2 lids |
| FeelsOrbMan | 06 / 05 | 2 lids | 2 lids |
| FeelsPeekMan | 06 / 05 | **moved, resized, recolored** | 2 lids |
| FeelsStrongMan | 06 / 06 | **moved, resized, recolored** | 2 lids |
| FeelsWeirdMan | 06 / 06 | **moved, resized, recolored** | 2 lids |
| FellForItAgain | 06 / 06 | none | none |
| FerretLOL | 06 / 06 | **moved, resized, recolored** | **1 lid to 2 lids** |
| fishEZ | 07 / - | **Added hidden** | Absent |
| Fishge | 07 / 06 | **moved, resized, recolored** | **moved, resized, recolored** |
| FISHIES | 07 / 06 | **hidden to 1 lid, froze APNG** | **hidden to 1 lid** |
| FishShy | 07 / 06 | **froze APNG** | **froze APNG** |
| FiveHead | 07 / 06 | **moved, resized, tilted, recolored** | 2 lids |
| FlawlessVictory | 07 / 06 | closed | closed |
| FLIPMYBURGER | 07 / 06 | **froze APNG** | **froze APNG** |
| ForYou | 07 / 06 | **2 lids to hidden** | 2 lids |
| FourHead | 07 / 06 | **moved, resized, recolored** | 2 lids |
| FrankerZ | 07 / 06 | **moved, resized, recolored** | **moved, resized, recolored** |
| gachiGASM | 07 / 06 | closed | closed |
| GAENGSTALKED-IN-YOUR-ATTIC-OHIO-STATE-STUDENT-MAKES-THOUSANDS-A-MONTH-AS-A-GAMING-STREAMER | 07 / 06 | 2 lids | 2 lids |
| GAGAGA | 07 / 06 | closed | closed |
| GAMBA | 07 / 07 | **froze APNG** | **froze APNG** |
| GameOfThrows | 07 / 07 | none | none |
| GatoPls | 07 / 07 | **froze APNG** | **froze APNG** |
| GIGACHAD | 08 / 07 | 2 lids | 2 lids |
| GLIZZY | 08 / 07 | 2 lids | 2 lids |
| glorp | 08 / 07 | **moved, resized, recolored** | 2 lids |
| GODSTINY | 08 / 07 | **moved, resized, recolored** | 2 lids |
| GRUG | 08 / 07 | **moved, resized, recolored** | 2 lids |
| GSN | 08 / 07 | closed | closed |
| guh | 08 / 07 | **moved, resized, recolored** | 2 lids |
| HACKERMAN | 08 / 07 | hidden | hidden |
| haHAA | 08 / 07 | **moved, resized, recolored** | **moved, resized, tilted, recolored** |
| HEIMERDONGER | 08 / 07 | hidden | hidden |
| hesRight | 08 / 07 | **moved, resized, recolored** | **moved, resized, recolored** |
| hhhehhehe | 08 / 07 | 1 lid | 1 lid |
| Hmm | 08 / 07 | 2 lids | 2 lids |
| HMMSTINY | 08 / 08 | **moved, resized, recolored** | **resized, recolored** |
| Hollow | 08 / 08 | none | none |
| HUH | 08 / 08 | **closed to 2 lids** | closed |
| IDidntKnowThat | 09 / 08 | 2 lids | 2 lids |
| IKneel | 09 / 08 | hidden | hidden |
| IKnowWhatYouAre | 09 / 08 | 2 lids | 2 lids |
| IMEANNN | 09 / 08 | 2 lids | 2 lids |
| IMPRESSED | 09 / 08 | 2 lids | 2 lids |
| INFESTINY | 09 / 08 | hidden | hidden |
| INREALLIFE | 09 / 08 | 2 lids | 2 lids |
| ITSBECAUSEYOUREYELLING | 09 / 08 | 2 lids | 2 lids |
| ItsFine | 09 / 08 | **moved, resized, recolored** | **moved, resized, recolored** |
| JAMSTINY | 09 / 08 | **moved, resized, tilted, recolored** | 2 lids |
| JARVIS | 09 / 08 | **moved, resized, recolored** | **moved, resized, recolored** |
| JOEVER | 09 / 08 | 2 lids | 2 lids |
| JustCantProveItYet | 09 / 08 | hidden | hidden |
| Kappa | 09 / 09 | **hidden to 2 lids** | **hidden to 2 lids** |
| KappaRoss | 09 / 09 | 2 lids | 2 lids |
| KEK | 09 / 09 | 2 lids | 2 lids |
| KING | 10 / - | **Added 2 lids** | Absent |
| Klappa | 10 / 09 | **hidden to 2 lids, fixed blank sprite** | **hidden to 2 lids** |
| KYEK | 10 / 09 | 2 lids | 2 lids |
| KYSNOW | 10 / 09 | 2 lids | 2 lids |
| LeRuse | 10 / 09 | 2 lids | 2 lids |
| LETHIMCOOK | 10 / 09 | **3 lids to 4 lids** | **3 lids to 4 lids** |
| LIES | 10 / 09 | **moved, resized, tilted, recolored** | 2 lids |
| LifeIsGreat | 10 / 09 | 2 lids | 2 lids |
| Listening | 10 / 09 | **none to 2 lids, frame 108** | **none to 2 lids, frame 89** |
| LOCKEDIN | 10 / 09 | 2 lids | 2 lids |
| Lonely | 10 / 09 | **moved, resized, recolored, froze APNG** | 2 lids |
| lookDown | 10 / - | **Added 2 lids, fitted fill** | Absent |
| Looking | 10 / 09 | **moved, resized, tilted, recolored** | 1 lid |
| LookUp | 10 / 09 | **moved, resized, recolored, fitted fill** | 2 lids |
| LUL | 10 / 09 | closed | closed |
| LULW | 10 / 10 | closed | closed |
| LUPUS | 11 / 10 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| MALARKEY | 11 / 10 | **moved, recolored** | 2 lids |
| MarioPissing | 11 / 10 | 1 lid | 1 lid |
| MASTERB8 | 11 / 10 | **2 lids to 1 lid** | 2 lids |
| Memegasm | 11 / 10 | 2 lids | 2 lids |
| mhm | 11 / 10 | **hidden to 2 lids** | **hidden to 2 lids** |
| MICROAGGRESSIONS | 11 / 10 | **1 lid to 2 lids** | **1 lid to 2 lids** |
| MILKERINO | 11 / 10 | **moved, resized, recolored** | 2 lids |
| MiyanoBird | 11 / 10 | **moved, resized, recolored** | **recolored** |
| MiyanoHype | 11 / 10 | **moved, resized, recolored** | 2 lids |
| MLADY | 11 / 10 | hidden | hidden |
| MMMM | 11 / 10 | **moved, resized, recolored** | 1 lid |
| MODS | 11 / 10 | 2 lids | 2 lids |
| monkaGun | 11 / 10 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| monkaS | 11 / 10 | **moved, resized, recolored** | 2 lids |
| monkaSMEGA | 11 / 11 | **moved, resized, recolored, fitted fill, froze APNG** | **moved, resized, recolored, fitted fill, froze APNG** |
| monkaVirus | 12 / - | **Added 2 lids** | Absent |
| monkaVIRUS | 12 / 11 | **moved, resized, tilted, recolored, froze APNG** | **moved, resized, tilted, recolored, froze APNG** |
| MonkeyListening | 12 / 11 | **1 lid to 2 lids** | **froze APNG** |
| MOPPING | 12 / - | **Added 2 lids** | Absent |
| MotherFuckinGame | 12 / 11 | **moved, resized, recolored** | 2 lids |
| NAHH | 12 / 11 | none | none |
| NAILS | 12 / 11 | **moved, resized, recolored** | 2 lids |
| Nappa | 12 / 11 | **hidden to 1 lid** | **hidden to 2 lids** |
| nathanFeels | 12 / - | **Added hidden** | Absent |
| nathanLook | 12 / 11 | 2 lids | 2 lids |
| nathanOOO | 12 / 11 | **moved, resized, recolored** | 1 lid |
| nathanPEPE | 12 / 11 | 2 lids | 2 lids |
| nathanTiny1 | 12 / 11 | 2 lids | 2 lids |
| nathanTiny2 | 12 / 11 | **2 lids to none** | **2 lids to none** |
| nathanW | 12 / 11 | 2 lids | 2 lids |
| nathanWeeb | 12 / 11 | **moved, resized, recolored** | **moved, resized, recolored, fitted fill** |
| nathanYee | 13 / 11 | 2 lids | 2 lids |
| NiceMeMe | 13 / 11 | **moved, resized, recolored** | 2 lids |
| NOBULLY | 13 / 12 | **moved, resized, recolored** | 2 lids |
| NODDERS | 13 / 12 | **moved, resized, recolored** | 2 lids |
| NOOOO | 13 / 12 | 1 lid | 1 lid |
| NOPERS | 13 / 12 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| Normgasm | 13 / 12 | **moved, resized, tilted, recolored** | 2 lids |
| NOSHOT | 13 / 12 | 2 lids | 2 lids |
| NoTears | 13 / 12 | **moved, resized, recolored** | 2 lids |
| NoThanks | 13 / 12 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| NOTHINGBURGER | 13 / 12 | 2 lids | 2 lids |
| NOTMYTEMPO | 13 / 12 | **moved, resized, tilted, recolored** | 4 lids |
| NOWWHAT | 13 / 12 | **1 lid to 2 lids** | 1 lid |
| OBJECTION | 13 / 12 | **1 lid to 2 lids** | 1 lid |
| OhBrother | 13 / 12 | **moved, resized, tilted, recolored, froze APNG** | **moved, resized, tilted, recolored, froze APNG** |
| OhKrappa | 13 / 12 | **moved, resized, recolored** | 2 lids |
| OhMyDog | 14 / - | **Added 2 lids** | Absent |
| OhNo | 14 / 12 | 2 lids | 2 lids |
| OkaygeBusiness | 14 / 12 | 2 lids | 2 lids |
| OMEGALUL | 14 / 13 | none | none |
| omgBruh | 14 / 13 | hidden | hidden |
| OneGuy | 14 / 13 | 8 lids | 8 lids |
| OOOO | 14 / 13 | **moved, resized, recolored** | 1 lid |
| OverRustle | 14 / 13 | none | **none to 2 lids** |
| PAINSTINY | 14 / 13 | **moved, resized, tilted, recolored** | **moved, tilted, recolored** |
| PARDNER | 14 / 13 | **moved, resized, recolored** | 2 lids |
| PEEKSTINY | 14 / 13 | **moved, resized, recolored** | **moved, resized, recolored** |
| peepoHug | 14 / 13 | closed | closed |
| peepoRiot | 14 / 13 | **moved, resized, recolored** | 2 lids |
| peepoShy | 14 / 13 | **moved, resized, tilted, recolored, froze APNG** | **moved, resized, tilted, recolored, froze APNG** |
| PEPE | 14 / 13 | **moved, resized, recolored** | 2 lids |
| PepegaCredit | 14 / - | **Added hidden, froze APNG** | Absent |
| PepeHands | 15 / 13 | closed | closed |
| pepeJAM | 15 / 13 | **moved, resized, recolored** | 2 lids |
| PepeLaugh | 15 / 13 | **moved, resized, recolored** | 2 lids |
| pepeMODS | 15 / 13 | **moved, resized, recolored** | 2 lids |
| pepeSmug | 15 / 14 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| PepeSteer | 15 / 14 | **moved, resized, recolored, froze APNG** | 2 lids |
| pepeW | 15 / 14 | **moved, resized, tilted, recolored, froze APNG** | 2 lids |
| pepoComfy | 15 / 14 | 2 lids | 2 lids |
| PepoG | 15 / 14 | 2 lids | 2 lids |
| PepOk | 15 / 14 | **moved, resized, tilted, recolored** | 2 lids |
| PepoPunch | 15 / 14 | **moved, resized, tilted, recolored, froze APNG** | 2 lids |
| PepoThink | 15 / 14 | **moved, resized, tilted, recolored** | 2 lids |
| PepoTurkey | 15 / 14 | 2 lids | 2 lids |
| PepoTurtle | 15 / 14 | 2 lids | 2 lids |
| PepoWant | 15 / 14 | **moved, resized, tilted, recolored** | 2 lids |
| Pog | 15 / 14 | none | none |
| POGGERS | 16 / 14 | **moved, resized, recolored** | 2 lids |
| Pointless | 16 / 14 | **moved, resized, recolored** | **moved, resized, recolored** |
| POOTUBE | 16 / 14 | **2 lids to 3 lids** | 2 lids |
| POPPERS | 16 / 14 | closed | closed |
| PoroPls | 16 / 15 | hidden | hidden |
| POTATO | 16 / 15 | **moved, resized, recolored** | 2 lids |
| RAGEBAIT | 16 / 15 | 2 lids | 2 lids |
| RainbowPls | 16 / 15 | **froze APNG** | **froze APNG** |
| RapThis | 16 / 15 | **froze APNG** | **froze APNG** |
| RATTED | 16 / 15 | hidden | hidden |
| RaveDoge | 16 / 15 | **moved, resized, recolored** | 2 lids |
| REE | 16 / 15 | **moved, resized, recolored** | **moved, resized, tilted, recolored** |
| RightThere | 16 / 15 | 2 lids | 2 lids |
| RIPBOZO | 16 / 15 | 2 lids | 2 lids |
| SALUTE | 16 / 15 | 2 lids | 2 lids |
| SCHEMING | 16 / 15 | 2 lids | 2 lids |
| SCHIZO | 17 / 15 | 2 lids | 2 lids |
| SHOCKSTINY | 17 / 15 | 2 lids | 2 lids |
| ShrimpleAs | 17 / 15 | **4 lids to 1 lid** | 4 lids |
| SHROOMSTINY | 17 / 15 | 2 lids | 2 lids |
| SHRUGSTINY | 17 / 16 | 2 lids | 2 lids |
| SICKO | 17 / 16 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| SideEye | 17 / 16 | 2 lids | 2 lids |
| Sippy | 17 / 16 | none | none |
| Skip | 17 / 16 | 1 lid | 1 lid |
| SLEEPSTINY | 17 / 16 | closed | closed |
| SLUGSTINY | 17 / 16 | **moved, resized, tilted, recolored** | 2 lids |
| Slumlord | 17 / 16 | 2 lids | 2 lids |
| Smadge | 17 / 16 | **moved, resized, tilted, recolored** | 2 lids |
| SMASHit | 17 / 16 | 2 lids | 2 lids |
| smolguh | 17 / 16 | **moved, resized, tilted, recolored** | 2 lids |
| SNAP | 17 / 16 | 1 lid | 1 lid |
| SNARKMAN | 18 / 16 | 2 lids | 2 lids |
| SNIFFA | 18 / 16 | hidden | hidden |
| SoDoge | 18 / 16 | **moved, resized, tilted, recolored** | 2 lids |
| SOTRIGGERED | 18 / 16 | **moved, resized, recolored** | 2 lids |
| SOY | 18 / 17 | **moved, resized, recolored** | 2 lids |
| SoyPoint | 18 / 17 | 2 lids | 2 lids |
| SpeedLaugh | 18 / 17 | **moved, resized, recolored** | 2 lids |
| SpookerZ | 18 / 17 | **moved, recolored** | 2 lids |
| Stare | 18 / 17 | **moved, resized, recolored** | 2 lids |
| SURPRISE | 18 / 17 | none | none |
| Susge | 18 / 17 | **moved, resized, recolored, froze APNG** | **froze APNG** |
| SWEATSTINY | 18 / 17 | **1 lid to hidden** | **1 lid to hidden** |
| SWEEPING | 18 / 17 | 2 lids | 2 lids |
| TeaTime | 18 / 17 | none | none |
| TeddYEE | 18 / 17 | 2 lids | 2 lids |
| TeddyPepe | 18 / 17 | **moved, recolored** | 2 lids |
| temmieDank | 19 / 17 | **moved, resized, recolored** | 2 lids |
| TF | 19 / 17 | 2 lids | 2 lids |
| THATNINJA | 19 / 17 | **2 lids to hidden** | **2 lids to hidden** |
| ThisIsFine | 19 / 17 | **froze APNG** | **froze APNG** |
| TINYING | 19 / 18 | 1 lid | 1 lid |
| tinySuffer | 19 / 18 | **hidden to 2 lids** | **hidden to 2 lids** |
| tinyWoah | 19 / 18 | 2 lids | 2 lids |
| tonyW | 19 / 18 | **moved, resized, recolored** | 2 lids |
| TRIAD | 19 / 18 | none | none |
| triHarder | 19 / - | **Added 2 lids** | Absent |
| TRUELOVE | 19 / 18 | closed | closed |
| TRUMPED | 19 / 18 | 2 lids | 2 lids |
| TRUTHED | 19 / - | **Added 2 lids** | Absent |
| UWOTM8 | 19 / 18 | 2 lids | 2 lids |
| VeryPog | 19 / 18 | **froze APNG** | **froze APNG** |
| WAOW | 19 / 18 | **moved, resized, recolored, fitted fill** | **moved, resized, recolored, fitted fill** |
| WarmWaterPort | 20 / 18 | 2 lids | 2 lids |
| wcat | 20 / 18 | 2 lids | **moved, resized, recolored** |
| WEEWOO | 20 / 18 | hidden | hidden |
| WEOW | 20 / 18 | **hidden to 2 lids** | hidden |
| WHAAAAT | 20 / 18 | **moved, resized, recolored** | 2 lids |
| WHISPERING | 20 / 18 | hidden | hidden |
| WhoahDude | 20 / 19 | **moved, resized, recolored** | 2 lids |
| WICKED | 20 / 19 | hidden | hidden |
| widepeepoHappy | 20 / 19 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| WOOF | 20 / 19 | 1 lid | 1 lid |
| WooYeah | 20 / 19 | none | none |
| WORTH | 20 / 19 | hidden | hidden |
| Wowee | 20 / 19 | **hidden to 1 lid** | **hidden to 1 lid** |
| WWWWaiting | 20 / 19 | **moved, resized, recolored** | 1 lid |
| YAM | 20 / 19 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| YAP | 20 / 19 | 2 lids | 2 lids |
| YEE | 21 / 19 | **1 lid to 2 lids** | **1 lid to 2 lids** |
| YEEHAW | 21 / 19 | **moved, resized, recolored** | 2 lids |
| YeeLaugh | 21 / 19 | **moved, resized, recolored** | 2 lids |
| YeeMODS | 21 / 19 | **moved, resized, recolored** | 2 lids |
| YeeSmug | 21 / 19 | **moved, resized, tilted, recolored** | **moved, resized, tilted, recolored** |
| YesHoney | 21 / 19 | **moved, resized, recolored** | 2 lids |
| YIKESTINY | 21 / 20 | 2 lids | 2 lids |
| Yoda1 | 21 / 20 | **moved, resized, recolored** | 2 lids |
| YouWouldntGetIt | 21 / 20 | hidden | hidden |
| ZOOMER | 21 / 20 | **moved, resized, recolored** | 2 lids |
| ZoomerSippy | 21 / 20 | none | none |

## Review-01 | 13 Dec 2026

I checked the independent Opus 5.5 review against the native captures, pixel grids and enlarged sheet pairs. I also scanned both full sets for the same problems. All 12 stream-size findings were valid. This pass changed 27 Christmas and 27 November results. The table above includes the revisions.

**Why the colors persisted.** All 763 eye records supplied to the previous two bakes already had explicit lid colors. The tool uses those before the optional ring sampler. The fallback doubles the weight of pixels above the eye and can pick up a hat, another eye or an outline, but it never selected these colors on this run. I compared the saved values with nearby face pixels and replaced the mismatches directly. A blanket ban on white would break white faces such as WAOW. I left the fallback calculation alone and clarified the precedence in the tool.

**Shape and season.** For cropped and irregular eyes, the bake now retains an optional native-pixel fill path. The page and both canvas readers use the same path and closed arc. Other eyes keep the oval. Six names in the shared list have different source files across seasons (BOGGED, PAINSTINY, DAFUK, SICKO, NOPERS and NoThanks). I checked both versions separately. The Christmas candy cane on Abathur still has no lid. The November stalk eye now has one.

### Stream size

| Catalog | Emote | Decision and reason |
| --- | --- | --- |
| Christmas | OhMyDog | Fixed. Added a wider red-lit lid over the glowing center and matched the other lid to the lighter fur. |
| Christmas | FeelsAmazingMan | Fixed. Matched the green face under the hat and refitted the slanted pair. |
| Both | Fishge | Fixed. Used blue from the Christmas face and orange from November, with a matching darker arc in each. |
| Christmas | lookDown | Fixed. Green fills follow the tapered whites down to the pupils. |
| Christmas | LookUp | Fixed. Replaced the white discs with green fills fitted to the top of the head. |
| Christmas | Smadge | Fixed. Matched the green face and the cooler color near the tears. Kept the green November lids. |
| Christmas | BibleThump | Fixed. Extended the fill into the surrounding reindeer fur and shortened the arc above the muzzle. |
| Christmas | Looking | Fixed. Narrowed and angled the green lid along the visible sliver at the edge. |
| November | Abathur | Fixed. Covered the illuminated stalk eye with a blue-green lid. |
| November | nathanTiny2 | Fixed. The red shirt shows a logo and no head. Removed both lids and marked it none, like the Christmas sweater. |
| November | monkaSMEGA | Fixed. Matched the green face and bounded both fills inside the crop. Also fitted the white Christmas snowman's eyes to the crop. |

### Close-ups

| Catalog | Emote | Decision and reason |
| --- | --- | --- |
| Both | DONTSAYIT | Fixed. Raised and shortened the pair to clear the bottom crop and matched the reddish shadows. |
| Both | Chud | Fixed. Small gray lids fit inside the glasses. |
| Both | ChokeDank | Fixed. Switched from olive-tan to cheek green and adjusted the angles. |
| Both | BOGGED | Fixed. The original fills were muted pink-brown. Softened the near-black arcs and separated the tan holiday lighting from November's rose tones. |
| Both | tinySuffer | Fixed. Matched each side to the adjacent cheek and moved the left lid over the eye. |
| Both | JARVIS | Fixed. Replaced beige with the cooler, darker tones of the eye sockets. |
| Both | PEEKSTINY | Fixed. Sampled the blue face and tightened the pair inside the outline. |
| Both | PAINSTINY | Fixed. Moved the Christmas eyes onto the blue-lit face. Kept the November purple lighting with a darker right lid. |
| Both | ItsFine | Fixed. The rear face's red mark is the mouth. Moved that arc to the faint eye above it and used neutral ink on white. |
| Both | DAFUK | Fixed. Used pale cream to soften the saturated peach and fit each pose separately. |
| Both | SICKO | Fixed. Centered the angled lids over the dark sockets in each pose and reduced the heavy outlines. |
| Both | NOPERS | Fixed. Pulled the left lid inside the silhouette and adjusted the right to cover the white corners. |
| Both | NoThanks | Fixed. Shortened the left lid and followed the narrower Christmas pose separately. |
| Both | WAOW | Fixed. Fitted the white fills between the hair strokes and narrowed the arcs. |
| Both | AWAWA | Fixed. Fitted the tall irises with shorter arcs and warmer skin fills that follow the hairline. |
| Christmas | dggL | Fixed. Recentered both small blue lids on the dark dots. |
| Christmas | monkaGun | Fixed. Enlarged and lowered the left fill to cover the rim. November uses the same file. |
| Christmas | PepegaCredit | Fixed. The striped box hides the eyes. Removed the green spot from the stripe and marked the eyes hidden. |
| Christmas | Nappa | Not changed. A white snowflake covers the far eye in the frozen globe. The near eye is visible. November shows two unobscured eyes and keeps two lids. |
| November | nathanWeeb | Fixed. Followed the iris boundaries under the bangs and shortened the arcs. |
| November | haHAA | Fixed. Lightened both sides with a warmer left and pinker right. |
| November | REE | Fixed. Used reddish orange and flattened the arcs along the narrow eyes. |
| November | DURRSTINY | Fixed. Matched the shaded skin around the eyes instead of the forehead highlight. |
| November | MiyanoBird | Fixed. Replaced gray-tan with cream from the face. |
| November | FrankerZ | Fixed. Darkened the left lid to match the brown fur, clear of the white blaze. |
| November | HMMSTINY | Fixed. Darkened the right lid in the shaded fur. |

**Verification.** Re-baked both catalogs and regenerated all 43 sheets on port 18781. Checked the revised cells at enlarged and small sizes. All 672 entries matched the intended lookup. The isolated Edge checks covered both tool modes, the shot and WebGL frame readers, nonblank stills, wake-up, SVG and canvas ellipse geometry, and matching mask and arc paths. All passed without console errors. The review PNGs keep their original names in the local sleep31 folder. The room check and independent re-review are still pending. On enlarged photos, a flat lid can remain distinguishable from the surrounding texture.

## Line colour

13 Dec 2026. The bake used to keep an explicit line color, even if it came from an older drawing. Without one it searched for the darkest pixel, including the pupil. Both paths could put a black arc on a face drawn in green.

The bake now keeps the fitted lid fill and samples the seventh field of every eye again from its own native still. The automatic search excludes the inner 78% of each rotated eye and pixels with alpha below 160. It favors dark strokes near the eye rim, brow or face contour with adjacent lighter pixels and nearby pixels of similar darkness. It scores color against the lid palette, strongly favoring dark greens on green faces and penalizing bright trim. Where a photo has no drawn line, it uses a nearby shaded edge. The result is one source pixel. Black remains eligible when the artwork supports it.

Colors below follow the saved eye order. A single value applies to both eyes.

| Emote | Christmas before | Christmas after | November before | November after |
| --- | --- | --- | --- | --- |
| FeelsStrongMan | #161011 | #283b1e / #273b1f | #000000 | #2c3928 |
| FeelsGoodMan | #161011 | #1c3610 / #1f3d0e | #000000 | #172f0f / #1c2f16 |
| PEPE | #161011 | #131f09 / #283c13 | #000000 / #0b0906 | #172c01 / #1b2615 |
| monkaS | #161011 | #3d5330 / #36401f | #000000 | #203c13 / #20490a |
| FeelsOkayMan | #161011 | #1e3712 / #132909 | #000000 | #102e03 / #14260d |

At close range the widest arcs looked heavier than the roughly one-pixel contours on Pepe. I reduced the shared SVG and canvas width multiplier from 0.45 to 0.36 and the range from 0.7-1.4 to 0.65-1.0 native pixels. Eye positions, arc paths, masks, fills, frame choices and classifications stayed the same.

- Inspected zoomed awake and asleep pairs across both catalogs, including every green face and Pepe variant. Rechecked noses and Christmas trim after adjusting the sampler. The local comparison `roxy3d/sleep31/linecolour-before-after.png` shows the previous and revised sleeping versions of 24 emotes, 12 per catalog.
- In the first pass I checked every sampled color against the corresponding still outside the eye centers. Of 519 Christmas lids, 508 changed. Of 480 November lids, 453 changed. All three lids on the two local overrides changed. All 260 green-lid occurrences use strokes with green stronger than red or blue.
- At 151ba98c I counted 123 pure black strokes and 286 instances of #161011 among 770 stored lids. There are now zero of either among 822 stored lids. The map grew from 486 to 513 entries because 27 more Christmas files need their own ink even though their eye positions match November. Catalog totals count shared labels in both sets.
- Rebuilt twice on port 18781 with identical SHA-256 results. To repeat, use the BASE setting above and set CATALOG for each of normal, xmas and local in turn. Run `node tools/emote-sleep-build.mjs bake roxy3d/sleep31/<catalog>/bake.json` for each, then regenerate the two sets of sheets. Verified all 43 copies by hash. All 672 isolated checks passed, including SVG and canvas stroke color and width, freeze and wake. No room or OBS run in this pass.

### Independent review follow-up, 13 Dec 2026

At 30-60 px, the automatic search sometimes favored a blended edge, a nearby decoration or a brighter stroke. The inner exclusion also skipped real rim pixels on small eyes. For 15 arcs on 10 drawings the sampler now reads reviewed native pixel coordinates on each bake, keyed by emote and image filename. These points can reach inside the automatic search boundary. Unmarked eyes and new filenames keep the automatic search. Only stroke colors changed in this follow-up.

| Art | Review result | Sample and reason |
| --- | --- | --- |
| Christmas FeelsStrongMan | Fixed both | #3b592b / #354f27 became #283b1e / #273b1f. The brows blend into the skin. The darker greens come from the bottom edge of this drawing at (13,31) and (23,30). |
| Christmas Cucked | Fixed both | #40541b / #334015 became #142012 from the upper left eye rim. The old left sample was on the propeller. |
| ItsFine, both sets | Fixed rear eye | #3e1f24 became #2c2c2c from the neutral face outline beside the maroon mouth mark. |
| Christmas ASLAN | Fixed right | #802c28 became #4c3204 from the cheek contour away from the nose. |
| Christmas ComfyFerret | Fixed left | #877a70 became #292929 from the upper rim above the black center. |
| ALARMA, both sets | Fixed both | #824940 / #70433b became #1a0c0b / #261412 from the outer edges above the glow. Both catalogs use the same drawing. |
| November PEPE | Fixed both | #234300 / #283c20 became #172c01 / #1b2615 from the darker side and upper contours. |
| November pepeJAM | Fixed left | #224618 became #142d11 to match the darker right outline. Kept the right arc. |
| peepoShy, both sets | Fixed both | #253919 / #1b300f became #0e1909 / #070d05 from the top outline of the shared drawing. |
| November PepOk | Unchanged | #1c5000 already matches the dark green line between the eyes. The darker pixels under the eyes belong to the pupils and their blended edges. |
| November PepoPunch | Fixed right | The catalog spells PepePunch as PepoPunch. Kept #15240e on the left and replaced #284215 with the darker upper contour #19250f on the right. |

Compared the original face, previous arcs and revised arcs at 30, 45 and 60 px in headless Edge on 18781, then checked enlarged pairs. The local size checks are in `sleep31/lc2-xmas-sizes.png` and `sleep31/lc2-normal-sizes.png`. Each group runs awake, previous, revised from left to right. The 24-pair comparison also shows the new colors.

Both bakes matched by SHA-256. All 1,002 lid occurrences matched source pixels and all 672 isolated checks passed. Verified no blank halves in 43 regenerated sheets. Overwrote and byte-checked the 10 affected review copies, Christmas 00, 03, 04, 06, 09, 14 and November 00, 08, 13, 14. No room or OBS run.
