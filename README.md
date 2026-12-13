<div align="center">

# 🎬 DinkDonk Cinema

**A living, pixel-sharp movie theater for your stream, filled by your chat.**

Every chatter who talks becomes a tiny moviegoer wearing their emote. They walk in off a rainy street, queue for
tickets, grab popcorn, chat in speech bubbles, and take a seat while the film plays on the big screen.

![Runs in OBS](https://img.shields.io/badge/runs%20in-OBS%20browser%20source-302E31?logo=obsstudio&logoColor=white)
![Node 22+](https://img.shields.io/badge/node-22%2B-5FA04E?logo=nodedotjs&logoColor=white)
![Windows](https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white)
![Art: Blender](https://img.shields.io/badge/art-Blender%205.2-E87D0D?logo=blender&logoColor=white)
![No build step](https://img.shields.io/badge/build%20step-none-brightgreen)

<img src="docs/images/lobby.jpg" alt="The DinkDonk Cinema lobby on a snowy night: an isometric late-90s cinema with a neon DINK DONK CINEMAS sign. Chatters wearing their emotes stand on the street, at the box office and at the snack bar, with speech bubbles over their heads." width="100%">

<sub>The lobby with real Destiny.gg chat, December 2026 (Christmas edition). Every little figure is a real chatter.</sub>

[What is this?](#-what-is-this) ·
[The two rooms](#-the-two-rooms) ·
[A movie night](#-a-movie-night) ·
[How it works](#-how-it-works) ·
[Run it](#-run-it) ·
[FAQ](#-faq) ·
[Docs](docs/README.md)

</div>

---

## 👋 What is this?

DinkDonk Cinema is a set of web pages that a streamer adds to **OBS** (the streaming app) as *browser sources*. They
are made for **DinkDonk movie nights** in the [Destiny.gg](https://www.destiny.gg) community, where chat votes on a film
and watches it together.

Instead of a plain "starting soon" screen, viewers see a whole cinema that reacts to them:

- 💬 **Chat becomes people.** Anyone who chats walks into the scene as a small figure wearing their emote, with their
  name above them and their messages in speech bubbles.
- 🏛️ **Two rooms.** A **lobby** to wait in while the poll runs, and an **auditorium** where everyone takes a seat for
  the film.
- 🎞️ **The real film on the screen.** In the auditorium, the movie the streamer is playing is pinned onto the cinema
  screen, so the audience watches it in the room.
- 🎥 **A camera director.** The camera follows arrivals, zooms in on conversations and flies from the lobby into the
  auditorium, all at full resolution so close-ups stay sharp.

Nothing in the scenes is fake: no scripted chatters, no filler crowd. If chat is quiet, the cinema is quiet.

<details>
<summary><b>New to Destiny.gg or streaming? A small glossary</b></summary>

| Word | Meaning |
|---|---|
| **DGG** | [Destiny.gg](https://www.destiny.gg), the streamer Destiny's website and its chat community |
| **Emote** | A small picture used in chat (like a custom emoji). Each chatter's figure wears the emote they use |
| **dinkdonk.mov** | The community site for movie nights: suggestions, polls and the watch log with ratings |
| **OBS** | [OBS Studio](https://obsproject.com), free software that streamers use to compose and broadcast their screen |
| **Browser source** | An OBS layer that shows a web page. Both rooms are web pages shown this way |
| **Jannies** | Chat moderators ("janitors"). In the cinema they show up as staff, not as customers |

</details>

---

## 🏛️ The two rooms

<table>
<tr>
<td width="50%" valign="top">

### The lobby
A pre-rendered isometric late-90s cinema on a city block at night. Chatters arrive on foot, by bus or by taxi, queue at
the box office and the snack bar, hang out by the jukebox, and head into the screens. The street
marquee shows tonight's film, and a screen in the lobby shows the live dinkdonk.mov poll.

**Page:** [`lobby.html`](lobby.html)

</td>
<td width="50%" valign="top">

<img src="docs/images/lobby-closeup.jpg" alt="Close-up of the lobby: chatters with emote heads at the snack bar, the box office and the marquee reading NOW SHOWING PARASITE.">
<sub>A director zoom: every figure here is a chatter, labeled with their name. (Speech bubbles hidden in this shot.)</sub>

</td>
</tr>
<tr>
<td width="50%" valign="top">

<img src="docs/images/auditorium.jpg" alt="The auditorium with the house lights up: 135 red seats filled with chatters' emotes, a wide screen reading The feature will begin shortly.">
<sub>The auditorium with the lights up and a full house.</sub>

</td>
<td width="50%" valign="top">

### The auditorium
"Screen 1": chatters come in through the corridor at the back, climb the stairs and find a seat. The page runs the
show in phases: **seating → lights down → film → lights up**. The pre-show plays on the big screen, the house lights
fade, and the film appears on the screen itself.

**Page:** [`auditorium.html`](auditorium.html)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Lights down, film on
When the film starts, the room goes dark and the screen turns pure green. OBS keys that green out and puts the
streamer's film capture there, corner-pinned to the screen's exact shape, so the audience sits in front of the real
movie.

</td>
<td width="50%" valign="top">

<img src="docs/images/auditorium-film-screen.jpg" alt="The auditorium in the dark during the film: a glowing green screen where OBS places the movie, and a projector beam over the seated audience.">
<sub>The green screen is where OBS places the film.</sub>

</td>
</tr>
<tr>
<td width="50%" valign="top">

<img src="docs/images/auditorium-closeup.jpg" alt="Close-up of the seated audience: rows of red seats with emote heads wearing Santa hats and 3D glasses, holding popcorn.">
<sub>A full house: popcorn, 3D glasses, Santa hats.</sub>

</td>
<td width="50%" valign="top">

### Life in the room
The rooms are meant to feel alive, the way a real cinema does:

- **Timed events** such as *PEPE vs. YEE*, *Quickdraw*, *Share an umbrella*, a beach ball passed across the seats,
  an usher selling ice creams at intermission, a rising house organ.
- **Staff:** moderators never queue as customers; they show up as jannies who clean up after the crowd.
- **Reactions:** sleepy emotes doze off with their eyes closed, and chat memes turn into small scenes (*PEPE WINS*).
- **13 cinema filters** (Curved CRT, VHS rental, Neon rain, …) rendered in the page itself.

</td>
</tr>
</table>

---

## 🍿 A movie night

```mermaid
flowchart LR
    A["🌧️ Lobby<br/>chat arrives,<br/>poll runs"] -->|"Fly to the auditorium"| B["🪑 Seating<br/>everyone finds<br/>a seat"]
    B --> C["🌑 Lights down"]
    C --> D["🎞️ Film<br/>on the big screen"]
    D --> E["💡 Lights up<br/>rating card,<br/>Q&A"]
```

1. **Before the film**, the stream shows the lobby. People drift in as they chat, and the dinkdonk.mov poll runs on the
   lobby screen.
2. **Fly to the auditorium.** One button in the control panel plays a ~50-second camera flight from the lobby into the
   auditorium, with the chatters in it, and OBS cuts to the auditorium on the matching frame.
3. **Seating, lights down, film.** The auditorium fills, the lights fade, and the film plays on the screen. Camera
   shots can push into the screen to show the film full-frame and pull back out into the room.
4. **Lights up.** The house lights come back, the screen shows the latest rated film from the watch log, and the
   room can run an audience Q&A from chat.

Everything is driven from one **control panel** in a normal browser (or a phone):

<p align="center">
<img src="docs/images/control-panel.jpg" alt="The Cinema control panel: scene switch between Lobby and Auditorium, room counts (49 people in the lobby, 135 of 135 seats), transition buttons, camera controls and a list of chatters with Follow and Remove buttons." width="85%">
</p>

---

## ⚙️ How it works

```mermaid
flowchart LR
    DGG(["Destiny.gg chat"]) --> R["Chat relay<br/>:18765"]
    DD(["dinkdonk.mov<br/>polls · watch log"]) --> S
    R --> S["standby-server.js<br/>:18770<br/>serves pages · keeps the room"]
    S --> L["lobby.html"]
    S --> A["auditorium.html"]
    P["control.html<br/>(browser or phone)"] <--> S
    L & A -->|browser sources| OBS(["OBS"])
    A -->|"screen corners"| B["obs-bridge.js<br/>:18790"]
    B -->|"obs-websocket:<br/>pin the film onto the screen,<br/>cut scenes"| OBS
```

- **Plain web pages.** No framework and no build step: HTML, CSS, canvas and WebGL. The pages are 1920×1080 and
  render at the device's pixel ratio times the camera zoom, so a director close-up stays sharp.
- **The art is pre-rendered in Blender** (Cycles), then layered: a base still, light loops, mist maps and separate
  packs for props like the marquee or the poll screen. Everything that moves (people, cars, rain, signs, the camera)
  is drawn live on top.
- **One shared room.** The server keeps who is in the lobby and who sits where in the auditorium, so every screen
  shows the same crowd, and a reload doesn't empty the room.
- **The film** stays in the streamer's own player (VLC). `obs-bridge.js` reads the screen's corners from the
  auditorium page and moves the OBS capture onto them with a corner-pin filter.

---

## 🚀 Run it

> **Needs:** Windows, [Node.js 22+](https://nodejs.org), [OBS Studio 30+](https://obsproject.com).
> For the film on the screen: the [obs-shaderfilter](https://github.com/exeldro/obs-shaderfilter/releases) plugin,
> OBS's WebSocket server turned on, and VLC. Without them everything still runs; the cinema screen just stays green.

```bash
node standby-server.js
```

Then open:

| Page | URL |
|---|---|
| Lobby | http://127.0.0.1:18770/lobby.html?everyone=1 |
| Auditorium | http://127.0.0.1:18770/auditorium.html?everyone=1 |
| Control panel | http://127.0.0.1:18770/control.html |

Chat comes from a local Destiny.gg relay on port 18765 (not part of this repo; the zip package below includes one).
By default only chatters who mention the streamer's DGG name walk in; `?everyone=1` lets everyone in.
`start-all.bat` starts the relay, the server and the OBS bridge in their own windows.

<details>
<summary><b>Other ways to use it</b></summary>

| Option | For | How |
|---|---|---|
| **Zip package** | A streamer who wants it on their own PC | `node package/build.js` builds a folder and zip with both rooms, only the art they load, the server, the OBS bridge, a chat relay and ready-made OBS scene collections (1080p, 1440p, 2160p). Unzip, run `START.bat`, import the collection. |
| **Hosted edition** | Other streamers who only want OBS | The same pages served from a web server with a private invite link per streamer: no Node.js, no relay. A setup page creates the OBS scenes. See [web/README.md](web/README.md). |
| **This repo** | Collaborators | Run the server as above. |

</details>

<details>
<summary><b>URL options</b></summary>

Every page lists its options in the comment block at its top, and the docs have full tables:
[lobby options](docs/lobby.md), [auditorium options](docs/auditorium.md). A few common ones:

| Option | Effect |
|---|---|
| `everyone=1` | Every chatter walks in, not only those who mention the streamer |
| `director=0` | Turns off the automatic camera director |
| `fit=cover` | Fills a squarer OBS source by cropping the sides instead of showing black bars (lobby) |
| `phase=seating\|dim\|film\|up` | Starts the auditorium in a given phase |

</details>

---

## ❓ FAQ

<details>
<summary><b>Is there a demo with fake chat?</b></summary>

The scenes are made to be filled by real chat. The pages have a scripted `demo=1` mode, but the project shows and tests them only with real chat (`everyone=1`). If the chat relay is offline, the rooms stay
empty.
</details>

<details>
<summary><b>What happens without the OBS plugin or VLC?</b></summary>

Both rooms still run. The auditorium screen stays plain green, which you can key out yourself in OBS.
</details>

<details>
<summary><b>Why are the files called <code>roxy</code> in places?</b></summary>

The lobby used to be `roxy.html`. `roxy.html` and `roxy-qa.html` are now redirect stubs, and the art folder keeps the
name `roxy3d/` because scripts and notes depend on it.
</details>

<details>
<summary><b>Where are the Blender renders and drafts?</b></summary>

Only the art the pages load is in the repo. Drafts, QA renders, old art packs, render caches and Blender itself (about
30 GB) stay on the owner's PC. The scripts, briefs, notes and source `.blend` files are in `roxy3d/`.
</details>

<details>
<summary><b>How is it made?</b></summary>

The streamer directs it; AI coding agents (Claude Code and the Codex CLI) write the code and make the art from written
briefs. Each art change goes from a researched concept to a Blender model and render, and an independent reviewer
compares the two. Large final renders run on rented cloud GPUs. The workflow is in
[docs/owner-workflow.md](docs/owner-workflow.md) and [docs/art-pipeline.md](docs/art-pipeline.md).
</details>

---

## 🗺️ Project map

| Path | What |
|---|---|
| `lobby.html`, `auditorium.html` | The two rooms, as shown on stream |
| `lobby-qa.html`, `auditorium-qa.html`, `control-qa.html` | QA copies for trying risky changes first |
| `control.html` | The control panel: scenes, camera, director, events, filters |
| `shared/` | Code the pages share: stage and chat (`core.js`), walkers (`cinema.js`), the room (`room.js`), WebGL room, transitions, filters, settings |
| `standby-server.js` | Local server: pages, art, video byte ranges, the shared room, control commands, DGG and dinkdonk.mov data |
| `obs-bridge.js` | Pins the film onto the auditorium screen and cuts OBS scenes through obs-websocket |
| `dinkdonk.js` | dinkdonk.mov data: polls, watch log, ratings |
| `lan-proxy.js` | Optional view-only proxy for phones and tablets on the local network |
| `package/` | Builds the zip package; `package/art.js` lists exactly the art the pages load |
| `web/` | The hosted edition ([web/README.md](web/README.md)) |
| `roxy3d/` | The art: briefs, notes, Blender scripts and `.blend` files, the live packs (`out10t*` for the lobby, `qa11/` for the auditorium), the cloud render helper |
| `intro-dinkdonk/` | The DINK DONK intro video |
| `concepts/` | Side projects and experiments: the [cinema looks shader for OBS](concepts/vaporwave/README.md), [cinema mods](concepts/cinema-mods/README.md), the cinema guide, mutoscope, projection booth and more |
| `docs/` | Developer documentation ([index](docs/README.md)) |

## 📚 Docs

| Doc | For |
|---|---|
| [docs/owner-workflow.md](docs/owner-workflow.md) | How the streamer runs it on movie nights |
| [docs/lobby.md](docs/lobby.md) | The lobby: structure, URL options, art layers, chatters, director |
| [docs/auditorium.md](docs/auditorium.md) | The auditorium: layout, seating, phases and lights, the film screen |
| [docs/server-and-shared.md](docs/server-and-shared.md) | The server, chat relay, OBS bridge, control protocol, `shared/` APIs |
| [docs/art-pipeline.md](docs/art-pipeline.md) | Blender rendering, art packs, cloud rendering, prop redesigns |
| [AGENTS.md](AGENTS.md) | Rules for AI coding agents working in this repo (read it first if you are one) |

---

## 🛠️ For contributors

- **No build step and no test suite.** To check a change, load the page with `?everyone=1`, wait for real chat to fill
  it, and look at it and at the browser console (it should show no errors).
- **Files are byte-exact.** The art packs carry SHA-256 manifests, and `.gitattributes` turns off line-ending
  conversion. Don't re-save or reformat art or manifests.
- **This repo is public.** No passwords, tokens, keys or account details in code or docs.

### Adding auditorium art

`roxy3d/qa11/` is ignored as a folder. After a new auditorium draft, add exactly the files the page loads:

```bash
node -e "const {artFiles}=require('./package/art');console.log(artFiles('.',m=>{throw m}).files.filter(f=>f.startsWith('roxy3d/qa11')).join('\n'))" > qa11-files.txt
git add -f --pathspec-from-file=qa11-files.txt && rm qa11-files.txt
```

<div align="center">
<br>
<img src="docs/images/auditorium-lights-down.jpg" alt="The auditorium with the house lights going down before the film." width="70%">
<br>
<sub>Please silence your sleigh bells. 🔔</sub>
</div>
