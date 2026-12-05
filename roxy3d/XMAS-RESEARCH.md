# Christmas makeover: research and proposed items (5 Dec 2026)

Owner, 5 Dec 2026: a "Christmas makeover" of DinkDonk Cinema, both rooms (lobby and auditorium). Branch
`experimental/christmas` (worktree `../standby-xmas`).

## Owner decisions, 5 Dec 2026

1. Lobby weather: **full snowy street** (new Blender render of the street with snowfall instead of rain and snow on
   the ground; RunPod budget asked when the render is planned).
2. Items: **all four groups** below (decorations both rooms, Santa hats on staff, chatter life, text and winks).
3. Switch: **always on, removed later** (taken out in January with a normal ship; no panel control).

Next: labelled blockouts of both rooms (Astra job 25, `roxy3d/ASTRA-25-christmas-blockout.md`).

## What the research found

Scope research by Claude (web search, server-side; no browser use while Astra job 24 times the GPU). The full photo
research of every part (Google Images of the owner's exact words first) is step 1 of each Astra job, per AGENTS.md.

| Topic | Finding | Source |
|---|---|---|
| Real cinema lobby makeovers | A tall tree with a film theme in the lobby, new wreaths and string lights; staff manager in a Santa hat | [Alabama Theatre (Yellowhammer News)](https://yellowhammernews.com/birmingham-couple-brings-holiday-cheer-to-the-alabama-theatre) |
| | Cinema chains dress the lobby with a tree, photo spot, festive treats at the snack bar | [Roxy Cinemas festive season (Gulf News)](https://gulfnews.com/business/corporate-news/roxy-cinemas-brings-the-festive-season-spirit-to-the-movie-screen-1.1702626718310), [Curly Tales](https://curlytales.com/tis-the-festive-season-at-roxy-cinemas-as-it-brings-christmas-classics-festive-treats-more) |
| | Snow machines, Santa's sleigh and decorations in and around the cinema | [Showcase "Snowcase" (Boxoffice Pro)](https://www.boxofficepro.com/showcase-cinemas-uk-home-alone/) |
| 1990s period | Michigan Theater, Ann Arbor, Nov 1994: staff trimming a Christmas tree in the lobby with tinsel garland | [AADL photo](https://aadl.org/BN065_065_005) |
| Marquee and street | Night street shots of cinemas at Christmas: garland and stars strung across the street, lit marquees on wet streets | [Los Angeles Theatres: Hollywood Christmas](https://losangelestheatres.blogspot.com/2020/12/hollywood-christmas.html), [Cinema Treasures](https://cinematreasures.org/photos/54592) |
| Concessions | Holiday drinks and seasonal menus at the snack bar; holiday sing-alongs and snowball fights in the auditorium | [Alamo Drafthouse holiday menu](https://www.boxofficepro.com/alamo-drafthouse-is-celebrating-the-season-with-a-holiday-menu-merch-and-programming/), [Alamo Planet Holiday (CBS Austin)](https://cbsaustin.com/features/we-are-austin/alamo-drafthouse-brings-christmas-magic-to-the-big-screen-with-planet-holiday), [Row House sing-along](https://rowhousecinemas.com/movies/holiday-sing-along) |
| DGG holiday | From 1 December DGG chat switches to Christmas emotes: "the frogs, dinosaurs, and fish of DGG gather around the fireplace and put on their favorite Santa hats and comfy sweaters". Chatters will already walk in wearing them once the r2cdn fix (other session) lands | [DGG wiki: Christmas Emotes](https://wiki.destiny.gg/view/Christmas_Emotes_(disambiguation)), `r2cdn.destiny.gg/emotes/emotes.json` (5 Dec 2026: 348 emotes) |
| DGG memes, last year | Already researched for Nov 2025 - Nov 2026 in `roxy3d/memes/LIFE-IDEAS.md` and `SHORTLIST.md`. Christmas winks can reuse the live ones: Dear Leader portrait, J6 video sticker stack, slop menu, nothing-burger cloche, PEPE vs YEE feud (its "Olympics" were Dec 2025), Aristortle, jannies | `roxy3d/memes/` |

## Technical facts that shape the scope

- **The lobby rain is baked** into the Blender light loop (`out10t/light_loop.webm`: rain, splashes, gutter
  reflections) and the foreground rain video (`rain_fg.webm`). The page's extra rain (`#rain2`) can be switched off,
  the baked rain cannot. So "snow instead of rain" needs a new Blender render of the street (base, light loop,
  foreground weather), which means RunPod money (the moody lobby render was about $6). `?loop=0` gives a dry still but
  loses the neon flicker and the DINK DONK bell.
- **Decorations as layer packs** (like `out10tm` marquee, `out10tl` poster, `out10tpoll` poll screen): rendered in
  Blender from the fixed camera and laid over the current art, so the base stays as it is. A Christmas pack can be
  switched on and off.
- **Staff hats** are rendered item sprites today (`cap_cashier`, `cap_usher`); a Santa hat sprite can replace them.
  The jannies are the cpMOP emote by design (a hat would be a small page-drawn or rendered overlay).
- **Page text** items (snack menu lines, marquee one-liners, pre-show slides) are Claude's page work, no art job.

## Proposed items (favoring life over lighting polish)

### Lobby
1. **Christmas pack** (Astra, Blender layer pack): a decorated tree in the lobby, garland with bulbs on the street
   marquee and the canopy, wreaths on the doors, a few lights in the shop windows across the street.
2. **Staff in Santa hats** (Astra sprite, page swap): cashiers, snack clerks, usher; the jannies' penguins too.
3. **Weather**: keep the rain (free), rain with page-drawn sleet flakes mixed in (page, cheap), or a full snowy
   street re-render (Blender + RunPod).
4. **Chatters react**: PEPE vs YEE snowball fight (the frog-vs-dino feud); chatters stop at the tree; now and then a
   chatter in the Santa emote walks in with a sack and leaves a gift under the tree.
5. **Snack bar specials** (page text): EGGNOG SLOP, HOT COCOA, NOTHINGBURGER STOCKING STUFFER; the nothing-burger
   cloche "nothing under the tree".
6. **Yule log on the back-bar TV** (wink at the DGG emotes "around the fireplace"): page or small rendered loop.
7. **Small winks**: Dear Leader portrait in a Santa hat, a CHRISTMAS sticker on the J6 poster stack, holiday
   marquee one-liners.

### Auditorium
1. **Christmas pack** (Astra, Blender layer pack): garland and wreaths on the side walls, string lights along the
   stage edge, a small tree by the screen or in the entrance corridor; must read in both lights-up and lights-down.
2. **Usher and jannies in Santa hats.**
3. **Holiday pre-show slides** (page): "please silence your sleigh bells", a cocoa ad.
4. **Audience life**: chatters carry cocoa cups instead of sodas; a quick holiday sing-along moment when chat spams
   a jam emote during the pre-show.

### Switch
- A per-room **Christmas** switch in the control panel (default on until 6 Jan 2027), so the normal rooms come back
  without a redeploy.
