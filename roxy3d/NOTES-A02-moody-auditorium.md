# Moody auditorium, draft 01

28 Nov 2026 (Astra). House lights up. The comparison reads left to right as the current auditorium (draft 14), the ImageGen study and the first Moody Blender render. Open `roxy3d/aud-moody/compare01.jpg` in the live art checkout. The full panels, including the entrance corridor at the left edge, fit inside the sheet. The independent visual review is Claude's next step.

## References and concept

- Started with the owner's wording, “moody look for the auditorium.” The exact-phrase image search returned many fashion portraits. The cinema and fixture references below guided the design. [Google Images query](https://www.google.com/search?tbm=isch&q=moody+look+for+the+auditorium)
- The screening-room photos show red upholstery broken up by small warm pools. I used that separation on the existing seats. [Soho House, Electric Cinemas](https://api.production.sohohousedigital.com/sitecore/-/media/pdfs/private-hire-2024/soho-house-uk-private-events-web.pdf)
- The Art Deco auditorium informed the rhythm of isolated vertical lights on the side wall. In this room the existing pleated acoustic surface catches the grazing light. [G F Holding, Muswell Hill](https://gfholding.co.uk/projects/everyman-3/)
- The contemporary AMC advertisement was the period reference for the prominence of the wide screen and the tiered seating. The photographs used for this study do not establish a measured half-house dimmer setting. [AMC Megaplex Experience, 1 Oct 1998](https://archive.cantonpl.org/observer/1998/10_Oct%201998/10-01-1998.pdf)
- Concealed seat-mounted lights and illuminated stair noses informed the low amber markers. The geometry available here for a seat lamp is the aisle-facing metal end cap. [Tivoli Usher Seat](https://tivolilighting.com/tivoli-product/usher-seat/) · [Tivoli SoftStep II](https://tivolilighting.com/wp-content/uploads/Tivoli_Assets/Product_SpecSheet_Files/2926-SoftStep%20II_Titanium_02-18-2026.pdf)
- Local references were the old and Moody lobby base plates, Briefs 104c/104d and NOTES-104 stages 2–3. I used the Moody lobby's localized pools and low walkway fill. The auditorium uses old rose and garnet, with petrol teal confined to the stage and entrance.

ImageGen edited the lit `qa11/cinema_draft_14.png` from the fixed camera. The single selected result is `aud-moody/concept01.png`. Prompt used verbatim:

> Relight the supplied 1920x1080 isometric Blender still as a design study for the house-lights-UP preshow in this late-1990s cinema. Same 16:9 frame right to the edges, exact fixed orthographic cutaway, black surrounds, same room, all 135 seats in these exact rows, same stair aisles, railings, floor, wall heights, all four existing tall side-wall sconces, signs, screen corners, accessibility markings and open entrance corridor at left. Change lighting and surface color only. The visual theme is oxblood velvet and old rose against ribbed ink-blue acoustic walls. Give the four visible Art Deco sconces luminous pale apricot cores and shaped warm rose-gold washes down the ribs, darker spaces between. Velvet seats deep garnet with soft red rim highlights and visible seat contours throughout the rows; charcoal plum carpet just light enough to read the walkway. Thin warm amber nosings and small shielded row-end markers on both aisles. Trace the front stage edge in restrained petrol teal, a low grazing cove at the base, not an outline around the screen. Subtle red and green EXIT spill; cool petrol corridor with three softly warm-lit poster frames. Keep the screen blank, perfectly flat neutral gray, same position and dimensions, no projection beam or graphic. Keep outside background dark unchanged. No extra architecture, people, lamps, ceiling, fog, typography or decoration. Render like the supplied detailed pre-rendered game art.

## Editable scene

The input is `qa11/corridor/corridor_draft.blend`, the approved lit draft-13 hall with Brief 88's corridor built into it and subsequently used in Brief 90. The builder restores the full-room beauty layer and the opaque world before applying the materials and lights. All geometry comes from that scene. The source and saved scene have identical camera transforms, projection settings and geometry signatures for 3,033 mesh, curve and text objects, including evaluated vertices, topology, transforms and camera visibility. Layout 14 has 135 seats. The GLORP image is packed.

The following colors are Blender scene-linear RGB. Wattages are Blender light powers.

| Area | Lighting and materials |
|---|---|
| Sconce wall | Four existing point lights at 34 W and four downward pleat washes at 48 W, rose (1, .29, .145). The four existing cores use apricot emission (1, .51, .25) at 3.8. The ribbed wall keeps its existing texture. |
| Seats | Three garnet dyes (.25, .013, .029), (.22, .012, .026) and (.31, .026, .041) preserve the woven variation and bump. The row-linked rear fills use 82% of original power in (1, .64, .66). The preshow pools use 76% in (1, .53, .40). The velvet edge bounce is 76 W. |
| Floor | Plum carpet dye (.036, .018, .029). The broad carpet and fascia fill is 1,009.8 W in (.90, .54, .57). A low bounce term (.88, .70, .82) at .012 on the carpet and .006 on the seats preserves dark detail. The same .012 term carries through the runner. |
| Aisles | Emissive existing stair nosings in amber (1, .38, .085) at 1.2. Twenty-five aisle-facing end caps on raised rows use the same color at 2.0 with .65 W of local spill each. |
| Stage | A 32 mm teal insert in the existing carpet-top material, with five 4 W cove washes (.025, .61, .50). The existing curtain folds take a garnet dye and two 24 W warm red grazers. The screen's matte shader remains active for bounce. Camera rays see neutral .063 stock. |
| EXIT and corridor | Red EXIT spill 2.6 W and green 1.3 W. Three 7 W warm picture lights graze the existing poster frames. Existing corridor sconces use 9 W each with opal emission 1.5. The 132 W corridor bounce and 100 W lower-wall fill use cool green-blue to separate the entrance from the hall. |

## Measurements

Rec. 709 luma in display bytes (0–255). A camera ray on a nine-pixel grid identifies the visible surface. Both images use the same pixel positions. Values include edges and shadows. The 10th percentile describes the dark end of each distribution without treating a single shadow pixel as a whole walking surface.

| Visible surface | Samples | Draft 14 dark tenth / median | Moody minimum / dark tenth / median |
|---|---:|---:|---:|
| Front, cross aisle and tier carpet | 2,080 | 11.6 / 21.5 | 7.0 / 18.5 / 23.7 |
| Stair carpet and upper landings | 232 | 21.6 / 31.0 | 13.8 / 24.5 / 33.7 |
| Visible seats and upholstery | 1,325 | 24.7 / 41.4 | 4.1 / 20.8 / 30.5 |
| Corridor floor and runner | 370 | 3.9 / 10.7 | 17.4 / 22.1 / 31.3 |

The design target was 20–22 in the darker places people occupy. The hall carpet's dark tenth is 1.5 below 20. The seat dark tenth reaches 20.8, and shadows on every surface include pixels below 20. This still checks background contrast only. Walker readability with real chat remains for a page integration.

Across 90,318 pixels in the central 95% of the projected screen quad by width and height, all three channels stayed in the 58–60 range. The draft uses 1920×1080 native Cycles OptiX on the local RTX 3050, adaptive 64–384 samples, threshold .007, seed 341997, AgX Medium High Contrast and OptiX denoising. One render took 27.40 seconds. Draft 13's production set used a 4K master. The first draft requested here is a single 1080p beauty. The OptiX disk cache reported a write warning during rendering. The still saved successfully.

## Page integration and review

For a future complete Moody set, use its baked nosings, row-end lamps, stage cove and two EXIT halos in both states and suppress the Moody room's `.alamp.nose`, `.alamp.dot`, `.alamp.cove` and `.alamp.halo` layers (currently grouped under `aisle`). The live film, slides, film-dependent light spill, projector beam and chatter lighting continue to come from the page. A modeled projection port would require new geometry and is deferred.

Visible differences from the concept include a thinner, sharper teal cove, smaller pools at the aisle-end caps and brighter pools at the curtain bases. The corridor poster lights reach the artwork. The Blender sconce washes are concentrated closer to the lamps. Claude can give the concept and still to the independent reviewer for the next pass.

## Files

- Live art checkout, `roxy3d/aud-moody/` — `cinema_moody_draft01.png`, `concept01.png`, `compare01.jpg` (3466×780, 399,651 bytes) and `roxy_cinema_moody01.blend`.
- Branch `art/moody-auditorium` — `roxy3d/build_cinema_moody01.py`, this note and the dated entry in `roxy3d/PROGRESS.md`.
- Local evidence — `roxy3d/qa-night/moody-aud-28nov/` in the live checkout. See `render01.log`, `verify01.log`, `sample-points.json` and `luma01.json`.
