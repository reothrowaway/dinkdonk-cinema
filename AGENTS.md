# Instructions for AI coding agents

This file is for any AI agent working in this repo (Claude Code, Codex, Cursor, Copilot, …). `CLAUDE.md` points
here. Read this file first, then the doc in `docs/` for the area you're touching.

## What this is

DinkDonk Cinema is a set of browser pages that run as **OBS browser sources** while the streamer waits for (and
runs) a DinkDonk movie night. People in Destiny.gg (DGG) chat become small walkers wearing their emote.

| Scene | File | Art |
|---|---|---|
| **Both rooms, live since 17 Dec 2026**: one three.js 3D world (lobby, auditorium and the flight between them in one OBS browser source; owner, 17 Dec 2026: "promote this to the actual live thing") | `cinema-3d.html` | `roxy3d/three/` art pack v1 (`package/three-v1.sha256`, 372 files; `p63/lobby.glb` in Git LFS). OBS collection "Moobies 1440p 3D" (one source over Film screen (src)); the two pages below are retired (see "2D is retired" below; the original two-source collection is untouched). Christmas only so far |
| Lobby (main screen): a pre-rendered isometric late-90s cinema on a rainy night | `lobby.html` | The dark magenta/cyan "moody lobby" (Brief 104, 18 Nov 2026), the only lobby since 28 Nov 2026: `roxy3d/out10t/` (base, mist maps) with its layer packs `out10tps/` (jukebox tubes, TV glow), `out10tm/` (street marquee), `out10tl/` ("Dear Leader" poster), `out10tpoll/` (the Blender poll screen and projector, 29 Nov 2026). The old normal look (`out10s` and its packs) was retired 28 Nov and removed from the repo, the zip and the hosted edition 29 Nov 2026 (git history keeps it) |
| Auditorium: seats, lights down and up, the film pinned onto the big screen | `auditorium.html` | `roxy3d/qa11/` (draft 14 = draft 13 + the entrance corridor) |

`roxy.html` and `roxy-qa.html` are **redirect stubs** left over from the old name. Never edit them, and never put
code in them. The `roxy3d/` folder keeps its old name on purpose: briefs, scripts and paths depend on it.

Docs: [docs/README.md](docs/README.md) (index), [docs/owner-workflow.md](docs/owner-workflow.md) (how the owner
uses it), [docs/lobby.md](docs/lobby.md), [docs/auditorium.md](docs/auditorium.md),
[docs/server-and-shared.md](docs/server-and-shared.md), [docs/art-pipeline.md](docs/art-pipeline.md).

## Run and check

```bash
node standby-server.js            # serves this folder on http://127.0.0.1:18770 (start-all.bat starts the services; it never opens OBS or the control panel)
```

- Lobby: `http://127.0.0.1:18770/lobby.html?everyone=1`
- Auditorium: `http://127.0.0.1:18770/auditorium.html?everyone=1`
- Control panel: `http://127.0.0.1:18770/control.html`

Chat comes from a local DGG relay on `ws://127.0.0.1:18765`, which is not part of this repo. If the relay is
offline, say so. Don't switch to fake chat instead.

There is no build step and no test suite. To check a change, load the page with `?everyone=1`, wait for real chat
to fill it, and look at it (screenshot) and at the browser console (it should show no errors).

## Hard rules

1. **Live vs QA copies.** `lobby.html` and `auditorium.html` are what OBS shows on stream. Try risky or
   experimental work in `lobby-qa.html` or `auditorium-qa.html` first. Back up a live file before replacing it.
2. **Real chat only.** Show and test scenes with `?everyone=1`. Never use `?demo=1` (scripted fake chatters) or
   synthetic chat floods. That applies to screenshots, QA and performance runs.
3. **Keep the full render resolution.** The 1920x1080 layout, the 2x art and the canvases sized to
   devicePixelRatio × zoom are there so director zoom-ins stay sharp. A performance fix must not lower them.
4. **Don't stop the server on port 18770** while the owner may be streaming. For a package smoke test, pick a
   free port from your assigned range under “Working together” and stop your test process afterwards.
5. **OBS.** The live scene collection is the owner's. Edit only a copy of its JSON (under
   `%APPDATA%\obs-studio\basic\scenes`), and only while OBS has a different collection loaded, because OBS
   overwrites the file it has loaded.
6. **Art workflow** (details in [docs/art-pipeline.md](docs/art-pipeline.md)):
   - A draft is **one** final-quality still from the fixed camera (lobby 1280x720 with the weather frame;
     auditorium 1920x1080). No close-ups,
     clips, extra audits or comparisons unless the owner asks.
   - Layout changes start as a quick labelled **blockout** (plain boxes). Styled drafts come only after the owner
     approves the layout.
   - Before writing the next brief, get a read-only second-opinion critique of the latest draft (from a
     Claude Opus 5.5 agent, see [model assignments for art](#model-assignments-for-art)) and say which points you took.
   - Run **full renders** only when the owner says so. Stage new packs in a separate folder (such as `out10i/`),
     verify them, back up the current pack, then promote.
   - For an experimental prop redesign in the lobby or the auditorium, work on the experimental branch. Show three labeled images in order:
     **1. Original Blender render**, **2. Researched ImageGen design draft**, **3. Updated Blender render**.
     Research the actual subject and its setting before generating the concept. Match the camera, framing and
     exterior lighting of the Blender renders and deliver the editable `.blend` alongside the comparison.
   - Have an independent reviewer compare the third image with the second at the size the prop has in its room. Fix material differences
     in Blender, render again and have the reviewer check the result. Report what changed and what still differs.
     Follow the [prop redesign workflow](docs/art-pipeline.md#lobby-and-auditorium-prop-redesigns).
   - Never redo something the owner already approved.
7. **Cloud GPU (RunPod)** costs real money. Use it only when the owner asks. Stay inside the credit the owner names,
   delete pods and volumes afterwards, and never put API keys in files.
8. **Files are byte-exact.** Art packs carry SHA-256 manifests, and `.gitattributes` turns off line-ending
   conversion. Don't re-save, re-encode or reformat art or manifests by hand.
9. **No computer use.** Agents (Codex included) must not drive other apps on the owner's PC (browser, history, media players); check videos by decoding frames.
10. **This repo is public.** No passwords, tokens, API keys, stream keys, OBS websocket passwords, account IDs or
   billing details, in code or in docs. The parent folder contains the owner's private OBS and server files.
   Open or copy one of those files only when the owner asks for that exact file. Keep it out of this public repo
   unless the owner explicitly asks to commit that file and it meets the requirements above.
11. **Git.** Owner, 13 Nov 2026: a finished, checked change goes everywhere in the same turn (see "Shipping"
    below); half-done work is not committed. Auditorium art in `roxy3d/qa11/` is ignored as a folder;
    add exactly the files the page loads with the recipe in [README.md](README.md). Draft, QA and old pack folders
    stay local.

## How the owner likes to work

- Short, concrete answers in American English. Dates look like "5 Nov 2026".
- When a decision is needed, ask **one** question at a time and give options. Put the recommended option first.
- Show results (a screenshot or one draft image) before moving on to the next thing.
- **Post progress pictures at milestones** (owner, 16 Dec 2026: "you really need to post images of the progress,
  because this is how I catch if you're actually doing something"; later the same day: no timed check-ins, to save
  Claude usage). Send the newest screenshots or renders when a job or a step finishes, not on a timer. Briefs ask the
  job to save numbered progress pictures as it goes.
- If you don't know a DGG meme, an emote, or what dinkdonk.mov is, search the web. Don't guess.
- Log what you changed, and why, in `roxy3d/PROGRESS.md` (newest at the bottom, with the date). Queued owner
  requests live in `roxy3d/QUEUE-owner.md`.
- Several agents may work at once (see "Working together" below). Stay inside the area you were asked
  to work on.
- **"Lobby and auditorium" means both rooms** (owner, 28 Nov 2026). Rules, workflows and design assignments for
  the rooms apply to the lobby and the auditorium alike. Don't narrow one to a single room unless the owner says so.

## Model assignments for art

**Every Codex job runs on GPT-6.3 Astra at high effort, and every Codex job stops at 90% weekly usage** (owner,
11 Dec 2026, the day GPT-6.3 Astra came out: "Switch all to 6.3". It replaces the 10 Dec rule that put every job on
GPT-6.2 Sol to save Astra usage; GPT-6.3 Astra comes with 3x the included Astra usage). This covers all Codex work:
design and Blender jobs, code jobs and QA passes. Run them with `codex exec -m gpt-6.3-astra -c model_reasoning_effort=high`
(normal speed, default service tier; Codex CLI 0.172 lists the model). Wherever this file or a brief says GPT-6.2 Astra,
Sol or Terra, read GPT-6.3 Astra at high effort; the workflow, briefs, reviews and usage watch stay the same. Jobs
already running on another model finish on it, under the 90% stop. The 90% stop is the owner's (10 Dec 2026:
"everything stops after 90% usage").

**Fast mode until 31 Dec 2026** (owner, 16 Dec 2026: Fast is billed at the Standard rate until 1 Jan 2027, "we should
use fast until January 1st ... Astra ... should be done on fast"). Until then every Codex job runs on the **Fast**
service tier instead of normal speed: `-c 'service_tier="fast"' -c features.fast_mode=true` (both `tools/astra-job.sh`
runners add it automatically before 1 Jan 2027). Wherever this file says "normal speed" or "default service tier", read
Fast until then. From 1 Jan 2027 jobs go back to normal speed. Model, effort, the 90% stop and the workflow are unchanged.

**At 90% or more Codex weekly usage, Claude Opus 5.5 does the work instead** (owner, 10 Dec 2026: "when codex is at 90%
or more, opus 5.5 does it instead"). Work that would go to a Codex job (design, visual and Blender work included) is then
done by Claude Opus 5.5, itself or through an Opus 5.5 subagent, from the same brief and with the same workflow. The
independent review stays with a separate read-only Opus 5.5 agent that didn't do the work. This overrides "Claude does
not do design or Blender work itself" below while usage is at 90% or more; once the weekly usage resets below 90%, new
jobs go back to GPT-6.3 Astra.

**All design and visual work goes to Astra (owner, 28 Nov 2026; GPT-6.3 Astra since 11 Dec 2026, rule above).** Every design or visual job, in both rooms
and for every item, scene, prop, look, sprite or animation, is Astra's, at **high effort** and **normal speed**
(default service tier). That includes the Blender work Claude Fable 5.2 used to do (the 12 Nov assignment, now
retired): blockouts, styled drafts, layer and production renders, art packs. Claude does not do design or Blender work
itself and does not hand it to Fable. Every design follows one workflow
([art pipeline](docs/art-pipeline.md#lobby-and-auditorium-prop-redesigns)):

1. **Research online first.** Find photos of every part that makes up the item or items, not one picture: for the claw
   machine that is the cabinet, the claw, the plushies inside and the prize chute, plus the real setting. Start with a
   Google Images search of the owner's exact words. Link the sources in the notes.
2. **ImageGen drafts** from those references, framed like the room's fixed camera.
3. **Blender**: build the selected draft as an editable model and render it from the room's camera and lighting.
   Show three labeled images: 1. what is there today (original render or page drawing), 2. the ImageGen draft,
   3. the Blender render.
4. **Independent review**: a read-only Opus 5.5 agent compares 3 with 2 at the size the item has in its room; Astra
   fixes and renders again until the review passes.

Claude (Opus 5.5) orchestrates: it writes the briefs (`roxy3d/ASTRA-NN-*.md`), runs the Astra jobs, gets the
independent reviews, checks the results, wires approved art into the pages and ships it.

**QA passes went to GPT-6.1 Terra at ultra effort; since 11 Dec 2026 they run on GPT-6.3 Astra, high (rule above)** (owner, 8 Dec 2026, after its first full QA of the Anything Else?
club: "terra as QA was actually ok, we'll keep using it in the future for QA"). Claude writes the QA brief (report
only, real chat, its own ports, no owner apps), runs it with `codex exec -m gpt-6.1-terra -c
model_reasoning_effort=ultra`, watches the Codex weekly usage, then checks every finding against the code before
fixing it. Example: `mrmouton/briefs/TERRA-QA1-full-pass.md`.

A brief states what to change, what must stay the same, the exact deliverable (for example the single draft
image) and "write only inside roxy3d/". It ends with a STATUS line.

## Working together: Claude and GPT Astra

Owner, 27 Nov 2026: GPT Astra (OpenAI, GPT-6.3 Astra since 11 Dec 2026) is a full collaborator on the whole project: pages, server, hosting,
packaging, art, Blender, QA and performance. Both agents can pick up or review each other's work, subject to the
art assignments above. Claude Code (Opus 5.5) and Astra work in the same
folder on the same PC, often at the same time.

- **Why two agents: even weekly usage** (owner, 28 Nov 2026). The point of working with both is to split the work so
  the weekly usage of the Claude and the OpenAI accounts is spent about evenly, not to have one agent do almost
  everything. Divide tasks between the two. Before taking on a large job, consider which side has more weekly usage
  left, and hand the job (or a self-contained part of it) to the other agent when its side has more room.
- **Who does what: Astra visual, Claude code** (owner, 20 Dec 2026: "from now it should just be that Astra mainly does
  things that involve visual stuff ... Blender, renders, making visual performance stuff"; smaller jobs that are mainly
  code, "like ... removing a feature", Claude does itself). Astra's jobs: design, Blender, renders, art packs and
  visual or performance work on how the rooms look. Mainly-code jobs (features, removals, clean-ups, server,
  packaging, docs) Claude does itself instead of briefing Astra. This narrows the even-usage split above; it doesn't
  replace the 90% rule.
- **Claude orchestrates** (owner, 28 Nov 2026). Claude Code (Opus 5.5) is the main orchestrator: it plans the work,
  divides it between itself and Astra along the line above, hands Astra its briefs and checks the results.
  Claude runs an Astra job with `codex exec` (owner, 28 Nov 2026): model `gpt-6.3-astra` (since 11 Dec 2026), high effort, default
  service tier, from a brief file (`roxy3d/ASTRA-NN-*.md`) on the job's own branch and worktree. GPT-6.2 and 6.3 Astra need
  Codex CLI 0.172 or newer (0.159 and 0.167 were refused); run `codex update` from PowerShell, not Git Bash, if the
  CLI falls behind. Each job keeps one Codex session: Claude notes the session id in `PROGRESS.md` and sends
  follow-ups with `codex exec resume <id>`, so Astra keeps its context. Astra ends with a STATUS line; Claude then
  checks the result. A new job starts a new session that reads this file, `PROGRESS.md` and its brief.
- **Watch Astra's weekly usage** (owner, 28 Nov 2026). Claude checks the Codex weekly usage
  (`bash roxy3d/tools/codex-usage.sh`) before handing Astra a job, when it reports progress, at least once per
  working session, and every 5 minutes while an Astra job runs (owner, 28 Nov 2026; Claude starts
  `bash roxy3d/tools/codex-usage-watch.sh <job output folder>` in the background, which logs each reading and wakes
  Claude at 90% used, at 95% used and when the job ends). As soon as less than 10% remains (90% or more used), Claude tells the owner so the owner can act.
  Every Codex job stops at a clean point once 90% or more is used (owner, 10 Dec 2026; it was a pause at 95%).
  The owner has Codex usage resets: a low reading is a reason to tell the owner, not to move work away from Astra.
  **Log every reset and tell the owner** (owner, 20 Dec 2026: "log and tell me"; the weekly limit has reset 2-5 days
  before its stated date every week since 5 Dec). `codex-usage.sh` notices a reset (the stated reset date jumps
  forward), writes it to `cache/codex-resets.log` (local) and prints a `CODEX_RESET` line on every call until an agent
  has told the owner (when it happened, how early, the new stated date) and run `codex-usage.sh --told`. The usage
  watchers and `mrmouton/tools/astra-job.sh` pass that line on. Plan with the stated reset date as the latest, not the
  expected one.
- **Hand-offs.** Leave work so the other agent can continue it without asking: a `PROGRESS.md` entry with what
  changed, what was checked, and what is open or unverified. Notes from art jobs go in `roxy3d/NOTES-NN.md` as before.
- **Second opinions.** A read-only critique or review by the other agent is welcome (drafts, risky changes to shared
  files, perf conclusions). Say which of its points you took.
- **Disagreements.** If you think the other agent's change is wrong, say so in `PROGRESS.md` or to the owner with the
  evidence; don't quietly undo it.

This file is the memory they share: `CLAUDE.md` loads it for Claude, and Codex-style tools read `AGENTS.md` on their
own. An agent's private memory does not reach the other one, so **when the owner gives a standing rule, add it to
this file (in the right section) and commit it.** Project history lives in `roxy3d/PROGRESS.md`, open owner requests
in `roxy3d/QUEUE-owner.md`, area details in `docs/`.

- **Say what you're on.** Before you edit, start a server, or use the GPU, add one line to `WORKING-ON.md` in this
  folder (local, not committed): who, what, which files or ports, since when. Remove your line when you're done.
  Read it first, and don't edit files someone else has listed. If you need them, tell the owner.
- **Uncommitted changes may be someone else's.** Check `git status` / `git diff` before editing a file. Never
  revert, reformat or overwrite another agent's uncommitted work. Commit only your own changes: stage your own files
  and hunks (for `PROGRESS.md`, only your entry), not `git add -A`.
- **Shared files** (`shared/*.js`, `control.html`, `standby-server.js`, `web/server.js`) are live the moment they
  are saved. Edit a copy, `node --check` it, then swap it in at once. Write with LF line endings (`newline='\n'` in
  Python); a Windows rewrite once turned whole files into CRLF.
- **Ports.** 18770 (live server), 18765 (chat relay) and 18790 (OBS bridge) are the owner's. Test servers: Claude
  uses 18771-18779, Astra 18780-18789. Stop your own test servers, relays and headless browsers by exact PID when
  you finish, and check that none are left. Never stop another agent's processes.
- **One GPU (RTX 3050).** Before a render, perf run or headless browser batch, check `WORKING-ON.md` and
  `nvidia-smi` for a running `blender.exe`. Timing taken while another job uses the GPU doesn't count.

## Owner's standing rules

From the owner, 7-18 Nov 2026. They apply to every agent.

### Shipping
- Owner, 27 Nov 2026: develop new ideas from the overnight research session in a separate experimental branch and checkout. Share that branch for review. Promotion to main, the hosted cinema and the release zip waits for the owner's direction.
- A finished, checked change goes to all four copies in the same turn: the local live files, the GitHub repo
  (commit + push), the hosted edition (`bash web/deploy/deploy.sh`, then compare the server's files with the local
  build by SHA-256), and the zip (`node package/build.js`, then smoke-test it on a spare port: a fresh room's
  auditorium must reach its seats, not only load). Skip a copy only when the change can't reach it, and say so.
- Back up a live file before replacing it. QA copies first for risky work.

### Services and processes
- **Never ask or offer to start the owner's services** (owner, 15 Dec 2026: "Whenever I want to start it, I'll start
  it ... If it's off, it's because I turned that off, or maybe it was never turned on ... You don't need to ask"). If
  18770, 18765 or 18790 is down, that is the owner's choice: test on your own ports, mention it only when it matters
  for a result, and leave starting to the owner (`start-all.bat`).
- The live server (18770), chat relay (18765) and OBS bridge (18790) always run in their own visible console window,
  started with `explorer.exe "<full path>.bat"` (`start-standby.bat`, `start-obs-bridge.bat`). Never run them hidden.
  To restart one, stop exactly that PID, start the .bat again, then check the port.
- Never tree-kill (`taskkill /T`) near the live server: on 10 Nov 2026 one likely took 18770 down. Kill exact PIDs,
  then check 18770 again a few seconds later.
- When a `.bat` is ready for the owner, give the owner a one-line command to run it: `explorer.exe "<full path>.bat"`.
- Godot runs with `--headless` only. Never flash a window on the owner's screen; compare JSON, not stills.

### Performance and OBS
- **Measure the finished version, not the drafts** (owner, 16 Dec 2026, on the three.js port: "I prefer to have
  everything finalized first, and then we measure the final round ... to avoid measuring stuff that we will change
  anyways"). While a rewrite or port is still being built, run no speed, load or OBS performance tests; build and
  check it with QA and look checks only. When it is finished, run one measurement round on the final version and
  compare it with the live page.
- **Depend on OBS as little as possible** (owner, 28 Nov 2026). Use OBS only for what needs its scenes: the scene
  switches and cinema transitions (fly-through cut, screen shots T1/T2/T3) and the film capture they show. Visual
  effects such as the cinema filters belong in the page itself, so they show in any browser, not only in OBS.
- **Take every measured gain** (owner, 14 Dec 2026: "i don't care there's no drops at 30 or 60 fps, if you can find
  any gains use them"). Clean 30 and 60 fps runs are no reason to stop or to reject a fix: a candidate that measurably
  cuts frame time, CPU or GPU per frame (uncapped headroom) and keeps the look is promoted, in both rooms.
- **Profile first, in short tours** (owner, 14 Dec 2026: the long measurement sessions take too long). A perf pass
  starts with one short scripted tour per room (about 2-3 minutes, every feature of the room, the lobby poll zoom in
  and out included) under a trace, and ranks what costs the most CPU, GPU and memory. Candidates are judged by the same
  tour, a few runs each; only a winner gets a short confirmation in the portable OBS at 30, 60 and uncapped. Long
  multi-visit OBS series are not the default. The goal is a cheaper scene and no fps collapse (black blocks, vanishing
  emotes, no recovery after the lobby zooms), and **any method is open**, a new renderer or a rewrite included (three.js,
  WebGL, Godot, others), if the measured gains are there; a full rewrite is the owner's call. Agents research online and
  on GitHub for better methods.
- **Test like the stream, judge by headroom** (owner, 2 Dec 2026). A capped 30 fps pass in a quiet rig proves little:
  on stream the owner still lags. Compare candidates **uncapped** (most frames, shortest worst frames win) under the
  owner's real load: **his own OBS recording** (never streaming) with his NVENC settings, **his own VLC** playing a 4K
  x265 movie from his `Z:` drive with GPU decoding, captured by OBS with **game capture** as on stream, both rooms
  loaded with real chat and transitions, a browser open, and optionally synthetic CPU/GPU load (~50%). Owner's OK to
  run his OBS and VLC for these tests (overrides "never touch the owner's live OBS" for them only): test changes go in a
  copy of his collection (rule 5), his OBS state, profile and collection are restored afterwards, recordings deleted.
- **The pages cap their own frame rate** (owner, 15 Dec 2026: "a default 30fps cap, just like the anything else scene",
  one global choice at the top of the control panel: 30, 60 or Uncapped). `shared/fps-cap.js` paces every animation frame
  of the lobby and the auditorium to the cap (30 by default), stepping on whole display frames. `?fps=<0|10-240>` in a
  screen link wins over the panel. **Uncapped perf legs must use `?fps=0`** (or the panel's Uncapped), or they measure
  the 30 cap.
- The owner's OBS browser sources run at a steady 30 fps on purpose (style). Never suggest changing that.
- **Perf tests run uncapped only, in short separate tests** (owner, 17 Dec 2026: "should just be always uncapped tests and
  from those we can infer whether 30 or 60 fps will be affected"; "compartmentalize ... one test for 2 or 3 mins ... instead
  of being all one continuous test where i don't know what is happening"). Each test is one room or moment, uncapped
  (`?fps=0`), 2-3 minutes, reported before the next one starts. Judge 30 and 60 from the uncapped frame times (worst and
  p99 frames under 33.3 ms / 16.7 ms mean no drops at that cap). No capped legs, no long multi-run series, and don't re-measure
  the live pages as a baseline unless the owner asks.
- **Judge headroom by GPU work per frame, not by fps** (owner, 17 Dec 2026: "we might be barely scraping by 70 FPS with
  100% GPU utilization, and then when we stream, we won't have that 100% allocated to the scene"). Every uncapped test
  reports the GPU time each frame takes (WebGL timer query, `roxy3d/three/p82/tour.mjs`) with the GPU clock, power and
  limit reason it ran at, and turns it into the share of the GPU the scene needs at 30 and 60 fps (GPU ms x fps / 1000).
  The RTX 3050 laptop GPU hits its 75 W power cap at about 1,600 MHz when it runs flat out, so that is the full-power
  reference. Store each test's profile (`profiles/`) next to its results.
- **Test browsers are always muted** (owner, 19 Dec 2026: "mute the edgeless browser i can hear everything and its so
  loud"). Every Edge/Chrome an agent starts for checks gets `--mute-audio`, headless or not.
- Keep QA runs free of Windows private/public network access prompts. Reuse the established portable OBS and browser
  helper executable paths across runs. Keep run-specific configurations and measurements separate from the binaries.
- During performance checks, repeatedly zoom from a wide shot to a tight close-up and back in both rooms. In the
  auditorium, also measure the lights going down and coming up, including zooms during the fades. Report frame
  timing during the moves and fades separately from the settled-room baseline.
- Preserve visual fidelity when fixing stutter. Compare the original and candidate at wide and close framing and during lighting changes before promoting a performance fix.
- During extended Codex runs, check the account’s weekly usage and stop at a clean point at 90% used (owner, 10 Dec 2026; was 95%).
- More RAM or VRAM for less stutter is fine; note the memory cost in `PROGRESS.md`.
- Check the baseline against what a normal scene should look like (people outside, chatting, at the jukebox), using
  a page that has been open a while and the room record (`/ctl/room-state`, `/ctl/room-roster`). Fix causes, not
  symptoms.
- After any change to a transition (`shared/transition*.js`, the fly-through), record it in the portable QA OBS
  (`roxy3d/qa-night/obs-portable`) with real chat and give the owner the video. Never touch the owner's live OBS.
- **No videos for the owner anymore** (owner, 19 Dec 2026: "no need for videos anymore btw"). Show results as
  screenshots instead; record a video only if he asks for one. When he does:
- **Videos for the owner are small MP4s** (owner, 18 Dec 2026: "idk why you made an mkv instead of a small mp4").
  Record MP4 in OBS (never MKV) at a low bitrate, about 1.8 Mbps at 1080p, so a 2-minute clip stays under 30 MB and
  reaches him over Remote Control.
- For timed lobby and auditorium events, show the owner a video of the full event. Have a second reviewer watch
  the recorded action at stream size, including where the chatters stand and whether their reactions are readable.
  The QA event screening room is `concepts/cinema-mods/events.html`. It lists automatic events and named previews.
- Each room’s control-panel card has a default-on automatic event switch, a dropdown of its released performances and a **Run event** button. The director can run one selected show with Auto off and respects the route and room phase. Automatic matchups require the matching emotes. For a manually requested PEPE vs. YEE or Quickdraw, fill missing roles using distinct active chatters’ names, with temporary costumes or performers. Keep PEPE vs. YEE and other standalone timed skits in the room director’s rotation. Black Hole cries, Infinity Foyer and poster remarks use the lobby’s normal incoming chatter-message path and speech queue.
- The lobby and auditorium render their cinema filters in the page. Use the original OBS shader captures in
  `concepts/vaporwave/index.html` and the **DinkDonk Cinema Looks QA** collection as visual references.
  Promote page looks to the QA pages and events to the QA room. Identify which events run on the timer.
- In the live Lobby and Auditorium, each room's Cinema filters dropdown can hold any of the thirteen looks or
  switch them off. **Filters are off by default** (owner, 17 Dec 2026: "the filter should be turned off by default"):
  Filter = Off and Change automatically = off. The director, when switched on, changes the look every 30 seconds. Test manual selection,
  independent room settings, and the auditorium's keyed film cutout when changing those controls.

### Design and content
- **2D is retired** (owner, 18 Dec 2026: "the main point of doing this 3D conversion was that we no longer use the 2D
  part of the scene. It shouldn't even be on the actual zip on the server or anywhere anymore ... we're just going 3D
  from now on ... just using the 2D as a reference"). The 3D world never switches to the 2D pages (only `?fallback=2d`
  does). The 2D pages and art stay in the repo as a reference for the look, not a target to copy one to one. Review and
  QA judge the 3D world on its own; don't critique the 2D rooms. Taking 2D out of the zip and the hosted edition needs a
  trace of what the 3D page itself loads: it still reads `auditorium.html` (its UI template) and parts of the old lobby
  packs.
- Any new design starts with a Google Images search of the owner's exact wording; use the results as reference.
- Improvements should add life (people, staff, small motion, chat reactions), not lighting or polish. The auditorium
  is "just a cinema": only what a real audience or staff would do.
- DGG memes: research them, nothing older than one year. Drama is welcome as winks. Leave out deaths, private
  people, sex-crime or minors accusations, slurs and terror jokes.
- Before any paid final render (RunPod), run automated motion, flash and rain checks plus a cheap full-length draft.
  On RunPod use several Blender workers per GPU (aim for ~100% GPU) and pick the data center with the best
  availability over the fastest GPU.
- **Save time with RunPod** (owner, 29 Nov 2026): once the owner has named a RunPod budget for a job, every render of
  that job that can run on RunPod runs there, the cheap drafts included; the local GPU is for what can't (quick checks,
  page tests). Stay inside the named budget, note the spend in the notes, delete pods and volumes afterwards.

Older briefs, notes and docs (`docs/art-pipeline.md`, `docs/owner-workflow.md`) still describe the Codex CLI calls
that made the art up to Brief 88; read "Codex" there as "the render agent".

## Map

| Path | What |
|---|---|
| `lobby.html`, `auditorium.html` | live scenes |
| `lobby-qa.html`, `auditorium-qa.html`, `control-qa.html` | QA copies |
| `control.html` | control panel (scene, director, commands) |
| `shared/` | `core.js` (SB: stage, chat, emotes, chat tokens), `cinema.js` (walkers), `live.js`, `emote-facing.json` |
| `standby-server.js` | local server (static files, video byte ranges, control events, DGG/dinkdonk data) |
| `obs-bridge.js` | pins the film capture onto the auditorium screen through obs-websocket |
| `dinkdonk.js` | dinkdonk.mov film data |
| `lan-proxy.js` | optional view-only proxy for phones and tablets |
| `package/` | builds the shareable zip; `package/art.js` lists the art the pages load |
| `web/` | hosted edition, live at https://2-29-56-208.sslip.io (see web/README.md) |
| `roxy3d/` | art: briefs, notes, Blender scripts and `.blend` files, packs, cloud render helper |
| `intro-dinkdonk/` | the DINK DONK intro video |
| `hall-*.html`, `cinema-*.html`, `0*-*.html`, `concepts/` | earlier concepts (not live) |
