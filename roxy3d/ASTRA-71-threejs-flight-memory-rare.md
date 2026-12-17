# Astra job 71: three.js world: lower the flight's memory peak, prepare KTX2, watch rare triggers (17 Dec 2026)

Resume of the job 68-70 session. **Don't download or install anything.** Three parts:

1. **Flight memory peak** (job 70: 4.51 GB during the flight vs 3.11 GB settled): stream the route's textures in the
   order the camera needs them and release what's behind it (part A's street once the camera is inside; the lobby after
   the dark cut; the reverse for the way back), keeping the warm path so no frame waits on a texture (check visually for
   pop-in or blank surfaces in a full flight capture both ways). Report the new peak per flight segment. Memory and look
   check only, no frame timing.
2. **KTX2 ready for one command**: write the conversion script and loader switch so that once the owner allows the
   KTX-Software download, `toktx`/`ktx create` turns every map into KTX2 (UASTC for base color and prints, ETC1S or
   UASTC for light/gloss/emit; mipmaps as now; color spaces as the extras say), writes new files next to the PNGs with
   a manifest, and the page prefers `.ktx2` when present. Test the loader path with no `.ktx2` files present (falls back to
   PNG). Don't run any encoder.
3. **Rare triggers with real chat**: keep the 3D page and the live lobby open side by side on your test relay with real
   DGG chat for up to 60 minutes and log every rare event that fires on its own (Reeducate with a Yee wearer, the golden
   WEOW by bus, gifts, the canvasser, chat combos: DinkDonk bell, WEEWOO siren, cat hearts, BREAKING NEWS TV, Dear Leader
   shouts, claw wins), with a screenshot pair each, and fix any 3D difference you find. Never fake chat.
Notes `roxy3d/NOTES-71-threejs-flight-rare.md`, pictures `roxy3d/three/progress/71-<n>-<what>.png`. Ports
18780-18789; real chat only; no speed tests; live files untouched; no commit; no PROGRESS edit; stop at 90% Codex weekly
usage. End with the STATUS line.
