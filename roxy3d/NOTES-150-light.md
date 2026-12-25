# Cataclysm lighting study · 25 Dec 2026

Queue 148 · Astra 150 · [Contact sheet](cataclysm140/light150/board.jpg) · [Match sheet](cataclysm140/light150/target.md)

## Independent verdict

**PASS · [L1 lobby](cataclysm140/light150/L1-lobby.png) and [L1 auditorium](cataclysm140/light150/L1-auditorium.png) · Black crust.** A separate high-effort Astra reviewer saw the images without the production notes. Light coming up under the entrance and catching the collapsed passage, slab and torn wall makes the same disaster visible in both rooms. The darkness between those fires gives the scene depth. At 1080p the reviewer could distinguish the staff, people outside, seated faces and all five names.

| Alternative | Why L1 wins |
|---|---|
| L2 | The emergency lamps make a convincing alarm, but they overpower the heat of the street and fires. |
| L3 · runner-up | The breach connects the rooms. The bright blue upper-right roof competes with the burning street. |
| L4 | It works as a passing rescue light. As a sustained look it puts the restroom first and loses most of the lava. |
| L5 | The warm entrance and gentle screen make the building feel like shelter. The danger recedes. |

Borrow a restrained cool rim from L3 on the auditorium breach. In the lobby, the ticket attendant is dim and some faces stand out too sharply from the counter. Let the marquee catch the lip of the counter. Both refinements are marked separately from the measured L1 values.

## Done when

- Both rooms have five visibly different, matched light treatments at 1920×1080.
- The supplied camera, damage, props, snow, signs, people and names stay fixed. No new dust, fog or light fixtures.
- At stream size the viewer can distinguish the counter staff, seated emotes and the five credits.
- The light can be traced to existing sources. A fresh reviewer picks one pair by mood, then depth, then people.
- The handoff includes 12 repeatable samples per room, dark and bright tails, and a starting mix.

## What looks washed out

Lobby — Near and far snow average (49,69,105) and (54,77,107). The roofs read as one blue plane around the red interior.  
The restroom wall is still (154,56,37) below the lamp. The marquee at (223,212,204) competes with the lava. Darkest 5% / brightest 1% mean luma is 3.4 / 204.5.  
Auditorium — The seat, wall gap and hall carpet run from (41,0,2) through (68,1,8) to (97,0,9). Red connects surfaces that should separate in depth.  
The sill at (154,208,254) and slab at (156,83,66) both draw the eye. Tail means are 0.3 / 150.3. The black surround skews these numbers.  
Both frames already reach black. Reduce the reach of the lights before lowering the entire exposure.

## References

The [exact-word Google Images query](https://www.google.com/search?tbm=isch&q=lighting+for+this+cataclysm+kinda+mood) was unavailable through search here. I used image and source searches for the same mood and individual light sources.

- [USGS, Fissure 8 flow at night](https://www.usgs.gov/media/images/kilauea-volcano-fissure-8-flow-night) shows how incandescent seams can stay distinct against dark plates. Keep that difference within the street.
- [Roger Deakins on lighting 1917, American Cinematographer](https://theasc.com/article/lives-under-siege-the-goldfinch-and-1917/) describes using patches of firelight to direct attention through ruins. Use the existing flames by the slab and corridor. Leave the air clear.
- [Das Boot stills](https://www.videobuster.de/dvd-bluray-verleih/63761/das-boot) give a reference for saturated alarm light at close range. Confine the red to the fixtures and nearby surfaces.
- [Peter van Agtmael, After the Earthquake](https://www.esquire.com/news-politics/a43217538/turkey-earthquake-photos/) gives a nighttime rescue reference for a hard pool on rubble surrounded by darkness. Take the falloff alone.
- [Panama film festival screening](https://www.ellas.pa/estilo-vida/cultura/8-datos-del-festival-internacional-cine-panama-2018/) shows the separation between a bright screen and a dark house. Reserve more fill for faces here.

## Light sources by pair

| Pair | Lobby | Auditorium |
|---|---|---|
| L1 · Black crust | Lava seams and fires throw amber up onto the glass. Dim ivory marquee, very low moon and wall fill. | Local fires key the collapsed slabs, high breach and corridor. Screen and phones hold faces in the dark. |
| L2 · Red circuit | Short red pools under the lamps. Low blue roofs, dim marquee and ember-red street. | Red fixtures pick out the cracks and hall. The breach goes dark, with neutral face fill and small embers. |
| L3 · Winter breach | Cool moon from the right on exposed snow and edge planes. Copper lava below, warm local lamps and ivory marquee. | Cool light through the left breach touches slabs and seats. Fires and low wall lamps stop the room going monochrome. |
| L4 · Search pass | A tight searchlight catches the restroom and ticket area. Drop the moon and keep the street and marquee low. | Searchlight from the left opening across rubble and people. Leave weak screen and phone fill outside its footprint. |
| L5 · Last show | Warm marquee spill picks out the entrance against dark teal snow. Weak red lamps and subdued street. | Pale screen spill on the front rows decays across the seating. Phones and the existing fires hold a few small accents. |

All five keep ambient low. Only L4 calls for a dominant searchlight. No additional light sources.

## Production

Built-in ImageGen, ten separate lighting edits from the supplied two stills at about 100 seconds. Raw generations can redraw letters and small faces. The delivered PNGs use ImageMagick to transfer the smoothed per-channel illumination change to the original 1920×1080 pixels. This preserves the original surface detail and crop. Soft masks limit local dimming on people and cap the harshest light on faces in L4 and L5. The black auditorium surround is held at (2,2,3) to prevent a lit fringe. The credits and speech bubble have separate protection. These are still-image concepts. No server, browser, page changes, commits or test of moving lights.

## ImageGen prompts

For each PNG concatenate the common paragraph, the room paragraph, then its numbered direction. The only image input is the corresponding today PNG.

Use case: lighting-weather. Edit ONLY the existing lighting in this exact 16:9 screenshot. A single full-bleed 1920x1080 game frame. Pin the four corners, every pixel of the layout, isometric camera, crop, background, geometry, signs and lettering, damage, props, every little emote face, position, hat, and snowflake. Preserve the original game art. Keep the faces and names clear, colors recognizable with localized neutral fill even in darkness. Only vary strength, color, contrast, direction and distance falloff of existing light. Strong separation with true near-black shadows and tiny hot highlights. No added objects, fire, particles, dust, snow, fog, haze, visible light shafts, vignettes or captions. No redesign.

**Lobby** — Lobby. Preserve the exact snow cover, street lava pattern, fires, bulbs and marquee text.

**Auditorium** — Auditorium. Keep the solid black surround. Preserve every seat, caption bubble, broken wall opening and screen credit verbatim. Keep the screen dark behind the names. No lava in this room.

### L1 · Black crust

**Lobby** — The power is almost out. Glowing gold-orange lava seams against black crust are the key light. Strong amber light from below rakes the sidewalk and shattered glass, fades fast past the counter. Marquee dim warm ivory, wall lamps barely lit, moonlight only a faint slate edge on very dark roofs.

**Auditorium** — The power is almost out. Only the small EXISTING fires at upper breach, left rubble, lower left hall and lower right throw intense orange-gold light upward across concrete, adjacent faces and a few seat edges. Fast falloff into pitch-dark burgundy. Wall lamps and blue breach light nearly out. Just enough neutral screen and phone fill for faces.

### L2 · Red circuit

**Lobby** — Isolated scarlet emergency wall lamps dominate. Fierce narrow red pools down the broken back wall and bathroom, separated by very dark gaps. Red reflects locally off counter. Suppress moon to deep blue-black snow, lava to ember red with small orange cores, marquee low neutral.

**Auditorium** — Isolated scarlet emergency wall lamps dominate. Fierce narrow red pools down the fractured left wall and corridor, separated by very dark gaps. Tiny red highlights on seat edges. Fires reduced to embers, breach almost black. Keep a little neutral screen and phone light on the crowd.

### L3 · Winter breach

**Lobby** — Hard directional steel-blue moonlight from upper right catches only the high exposed planes of the snowy roof, top edges of wreckage, counter and faces. Long blue-black shadows. Bright copper-orange lava and fires rake front sidewalk in sharp warm contrast. Local amber-red wall lights, soft ivory marquee, dark unlit gaps.

**Auditorium** — Hard steel-blue moonlight enters from the existing hole on the left and open roof. Cool blue highlights across rubble, seat tops and faces from left to center, deep blue-black shadows between rows. Counterpoint of vivid copper-orange local fires against cool concrete, sparse low warm wall lamps. Neutral screen spill on front rows.

### L4 · Search pass

**Lobby** — Power cut. One intense compact elliptical patch of cold white helicopter searchlight from above straddles the damaged restroom, ticket desk, mid-counter and a few people. Bright sharp center fading rapidly. Everywhere else midnight dark. Dark snow. Muted orange lava threads, dim marquee and minimal wall lights. No helicopter or beam in air, light ONLY on surfaces.

**Auditorium** — Power cut. One intense compact elliptical patch of cold white helicopter searchlight from the left opening catches fallen slabs and several center rows of emote faces, white hot at center falling rapidly to black edges. Minimal screen and phone fill elsewhere, wall lamps very low, fires tiny warm accents. No helicopter or beam in air, light ONLY on surfaces.

### L5 · Last show

**Lobby** — After shutdown only the warm champagne-white marquee and its existing border bulbs seem to have power. Strong buttery light pools on the entrance, glass, tree, counter and nearby people. Wall lamps nearly out. Snow in deep desaturated teal darkness. Restrained burnt orange lava, no searchlight. A quiet eerie refuge.

**Auditorium** — After shutdown the film screen is the last source of power. Luminous pale pearly aqua screen glow grazes front row faces and steps, reflected light fades to very dark muted teal in back rows with isolated neutral phone glow on faces. Keep screen dark enough for readable credits. Wall lights and breach light almost dead, only tiny amber fires. Quiet eerie refuge.

## Verification

All ten final drafts decode as 1920×1080 8-bit sRGB. Both original SHA-256 values were unchanged. The labelled board is 1840×3664. Measured the delivered stills, excluding the auditorium bubble from the statistics. Per-light percentages are estimates. Page matching and motion remain outside this study.

STATUS: PASS · L1 Black crust selected · 25 Dec 2026 · local drafts only · Codex weekly usage 63%.
