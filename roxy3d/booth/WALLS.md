# The booth's walls: contract for the people who build them (31 Dec 2026)

Owner (spoken, 30 Dec 2026): "search the internet for a bunch of pictures of projectionist rooms from cinemas in the 90s. Based on that, you make the room ... you try to find a way to integrate the controls into this look. For
example, if you have a rack ... then for this rack maybe you add one that's specifically something related to the events ... that you can select buttons for, like to trigger an event ... Things that are repurposed so we can do the
stuff that we wanted, right? Like the settings from the control panel." "When I see this tomorrow, I want to see the finished room. Everything done. Looking correct."

So: real booth equipment first (`standby/roxy3d/NOTES-172-booth-research.md` and its photos in `standby/roxy3d/booth172/research/`), our functions built INTO it. Not the drawings W1-W4. No wood paneling, no brass, nothing from the 50s or
the 2000s, no real brands or logos (invent maker names: DINK DONK, DINKSOUND, DGG AUDIO).

## Who builds what
One module per station, `st_<station>.py`, all at the same time. Place (page metres), and the real booth gear that carries it (from the research; the builder studies those photos and finds more):

| station | atlas | place | carried by |
|---|---|---|---|
| shows | wall1 | right wall (x 14.4, faces -x), z 16.05-17.65 | two 19 inch racks: an event playback/automation rack. 14 show keys that light up in a playback unit, transport keys, the options as trim and selector units, `crt cast` as a small rack monitor |
| ropes | wall1 | right wall, z 17.95-19.35 | wall-hung automation cabinet with open door and relay cards behind a front panel: the 15 timed events as programmed cue buttons, one auto switch per room |
| cues | wall2 | back wall (z 20.4, faces -z), x 12.65-14.15 | the make-up bench: two rewinds with cranks, three splicers, film counter, wall rack with 4 rows of 10 film pockets with blue labels, tape, sheets on the wall, reels and cans below. Only `display cues` works; it is the room's best 90s picture |
| people | wall2 | back wall, x 10.60-12.30 | the house manager's position: monitor with the seating plan (`crt seats`), keyboard, intercom station, usher call panel, key cabinet |
| queue | wall2 | back wall, x 9.10-10.30 | box office link: wall panel with 3-digit red counter, door release box, key switch, relay box with conduit, phone |
| tube | wall3 | back wall, x 6.35-7.95 | film booking: sound processor rack style trims for the rules, `crt films`, dot matrix printer with green-bar paper, trailer rack, shipping cases with tags |
| print | wall3 | back wall, x 4.70-6.10 | public address and sign control: gooseneck microphone, PA mixer, sign keyboard, long red LED sign above, non-sync music player |
| weather | wall4 | left wall (x 4.4, faces +x), z 18.85-20.00 | building control: HVAC and effects panel, chart recorder or thermostat displays, duct and valves |
| lenses | wall4 | left wall, z 17.15-18.60 | lens and aperture cabinet: a steel cabinet with real lenses on pegs and aperture plates, a lens turret control panel, slide/effects projector |
| breakers | wall4 | left wall, z 15.55-16.85 | the electrical wall: breaker panel, contactor cabinet, dimmer unit, emergency light, fire panel, conduits |
| habits | wall4 | window wall left of the projector (z 15.1, faces +z), x 4.75-6.45 | monitor and amplifier rack: a graphic equalizer and crossover units carry the ten values, speaker grille, VU-type LED bars |

Each has `build(M)` -> dict of pivots, using `parts90.Kit90(M, '<atlas>', PIV)`. Read parts90.py first: every control type is there; use those for everything operable. Your own static shapes: `k.fix(obj)` in page metres. Materials: `M` (see booth.materials()) plus your own.
Coordinates: page metres, x right, y up (floor 4.2, ceiling 6.95), z toward the back wall; kit's P(u, v, z) = (x, z_page, y).

## Rules
1. Every name in your stations' tables below appears exactly once as a control with exactly that name. Kinds: on/off -> toggle, rocker, lens (lights up) or key + lamp; push -> button or key; value -> knob or fader; choice -> pointer (up to about 8) or knob;
   typing -> a button or key labelled for it (the page then takes the keyboard; put a real keyboard or keypad next to the display as dressing). GUARDED -> put `face.cover(name, u, v)` over its button. Same job, same kind of control.
2. Displays and tubes the page fills, use these names, each at most once: text: `display shows`, `display events`, `display people`, `display queue` (3 red digits), `display cues`, `display films`, `display rules`, `display print` (long red LED sign), `display weather`, `display filters`,
   `display power`, `display habits`, `display clock` (HH:MM, red), bars: `bar queue`, `bar sleepers`, `bar films`; lamps: `lamp shows`, `lamp queue`, `lamp films`; tubes (`face.crt`): `crt seats` (seating plan), `crt films` (list), `crt cast` (chosen show and its options). Leave their glass dark.
3. Operable things between y F+0.75 and F+1.95, at least 15 mm between controls, readable from 1 m: main names on blue tape, small ones printed. Front panels need as much life as the desk: screws, vents, handles, lamps, wear, dust, cables that go somewhere.
4. Nothing operable is decoration and nothing decorative looks operable by accident, except the equipment's own dressing (dead rack units) which stays clearly apart from the labelled panels.
5. Deep things (benches, racks) may stand up to 0.75 m into the room. Keep free: a 1.1 m wide path everywhere, the door, the chair [9.24, 9.86, 16.69, 17.34], the projector and its platters (footprints in the projector helper's report or measured from projector70.py). Report your footprints.
6. At most 35,000 triangles static and 15,000 moving per station. Quality bar: console90.py, pc90.py, projector70.py. Viewers walk up to 0.5 m and can zoom in.
7. Test with `preview_station.py` (read its head: one station, own light, seconds; it also prints missing and extra control names). GPU lock before every render (mkdir ../standby/cache/gpu.lock, wait and retry if it exists, `who` file inside, remove right after); ten others share it and the PC runs in silent mode, so: 16 samples, 50 percent, one or two views per run, and look hard at every picture before the next one.
8. Write only your module `roxy3d/booth/st_<station>.py`. No commits, no servers, no browser. LF line endings.

Light comes from room90.lights(); you may define `lights()` in your module for at most two small work lamps (a tube over a bench, a rack light), light.py calls it.

## The controls

### shows (36)
| exact name | what | short label |
|---|---|---|
| Show: Men in Black | on/off | Men in Black |
| Show: Minecraft | on/off | Minecraft |
| Show: Kiss Cam | on/off | Kiss Cam |
| Show: Western Showdown | on/off | Western Showdown |
| Show: Ratatouille | on/off | Ratatouille |
| Show: Glorp | on/off | Glorp |
| Show: NOPE | on/off | NOPE |
| Show: Inception | on/off | Inception |
| Show: Paranormal Activity | on/off | Paranormal Activity |
| Show: Truman Show | on/off | Truman Show |
| Show: Dune | on/off | Dune |
| Show: Wizard of Oz | on/off | Wizard of Oz |
| Show: Sorting Hat | on/off | Sorting Hat |
| Show: Golden Heist | on/off | Golden Heist |
| Run the loaded show | push | Run |
| Preload the show | on/off | Preload |
| Retry the mining assets | push | Retry assets |
| Release MovieCritic | push | Release critic |
| Show music | on/off | Music |
| Show sound effects | on/off | Effects |
| Show dialogue | on/off | Dialogue |
| Men in Black: gentle flash | on/off | Gentle flash |
| Minecraft: the miner respawns | on/off | Respawn |
| Paranormal Activity: jump scare | on/off | Jump scare |
| Sorting Hat: keep the house emotes | on/off | Keep emotes |
| Western Showdown: winner | choice of 3 | Winner |
| Ratatouille: flashback clip | choice of 7 | Clip |
| Inception: soundtrack | choice of 2 | Soundtrack |
| Kiss Cam: which neighbor | choice of 2 | Neighbor |
| Sorting Hat: guests | choice of 3 | Guests |
| Sorting Hat: house 1 | choice of 3 | House 1 |
| Cast ticket 1 | type chatter | Ticket 1 |
| Sorting Hat: house 2 | choice of 3 | House 2 |
| Cast ticket 2 | type chatter | Ticket 2 |
| Sorting Hat: house 3 | choice of 3 | House 3 |
| Cast ticket 3 | type chatter | Ticket 3 |

### ropes (17)
| exact name | what | short label |
|---|---|---|
| Event: Black Hole | on/off | Black Hole |
| Event: Mirrorball | on/off | Mirrorball |
| Event: Infinity Foyer | on/off | Infinity Foyer |
| Event: Glyph Cascade | on/off | Glyph Cascade |
| Event: PEPE vs. YEE | on/off | PEPE vs. YEE |
| Event: Restroom | on/off | Restroom |
| Event: Quickdraw | on/off | Quickdraw |
| Event: Aristortle | on/off | Aristortle |
| Event: Marquee photo | on/off | Marquee photo |
| Random event: lobby | push | Random lobby |
| Event: Aisle vendor | on/off | Aisle vendor |
| Event: Popcorn run | on/off | Popcorn run |
| Event: Pass the popcorn | on/off | Pass the popcorn |
| Event: Beach ball | on/off | Beach ball |
| Event: Ice creams | on/off | Ice creams |
| Event: Phone Check | on/off | Phone Check |
| Random event: auditorium | push | Random auditorium |

### people (10)
| exact name | what | short label |
|---|---|---|
| Follow a chatter | type chatter | Follow |
| Reeducate a chatter | type chatter | Reeducate |
| Remove a chatter | type chatter, GUARDED | Remove |
| Find a chatter | type chatter | Find |
| Step out and hold the seat | type chatter | Step out |
| Everyone leaves | on/off, GUARDED | Everyone out |
| Yee to the front | push | Yee front |
| Seat to hold | type text | Pick a seat |
| Hold the seat for a guest | type text | Hold seat |
| Release a held seat | type text | Release seat |

### habits (13)
| exact name | what | short label |
|---|---|---|
| Give up in the ticket line | value 0-1 | Give up |
| Fall asleep after | value 10-7200 | Sleep |
| Sleepers go home after | value 0-240 | Sleepers leave |
| Phone comes out after | value 2-20 | Phone |
| People with a phone | value 0-1 | Phones |
| An usher visit ends in a kick | value 0-1 | Usher kicks |
| Seated emote size | value 0.5-2 | Seat size |
| Seated emote height | value 0-120 | Seat height |
| Jannies go home after: lobby | value 20-3600 | Janny stays (lobby) |
| Jannies go home after: auditorium | value 20-3600 | Janny stays (hall) |
| Who mops the lobby | choice of 3 | Lobby mop |
| Where the jannies mop | choice of 4 | Mop where |
| Litter | on/off | Litter |

### queue (15)
| exact name | what | short label |
|---|---|---|
| Arrivals queue | on/off, GUARDED | Queue |
| Queue signups | on/off | Signups |
| Release the queue | on/off | Release |
| Fast fill | on/off | Fast fill |
| Join overlay | on/off | Join overlay |
| Clear the waiting queue | push, GUARDED | Clear queue |
| Minutes asleep | value 0-1440 | Minutes asleep |
| Auto refill | on/off | Auto refill |
| Kick sleepers and refill | push, GUARDED | Kick + refill |
| Kick sleepers only | push, GUARDED | Kick sleepers |
| Walk in: Everyone who chats | on/off | Everyone |
| Walk in: Only who tags the name | on/off | Tag only |
| Walk in: Tag or !cinema | on/off | Tag or !cinema |
| Walk in: !cinema only | on/off | !cinema only |
| Walk in: the name to tag | type text | Tag name |

### tube (29)
| exact name | what | short label |
|---|---|---|
| Movie suggestions | on/off | Suggestions |
| New round | push, GUARDED | New round |
| Take a film out | type text, GUARDED | Remove film |
| Bench film into the builder | type text | Add now |
| Rule: entries per person | choice of 5 | Entries |
| Rule: builder cap | value 2-40 | Builder cap |
| Rule: lowest TMDB score | value 0-100 | Min score |
| Rule: fewest TMDB votes | value 0-100000 | Min votes |
| Rule: not watched within | value 0-3650 | Watched |
| Rule: longest runtime on | on/off | Runtime limit |
| Rule: longest runtime | value 30-600 | Max runtime |
| Rule: reject if shown more than | value 0-100 | Shown before |
| Rule: films only, no TV | on/off | Films only |
| Rule: release window on | on/off | Release window |
| Rule: not newer than | value 0-3650 | Not newer |
| Rule: not older than | value 1888-2100 | Not older |
| Rule: banned films, one per line | type text | Banned films |
| Rule: banned genres, with commas | type text | Banned genres |
| Rule: chat command on | on/off | Command |
| Rule: chat command | type text | Command word |
| Rule: tag trigger on | on/off | Tag trigger |
| Rule: tag name | type text | Tag name |
| Rule: dry run | on/off | Dry run |
| Rule: test feed | on/off | Test feed |
| Rule: test feed, one message in | value 1-200 | Test every |
| Reset the rules | push, GUARDED | Reset rules |
| Poll screen down | on/off | Poll screen |
| Zoom to the poll | push | Poll zoom |
| Poll screen on the wall | on/off | On the wall |

### print (14)
| exact name | what | short label |
|---|---|---|
| Announcement | type text | Announcement |
| Take the announcement down | push | Take down |
| Speaking tube: who | type chatter | Who |
| Speaking tube: looks like | type text | Looks like |
| Speaking tube: say it | type text | Say it |
| Bubble style: lobby | choice of 6 | Bubbles (lobby) |
| Where bubbles sit: lobby | choice of 3 | Bubble place (lobby) |
| Name tags: lobby | choice of 3 | Name tags (lobby) |
| Bubble style: auditorium | choice of 6 | Bubbles (hall) |
| Where bubbles sit: auditorium | choice of 3 | Bubble place (hall) |
| Name tags: auditorium | choice of 3 | Name tags (hall) |
| Most chat bubbles at once | choice of 13 | Bubble limit |
| Marquee line 1 | type text | Line 1 |
| Marquee line 2 | type text | Line 2 |

### weather (5)
| exact name | what | short label |
|---|---|---|
| Snow brightness | value 0.1-4 | Brightness |
| Snow fall speed | value 0-2 | Fall speed |
| Mist | choice of 5 | Mist |
| Mist brightness | value 0.1-4 | Mist light |
| City view move time | value 2-20 | City time |

### lenses (17)
| exact name | what | short label |
|---|---|---|
| Filter for the lobby | choice of 13 | Lobby filter |
| Filters change by themselves: lobby | on/off | Auto filter (lobby) |
| Filter changes every: lobby | value 5-600 | Change every (lobby) |
| Wide shot zoom: lobby | value 1-1.6 | Wide shot (lobby) |
| Filters change by themselves: auditorium | on/off | Auto filter (hall) |
| Filter changes every: auditorium | value 5-600 | Change every (hall) |
| Wide shot zoom: auditorium | value 1-1.6 | Wide shot (hall) |
| Poll screen zoom | value 0.5-2.5 | Poll zoom |
| Front fades when zoomed in | value 0-1 | Front fade |
| Screen always green | on/off | Green screen |
| How the slides change | choice of 2 | Slides |
| Lobby camera: wide shot | push | Lobby wide |
| Lobby camera: follow the next arrival | on/off | Lobby next |
| Lobby camera: follow someone now | push | Lobby follow |
| Lobby camera: automatic director | on/off | Lobby auto |
| Lobby camera: follow someone every | value 30-1800 | Lobby every |
| Lobby camera: follow zoom | value 1.2-3 | Lobby zoom |

### breakers (10)
| exact name | what | short label |
|---|---|---|
| Cataclysm sound | value 0-1 | Quake sound |
| Cataclysm shake: lobby | value 0-1.5 | Quake shake (lobby) |
| Cataclysm shake: auditorium | value 0-1.5 | Quake shake (hall) |
| Frame rate | choice of 3 | Frame rate |
| Empty the lobby | push, GUARDED | Empty lobby |
| Empty the auditorium | push, GUARDED | Empty auditorium |
| Empty both rooms | push, GUARDED | Empty both |
| Reset all | push, GUARDED | RESET ALL |
| Undo the scene settings: lobby | push, GUARDED | Undo lobby |
| Undo the scene settings: auditorium | push, GUARDED | Undo auditorium |
