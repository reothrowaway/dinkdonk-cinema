# Job 26 revision 08 review

5 Dec 2026 | Astra | experimental/christmas

[Stream-size comparison](xmas/fixes08/stream-snow08.png) · [1280 × 720 lobby](xmas/fixes08/lobby-fixes08.png) · [Native marquee](xmas/fixes08/marquee-2x.png) · [Native street](xmas/fixes08/street-2x.png)

## Marquee

The marquee uses the material slot from the bus shelter's `deep rounded caps | cap` object, identified by ray casting the native scene. The new mesh shares the same `Christmas | camera paint | packed powder` material, receiver memberships and zero-stop exposure. The shelter's local window spill uses the same lamp data at the same offset from the new roof. The animated marquee sockets illuminate only the lip of the cap.

I checked the three roofs side by side at their actual size in the 1280 × 720 still. Five broad drifts catch the light, with cool blue-lavender between them. The rounded front lip extends a median 8.6 native pixels beyond the bare deck edge and 11.4 pixels at the 90th percentile. Five short icicles project below it. The three reported back-edge locations are clear. The marquee's shoulders are more regularly spaced than the shelter's windblown clumps.

| Native camera sample | Marquee | Bus shelter |
|---|---:|---:|
| 90th percentile luma | 201.66 | 202.63 |
| 95th percentile luma | 208.00 | 209.29 |

The mean of the marquee's brightest third was 197.58 on the 0–255 luma scale. All 35 top lenses responded between the lit and off exposures, with a minimum local peak change of 173 codes. Along the front, the strongest warm response sits in the first four native pixels. The lit-minus-off red-over-blue response at the 90th percentile falls from 26 codes at the edge to 13 three pixels in and 2 ten pixels in. [Measurements and replay](xmas/fixes08/verification.json)

## Near curb and tree

The paving correction excludes the upper faces of the plowed clumps and the full height of the registered foreground post. A feathered surface matte blends each rounded crown into the clean paving along the wire. The restored post differs from fixes05 by 0.38 RGB codes on average across its 15 × 110 native sample. The approved globe and west pole retain their revision 07 geometry.

The velvet skirt uses smoothing followed by one subdivision level. The 2× tree slice differs at 3,926 pixels inside the skirt crop and zero outside it. Use the reviewed [1×](xmas/fixes08/slices/christmas_tree.png) and [2×](xmas/fixes08/slices/christmas_tree@2x.png) slices with the [existing layer registration](xmas/fixes07/layer.json) and [page contract](xmas/fixes07/wiring.json).

## Production handoff

The cloud worker rendered the native beauty, off and holdout passes with Blender 5.2.3 and assembled the registered still and comparison on the pod. For the final room, run `winter_render26.py` with `--fixes08 --tree06-asset <fir06.blend>`, using the [approved tree collection](xmas/fixes07/pass4/result/fir06.blend) and the existing full-tree scene. Place [shelter-uv.npz](xmas/fixes08/shelter-uv.npz) beside the revision 08 builder on the worker, along with the revision 07 room builder and its imports. To regenerate the UV registration, run `winter_shelter26.py <native-shelter-source.png> <shelter-uv.npz>` using the [archived donor crop](xmas/fixes08/native-shelter-source.png). The regenerated coordinates matched the ones used for the cloud render exactly. Use `corrected(..., review08=True)` with the [revision 08 receiver correction](xmas/fixes08/receiver08.npz) on every opaque frame, including the independent lights-off exposure. Composite the independent festoon on the street. Both native review crops replay pixel-for-pixel through that path. The manifest still uses `winter_fix_pack26.py --fixes07 --final-manifest <assembled-out10x-manifest>`.

The review used only crop allocations. The final launch awaits Claude's go.

STATUS: REVIEW-FIXES3
