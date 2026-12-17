# Astra 67 · Three.js cinema QA

17 Dec 2026 · `standby-3d` · `experimental/threejs-world` · `83a4ea9a26ac350d0ced6298c7b2b571a8b624d3`

**Hold promotion.** The 30-minute real-chat soak completed without a spontaneous page error. The main risks are losing access to the auditorium after a transient fault, sending events to an invisible room, and shipping an incomplete build. I found **7 High, 4 Medium and 1 Low**. High means a credible loss of the intended on-air picture, show or distribution. Medium means a command or resource problem with a workaround or a longer exposure. Low means cumulative housekeeping.

The branch's `roxy3d/PROGRESS.md` ends on 16 Dec. I used the 17 Dec branch history, job 66 notes and checklist for subsequent work. This pass covers the Christmas world and keeps the accepted look and staging decisions. Report only. No source, progress log, commit, deployment or speed test.

## Ranked findings

I reproduced the first three findings with isolated failures after the uninterrupted run. A [clean direct auditorium start](fault-direct.png) with `room=aud` reached the seats with both subscriptions live and zero missing face keys at the sample.

### 1. High · One transient texture error blocks every subsequent trip

`shared/three-materials.js:55–90`, `shared/three-flight.js:48–70,79–94`, `shared/three-aud.js:82–92,104–108`. On the first cut to cinema, fail just `route/maps/doors-3-up-0367ad9a0f-base.png` once. Remove the block and repeat the cut. Both attempts logged “Flight unavailable” and “Route did not load.” [The second cut remained in the lobby](fault-retry.png). There was no second request for that URL until a fresh page. The material cache keeps the rejected promise and the flight player swallows the error. A hard cut also depends on loading the full route. Evict a rejected entry if it still owns the cache key, make partial binding safe to retry and expose a recoverable failure to the panel. Separate a direct room cut from the travel asset requirement. [Fault log](faults.jsonl).

### 2. High · Losing WebGL can put the wrong room on air

`shared/three-model.js:354–365`, `shared/three-aud-life.js:4038–4045`, `cinema-3d.html:691–697`. With the [auditorium seated](fault-seated.png) on the normal link, lose the context and restore it after 500 ms. The full reload rebuilt both subscriptions but [showed the lobby](fault-restored.png). The first snapshot infers a destination only for dim, film or up. Next, with Film confirmed active, leave the context lost. The three-second timer [redirected to the legacy lobby](fault-fallback.png) with 45 lobby visitors and no hall. The fallback renders, but it loses the film aperture and auditorium controls. Persist the last settled room per source across recovery, restore it before reveal and provide a room-aware emergency path with explicit panel status. Check compatibility with the actual one-source film layer before relying on the legacy auditorium. [Fault log](faults.jsonl).

### 3. High · A missing seating layout leaves an apparently connected but unusable auditorium

`shared/three-aud-life.js:4609–4616,4662–4669`, `shared/three-aud.js:47–50,102–108`, `cinema-3d.html:8416–8425`. Block only `roxy3d/qa11/cinema_layout_16.json` on startup, then send Movie. The loading card disappeared and both room streams were live. The child logged the layout error, kept ready false and never processed the cut. [The lobby remained on screen](fault-layout.png). The two layout requests also assign the first result before the second succeeds. Validate both responses before publishing layout state, retry transient failures and expose failed readiness to the panel. Keep an operable lobby while disabling actions that require the failed hall. [Startup log](startup.jsonl).

### 4. High · The two distribution builds cannot start this world

`.gitignore:23`, `cinema-3d.html:26–27,691–703`, `shared/three-model.js:367–382`, `package/build.js:69–73,89–90`, `package/art.js:81–99`, `web/build.js:62–68,82–83`. Compare the requested paths against `git ls-files` and the return value of `artFiles()`. Both builders omit the entry point, module tree under vendor, and all 242 requested 3D art files. A clean branch checkout also lacks 240 of those files. Fix the file selection and pack distribution together. See the [promotion checklist](#promotion-checklist).

### 5. High · Hosted authentication stops at the outer page

`web/server.js:62–63,575–589,721–728`, `web/shim.js:17–47,439–454`, `shared/three-aud.js:7–46`, `shared/three-aud-life.js:586–589,4122–4141`. Trace a hosted world link with a valid room key after copying the files. The world is absent from both page lists. Even adding it to those lists leaves the request for `auditorium.html` without the key. The shim only adds it to selected API paths, so the template request gets 403 and initialization falls back. Adding the key to that fetch alone still strips the injected script and creates a new window with its own native fetch, EventSource and WebSocket. A same-origin child does not inherit the parent's wrappers. Initialize both transports before subscribing and verify the child in a real keyed room. Static review only.

### 6. High · The stock hard cuts and one-source layout disagree

`control.html:380–382,691–735,1139–1142`, `obs-bridge.js:189,288–289`, `cinema-3d.html:665–681,8125–8128`, `shared/three-aud.js:77–93`, `shared/three-flight.js:78–95`. The two hard-cut buttons POST to the legacy OBS bridge. They don't send the in-page cuts. Discovery looks for the separate page filenames. The hosted panel hides those buttons. In a one-source scene the camera needs to move even when the program scene never changes. Fly also toggles direction when parked, although its label always says it goes to the auditorium. Local `/ctl/cmd` cuts worked both ways and a second Fly brought the camera home. Expose active room, loading, travel direction, destination and failure through both state records. Use explicit destinations, dispatch local world cuts for this source type and retain the separate-page path for legacy setups. Update discovery and the T2 warm-up path. No calls were sent to the owner's bridge.

### 7. High · Run event can spend the entire show in the hidden room

`cinema-3d.html:7969,8364,10052–10053`, `shared/three-aud.js:94–125`, `shared/three-aud-life.js:3876–3885,4739–4748`, `concepts/cinema-mods/lobby-events.js:257–264,352–355`, `concepts/cinema-mods/preshow/house-events.js:281–285`. In Seating with Auto off and both directors wide, run Beach Ball on screen, select the Lobby card and run Mirrorball. The panel said “Playing Mirrorball Ballroom” over the [visible auditorium](background.png). In reverse, [the lobby stayed visible](awayBall.png) while the panel reported Beach Ball. Cutting over revealed [the show already in progress](ballCut.png). See `check-3.json.log` and `check-8.json.log`. Both simulations tick and the document stays visible when the canvas moves. The same eligibility checks serve automatic starts. Gate starts and active shows on the settled world room and actual source visibility, forward parent visibility changes to the child, and report a waiting or interrupted cue. Keep roster updates running.

### 8. Medium · Credits can block the next auditorium show indefinitely

`shared/three-aud-life.js:216–223,3740–3742,3923–3931,3948,4689,4741`, `concepts/cinema-mods/preshow/house-events.js:192–196,235`. In the visible auditorium with director and Auto events off, choose Film, no zoom → Credits → Seating → Wide → Run Beach Ball. The [room was wide](outroWide.png), but the request stayed waiting and became unavailable after 90 seconds. The reason was still “the camera is easing out after the film.” See checks 8 and 23. `director.outro` is set by the camera command and clears on a follow or screen push. It has no completion path when the camera settles wide. Clear it on settling, Wide, phase exit and reset. Verify that a new show starts with no intervening follow. Inherited from `auditorium.html:4809–4811,4956,5772,5824`.

### 9. Medium · Ready shot buttons can reject the very next click

`control.html:1175–1194`, `shared/three-shots.js:151–173`, `shared/three-aud-life.js:4131–4136,4159–4160`. Set Film, then hold the Up next slide with the screen picker. T1 is enabled and labeled ready. Pressing it leaves the [slide in place](filmSlide.png) and adds “T1 needs the auditorium with the film visible.” The same happens with the [lobby on screen](hardLobby.png) after a hard cut. See `check-7.json.log`. T3 reversed shares this guard. The shot player is right to decline. Have it publish one readiness result with a reason, including the settled room, screen contents and bridge availability when required. Consume that result in the panel.

### 10. Medium · Hidden lobby work builds a backlog until the camera returns

`cinema-3d.html:769–784,1667,1691,1918,1937,2381,2399,6769,8364–8415`, `shared/three-crowd.js:422–429,685–689`, `shared/three-scenery.js:115–118,438–440,506–519`. Leave the page in Film with real chat buying tickets in the lobby. The parent still creates timed ticket and reaction records, but the only expiry loop is in the skipped lobby draw. Ground marks and spills have the same lifetime issue when emitted. Existing reaction textures can also outlive their intended expiry. Expect growth with time away and a sweep on return, not a permanent leak of every record. Expire records on the simulation tick, skip new invisible purely visual effects and release any associated GL handles exactly once. Keep game and chat state independent of that choice.

### 11. Medium · Full face atlases have no recovery in the hall or on the route

`shared/three-aud-cards.js:92–96`, `shared/three-aud-life.js:921–926,963–970,3284`, `shared/three-crowd.js:119–153,611–615,733–745,789`, `shared/gl-emotes.js:376–378,470–478,527–539`. Keep admitting different emotes, sleep, tint and pose variants across multiple full houses and repeat the flight. Only the lobby rebuilds its atlas as it fills. At capacity a failed allocation records a null entry. The hall skips the face, and the travel draw throws on a full bank, reaching the live-lobby fallback. The decoded pose byte limit does not reclaim atlas cells. Add a visible fallback and a bounded rebuild for the active cast in both banks. Count misses and failures separately. This is a capacity path found in source, not a demonstrated exhaustion time.

### 12. Low · Several per-session maps retain old keys

`shared/three-aud-life.js:792,967–968,1569–1570` keeps a phase per nickname after removal. `shared/three-poll.js:4–15,98,141–155` keeps every poster URL and Image, including failed ones. `cinema-3d.html:9831,9850–9873` prunes displayed suggestion nodes but keeps seen IDs. Cycle visitors and change ballots without reloading. Delete obsolete walker phases, bound poster retention to the current and recent ballots, evict failed images for retry and scope suggestion history to a round. These are source-level retention paths. Renderer counters cannot quantify heap growth.

## Correctness soak

17 Dec 2026, 03:51:43.652–04:21:52.250 UTC after reveal, **30 min 8.598 s** without reloading. Headless Edge at 1920 × 1080 with the real control panel. Test server 18781, a read-only DGG relay on 18782 and isolated Edge controller 18783. The owner's relay on 18765 was offline. The only scene parameters were `?everyone=1&relay=127.0.0.1:18782`. No test chat, time compression or FPS measurement.

- **No spontaneous errors.** No page exceptions, recorded console warnings/errors, HTTP error responses, crashes, context losses or redirects in the main run. The two page sockets recorded 4,684 MSG frames by close, 22 by reveal. Both can receive the same message. These are not distinct chat lines or users. Fault injection ran separately.
- **Movement and speech.** 347 five-second checks from 03:52:58 through 04:21:52 paired state and rosters. Both rooms always had one subscriber and the oldest screen post was 1.525 s old. All 239 lobby identities seen more than once changed reported status. Two appeared once. The longest unchanged street status was 80 s. In the auditorium the longest sampled walking-in stretch was 35 s and tunnel was 5 s. Waiting outside reached 1,343 s with constrained seating. A seat, a queue or a street status alone does not establish a stuck walker. No persistent freeze or room-wide speech outage was visible in the reviewed captures. The generic `.bubble` counter in the raw log did not match the live elements. Speech evidence is visual, not an assertion that every message appeared.
- **Route and resets.** Three full trips to the auditorium and two back via Fly, plus direct cuts. See [street](door.png), [arrival](arrival.png), [reverse](reverseA.png), [home](home.png), [film on return](returnFilmB.png) and [third arrival](thirdHall.png). The film opening measured 988 clear grid points in each of three held-film captures, then closed over the lobby. Everyone leaves and Seating exercised departure and return. Auditorium Reset went from 117 occupied to 2 on the next sample and back to 87 at the [end](finalHall.png). Lobby reset went from 29 to 1 then 40 before the last cut.
- **Resources.** 111 world samples, with gaps while panel sequences ran. After the first round trip and subsequent cuts the Three counters stayed at 856 geometries and 243 textures from elapsed second 826 through the end, including subsequent travel. The lobby reported 12 atlas repacks. These counts exclude raw GL allocations, decoded data, the JavaScript heap and pending work. They do not prove an hours-long memory bound.
- Evidence stays local because screenshots include real chat. See [soak log](soak.jsonl), [anonymized status samples](movement.jsonl), [roster controls](controls.jsonl) and the numbered action logs. No hosted instance, zip, live server, owner apps or OBS collection was changed.

## Controls and shared state

The following combines the source diff and local exercises. Check numbers refer to `check-N.json.log` in this folder. The panel was open alongside a single world. HTTP commands targeted only the QA room. No live chat posts, fake participants or external ballot were used.

| Area | Evidence and limits |
|---|---|
| Room wiring | `cinema-3d.html:636–637,8303–8338` sets lobby and peek/vote/timedstall. `shared/three-aud.js:16–46` and `shared/three-aud-life.js:4118–4146` set auditorium and vote. Both use separate IDs, a room stream and a command stream each. `shared/cinema.js:156–187` uses the shared room unless disabled. Each screen posted to `/ctl/state` and the respective rosters were live. The two records lack a shared world ID and an active-room indicator. |
| Both camera cards | Clicked Wide, Random, Next, Automatic director. Sent Every and Zoom through the same command endpoint. Both screens reported 75 and 2.1. Follow targeted a real person in each room and both returned followed. Remove was verified in each roster. See `controls.jsonl`. Next was requested and canceled, with no assertion about which arrival would win. |
| People and global actions | Yee to front dispatched. Neither roster had an eligible wearer during the Reeducate check. Reviewed the eligibility and reassignment code at `shared/room.js:538–581,595–613`. Reviewed Walk in / say it without fabricating speech. The shared server feeds this through both rooms (`shared/room.js:395–410,589–593`), unlike per-room Follow and Remove. Label the scope. Read the global Who, frame cap, Undo settings, Clear both and Reset all paths. Reset all sends Seating, so it also selects the auditorium in this world (`control.html:757–768`, `shared/three-aud-life.js:3873`). No timing or cap comparison. |
| Lobby | Opened, zoomed and closed the poll on its real waiting screen ([zoom](zoom.png)). Exercised Fly both ways and both in-page cut commands. Reviewed the OBS-only button paths separately. No vote or suggestion was submitted. |
| Auditorium | Exercised Auto scenes off, Seating, Pre-show, Film, Film without zoom, Credits, After the film, Lights up/down, camera push, Ease out, Wide, litter toggle, intermission start/end, announcement/withdraw and slide override/Auto. Checked house notice and withdrawal in state. See checks 4–8 and `controls.jsonl`. |
| Shows and filters | Both Auto event toggles turned off and on. Both Run buttons played with Auto off ([Mirrorball](manualLobby.png), [Beach Ball](ball.png)). The cue desk shares the same request path (`control.html:903–907,1165–1168`). No claim of observing every random event or rechecking all fifteen casts. Selected and visually inspected filter indices 0 through 12 on each card (checks 10–22 and 24–36), plus lobby Off. Restored automatic selection. Independent changes appeared in the two stage datasets, including one changing while the other held. |
| Screen shots | T1 → fullscreen → T2 → hold → T3 → wide, T3 reversed → hold → T2 reversed → fullscreen, then T2 and Stop during T3. Returned to idle. With filter 10, sampled alpha on a 10-pixel grid of 20,736 points in each PNG. Fully transparent counts were 988 at [Film](film.png), 5,988 in [T1](T1.png), 20,736 at [fullscreen](full.png), 14,332 in [T2](T2.png), 9,976 at [hold](hold.png), 4,823 in [T3](T3.png), then 988 again [wide](wideFilm.png). Reverse fullscreen also reached 20,736. Transparent pixels look black or white in different previews. This checks the page output, not corner-pin alignment or the OBS scene handoff. |

## Resource and error-path review

Reviewed the lobby diff, compared the auditorium inline controller against `three-aud-life.js` and checked all 18 `shared/three-*.js` modules. The normal route loaded 17. `three-world.js:91–125` is the plate comparison. `?plate=1` and `?model=p1` omit the dual-room controller, `?view=free` enables manual input, and Christmas opt-out, GL opt-out or `?bridge=1` redirect to the legacy lobby. No seek, preview event, forced clock, fake OBS or debug chat flag was needed for the soak.

- **Resident graphics.** `three-model.js:349–461`, `three-materials.js:44–90`, `three-post.js:11–46,154–173`. Both room roots remain resident. A/B, motion and snow data remain after the first trip. The HDR target, depth texture and three blur targets are reused and resized. Concurrency is limited for texture decoding and successful ImageBitmaps are closed. The post pass and raw GL atlas memory are different accounting domains. Keep the full resolution.
- **Bounded work.** `three-traffic.js:6–84` pools vehicles and shares a fixed vocabulary of sign materials. `three-snow.js`, `three-powder.js` and `three-lights.js` use persistent buffers, geometry and uniforms. `three-crowd.js:334,485–545,743,817–824` avoids a second pending probe for a walker, recycles completed queries, weakly holds visibility and bounds fences. No per-trip listener installation was found. `three-events.js:16–36,71–79` disconnects removed SVG observers and deletes their textures at collection. This cleanup also depends on the lobby drawing again.
- **Repeated work.** The dual simulation is useful for continuity. The hall also keeps collecting speaker data in the parent and refreshing the auxiliary roster and 1920 × 1080 slide canvas while parked (`cinema-3d.html:2063–2101`, `three-flight.js:124–137`, `three-preshow.js:24–52,85`). The parked controller hides those planes (`three-aud.js:152–158`). Limit auxiliary painting and speech to travel and refresh on departure. A dirty poll can re-upload 2360 × 1260 RGBA, about 11.3 MiB per full upload, up to ten times per second (`three-poll.js:149–156`, `three-scenery.js:8–48`). Consider dirty regions.
- **Allocation sites.** `three-aud-life.js:921–1121` builds sprite arrays, transforms and UVs, `three-aud-cards.js:138–199` reuses a typed array but allocates intermediate objects and streams the active vertex range, `three-aud.js:161–171` allocates corners, and `three-shots.js:35–86` builds pose maps and a set on every shot sample, including the hold. Reuse scratch space where profiling later justifies it. The shot player removes departed turn keys, bounds bridge waits and invalidates canceled generations. These observations are from source. No frame timing, FPS comparison or performance diagnosis was made.

## Promotion checklist

1. **Publish the actual runtime pack.** `.gitignore:23` ignores the working art. The installed model uses `shared/three-model.js:367–382`, the route uses `shared/three-flight.js:48–70`, the auditorium uses `shared/three-aud-life.js:4611–4615`, and the poll uses `shared/three-poll.js:27`. In a clean checkout the p63 camera and both room GLBs are absent. The lobby loader can redirect to the old page, which makes an HTTP 200 or a populated lobby a poor smoke check. Of 242 distinct 3D art requests (656,687,838 bytes), only `lobby/extras.glb` and `lobby/poll-logo.png` are tracked. Ship an explicit versioned pack with checksums, including a delivery plan for the 114,034,380-byte lobby GLB. Keep QA, source scenes, chat, logs and intermediate bakes out. The [exact observed paths](#observed-dependencies) below form a minimum for the tested configuration.
2. **Update both builders.** `package/build.js:69–73,89–90` and `web/build.js:62–68,82–83` copy shared scripts, but omit `cinema-3d.html` and `vendor/three/`. Include the page, the vendored r187 module tree, add-ons, decoder dependencies and license. Keep `lobby.html` for fallback, `auditorium.html` for the embedded UI, the existing scene scripts, event modules, filters, fonts, winter art, layout 16 and shared assets. `package/art.js:81–99` already includes the three Christmas camera JSONs but selects none of the 242 new files. Add a validated allowlist used by both builds. Support the separate P1/plate assets only if those experimental links are retained. The model path doesn't use the old transition movies. Legacy pages and opt-in preload still reference them.
3. **Wire hosted rooms.** Include the page in both sets at `web/server.js:62–63`, keep the check at 725 and injection at 585. Pass the active key to the auditorium template fetch and keep it on fallback navigation. Initialize the hosted transport inside the child before its shared scripts or use an explicit parent adapter for its keyed HTTP, event streams, DGG and OBS. Update the page matching in `web/shim.js:439–454,513` and hosted setup links at `web/setup.html:151–152`. Test with two isolated keys, including reload and reconnect. Count two screen subscriptions and two chat sockets per world, plus its two command streams, when checking room limits. Both branch servers already map GLB, glTF, BIN, KTX2 and WASM (`standby-server.js:35–39`, `web/server.js:58–59`). The observed default maps use PNG. No new MIME type was required here.
4. **Wire a single source.** Keep one alpha-enabled browser above the pinned film, with no chroma key. Use a copy of the collection. Update the package scene URL and setup/discovery rules, the bridge and the two panel cut buttons. Verify T1 fullscreen, T2 return, T3 wide, reverse shots, failure and Stop with a disconnected and a working bridge. Only T1 should leave the scene. The earlier job 55 notes describe a separate harness. They don't establish that the unchanged bridge in this tree supports the new URL.
5. **Gate the release on fresh installs.** In an extracted zip and in a new hosted room, check the final pathname, both state records, occupied seats and visible speech. Perform the first cold flight and a hard cut with no development directories present. Verify the second direction, a slide override, a film aperture with a filter, and loss/recovery while seated. Inspect both normal and failed network paths. No build, deployment, OBS change or promotion was performed here.

## Observed dependencies

All five loaded GLBs were inspected. Their 229 unique external map references were all requested successfully during the clean run. The list includes those maps and the other 13 files under `roxy3d/three/`, plus the imported vendor modules and shot tracks. Paths are relative to the project root. Retain the full shared directory. The old art list already covers the other observed roxy3d dependencies.

<details>
<summary>Exact paths from the clean run</summary>

```text
roxy3d/aud101/page/xmas/T1-camera.json
roxy3d/aud101/page/xmas/T2-camera.json
roxy3d/aud101/page/xmas/T3-camera.json
roxy3d/three/aud/aud.glb
roxy3d/three/aud/seats.json
roxy3d/three/lobby/extras.glb
roxy3d/three/lobby/poll-logo.png
roxy3d/three/p51/agx-base.png
roxy3d/three/p51/maps/doors-0-up-4ed8f9351b-gloss.png
roxy3d/three/p51/maps/doors-0-up-8c6e0d34c2-light.png
roxy3d/three/p51/maps/doors-0-up-c35802f7b5-base.png
roxy3d/three/p51/maps/doors-10-up-2a46147140-light.png
roxy3d/three/p51/maps/doors-10-up-5033de25d2-gloss.png
roxy3d/three/p51/maps/doors-10-up-ee76bc7908-base.png
roxy3d/three/p51/maps/doors-11-up-5a3bc00956-base.png
roxy3d/three/p51/maps/doors-11-up-6192e70032-gloss.png
roxy3d/three/p51/maps/doors-11-up-bb776f2cc8-light.png
roxy3d/three/p51/maps/doors-12-up-3498013a1f-base.png
roxy3d/three/p51/maps/doors-12-up-89e9293cef-gloss.png
roxy3d/three/p51/maps/doors-12-up-c1e753eb8f-light.png
roxy3d/three/p51/maps/doors-13-up-33b8c546d3-gloss.png
roxy3d/three/p51/maps/doors-13-up-c48e417646-base.png
roxy3d/three/p51/maps/doors-13-up-cca02b7f3d-light.png
roxy3d/three/p51/maps/doors-14-up-0fe0f21a59-light.png
roxy3d/three/p51/maps/doors-14-up-14b7bb8712-base.png
roxy3d/three/p51/maps/doors-14-up-f3f4e7dc61-gloss.png
roxy3d/three/p51/maps/doors-15-up-0ac136011f-light.png
roxy3d/three/p51/maps/doors-15-up-50bfffd86d-base.png
roxy3d/three/p51/maps/doors-15-up-91cccaf4f3-gloss.png
roxy3d/three/p51/maps/doors-15-up-a7b00c5139-emit.png
roxy3d/three/p51/maps/doors-16-up-266481d067-gloss.png
roxy3d/three/p51/maps/doors-16-up-5b5147de46-light.png
roxy3d/three/p51/maps/doors-16-up-843c30e04b-emit.png
roxy3d/three/p51/maps/doors-16-up-9c8b66f5fb-base.png
roxy3d/three/p51/maps/doors-17-up-950883bc14-gloss.png
roxy3d/three/p51/maps/doors-17-up-9e6cbc5408-base.png
roxy3d/three/p51/maps/doors-17-up-c625fe11bc-light.png
roxy3d/three/p51/maps/doors-17-up-d5c694aaae-emit.png
roxy3d/three/p51/maps/doors-18-up-1f5633ac5d-base.png
roxy3d/three/p51/maps/doors-18-up-82702d1aa9-gloss.png
roxy3d/three/p51/maps/doors-18-up-aacb66bcbb-emit.png
roxy3d/three/p51/maps/doors-18-up-b451777caa-light.png
roxy3d/three/p51/maps/doors-19-up-01567e61e5-base.png
roxy3d/three/p51/maps/doors-19-up-39a6c2c543-gloss.png
roxy3d/three/p51/maps/doors-19-up-919505510d-light.png
roxy3d/three/p51/maps/doors-19-up-cb75d6a7a5-emit.png
roxy3d/three/p51/maps/doors-20-up-153a8a85e3-emit.png
roxy3d/three/p51/maps/doors-20-up-9d9ccbb6f9-base.png
roxy3d/three/p51/maps/doors-20-up-a282457b62-light.png
roxy3d/three/p51/maps/doors-20-up-f23927d5f1-gloss.png
roxy3d/three/p51/maps/doors-21-up-171bde4121-emit.png
roxy3d/three/p51/maps/doors-21-up-b6fad42f61-base.png
roxy3d/three/p51/maps/doors-21-up-e51e34456f-gloss.png
roxy3d/three/p51/maps/doors-21-up-f0afbd9986-light.png
roxy3d/three/p51/maps/doors-22-up-0af326472c-base.png
roxy3d/three/p51/maps/doors-22-up-25aa4a6825-emit.png
roxy3d/three/p51/maps/doors-22-up-73d40c4451-gloss.png
roxy3d/three/p51/maps/doors-22-up-f57fba78da-light.png
roxy3d/three/p51/maps/doors-23-up-5519402e16-light.png
roxy3d/three/p51/maps/doors-23-up-77057ffcd4-emit.png
roxy3d/three/p51/maps/doors-23-up-d634e5d6a7-base.png
roxy3d/three/p51/maps/doors-23-up-fa16f61554-gloss.png
roxy3d/three/p51/maps/doors-24-up-1fb37ab318-emit.png
roxy3d/three/p51/maps/doors-24-up-ad25a976b7-gloss.png
roxy3d/three/p51/maps/doors-24-up-de4770c122-base.png
roxy3d/three/p51/maps/doors-24-up-e53651d419-light.png
roxy3d/three/p51/maps/doors-25-up-15a048938a-emit.png
roxy3d/three/p51/maps/doors-25-up-6c3d9e0809-base.png
roxy3d/three/p51/maps/doors-25-up-6fa38c1055-light.png
roxy3d/three/p51/maps/doors-25-up-d91549870c-gloss.png
roxy3d/three/p51/maps/doors-5-up-ed38d01275-emit.png
roxy3d/three/p51/maps/doors-9-up-2c78054614-light.png
roxy3d/three/p51/maps/doors-9-up-82dc192c94-emit.png
roxy3d/three/p51/maps/doors-9-up-aceebf9fe6-gloss.png
roxy3d/three/p51/maps/doors-9-up-f546fcf1be-base.png
roxy3d/three/p52/maps/chase1485.png
roxy3d/three/p52/maps/chase2200.png
roxy3d/three/p52/maps/chase770.png
roxy3d/three/p52/maps/doors-1-up-6290a3fb40-base.png
roxy3d/three/p52/maps/doors-1-up-a7da81cf77-gloss.png
roxy3d/three/p52/maps/doors-1-up-d939ef14c9-emit.png
roxy3d/three/p52/maps/doors-1-up-ffc6a43747-light.png
roxy3d/three/p52/maps/doors-2-up-2615ed47fe-gloss.png
roxy3d/three/p52/maps/doors-2-up-26d8e1f398-base.png
roxy3d/three/p52/maps/doors-2-up-9b91489734-light.png
roxy3d/three/p52/maps/doors-3-up-a1c97b2969-emit.png
roxy3d/three/p52/maps/doors-3-up-b7e4ec0d30-gloss.png
roxy3d/three/p52/maps/doors-3-up-d1a9cd48cf-light.png
roxy3d/three/p52/maps/doors-3-up-e5c949a6a9-base.png
roxy3d/three/p52/maps/doors-4-up-1cc0787951-light.png
roxy3d/three/p52/maps/doors-4-up-1e60221c78-gloss.png
roxy3d/three/p52/maps/doors-4-up-a78ac77b39-base.png
roxy3d/three/p52/maps/doors-4-up-bbdf7a609b-emit.png
roxy3d/three/p52/maps/doors-5-up-0449afbaf4-base.png
roxy3d/three/p52/maps/doors-5-up-43c607d873-light.png
roxy3d/three/p52/maps/doors-5-up-c362788085-gloss.png
roxy3d/three/p52/maps/doors-6-up-35234552a6-gloss.png
roxy3d/three/p52/maps/doors-6-up-3d4f32b251-light.png
roxy3d/three/p52/maps/doors-6-up-8d8cd4df2e-base.png
roxy3d/three/p52/maps/doors-6-up-e4bf81c359-emit.png
roxy3d/three/p52/maps/doors-7-up-9379e4360f-light.png
roxy3d/three/p52/maps/doors-7-up-b54a89c87a-base.png
roxy3d/three/p52/maps/doors-7-up-bfb05eeaeb-emit.png
roxy3d/three/p52/maps/doors-7-up-e3f5d0f3a5-gloss.png
roxy3d/three/p52/maps/doors-8-up-4938652b53-base.png
roxy3d/three/p52/maps/doors-8-up-61bbc00c99-gloss.png
roxy3d/three/p52/maps/doors-8-up-a18e301f4f-emit.png
roxy3d/three/p52/maps/doors-8-up-cb8d830552-light.png
roxy3d/three/p56/maps/doors-27-up-189d18b4c1-gloss.png
roxy3d/three/p56/maps/doors-27-up-4ceba23841-base.png
roxy3d/three/p56/maps/doors-27-up-77bd42e19b-light.png
roxy3d/three/p56/maps/doors-29-up-94812854c7-light.png
roxy3d/three/p56/maps/doors-29-up-954c3cc443-base.png
roxy3d/three/p56/maps/doors-29-up-d38806b99b-gloss.png
roxy3d/three/p56/maps/minis.png
roxy3d/three/p56/maps/sill-0.png
roxy3d/three/p56/maps/sill-1.png
roxy3d/three/p56/maps/zero.png
roxy3d/three/p63/lobby-camera.json
roxy3d/three/p63/lobby.glb
roxy3d/three/p63/maps/bulb1.png
roxy3d/three/p63/maps/bulb2.png
roxy3d/three/p63/maps/bulb3.png
roxy3d/three/p63/maps/bulb4.png
roxy3d/three/p63/maps/bulb5.png
roxy3d/three/route/A.glb
roxy3d/three/route/B.glb
roxy3d/three/route/camera.bin
roxy3d/three/route/flakes.bin
roxy3d/three/route/flakes.json
roxy3d/three/route/maps/A-0-up-9c52d5c0f9-emit.png
roxy3d/three/route/maps/A-0-up-b39a8f1aaa-base.png
roxy3d/three/route/maps/A-0-up-cd08cc87d5-light.png
roxy3d/three/route/maps/A-0-up-dbf95190af-gloss.png
roxy3d/three/route/maps/A-1-up-10b17e78ae-emit.png
roxy3d/three/route/maps/A-1-up-51bab5e770-light.png
roxy3d/three/route/maps/A-1-up-63b48d007c-gloss.png
roxy3d/three/route/maps/A-1-up-b625c8ce68-base.png
roxy3d/three/route/maps/A-2-up-0c0297bdd8-light.png
roxy3d/three/route/maps/A-2-up-57c8f84457-base.png
roxy3d/three/route/maps/A-2-up-71d0f02049-gloss.png
roxy3d/three/route/maps/A-2-up-85d5271e78-emit.png
roxy3d/three/route/maps/A-3-up-0e67924d24-light.png
roxy3d/three/route/maps/A-3-up-420f969d70-base.png
roxy3d/three/route/maps/A-3-up-706c0810d3-emit.png
roxy3d/three/route/maps/A-3-up-ae5f5c4485-gloss.png
roxy3d/three/route/maps/B-0-up-5ede550e88-gloss.png
roxy3d/three/route/maps/B-0-up-ac4a23b6af-light.png
roxy3d/three/route/maps/B-0-up-de97396aae-base.png
roxy3d/three/route/maps/aud-0-down-44c23122fe-emit.png
roxy3d/three/route/maps/aud-0-down-51d4d0a497-gloss.png
roxy3d/three/route/maps/aud-0-down-a1cb7172f0-light.png
roxy3d/three/route/maps/aud-0-up-1dff294edd-base.png
roxy3d/three/route/maps/aud-0-up-88811851e0-light.png
roxy3d/three/route/maps/aud-0-up-adbdb89449-gloss.png
roxy3d/three/route/maps/aud-0-up-fdd26f65ee-emit.png
roxy3d/three/route/maps/aud-1-down-49b2781109-base.png
roxy3d/three/route/maps/aud-1-down-b2ff05e181-gloss.png
roxy3d/three/route/maps/aud-1-down-ffde9a201d-light.png
roxy3d/three/route/maps/aud-1-up-539e9779ee-base.png
roxy3d/three/route/maps/aud-1-up-611ef0ec26-light.png
roxy3d/three/route/maps/aud-1-up-8e661b9466-gloss.png
roxy3d/three/route/maps/aud-1-up-b18cd7cd68-emit.png
roxy3d/three/route/maps/aud-2-down-0902e343d3-base.png
roxy3d/three/route/maps/aud-2-down-1b4e4c86f9-gloss.png
roxy3d/three/route/maps/aud-2-down-5c5f0fc59a-emit.png
roxy3d/three/route/maps/aud-2-down-a7fc16fd09-light.png
roxy3d/three/route/maps/aud-2-up-8d18128948-emit.png
roxy3d/three/route/maps/aud-2-up-af3fe3b8cb-gloss.png
roxy3d/three/route/maps/aud-2-up-e95d90545d-base.png
roxy3d/three/route/maps/aud-2-up-f08e858b01-light.png
roxy3d/three/route/maps/aud-3-down-01d9282599-light.png
roxy3d/three/route/maps/aud-3-down-6909ad240a-emit.png
roxy3d/three/route/maps/aud-3-down-b343b84e05-gloss.png
roxy3d/three/route/maps/aud-3-down-d9aa4cd9c8-base.png
roxy3d/three/route/maps/aud-3-up-28091a534c-emit.png
roxy3d/three/route/maps/aud-3-up-538af8e8d8-base.png
roxy3d/three/route/maps/aud-3-up-67802a95e6-light.png
roxy3d/three/route/maps/aud-3-up-76f426104b-gloss.png
roxy3d/three/route/maps/doors-0-up-4d3e237646-light.png
roxy3d/three/route/maps/doors-0-up-6afd11bb30-gloss.png
roxy3d/three/route/maps/doors-0-up-b30a2722e6-emit.png
roxy3d/three/route/maps/doors-0-up-f778592c7f-base.png
roxy3d/three/route/maps/doors-1-up-00878c9a61-emit.png
roxy3d/three/route/maps/doors-1-up-97f2c7d8d9-base.png
roxy3d/three/route/maps/doors-1-up-b28d4b836f-light.png
roxy3d/three/route/maps/doors-1-up-bf0b0174c9-gloss.png
roxy3d/three/route/maps/doors-10-up-2412381afb-emit.png
roxy3d/three/route/maps/doors-10-up-34425761a1-light.png
roxy3d/three/route/maps/doors-10-up-a286fc14d6-base.png
roxy3d/three/route/maps/doors-10-up-c02fe0ccbd-gloss.png
roxy3d/three/route/maps/doors-11-up-1b4eb0f06b-light.png
roxy3d/three/route/maps/doors-11-up-28830e9b9d-base.png
roxy3d/three/route/maps/doors-11-up-767acbbafd-emit.png
roxy3d/three/route/maps/doors-11-up-b905f3d3d3-gloss.png
roxy3d/three/route/maps/doors-12-up-8135d6ce02-emit.png
roxy3d/three/route/maps/doors-12-up-8309ccbf8c-light.png
roxy3d/three/route/maps/doors-12-up-d330978db5-gloss.png
roxy3d/three/route/maps/doors-12-up-f9dc92805a-base.png
roxy3d/three/route/maps/doors-2-up-83f9c4cc49-gloss.png
roxy3d/three/route/maps/doors-2-up-8460a59384-base.png
roxy3d/three/route/maps/doors-2-up-d8c61ada8a-light.png
roxy3d/three/route/maps/doors-2-up-f8d32e242f-emit.png
roxy3d/three/route/maps/doors-3-up-0367ad9a0f-base.png
roxy3d/three/route/maps/doors-3-up-26d9532436-gloss.png
roxy3d/three/route/maps/doors-3-up-32d1cce52c-emit.png
roxy3d/three/route/maps/doors-3-up-4fd364d32b-light.png
roxy3d/three/route/maps/doors-4-up-0b9e751490-light.png
roxy3d/three/route/maps/doors-4-up-1b4c2b43f8-emit.png
roxy3d/three/route/maps/doors-4-up-c5d8f24584-base.png
roxy3d/three/route/maps/doors-4-up-f8a708486e-gloss.png
roxy3d/three/route/maps/doors-5-up-039f1777f3-base.png
roxy3d/three/route/maps/doors-5-up-6056eaa54c-light.png
roxy3d/three/route/maps/doors-5-up-b2fc1faca1-emit.png
roxy3d/three/route/maps/doors-5-up-f6dc143056-gloss.png
roxy3d/three/route/maps/doors-6-up-8c71041bb1-light.png
roxy3d/three/route/maps/doors-6-up-b72574008b-gloss.png
roxy3d/three/route/maps/doors-6-up-d4d5463729-base.png
roxy3d/three/route/maps/doors-6-up-dfd7ffc4fd-emit.png
roxy3d/three/route/maps/doors-7-up-0653aa9caf-light.png
roxy3d/three/route/maps/doors-7-up-6dc74979a2-base.png
roxy3d/three/route/maps/doors-7-up-bf79a0bcf7-gloss.png
roxy3d/three/route/maps/doors-7-up-c668bbde57-emit.png
roxy3d/three/route/maps/doors-8-up-38431c4f3d-base.png
roxy3d/three/route/maps/doors-8-up-4bb2a59046-gloss.png
roxy3d/three/route/maps/doors-8-up-8f547e9276-light.png
roxy3d/three/route/maps/doors-8-up-af44d6f4df-emit.png
roxy3d/three/route/maps/doors-9-up-0ed62630d3-emit.png
roxy3d/three/route/maps/doors-9-up-27f0495470-gloss.png
roxy3d/three/route/maps/doors-9-up-6b443f00d6-light.png
roxy3d/three/route/maps/doors-9-up-f5f2d67298-base.png
roxy3d/three/route/motion.json
roxy3d/three/route/print/1b5f2456d3123ded.png
roxy3d/three/route/print/221a0424685a6742.png
roxy3d/three/route/print/61486768432d9b0b.png
roxy3d/three/route/print/62708714824d84d5.png
roxy3d/three/route/print/77db9d054bf1f458.png
roxy3d/three/route/print/7a5eb9c25461251d.png
roxy3d/three/route/print/abf0da1372e2a22b.png
roxy3d/three/route/print/b131caadc4c753a0.png
roxy3d/three/route/print/b7d6386c5fb3208b.png
roxy3d/three/route/print/c48136200dcb4c7e.png
roxy3d/three/route/print/e76be1e196c8f8a4.png
roxy3d/three/route/print/e9107c516f4f1b51.png
roxy3d/three/route/print/f4f46c763c0ffdcf.png
vendor/three/addons/libs/fflate.module.js
vendor/three/addons/libs/ktx-parse.module.js
vendor/three/addons/libs/meshopt_decoder.module.js
vendor/three/addons/libs/zstddec.module.js
vendor/three/addons/loaders/EXRLoader.js
vendor/three/addons/loaders/GLTFLoader.js
vendor/three/addons/loaders/HDRLoader.js
vendor/three/addons/loaders/KTX2Loader.js
vendor/three/addons/math/ColorSpaces.js
vendor/three/addons/utils/BufferGeometryUtils.js
vendor/three/addons/utils/SkeletonUtils.js
vendor/three/addons/utils/WorkerPool.js
vendor/three/build/three.core.js
vendor/three/build/three.module.js
```

</details>

All QA browser, monitor, server and relay PIDs exited. No listener remained on 18781–18783. Weekly usage was 42% at the last check.

STATUS: COMPLETE — Astra 67 report only. Hold promotion. 7 High, 4 Medium, 1 Low.
