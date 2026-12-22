# Astra job 108: five new object concepts, ImageGen only, queue 128 (owner, 22 Dec 2026)

Read AGENTS.md and docs/workflows/design.md (Object, steps 1-3 only).
Worktree ../standby-props108, branch astra/job108. No server or browser needed.

Goal: one ImageGen concept for each of five new objects, so the owner can pick one. The picked concept is then built in
Blender in a later job, so it must show a thing that can be modelled.
Owner's words: "think of 5 objects that could be added either to the city lobby or auditorium and task astra to generate
imagegen, after that show them to me and i pick".

## The five

The base stills in `roxy3d/objects108/base/` are today's live page from the fixed camera, the close ones at 2.5x zoom
(1920x1080). `lobby-wide.png` and `aud-wide.png` show the whole rooms. Each concept is an edit of its own base still.

| # | Base | Object and place | The life it brings |
|---|---|---|---|
| 1 | `01-pinball.png` | A full-size pinball machine on the open red carpet between the green bench and the jukebox. Backglass and playfield visible from the camera. Game name **NOTHING EVER HAPPENS** | A chatter plays it, bumpers and score light up |
| 2 | `02-subway.png` | An old city subway entrance on the sidewalk in front of Video Rental, between the street lamp and the bus shelter: stairs going down, iron railings, two globe lamps, sign **d.gg SUBWAY** | Chatters come up the stairs, warm light and steam from below |
| 3 | `03-cocoa.png` | A street vendor's hot cocoa and roasted chestnut cart on the sidewalk by the lobby glass, left of the entrance doors: striped canopy, big wheels, copper urn, chestnut pan, sign **HOT COCOA** | A vendor, a short line, steam |
| 4 | `04-plow.png` | A city snowplow truck driving down the road, blade down, salt spreader at the back, amber beacon on the cab. Replaces the bus and the red car in this still. Door lettering **d.gg PUBLIC WORKS** | Drives through now and then and pushes snow aside |
| 5 | `05-cart.png` | A theater janitor's cleaning cart on the open front floor near the red EXIT door: yellow trash bag, broom, dustpan, mop bucket with wringer, spray bottles, paper rolls. Small plate **JANNY** | The clean-up crew pushes it along the rows |

## How

1. Research each one first: a Google Images search, photos of every part and of the real setting. Link the sources and
   write a short parts list with real sizes for each object.
2. Generate from the photos and the base still. Try more than once where needed, then pick the best one yourself.

Must stay the same: the camera, the room, the lighting, the snow and Christmas look of each base still. Speech bubbles and
names may be left out. No people in the concept: the vendor, players and crew are chatters added by the page.
Write only in: `roxy3d/objects108/` and `roxy3d/NOTES-108-object-concepts.md`.

Done when (each concept):
- The object is at the place named above, stands on the floor or road, and blocks no door.
- Its size is right next to the bench, bus shelter, seats or doors in the same still.
- Same isometric camera direction and same light as the base still.
- Its parts match the real photos and read clearly. Nothing floats or melts together.
- The lettering is spelled exactly as given.
- The rest of the room still looks like the base still.

Deliver: `roxy3d/objects108/01-pinball.png` to `05-cart.png`, each one still at 1920x1080 with no labels drawn on it, and
the notes with sources, parts lists, prompts and what ImageGen changed in the room by mistake.
Limits: ImageGen only. No Blender, page code, GPU work or RunPod. No commits. Stop at a clean point at 90% weekly usage.
End with a STATUS line.
