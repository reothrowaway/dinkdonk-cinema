# Astra job 78: three.js world: KTX2 compression + zoom detail (17 Dec 2026)

Resume of the job 68-77 session. The owner accepted parity for now (auditorium "looks fine", lobby "fine for now" after
the job 77 snow rounds) and approved the KTX-Software download. It is unpacked (not installed) at
`C:\Users\maxsp\tools\ktx-4.4.2\bin` (ktx.exe, toktx.exe ... v4.4.2, Authenticode-signed by The Khronos Group). Put
that folder on PATH for your run only.

He also asked, in his words: "are we also using much higher res textures to combat zoom in pixelation like i mentioned
before? Using lod, stuff like that if necessary". Today: 53 base-colour atlases at 4096², lightmaps / gloss / emissive at
2048², mipmaps, anisotropy on the detail channel, all resident (no zoom LOD); texture memory 3.11 GB settled, 3.91 GB in
the flight.

1. **KTX2.** Run `roxy3d/three-ktx2.cjs` (plan first, then for real), pick the codec per map type (UASTC + zstd for base
   colour and anything with fine detail, ETC1S where it does not show, linear maps kept linear), write
   `roxy3d/three-ktx2.json`, and confirm the page loads the sidecars (the PNG fallback stays). Compare before/after at
   wide and at the closest zooms with the same labelled pairs (`roxy3d/three/p77/shots.mjs`, `crop.ps1`, `pair.ps1`):
   no visible block artifacts, banding in the dark gradients or colour shifts. Report the texture-memory accounting
   (settled and flight peak) as in job 70; this is accounting, not a speed test.
2. **Zoom detail.** Use the room's real close views: the lobby director at its max zoom (3x), the poll zoom (up to
   10x), the auditorium shots, and a few free-camera close-ups of the hero spots (DINK DONK sign, marquee, counter and
   menu, posters, tree, claw machine, seats, the screen frame). Find what goes soft or pixelated (base colour, lightmap
   or emissive). With the memory KTX2 frees, raise resolution where it shows: 8192² or extra detail atlases for the
   hero areas, and zoom LOD (load the high-res set only when the camera goes close, and drop it on wide) if keeping it
   all resident would cost too much. Re-bake in Blender only what needs it (local RTX 3050, check `nvidia-smi` first).
   Show the before/after pairs of every spot you changed at its close zoom.

Save numbered progress pictures in `roxy3d/three/p78/` and the final labelled pairs in `roxy3d/three/p78/pairs/`. Your
own server on 18785 (`DGG_RELAY=127.0.0.1:18786`), relay on 18786, off-screen headful Edge only. Stop your processes by
PID. Keep the art-pack manifests byte-exact (regenerate `package/three-v1.sha256` if the pack changes and say so). No
speed or OBS tests, live files untouched, no commit, no PROGRESS edit, stop at 90% Codex weekly usage. Notes
`roxy3d/NOTES-78-threejs-ktx2-zoom-detail.md`. End with the STATUS line.
