# Astra job 92: remove the jukebox standee, draft the living windows (20 Dec 2026)

Two owner requests from today (`roxy3d/QUEUE-owner.md` items 98 and 100), both in the live 3D world
(`cinema-3d.html`, lobby model `roxy3d/three/p63/lobby.glb`, Christmas). Read `AGENTS.md` (the design workflow and
"Files are byte-exact"), the last entries of `roxy3d/PROGRESS.md` and this brief. Worktree `../standby-astra92`
(branch `astra/job92`, from main). **No commits**: Claude reviews and ships. Write notes to
`roxy3d/NOTES-92-standee-and-windows.md` and numbered progress pictures to `roxy3d/three/p92a/` as you go.

Claude is working in parallel on other files (emote sizing, the marquee draw order, golden glorp glow, chat bubbles in
the screen shots: `cinema-3d.html`, `shared/three-crowd.js`, `shared/three-scenery.js`, `shared/three-aud-*.js`,
`shared/gl-emotes.js`). Don't edit those; if you need to, say so in the notes and stop that part.

## Part A: remove the cardboard standee in front of the jukebox (item 98)

Owner: "remove this cardboard cutout that's in front of the jukebox". It is `standee_1` in the old 2D Christmas pack
(`roxy3d/out10x9/manifest.json`, footprint u 12.15-12.67, v 4.92-5.14, `occ_standee_1`), and in the 3D world it is
geometry inside `p63/lobby.glb` (merged into one of the `doors-NN-solid` material groups, not a named node).

- Find its source in the Blender scene the lobby model was exported from (see the p63 / job 63-69 notes and
  `roxy3d/three/lobby/`), delete it there, and re-bake what it affected: its shadow and the jukebox light on the floor
  under it, so no hole, outline or baked shadow is left. Leave the other standee (`standee_2`, by the ticket queue)
  and everything else as it is.
- Export only what has to change. Every other art file stays byte-exact. Update the manifests the build checks
  (`package/three-v1.sha256`, `roxy3d/three-ktx2.json` if a KTX2 map changes, any per-folder MANIFEST) so
  `node package/build.js` passes. `lobby.glb` is in Git LFS; keep it there.
- If the standee can't be removed without re-exporting the whole model or re-baking the whole lobby, stop and say
  what it would take and how long, instead of doing it.
- Check in the page on your own server with real chat: labeled before/after stills of the wide room camera and a
  close zoom on the jukebox, plus a dancer at the jukebox (chatters dance there) to see nothing floats or clips.

## Part B: living windows, stage 1 only (item 100)

Owner (8 Nov, again today): life in the windows of every neighbour building, never all at once and never on a short
loop: lights switching on/off and staying changed, a flickering bulb, TV glow changing colour, a silhouette walking
past behind the curtain, a curtain moving, a cat on a sill, someone smoking at a window (ember), a party window with
coloured light. Today the 3D world only has the old L9 overlays (windows on/off, one TV window, neon dips:
`cinema-3d.html` "neighborhood life (L9)", ~line 556).

Follow the design workflow, stage 1 only:
1. Research online first (Google Images of the owner's words: "apartment window silhouette at night", "cat on window
   sill at night", "smoking at window night", "party window colored lights", "tv glow window night", and the same for
   snowy Christmas streets). Link the sources in the notes.
2. One ImageGen draft framed like the lobby's fixed wide camera, on the current 3D lobby still, showing the events
   on the neighbour buildings (several at once only to show them, labeled), plus a short list of which windows can
   carry which event (all neighbour buildings, not just the video-rental block).
3. A short build plan for the 3D world: how the events are drawn (sprites on the window planes or model changes),
   how they are scheduled (random per window over minutes, wall clock so every screen of a shared room agrees),
   performance cost, and what a `?life=0` / test switch looks like.

**Stop after stage 1** and end with the draft and the plan: the owner picks before anything is built.

## Rules

- Your ports: server 18781, test relay 18782 (the owner's 18765 relay is off; run the zip's chat relay, real DGG chat).
  Never touch 18765, 18770, 18790. Muted Edge (`--mute-audio`), off screen. Stop your processes by PID.
- GPU: one RTX 3050; Claude runs short page checks at the same time. No speed tests.
- Stop at 90% Codex weekly usage at a clean point.
- End with one line: `STATUS: <done|partial|blocked> - <one sentence>`.
