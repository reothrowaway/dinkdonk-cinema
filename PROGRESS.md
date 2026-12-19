- 7 Nov 2026 (Claude): fly-through blockout tested on 18771 with real chat (53 lobby + 118 seated). Frame 1 and the
  last frame match the lobby/auditorium page projections to <0.1 px. Depth hides cards correctly behind counters,
  queue ropes and seat backs. Player: far-to-near sort, cards fade within ~1.25 units of the lens, people within
  1.4 units of the camera's ground track step aside over the 2 s before it passes (start exactly at their lobby spot).
  Open: glass is in the depth pass (first hit), so everyone inside the lobby seen through the front windows, and the
  cashiers behind the ticket glass, are hidden (speckled by rain on glass). Fix = a depth-only pass without glass/rain.
  QA stills: fly/transition/qa/. Note: the in-app browser only renders while screenshotting when its pane is hidden.

## 19 Dec 2026: emote text overlay for OBS (Claude)
Owner asked for an OBS text source that works like DGG chat input: emote suggestions as you type, Tab to complete,
emotes drawn as emotes. Built as two pages, no server or cinema change (owner was live): `emote-text-dock.html`
(OBS custom browser dock: suggestions, Tab/Shift+Tab cycles, recent emotes first, live preview, Clear) and
`emote-text.html` (transparent browser source; URL options size, color, font, weight, align, stroke, shadow, escale,
bg, ch). Shared renderer `emote-text.js` uses DGG's emotes.css (sprite animations, combos; size by CSS zoom).
Text travels over `/ctl/cmd` with its own screen id (`emotetext-<ch>`), so lobby/auditorium screens never get it;
a reloaded source asks the dock for the text again. Checked on 18771 (typing, Tab, reload, no console errors).
Not in the hosted edition or the zip (a local OBS tool for the owner).
