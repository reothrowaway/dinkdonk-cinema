# Job 26 · Fir, marquee and street review

5 Dec 2026 · Astra · experimental/christmas

[1280×720 lobby still](xmas/fixes07/lobby-fixes07.png) · [2× tree corner](xmas/fixes07/tree-corner-2x.png) · [2× marquee](xmas/fixes07/marquee-2x.png) · [2× street wire](xmas/fixes07/street-2x.png) · [2× west lamppost](xmas/fixes07/west-2x.png)

## Tree and page

| Review point | Result |
|---|---|
| Size, placement and star | 3.200 m to the tip, 1.798 m across the camera, foot (12.80, 6.52). The five-point star uses its approved geometry and registered glow. |
| Amber bulbs | 524 molded lamps, up from 318. The extra lamps concentrate on the right and along the outline. In the native right half below the star, 5,369 opaque pixels meet the amber threshold, up from 1,824. |
| Branches, skirt and ornaments | Eight scalloped tiers have individual downward-facing branch fans. Low boughs overlap the round, radially pleated red velvet skirt and hide the trunk. There are 51 mixed-size baubles, mostly red and gold, with scattered teal and green glass. |
| Floor pool | The bulbs and low practicals illuminate the room with the tree meshes hidden from camera rays. The base carries the shadow and the amber light. A separate lights-disabled exposure and carpet matte let the compositor develop that light on the carpet alone. Across 1,878 exposed carpet pixels, the mean lift is **56.53** luma codes, against **23.85** on the same pixels in tree06. |
| Holes and bench | Front bough fans overlap the backrest. Both reported holes measure **100% mean tree alpha** in the final layer. The uncovered section of the upholstered bench remains visible beside the tree. |
| Claw glass and cups | The claw’s registered foreground mask gives the reported glass area **zero tree alpha**. The stacked white tubs and their red bands moved 0.33 m along the counter, opening a gap beside the treetop. |
| VOYAGER | Kept its approved position. All 900 sampled east/north displacements that would recover at least 18 native pixels of lettering obstructed an existing walkable point. Two confirmed guest-route endpoints beside the standee are (12.82, 5.03) and (12.60, 4.775). The left part of the title remains behind the fir. |

All triangles fit the 12 approved crown obstacles. Rechecked 90 outward and return route directions, including the claw approach, look jitter, talk ring, gifts, Santa, cat, janny and dancing gnome. The largest tree coverage of a retained standing card is 6.0%. The new layer covers 56.5% of the retired bench sitter. The page marks and moves carry forward, including retiring the bench and moving the talk-ring center. This round used the page’s router offline while job 24 held TIMING. [Manifest fields](xmas/fixes07/wiring.json) · [Route results](xmas/fixes07/route-check.json)

## Exterior

**Sidewalk.** The 305–565 × 515–700 review rectangle straddles the carpet, exterior walk and a snowy roof. The 18,474 bare sidewalk samples within it tell a different story from the whole rectangle. Revision 03 measures **43.79** luma on the bare pavement, the raw tree06 render **43.87**, and the tree06 review base **64.31**. The revised sidewalk measures **45.67**. The correction removes the low-frequency brightness lift while retaining the repaired native paving texture. Across the entire mixed rectangle, the result is 69.16 versus 71.47 in revision 03.

**Marquee.** The roof uses powder sampled from the approved bus-shelter render, a rolled edge with modeled clumps and crevices, and seven additional short icicles. The sampled top averages **RGB (173.1, 151.1, 178.1)** against the shelter target **(173, 151, 178)**. Extra warm bulb reflection occupies the lowest 8.5 native pixels of the lip, about 30% of its depth. The actual lit and off exposures drive the warm response. All 35 top lenses respond, with a minimum peak change of 191/255.

**Street and west block.** The grey disc is the existing far pavement globe. Its opal glass now lights independently of the colored C9 strand. A continuous opaque bronze shaft and collar repair the broken west pole. The paving beneath the wire uses native stone texture and registered joints. A measure of vertical streaks persisting over 12 pixels fell from 7.09 to 0.00 across 11,869 sampled pixels. The foreground wire, sockets and colored lenses still use their independent layer. [Measurements](xmas/fixes07/verification.json)

## Production handoff

The four review crops replay pixel-for-pixel through the production correction, including the independent festoon on the street crop. The tree ships source-over at (1210, 690), 143 × 261 nominal pixels, depth 2932. [Lit base and contact shadow](xmas/fixes07/tree-base@2x.png) · [Tree layer metadata](xmas/fixes07/layer.json) · [1× slice](xmas/fixes07/slices/christmas_tree.png) · [2× slice](xmas/fixes07/slices/christmas_tree@2x.png) · [Editable tree](xmas/fixes07/pass4/result/fir06.blend)

After approval, include `winter_fixes07.py`, `winter_tree06.py`, `winter_fix05.py`, `xmas_geometry26.py` and `powder07.png` next to the cloud worker. The room renderer uses `--fixes07 --tree06-asset <fir06.blend>`. Apply `corrected(..., review07=True)` to the base, loop phases, off exposure and registered opaque crops using the stored receiver corrections. Use the reviewed transparent slices and `winter_fix_pack26.py --fixes07 --final-manifest <assembled-out10x-manifest>`. [Packed powder texture](xmas/fixes07/powder07.png) · [Receiver corrections](xmas/fixes07/paving-delta.npz) · [Marquee light-response reference](xmas/fixes07/lip-response.npz)

RunPod handled one scene probe and four crop passes. The balance moved from **$9.2697 to $9.0730**, a **$0.1967** charge for this review and **$0.6600** cumulative makeover spend. The account showed zero pods, zero network volumes and $0/hour after cleanup. The prior final-launch estimate of **$1.96–$4.86 additional** puts the projected cumulative spend at **$2.62–$5.52**, below the $8 cap and leaving at least **$4.21** against the $1 reserve. Only the requested crops were rendered at this gate. [RunPod cleanup record](xmas/fixes07/pass4/settlement.json)

STATUS: REVIEW-FIXES2
