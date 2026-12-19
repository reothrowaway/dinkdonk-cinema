# DGG Emote Text (OBS plugin)

A native OBS source, **DGG Emote Text**, that shows Destiny.gg emotes as emotes, plus a **DGG Emote Text** dock
(Docks menu) to type into: emotes matching the word you type show above the box, Tab / Shift+Tab completes and
cycles like DGG chat, a click inserts one. The text, the last emotes you used and your typing survive a restart.

How it draws: the source holds a hidden OBS browser (obs-browser, private, never in your source list) that loads
`data/emote-text.html` with DGG's `emotes.css` injected, so sprite animations and emote combos look exactly as in
DGG chat. The emote list comes straight from `r2cdn.destiny.gg` (WinHTTP), refreshed every 30 minutes; no local
server needed. Look settings (font, color, outline, shadow, alignment, emote size, background, canvas size) are in
the source's properties.

Status (19 Dec 2026): built (VS 2022 Build Tools, against OBS 31.1.1 headers from the template's buildspec) and
tested in a copy of the portable QA OBS 32.2.2: the source draws text and emotes, look changes apply live, the dock
registers. The dock's Tab completion was not driven by hand (no UI automation here). Windows only.

## Build

It builds inside [obs-plugintemplate](https://github.com/obsproject/obs-plugintemplate): copy `src/`, `data/`,
`CMakeLists.txt`, `buildspec.json` and `CMakePresets.json` (Qt and frontend API on, Windows SDK 10.0.26100) over a
checkout of the template (delete its `src/plugin-*` files), then `cmake --preset windows-x64` and
`cmake --build build_x64 --config RelWithDebInfo`. Needs Visual Studio 2022 Build Tools with the C++ tools, the
Windows 11 SDK 26100 and CMake. The build tree lives outside the repo (local only).

## Install

Close OBS and run `install-dgg-emote-text.bat` next to the built `dgg-emote-text\` folder (`bin\64bit\dgg-emote-text.dll`,
`data\`): it copies them to `C:\ProgramData\obs-studio\plugins\dgg-emote-text\`. Uninstall: delete that folder.
