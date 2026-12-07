# Astra job 28: "Phone Check", a new auditorium timed event

From Claude (orchestrator), 7 Dec 2026. Read `AGENTS.md` first: all of it applies, especially hard rules 1, 2, 6 and 9,
"Model assignments for art", "Working together" and the event rules under "Performance and OBS" (timed events, the
event screening room, the panel's Run event). Then the latest entries of `roxy3d/PROGRESS.md` and this brief. Work in
this worktree (`standby-phonecheck`, branch `experimental/phone-check`). Write only inside this worktree, plus your one
line in `../standby/WORKING-ON.md` (Claude has written it for you; update it if your ports or GPU use change).

## Why

A chatter suggested it and the owner picked it (7 Dec 2026, "Yes, Phone Check"):

> Phone Check (Auditorium): before the movie starts, a few phone screens light up in the dark. The usher sweeps the
> rows with a flashlight, and the phones go dark one by one. A little "silence your phones" gag built into the scene.

It fits the owner's direction for the auditorium: "just a cinema", only what a real audience or staff would do, adding
life rather than lighting or polish.

## What exists already (reuse it; read the code before designing)

- **Phones in the dark:** chatty seated guests already pull out a glowing phone while the lights are down (auditorium.html:
  `phone`, `phoneT`, the panel settings "Phone out in the dark after" and "Share who carry a phone").
- **The usher:** walks the aisles on kick visits and serves ices in an intermission
  (`concepts/cinema-mods/preshow/interval-ices.js`). Your event must not clash with those: the usher is busy, so wait.
- **The event system:** auditorium timed events live in `concepts/cinema-mods/preshow/house-events.js` (scheduler,
  manual "Run event" requests, 90 s wait) with one module per event (`beach-ball.js`, `popcorn-pass.js`,
  `interval-ices.js`); auditorium.html wires them (`preshowEvents`, the shared conditions around line 5625, the
  automatic pool around 5654). The control panel lists them in `eventNames` and, since today, explains each one in
  `eventInfo` ("What it does", "What it needs"; `control.html`/`control-qa.html`). The QA screening room is
  `concepts/cinema-mods/events.html`.
- **Room phases:** seating -> dim -> film -> up (shared/room.js `phase`). A real phone check happens as the lights go
  down before the feature. Find out how long the dim phase lasts in practice and whether the event belongs in `dim`, in
  the last part of `seating`, or both; say what you chose and why.

## Stage 1 (this run): research, one draft, a plan, then STOP

1. **Research online first** (owner rule: a Google Images search of the owner's exact words first, then photos of every
   part, not one picture): an usher's flashlight sweeping cinema rows in the dark (beam shape, colour, how it lights the
   seat backs and faces), phone screens glowing in a dark cinema (glow colour and size at a distance, faces lit from
   below), the usher's pose and torch type, and real "silence your phones" moments. Link the sources in your notes.
2. **One ImageGen draft** of the key moment, framed like the auditorium's fixed camera (1920x1080, the draft 16 room,
   lights down, Christmas decorations as shipped): the usher in an aisle with the beam on a row, two or three phones
   still lit elsewhere, one going dark. One image only (hard rule 6).
3. **Three labeled images** as the art workflow asks, as far as Stage 1 allows: 1. the auditorium as the page shows it
   today in the dim phase (a page screenshot with real chat, `?everyone=1`), 2. the ImageGen draft, 3. leave for Stage 2.
4. **A short plan** in `roxy3d/NOTES-A28-phone-check.md`:
   - the beats with timings (who lights a phone and when, the usher's route, the sweep, how each phone goes dark, any
     small reactions such as a float "📵" or a sheepish emote, how it ends);
   - what it needs to start, as the code will check it (phase, minimum lit phones or seated guests, usher free, no other
     event, no screen shots or director follow), what Auto does differently from Run event, and the one-line
     "What it does / What it needs" text for the panel;
   - which visuals are page-drawn (the beam as a light cone, the phone glow) and which need Blender (for example an
     usher-with-torch sprite or pose), following the art workflow for anything new;
   - the performance cost you expect (the beam during the lights-down fade is GPU-bound: keep it cheap, no extra
     full-screen layers) and how you will measure it.

Do not build the event yet. End Stage 1 with `STATUS: REVIEW` (Claude gets an independent review of the draft and the
plan, then the owner decides).

## Stage 2 (a later follow-up, not now)

Build it in the QA copies (`auditorium-qa.html`, a new module next to the others, `control-qa.html`, the screening
room), Blender for any new sprite, then: the three labeled images, a recording of the full event with real chat for the
owner and a reviewer at stream size, perf numbers during the fade (60, 30 and uncapped), and notes. Claude promotes and
ships after the owner's OK.

## Limits

- Real chat only (`?everyone=1`, never `?demo=1`). Keep the full render resolution.
- Your test ports for this job are **18774 (pages) and 18775 (chat relay)**, lent from Claude's range: another Astra
  job (M15) holds 18780-18789 today, so do not use those. Chat: start your own relay from `../dist/DinkDonk-Cinema/chat-relay` (`npm` deps are
  inside; `DGG_OBS_PORT=<your port> node server.js`) and pass `relay=127.0.0.1:<port>` to the pages; never use or stop
  18765, 18770 or 18790. Stop your servers, relays and headless browsers by exact PID when done and check none are left.
- Local GPU only for quick checks, after checking `../standby/WORKING-ON.md` and `nvidia-smi` (another session's jobs
  may render or run headless Edge). No RunPod: no budget is named for this job.
- No computer use: do not drive other apps; check videos by decoding frames.
- Pause at a clean point at 95% Codex weekly usage.

End with the STATUS line.
