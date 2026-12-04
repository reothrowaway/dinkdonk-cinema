# OBS 33.0.3 comparison and CEF trace

4 Dec 2026. **Keep OBS 32.2.2 for the stream pending a measured comparison.** Job 22 stopped before launching either portable OBS. The required OBS 33 websocket listener could trigger a Windows network-access prompt on this machine. The job brief calls for stopping at this point.

## What established the blocker

- The portable executables report OBS 32.2.2 and 33.0.3. On this host the active Private firewall profile was on, blocked inbound connections by default, and had inbound user notifications enabled. The installed firewall rule inventory had zero exact-path rules for either the new portable OBS 33 executable or its browser helper. The established OBS 32 path has its own rules. A prompt was never triggered during the check.
- OBS 33.0.3 pins obs-websocket to `e28f84975984340e84fc4879cfc05741cc0afde1`. Its server takes a port alone in the default branch and an IPv4 protocol plus port in IPv4-only mode. Both bind wildcard addresses. Its configuration exposes no listener address. The local DLL contains the IPv4-only and port switches and has SHA-256 `f06e290774354acca1bc889ca4b9d8fc8e0ad84aa676a89f3f991909d2f5185f`. [Release submodule](https://github.com/obsproject/obs-studio/tree/33.0.3/plugins) · [Listener implementation](https://github.com/obsproject/obs-websocket/blob/e28f84975984340e84fc4879cfc05741cc0afde1/src/websocketserver/WebSocketServer.cpp) · [Configuration](https://github.com/obsproject/obs-websocket/blob/e28f84975984340e84fc4879cfc05741cc0afde1/src/Config.cpp)
- Loopback CDP controls Chromium only. The film bridge needs the separate OBS websocket to position the game capture, and the timing run uses that socket for scene changes and OBS statistics. Disabling it would remove part of the workload being compared. [Film bridge](../obs-bridge.js)

The read-only [Windows preflight](tools/obs33-firewall-preflight.ps1) accepts the OBS 33 portable root and reports the active firewall policy, exact-path rules and bundled websocket DLL hash. It does not start OBS or change firewall settings.

## Measurement coverage

| Leg | Completed blocks, OBS 32 / 33 | Result |
|---|---:|---|
| Portable 30 fps | 0 / 0 | Stopped before launch |
| Portable synced 60 fps | 0 / 0 | Stopped before launch |
| Portable uncapped | 0 / 0 | Stopped before launch |
| Portable uncapped with CPU stress | 0 / 0 | Stopped before launch |
| NVENC recording and VLC, 30 fps | 0 / 0 | Stopped before launch |
| NVENC recording and VLC, uncapped | 0 / 0 | Stopped before launch |

Neither room produced a frame sample, adapter reading, picture comparison, console log or CEF trace in this job. The stream bottleneck, three largest costs per room, and lobby layer and tile memory remain unknown. Job 20 used a companion Edge renderer for its uncapped measurements, so those numbers cannot answer this CEF version comparison.

**Next research avenue:** retain avenue 2, the trace inside OBS under recording load, as the next measurement once the listener constraint is resolved. There is no trace evidence yet to select an auditorium or lobby change, or to run the optional tile-memory experiment.

OBS and VLC were closed at preflight. The job started no QA service or recording and made no change to either portable configuration, the installed applications, Windows firewall, or the cinema pages.
