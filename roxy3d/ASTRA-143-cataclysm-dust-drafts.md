# Astra job 143: five drafts of a dustier cataclysm, queue 145 (owner, 24 Dec 2026)

Read AGENTS.md, docs/workflows/design.md (sections 1 and 2) and docs/cataclysm.md (what the event looks like today).

Goal: five clearly different ImageGen drafts of the wrecked cinema with much more debris and **settled dust**. The owner picks one; Claude then builds it in the 3D page. Drafts only, no code, no Blender.

Owner's words: "if you can make like less graphical pass on the cataclysm scene, specifically to add more, when there's destruction, there's a lot of debris and dust. I want more dusty looking overall area, not like smoke, but just dust over surfaces. [...] ask it to create some around 5 different image and drafts of what I'm asking right now, and I'll pick the one that you will try to accomplish".

Start from today's pictures, and edit them rather than inventing a new place:
- `roxy3d/cataclysm140/dust143/today-lobby.jpg` (street and lobby)
- `roxy3d/cataclysm140/dust143/today-auditorium.jpg` (auditorium)

What to do:
1. Short photo research first: rooms and streets after an earthquake or a ceiling collapse, once the air has cleared. Note where dust really lies (up-facing surfaces, seat backs and arms, steps, sills, car roofs, clean trails where people walked, clean shapes where something lay) and its colors by source (plaster, concrete, brick, wood). Link the sources in the notes. No pictures with victims.
2. Five directions A-E that differ in more than strength: how much dust, its color, where it gathers, what kind of debris (plaster chunks, ceiling panels, brick, splintered wood, glass, paper). At least one restrained and one heavy.
3. For each direction one lobby and one auditorium picture, 16:9, same direction in both.

Must stay the same in every draft: camera, layout, the film on the screen, the fissures and lava, lamps and night light, snow outside, the people and their emotes (they stay readable and in the same places). The dust is **on surfaces**: no smoke, no fog, no clouds, no haze over the picture.
Must be buildable: dust as a layer on existing materials plus scattered debris meshes; no new rooms or furniture.

Done when:
- five labelled directions, each with both rooms, told apart at a glance at 1280 wide;
- dust is visible at stream size on floor, seats or furniture and ledges, and the air is clear;
- the room is recognizably today's room;
- nobody hurt, no blood, no real brands or readable text that wasn't there.

Deliver in `roxy3d/cataclysm140/dust143/`: `A-lobby.png`, `A-auditorium.png` ... `E-auditorium.png` (without labels), and `board.jpg`: today on the first row, then A-E, one row each, lobby left, auditorium right, with the letter and a name of two to four words, legible at 1600 px wide. Notes in `roxy3d/NOTES-143-dust.md`: sources, one line per direction, which one you would pick and why, and what is hard to build in each.

Write only in those two places. No commits, no servers, no browsers with the page, no GPU timing. Stop at a clean point at 90% weekly usage. End with a STATUS line.
