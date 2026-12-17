# Astra job 81: three.js world: white line across the car roofs (17 Dec 2026)

Resume of the job 68-80 session. The owner checked the hosted copy remotely (`https://new3d.2-29-56-208.sslip.io`,
built from this branch) and sent a crop of a passing car (`roxy3d/three/p81/00-owner-crop.png`) (the dark red sedan driving along the street, headlights on,
red tail glow on the road): "there's a lighting issue that has to do with the layers or something that makes them look
like this when going through the street, notice that white line on the car roof". A thin bright white diagonal streak
runs across the roof and onto the windshield; the body also reads flat. Likely suspects: the job 77 vehicle materials in
`shared/three-traffic.js` (a gloss / environment reflection or a baked light card laid over the body as a separate layer,
a reflection plane or emissive strip with depth/sort or blending issues, the street light's specular band, a lightmap
sampled from the road under a moving car, or a bloom halo from the headlight sprite). Find the real cause.

1. Fix it so moving cars (all five types, both directions, the bus too, in the room and during the fly-through) carry no
   stray line or band, at wide and at the director's 3x zoom, at every point along the street (under the lamps, by the
   marquee, in the dark stretches), while keeping job 77's look (gloss, contact shadow, head/tail light spill).
2. While on it, check the body doesn't read flat pink: shading should follow the car's shape like the regular page's
   cars.

Claude is changing the cinema filter defaults at the same time: do not edit `shared/settings.js`,
`shared/obs-look-director.js`, `shared/page-look.js`, `shared/scene-filter-menu.js` or `control.html`.

Deliverables: numbered progress pictures in `roxy3d/three/p81/`; labelled pairs in `roxy3d/three/p81/pairs/`
(`BEFORE | roof line` / `AFTER | fixed`) of each car type at a few spots along the street, wide and 3x. Your own server on
18785 (`DGG_RELAY=127.0.0.1:18786`), relay on 18786, off-screen headful Edge only, stop your processes by PID. Keep
manifests byte-exact if art changes. No speed or OBS tests, live files untouched, no commit, no PROGRESS edit, stop at
90% Codex weekly usage. Notes `roxy3d/NOTES-81-threejs-car-roof-line.md`. End with the STATUS line.
