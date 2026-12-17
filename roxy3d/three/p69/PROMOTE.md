# Cinema 3D promotion and rollback

17 Dec 2026 · experimental/threejs-world · job 75 refresh of job 69

**Hold release for the owner's go-ahead.** These are future steps. The branch still opens the existing rooms at their original URLs. The opt-in world starts at `cinema-3d.html?everyone=1`. The two legacy pages remain required for fallback and the embedded auditorium UI. The release target is the default Christmas model with layout 16. The old plate, P1 and alternate season experiments are outside this pack.

## 1. Prepare and review the branch

1. Read AGENTS.md and WORKING-ON.md, claim the files and spare ports, and check both checkouts for edits. Record the branch head and the old main SHA. Job 75 started at `54e7e842`. Prepare a separate integration worktree from current main. Review the full branch diff including the page, shared scripts, events, servers, MIME types, vendor modules and jobs 70–74.
2. Claude stages only reviewed changes. At this revision three pack files are already tracked, including the empty KTX2 index. The pending job 69 ignore rules expose another 240 paths. Four more are still ignored. Stage those four by exact name below. Leave all other working art, test logs, room data, screenshots, scratch files, private settings and local builds out of Git.
3. Check Git LFS availability and repository quota first. The exact path `roxy3d/three/p63/lobby.glb` needs LFS (114,034,380 bytes). Ensure the pre-push hook runs Git LFS, preserving any existing hooks. Use `git lfs install --local` if needed. Install the attributes before staging the binary. In PowerShell, from the branch root, stage after review with the following commands.

```powershell
node -e "require('./package/art').threeArtFiles('.')"
if ($LASTEXITCODE) { throw 'Verify the world pack before staging' }
git add -- .gitattributes .gitignore package/three-v1.sha256 package/art.js package/build.js web/build.js
git add -- roxy3d/three/p69/PROMOTE.md roxy3d/NOTES-75-threejs-refresh.md
$pack = Get-Content package/three-v1.sha256 | ForEach-Object { $_.Substring(66) }
$winter = @('roxy3d/three/p72/lenses.json', 'roxy3d/three/p72/practicals.png',
            'roxy3d/three/p73/rolls.bin', 'roxy3d/three/p73/wrap.png')
if ($winter | Where-Object { $_ -notin $pack }) { throw 'Review winter pack selection' }
git add -f -- $winter
git add -- $pack
git check-attr filter -- roxy3d/three/p63/lobby.glb
git cat-file -s :roxy3d/three/p63/lobby.glb
git lfs ls-files
git diff --cached --check
git diff --cached --stat
```

The staged lobby blob should be a small pointer. Confirm its SHA-256 object ID and size against the manifest and original. If the blob is large, stop and correct LFS before committing. After Claude commits the reviewed branch, push with its LFS object and verify from a clean checkout with `git lfs pull` and `git lfs fsck`. Never publish a pointer without its object. Run the following from the clean root.

```powershell
node -e "const fs=require('node:fs'),files=require('./package/art').threeArtFiles('.'); console.log(files.length,files.reduce((n,f)=>n+fs.statSync(f).size,0))"
```

Expect **247 files, 658,500,486 bytes** in the refreshed v1 pack. The manifest is relative to the project root, or to `screens/` and `site/` in the builds. Both builders verify SHA-256, copy the manifest and report the world count and bytes. A missing file, LFS pointer or wrong digest fails the build. Keep the full `vendor/three/` tree with its license and decoders, all shared modules including the winter, lighting and post passes, fonts, assets, emotes, event and filter modules, the Christmas shots and camera tracks.

The PNG release requests `roxy3d/three-ktx2.json` once. Keep its empty version 1 map table until a separate compressed pack has passed review. A conversion requires updating the builder allowlist, hashes and count for the populated index and sidecars. Keep the PNG fallbacks. Job 73 replaced both job 72 snow files. Only the lamp positions and practical-light sheet still come from p72. Check all 247 requests with the poll open and the flight loaded.

The two pre-existing legacy Christmas fly-through files remain outside Git by design. On a clean checkout restore just these from `screens/roxy3d/fly/transition-xmas/` in the last trusted extracted Christmas package into `roxy3d/fly/transition-xmas/` before either full build. Verify both with `Get-FileHash`.

| File | SHA-256 |
| --- | --- |
| transition.webm | 1dbc2c1424ecf00fb35192ee8aa4f8c58e4dfe84a8cccf985964817ae188a68a |
| transition-camera.json | 6d71ac421de183a4b52efbc0f76e6c6a55c31d83882dc75e15aa5f91627d22a2 |

## 2. Stage and verify the proposed release

1. Merge the reviewed branch into the isolated candidate from main. Resolve concurrent changes deliberately. Run the manifest check again. Use Node 20 or newer. Install web dependencies with `npm.cmd ci --prefix web --ignore-scripts`. On a free Astra port run `$env:DD_TEST_PORT='18785'` then `node --test web/test/security.test.js` and check all five tests. Use a previously extracted shareable package for the sanitized scene templates, relay and corner-pin shader. Keep its folder separate from all outputs. Choose new scratch paths for each run. For example, with `$base` set to that package and `$scratch` to a new folder on Y, run the following.

```powershell
node package/build.js --base-package $base --out cache/release-qa/DinkDonk-Cinema --zip-dir $scratch
node web/build.js --base-package $base --out cache/release-qa/web
Get-FileHash "$scratch/DinkDonk-Cinema.zip"
& "$env:SystemRoot\System32\tar.exe" -xf "$scratch/DinkDonk-Cinema.zip" -C $scratch
```

2. Check WORKING-ON.md and `nvidia-smi` first. Use an isolated read-only real DGG relay on 18785 and the extracted `screens/standby-server.js` with `STANDBY_PORT=18786` and `DGG_RELAY=127.0.0.1:18785`. Give the test bridge a separate OBS WebSocket endpoint on 18788, `OBS_BRIDGE_PORT=18789` and isolated credentials. Keep 18787 for headless QA. Never use the package launcher against the owner's running services. Test `http://127.0.0.1:18786/cinema-3d.html?everyone=1&relay=127.0.0.1:18785&bridge=127.0.0.1:18789` and `/control.html`. Use actual rendered frames and the console. An HTTP 200 alone can hide a fallback.
3. Stop the test bridge and its endpoint. Run the built `web/server.js` on loopback with `PORT=18788`, private fresh DATA and a temporary random ADMIN_TOKEN of at least 24 characters. Create two isolated rooms through the admin UI. Unkeyed world and auditorium URLs must be refused. Use the keyed setup page's 3D link and control link. Check that the auditorium template, control requests, two room streams, two command streams and two chat sockets use the correct key. Test each room, reconnect, reload and emergency fallback. Keep keys out of logs. Stop all owned processes by exact PID and verify the ports are clear.
4. Compare both builds with the [job 75 evidence](../../NOTES-75-threejs-refresh.md). Check the night grade, marquee spill, snow, occupied seats and speech, auditorium halos and both house fades. Verify transparent film pixels and opaque surroundings after bloom. Test route texture retries and eviction, both flights, direct cuts, T1–T3 and context recovery in the active room. Run a separate 20-minute real-chat console check without fault injection.

## 3. Prove the OBS collection copy before shipping

1. Save a private backup of the current collection, profile and scene names. Preserve the running collection untouched. Use a separate QA collection in portable OBS, editing its copy only while another collection is loaded. Import the matching `obs/DinkDonk Cinema 3D 1080p.json`, `1440p` or `2160p` from the package or reproduce its structure in that copy. Repoint the test URLs to the spare ports. The original two-source collections remain available. Hosted setup has a separate 3D collection option.
2. In **DinkDonk Cinema** put one full-canvas transparent browser above **Film screen (src)**. Use the world URL, 30 fps, no color/chroma key, no background fill, no shutdown when hidden and no refresh on activation. Keep **Film fullscreen** and the same film capture in its holder. Remove duplicate room browsers from this copy. The bridge pins the holder, toggles it with Film and leaves it underneath the source. Never key the 3D browser green. Hosted credentials stay in the local fragment or linked panel.
3. At cold start confirm the final path is still `/cinema-3d.html`, a populated lobby, matching `world.id` on both state records, layout and hall ready, and no missing runtime requests. Open the poll for the logo. Fly to the seats and back. Verify real speech, seated heads, both direct cuts, failure reporting and off-air event gating. A cut must move only the selected source's camera without changing OBS scenes. Verify with a second preview open. A single-source scene activation must preserve the camera. The legacy two-scene listener on the world is opt-in via `twoScenes=1` or an explicit `lobbyScene`.
4. Check Movie, a held slide, filters and the film aperture through a camera move. Match all four corners and foreground occlusion. Confirm T1 alone leaves for fullscreen, T2 warms the same source and returns to a hold, T3 lands wide, reversed T3 and T2 stay inside the source, and Stop is enabled only during an active sequence. Disconnect and reconnect the bridge. Confirm reasons and recovery in the panel. Force context loss while seated and during Film. Verify a restored world and a sustained-loss redirect to the appropriate keyed legacy room. Check film alignment there and return to the original collection if the emergency path is unsafe. Record the transitions for review under the project rules. A protocol test peer cannot validate compositing.

## 4. Ship together after approval and successful checks

1. Freeze the tested candidate SHA. Record the previous main, live checkout SHA and any local changes independently. Back up the live files that will change, including the two legacy pages, world HTML, panel, both server and bridge scripts, shared files, vendor modules and art. Back up the last working zip, extracted distribution, their hashes, hosted current tree and persistent data separately. Keep every backup outside builds and Git. Preserve all unrelated edits.
2. **GitHub.** Publish the checked integration commit and LFS object to main. Verify the remote SHA and a clean fetch with hydrated pack. Do not force push.
3. **Local live copy.** In an agreed off-air window fast-forward the clean live checkout to the verified SHA, hydrate LFS, verify all checksums and confirm the two local legacy transition files remain. If the live tree has unrelated edits, reconcile those with their owner before replacing anything. Arrange a controlled reload of already-running components only when safe. Leave stopped owner services off. Switch only to the tested collection copy with production URLs, retaining the original. Check room and panel state, the bridge, film and fallback again.
4. **Hosted.** Run `bash web/deploy/deploy.sh` from the tested revision. Verify health, service status, and a fresh keyed room. Compare every deployed file against `../dist/web` by SHA-256 using relative paths, including server, site, node_modules, seed and deploy files. For example, from each root run `find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum` in Bash and compare the two lists. The remote root is `/opt/dinkdonk-cinema/current`. Compare files on disk because served HTML has shim injection. Keep `/var/lib/dinkdonk-cinema` out of this comparison. Do not redeploy over the rollback copy.
5. **Zip.** Use `node package/build.js --base-package $base` with a separate backed-up base. Verify the new `../dist/DinkDonk-Cinema.zip` by SHA-256, extract it afresh, repeat the lobby and occupied-seat smoke check, and replace the release download with the verified bytes. Confirm its downloaded hash. Report each of the four results separately and log the release in PROGRESS.md.

## Rollback

Switch back to the untouched legacy collection and its original page URLs first. Stop the rollout and record the failing revision. Revert the promotion on main with a new reviewed revert commit (for a merge use `git revert -m 1 <merge-sha>` after verifying parent 1). Push and check the new SHA. Restore the backed-up live set as a unit, retain room records, verify hashes and reload only affected components when safe. Restore the saved zip and verify its download. On the host, preserve the failed current tree separately, put the verified previous tree back at `/opt/dinkdonk-cinema/current`, restart `dinkdonk-cinema`, check `/healthz` and compare the saved file hashes. Preserve keys and room data. Recheck a real lobby, occupied auditorium, panel and pinned film on the legacy setup. Document the copies rolled back and anything still pending.
