# Astra job 140, round 2: one scene that gets worse step by step (owner, 23 Dec 2026)
Read the new last section of `cataclysm140/IDEA.md` (the owner's verdict). Round 1 is kept in `cataclysm140/round1/`. Same session, worktree and limits as round 1.

Owner: "first you take the first image [...] then you use the same image and you prompt it again [...] add to this image also a big hole in the street. And this is how you get procedural damage [...] instead of generating brand new images
which differ between each other. [...] they're additive."

**The rule of this round: a chain.** Every picture is an ImageGen edit of the picture right before it (that one is the edit target; others only as look references). Nothing broken heals, moves or changes shape in a later step: same rift, same cars
in the same place, same cracks. Snow that has fallen stays off. Tell ImageGen each time what is already broken and must stay. If ImageGen drifts in an area that should not change, lay that area back from the previous picture with a soft mask
(same pixels, no resampling), where the light allows it. Blink every pair before you accept it.

**Lobby chain** → `cataclysm140/round2/`
- `L1-first-jolt` from round1/01. Snow lying on roofs, sign, billboards, awning, bus stop and neighbors comes loose everywhere: some edges already bare, slabs in the air, powder clouds, heaps on the ground. Several clear cracks form along the road,
  steam. All lights still on. Screaming faces stay.
- `L2-street-opens` from L1. The road splits into the long rift of round1/02 (that picture is the reference for shape, slabs, pipe, depth, taxi, light car, snowman). All cars on the road are going in. People run. Lights flicker: some sign letters
  and bulb chains already dead, a few sparks, the rest still on.
- `L3-lights-out` from L2. Exactly the same damage, only the light changes: everything dead, red emergency lamps on, orange glow from the rift.
- `L4-neighbors-break` from L3. The damage spreads round the cinema: on the left the café / video rental row partly collapsed, one front torn open so you see its floors; roofs behind caved in, a billboard down; on the right the low buildings
  cracked, one with a huge opening. The DINK DONK sign hangs lower on one side, some tubes broken, a panel missing, still readable. The lobby itself is battered but stands, every area readable, emotes visible: cracks in the brick and back wall, one
  nutcracker down, tree leaning, garland and stars hanging, posters crooked, some front glass broken, popcorn and debris (round1/06 is the reference for this level).
- `L5-lava-rises` from L4. Lava has risen in the same rift, wells over its edges and runs along the existing cracks toward curb and ruins (look: crust and seams of round1/05, never islands). The cars in the rift half sunk, snowbanks burning, heavy smoke
  on the left. The entrance stays reachable.
- `L6-counter-close` from round1/06. Only: the TV shows design C of round1/07 (color bars above and below a black band, "EMERGENCY ALERT" readable), the snow on the marquee and roof edge partly gone as in L4, cracks in the back wall.

**Auditorium chain**
- `H1-first-jolt` from base/HALL.png. Dust trickles from the ceiling, wreaths and garland swing, wall lamps flicker (some off), first thin cracks exactly where round1/09 has its big ones, seated people look round. Screen: the black and white street film.
- `H2-damage` from round1/09 so its hole with pipes, rubble, torn curtain and tipped tree stay exactly. Add: the wall garland has come down and hangs across the upper left corner of the screen; the tree has tipped further so its top covers the lower
  right edge of the screen; a visible crack in the screen from one corner; a few more broken seats spread over the rows; all fairy lights dead; the hallway on the far left in red emergency light like the hall, no warm lamps.
- `H3-refuge` from H2. People pour in through the emergency exit by the screen, stand and huddle on the front floor and in the aisles because seats are broken; most hold a flashlight or phone, beams in thick dust; the janny penguin sweeps rubble. As in
  round1/10, faces varied like the seated ones, all at the size of the emotes in the seats.

In H1 to H3 the film stays at least 85 percent free, the middle and subtitle area completely. In H2 and H3 the decorations must clearly cover a bit of the screen (about 5 to 12 percent): the owner asked for that and round 1 missed it.
Done when: nine PNGs · blinking L1-L5 and H2-H3 shows only added damage or changed light · same camera and building · lobby readable in L4 and L5 · no text added. At most two extra tries each.
Deliver the PNGs and a "Round 2" section in NOTES-140: prompts, what drifted, what was laid back by mask. No commits. STATUS line at the end.
