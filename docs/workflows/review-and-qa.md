# Independent review and QA

Two different jobs. The **review** asks "does this look right?" about one draft or build. The **QA pass** asks "what is
broken?" across a finished feature or room. Neither one edits anything.

## Visual review

**When:** once per draft or build, before the owner sees it. Skip it for plain-box blockouts the owner is steering.

**Who:** Astra, in a new session that didn't build it (owner, 22 Dec 2026). Claude starts it through the runner
([astra-jobs.md](astra-jobs.md)) with a short report-only brief, and the pictures or recordings on disk. If Astra built the
thing, a different Astra session judges it. While Codex is at 90% or more, use the read-only `visual-critic` agent
(`.claude/agents/visual-critic.md`) instead. Sessions that start in the parent folder need a copy in that folder's
`.claude/agents/`.

**Sound and motion.** Anything with sound (events, music, videos) or timing gets the recording too, not only stills. Only
Astra or the owner signs off sound.

**Clips of somebody using it** (owner, 31 Dec 2026: "making small videos that does some things like press buttons, walks around, use the camera, you know everything the user
would do. Those videos are then examined by astra for errors"). For anything a person operates: record short clips in the portable test OBS with real mouse and key input and real chat, then a new Astra session
goes through them in motion, frame by frame and with sound. The recorder draws the pointer and says in one line what the hand does. Example: `roxy3d/booth/clips/clips.mjs`. Only one copy of the
cinema may be open in that OBS: three use up the browser's six connections and the hall stays empty. Send the owner a clip when they ask, under 30 MB.

**Comparing two versions.** Name the files A and B, not by builder.

**Give it:** the pictures (today, concept or photos, new version), the owner's exact words, the "Done when" list, what is
already approved and must stay. **Don't give it** the builder's notes, the code, or your own opinion.

**It answers** (under 400 words):

1. **PASS**, **PASS WITH FIXES** or **FIX**.
2. Each "Done when" check: yes or no, with where in the picture.
3. At most 8 differences a viewer would notice at stream size, most important first, each with what to change. Mark
   expensive ones. "Nothing to fix" is a good answer.
4. What is better than the concept and should stay.

**Then:** Claude checks the points, says which ones it took and why it left others, and sends them to the builder. For
the next round use a new reviewer, with the new pictures and the list of open points. After **three rounds** without a
pass, stop and show the owner the current picture with what is still open.

## Second opinions

For a risky change to shared files, or a conclusion about performance, ask the other agent for a read-only look before
shipping. Say which points you took. Claude's own code changes get a review from an agent that didn't write them.

## QA pass

**When:** before a big release, after several features have piled up, or when the owner asks. Small changes get the
check in [shipping.md](shipping.md) instead.

**Who:** Astra in a **new** session. For a large round, split the rooms between Astra and Claude; Astra judges
the looks and the sound of both halves.

**The brief says:**

- Report only. Don't fix, and write only in the QA folder named in the brief.
- What changed since the last pass (dates or commits), and which areas to cover: layering and clipping, motion, events
  and panel controls, room changes, late joiners and reloads, console, server and request errors, packs against their
  checksums.
- Real chat, Astra's ports, muted headless browsers, no owner apps, no renders, a time limit.
- No performance numbers unless the GPU is free ([performance.md](performance.md)).

**Each finding has:** severity (broken / looks wrong / minor), where, steps to see it, expected and actual, a screenshot or
log line, and whether it happened again on a second try. Most severe first. Then what was checked and fine, and what
wasn't checked.

**Then:** Claude checks every finding against the code or the page before fixing it, and drops what it can't confirm.
Example: `../mrmouton/briefs/TERRA-QA1-full-pass.md` (local).

**Judging a baseline.** Before calling something normal, compare it with what the room should look like (people outside,
chatting, at the jukebox). Use a page that has been open a while and the room record (`/ctl/room-state`,
`/ctl/room-roster`). Fix causes, not symptoms.
