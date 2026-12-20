# Job 92 · Jukebox standee and living windows · 20 Dec 2026

Local `standby-astra92`, branch `astra/job92`, base `fefd69808a9081f93f1b48837650c23a7c90685b`. Unstaged for Claude. No edits to the page, shared modules or live copies. No commit, deployment, paid rendering or speed tests.

## 98 · VOYAGER removal

[Before wide](three/p92a/01-before-wide.png) · [After wide](three/p92a/03-after-wide.png) · [Before 4×](three/p92a/02-before-jukebox.png) · [After 4×](three/p92a/04-after-jukebox.png) · [Dance check](three/p92a/05-dancer.png) · [Editable interior bake source](three/p92a/doors-92.blend)

- Source trail follows [51](NOTES-51-threejs-parity.md), [58](NOTES-58-threejs-parity-5.md) and [63](NOTES-63-threejs-levers.md). Job 63's test master includes a rejected roof. The shipped interior uses Job 51's corrected sheets 9–25. The six pieces come from `build_scene.py` at (12.2, 5). I checked the archived Job 51 `fix/input.tar` against its input hashes for the files used. Its `doors.blend` SHA-256 starts with `88d4e3b07130`. The updated local copy starts with `8af661cb1778`. The archive is unchanged.
- Blender 5.2.3 reported layer `standee_1` for all six objects 1160–1165. Removed the foot, board, body, head, horizon and lettering. Kept the six .001 objects for MIDNIGHT at the queue. The original source builder and historical packs are unchanged. Reapply the deletion in `three/p92a/work/patch92.py` if regenerating from the archive.
- Matched the footprint, height and Job 51 UVs. Dropped 5,789 triangles from doors-17-solid and 10,946 from doors-18-solid in p63/lobby.glb. Only their shared meshopt index buffer needed encoding. Decoding verified all retained indices in order, including winding, with zero rotations. The other 81 buffer views retain their original payloads. Unused vertices are left unreferenced to preserve the original vertex streams. No full model export.
- Local Cycles OptiX, phase zero, 512 samples. Rebaked only a 192 × 192 region of receiver 118, Main lobby carpet, at native 2048² sheet 24 density with the source light links. Replaced diffuse and glossy response through the footprint, feathering outward before the gold piping. The new light map reads 81–116 across the old base, which was nearly black. The diffuse patch uses a small noise filter. No change to albedo, emission or the animated JAMS light. The close view shows continuous red carpet and the pink pool.
- The PNGs changed at 3,058 light and 2,780 gloss texels. KTX 4.4.2 validated both linear UASTC/Zstd sidecars. Compared decompressed UASTC blocks with the originals. All changes are within x 436–499 and y 1644–1711 (216 light and 221 gloss blocks). All other world files match the original manifest except the GLB and texture index. No p51 or p63 folder manifest in this checkout.

### Integration checklist

The replacement pairs use content hashes. **Git ignores new files here.** Include all four new files explicitly when shipping, along with removal of the old `ad25a976b7-gloss` and `e53651d419-light` pairs. A tracked-only diff misses the replacements.

- `roxy3d/three/p51/maps/doors-24-up-2e61048594-gloss.{png,ktx2}`
- `roxy3d/three/p51/maps/doors-24-up-f09bd05682-light.{png,ktx2}`
- `roxy3d/three/p63/lobby.glb` remains LFS, SHA-256 `0f712e95384a6c194e9250e70aa722d3cb1e0384f73db9531b90cf497a2ced16`
- `roxy3d/three-ktx2.json`, `package/three-v1.sha256`, these notes and the progress entry. Keep p92a and cache local.

### Checks

Muted headless Edge at 1920 × 1080 on 18781, zip relay on 18782, real DGG, `?everyone=1&relay=127.0.0.1:18782&bridge=0`. Wide room counts were 29 before and 53 after. The test camera used `__doors.look(1360,813,4)`. With `dancetest=1`, four real arrivals were dancing at all four scheduled spots with 54 in the lobby. No remaining board, foot, floating piece or clipping against the deleted prop. The enlarged emotes overlap one another and some labels at this zoom. Crowd sizing is outside this job. The same external artwork 404 and dinkdonk.mov data 502 appeared before and after. No observed model, WebGL or script errors.

Built a private QA zip with `node package/build.js --base-package ../dist/DinkDonk-Cinema --out cache/job92/DinkDonk-Cinema`. SHA-256 `026e9f38a5197de22ef1f05adfedcd677ea078c1d4c66853a3e8358c2ff8d3fc`. All 372 world files verified in the worktree, built directory and fresh extraction. Both new KTX2 requests returned 200 from the extraction.

The [fresh zip floor](three/p92a/06-floor.png) is clear. A [solo dancer](three/p92a/07-solo.png) reached (11.97,4.14) in normal playback with 42 in the lobby, without the dance switch. The still caught a hop above the floor shadow. The existing dance code applies a sinusoidal lift. The [auditorium](three/p92a/work/zip-seats.png) revealed with 56 seated. Closed all QA sessions and checked the two ports.

## 100 · Living windows, stage 1 only

[One labeled ImageGen draft at lobby size](three/p92a/08-living-windows.png), based on the [wide 3D still](three/p92a/work/after-clean.png). Six simultaneous examples for selection only. The draft redraws small details, especially signage, chat and the right-hand panes. Use the actual model openings for placement. The curtain and faulty bulb are motion proposals. No runtime windows, sprites or model changes for this part.

### Reference notes

I tried Google Images with the [six requested searches](#searches). It returned script shells without viewable results. I used photo pages found by web search.

- [Apartment silhouettes](https://unsplash.com/photos/silhouettes-of-people-seen-through-illuminated-windows-at-night-oFvxxoVUrT4) and [sheer curtain](https://unsplash.com/photos/sheer-curtain-blowing-across-a-window-pane-X_hbl42_cSQ) suggest letting just a head and shoulder cross a lit gap. Keep the hem on a different timing.
- [Cat at the curtains](https://www.pexels.com/photo/cat-sitting-on-window-sill-near-curtains-4560972/) gives a clear ears-and-back outline on the sill. [Smoker at night](https://www.pexels.com/photo/silhouette-of-person-smoking-by-window-at-night-37039738/) suggests a dark profile, with one dim red point that briefly brightens.
- [TV by glass](https://unsplash.com/photos/black-flat-screen-tv-turned-on-near-glass-window-HA4ZtdkjvMM) and [TV with lamp](https://www.vecteezy.com/photo/72209937-a-vintage-tv-and-lamp-near-a-window-at-night) suggest indirect blue light mixing with amber. Use uneven changes in color.
- [Festive window](https://unsplash.com/photos/festive-bunting-and-lights-through-window-j844sR8OAZ4) and [colored lights](https://www.pexels.com/photo/colored-lights-in-the-club-8448565/) inform the party pane. Keep its two colors behind the glass and below the marquee brightness. [Snowy Christmas street](https://unsplash.com/photos/a-snowy-street-at-night-with-lights-and-a-wreath-XT0RGfma6F8) suggests keeping most of the snow blue.

### Pane assignments

These are candidate openings from the archived object bounds projected through the lobby camera at 1920 × 1080. Check occlusion against the final GLB before building. Give each building an independent schedule and use only visible glazing. Blank roofs, signs and the cinema stay untouched.

| Neighbor | What can happen |
|---|---|
| West apartments above Video Rental and CABGE | Three rows of four. Top .023 near (154,300) for a walker and curtain. Middle .013 near (205,380) for a cat. Keep .014 for the binoculars. Use the existing TV at bottom right .003 near (256,461), one bay right of the sketch. Other panes can switch or dim, with an occasional failing bulb. |
| Right apartments, both faces | At the bottom edge .047 (1618,1032) and .048 (1669,1058) can host the party or a curtain. Prefer .076 (1868,1015) for the smoker and ember since the draft's central bay may be obscured. Let narrower or partly cut-off panes carry light changes only. |
| Corner café, rental and CABGE storefronts, noodle shop and other shop glazing | An employee passes, a shade shifts, a back-room lamp dims or a kitchen bulb falters. Skip a pane when an awning or bus shelter fully hides it. Keep the existing neon dips separate. |
| Distant blocks and skyline | Assign each B95 cluster and each visible P8 or P8B building its own infrequent warm switch or muted TV. Tiny panes get light only. Suppress any hidden behind the billboard or roof. |

### Build after selection

1. Reuse the six L9 window levels in `shared/three-lights.js` so one controller owns each switch. Anchor one batch of depth-tested quads just inside the reveals, behind the frames, blinds, snow and strings. One small atlas for silhouettes, cat, curtain and ember. Tint the pane for TV and party light. Use a short irregular dip and recovery for a bulb. Avoid a GLB rebake, new live lights or screen-space overlays.
2. Use server-adjusted wall time, a shared room seed and stable building and pane IDs. Generate deterministic jittered candidates over absolute minute slots, including the preceding slots on join or resume. Apply the last accepted switch until the next one, usually 5–20 minutes. Choose at most one moving vignette streetwide, with quiet gaps of 30–120 seconds and a 10–30 minute cooldown per pane. Reject adjacent overlaps in a stable order. No synchronized resets, short animation loop or dependence on arrival time.
3. Budget one extra draw and a 512² RGBA atlas (1 MiB before mipmaps). Recompute choices once a second, animate only the active pane using elapsed time and skip the batch when hidden. Estimates only. Preserve existing native resolution.
4. Keep `?life=0` as the master off switch and `?lifetest=1` for alignment. Propose `?lifetest=cat&pane=west-013&at=3` for a pinned, reproducible preview three seconds in. Test matching wall-clock states on two clients and after reconnect. No labels in normal playback.

### Searches

[apartment window silhouette at night](https://www.google.com/search?tbm=isch&q=apartment%20window%20silhouette%20at%20night) · [cat on window sill at night](https://www.google.com/search?tbm=isch&q=cat%20on%20window%20sill%20at%20night) · [smoking at window night](https://www.google.com/search?tbm=isch&q=smoking%20at%20window%20night) · [party window colored lights](https://www.google.com/search?tbm=isch&q=party%20window%20colored%20lights) · [tv glow window night](https://www.google.com/search?tbm=isch&q=tv%20glow%20window%20night) · [snowy Christmas streets apartment windows night](https://www.google.com/search?tbm=isch&q=snowy%20Christmas%20streets%20apartment%20windows%20night)
