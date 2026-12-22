# Design workflow: tweaks, objects, layouts, scenes, events

For both rooms. Claude models in Blender, wires it in and ships it. Astra makes the ImageGen concepts, the looks drawn by the
page, and judges the result. Who does what, and what happens when usage runs out: [AGENTS.md](../../AGENTS.md).

## 1. Pick the size

Do the smallest one that fits. When in doubt between two, ask the owner.

| Size | When | Steps |
|---|---|---|
| **Tweak** | Something that exists gets stronger, softer, moved, recolored or fixed | brief → change in the page → before and after stills → review → owner |
| **Object** | A new prop or character, or a redesign of one | brief → research → concept → Blender → in the page → review → owner |
| **Layout or scene** | Things move, a new area, a new room | labelled blockout → **owner approves the layout** → then as Object, styled in the page |

Rules for all three:

- **Write "Done when" before building.** The brief lists 3-6 checks that can be answered yes or no: what must be visible
  at stream size, what must not change, the cost limit. The builder and the reviewer use the same list.
- **Never redo something the owner approved,** and don't add clips, close-ups, audits or comparisons the owner didn't
  ask for. If one would help, ask first in one line. Pictures the reviewer needs are fine; they don't go to the owner.
- **A draft is one still** at final quality, from the room's fixed camera with its weather, at 1920x1080. For a change,
  use one before | after pair at the same camera, weather and time.
- **Research comes first for anything new,** events, looks, sprites and animations included: a Google Images search of
  the owner's exact words, with the sources linked in the notes. A tweak doesn't need it unless the look is unclear.
- **Who decides when it ships.** A tweak the owner asked for ships once it passes the review, if the owner's words settle
  the look; show the pair with the message that it's live. If there is a choice to make, show it first. Objects,
  layouts, new events and ideas the owner didn't ask for wait on their branch for the owner's OK.

## 2. Object: from photos to the page

1. **Research.** Start with a Google Images search of the owner's exact words. Find photos of **every part** and of
   the real setting: for a claw machine, that is the cabinet, claw, plushies and prize chute. Link the sources in the
   notes. The owner's own notes win over reference photos.
2. **Parts list.** From the photos, list the named parts, their real sizes and what each one is attached to. The photos
   are the truth for shape and size.
3. **Concept (ImageGen).** Draft from the photos and today's render, framed like the room's fixed camera. Pick one. It
   sets the look; it isn't evidence of how the object is built.
4. **Blender.** Build it as editable geometry and materials (Blender 5.2.3) and render from the room's camera with the
   same exterior light. The object's own lights belong in the model.
5. **Measure before anyone looks.** Check in code for floating parts, gaps, parts passing through each other and sizes
   that don't match the parts list. Image reviewers often miss these.
6. **In the page.** Put it in the 3D world on the branch and check it there with real chat, wide and at 4x: people pass
   in front and behind correctly, no holes or flicker, and the rest of the room is unchanged. The page is what people
   see, so a good Blender render alone isn't finished.
7. **Review and fix** ([review-and-qa.md](review-and-qa.md)).
8. **Show the owner three labelled images in this order:** 1. what is there today, 2. the concept, 3. the new version.
   Add what the reviewer found, what was fixed and what still differs. Deliver the editable `.blend` too.

Example: the [Buddy claw comparison](../../concepts/buddy-claw/three-stage-review.jpg) and its
[model and references](../../concepts/buddy-claw/README.md).

## 3. Layouts and scenes

- **Blockout:** plain colored boxes with labels on the picture, made in the page from the real camera when the result
  lives in the page. No materials or lighting. Keep the owner's style remarks in the notes for the styled round.
- After the owner approves the layout, style it with the Object steps, one area at a time.
- Keep the cost visible: note triangles, draw calls and texture memory added. Timing waits until it is finished
  ([performance.md](performance.md)).

## 4. Events, filters and transitions

- **Events.** Each room's panel card has an automatic switch (on by default), a dropdown of released events and **Run
  event**, which also works with Auto off and respects the route and room phase. Automatic matchups need the matching
  emotes. For a manually requested PEPE vs. YEE or Quickdraw, fill missing roles with distinct active chatters' names
  and temporary costumes or performers. Standalone timed skits stay in the director's rotation. Black Hole cries,
  Infinity Foyer and poster remarks use the lobby's normal chat message path and speech queue.
- New events go into the QA room `concepts/cinema-mods/events.html` first. Say which ones run on the timer.
- Astra checks the full recorded action, with its sound, at stream size: where people stand and whether their reactions can
  be read. Show the owner stills of the key moments.
- **Filters** (`shared/three-looks.js`) redraw the whole finished 3D picture, never only tint it (owner, 22 Dec 2026: the thirteen
  old color looks are gone, the club's twelve took their place; don't bring the old ones back). They are **off by default**, with "change automatically" off (17 Dec 2026). When it is
  on, the look changes every 30 seconds. After changing them, test manual selection, each room's own setting and the
  auditorium's transparent film cutout. New filters go to an isolated QA copy first.
- **Transitions.** After any change to `shared/three-flight.js` or the fly-through, record it in the portable QA OBS
  (`roxy3d/qa-night/obs-portable`) with real chat and check the recording frame by frame for jerks, flashes and rain
  glitches. Never use the owner's live OBS. The owner gets stills.

## 5. Finishing art

- **Full renders** run only when the owner says so. Stage new packs in a separate folder, verify them, back up the
  current pack, then promote.
- When a KTX2 texture changes, make new BC7 copies ([steps](../art-pipeline.md#the-3d-pack)). New or changed files in the 3D pack also go into `package/three-v1.sha256` and
  `package/art.js`; a new page script goes into `package/cinema-release.js`.
- **RunPod.** Once the owner has named a budget, every render of that job that can run there does, drafts included.
  Before a paid final: automatic motion, flash and rain checks plus a cheap full-length draft. Use several Blender
  workers per GPU (aim for about 100% GPU) and the data center with the best availability. Write the spend in the
  notes. How the helper works: [art-pipeline.md](../art-pipeline.md).
