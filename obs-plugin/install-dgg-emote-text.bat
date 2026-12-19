@echo off
rem Installs the DGG Emote Text plugin for OBS (all users): C:\ProgramData\obs-studio\plugins\dgg-emote-text
rem OBS must be closed. Uninstall: delete that folder.
setlocal
set "SRC=%~dp0dgg-emote-text"
set "DST=%ProgramData%\obs-studio\plugins\dgg-emote-text"

tasklist /FI "IMAGENAME eq obs64.exe" /FO CSV /NH | find /I "obs64.exe" >nul
if not errorlevel 1 (
  echo OBS is running. Close OBS first, then run this again.
  pause
  exit /b 1
)

if not exist "%SRC%\bin\64bit\dgg-emote-text.dll" (
  echo Plugin files not found next to this script: "%SRC%"
  pause
  exit /b 1
)

robocopy "%SRC%" "%DST%" /E /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 (
  echo Copy failed. Try running this script as administrator.
  pause
  exit /b 1
)

echo Installed to "%DST%".
echo Start OBS, then: Docks menu ^> DGG Emote Text, and Add Source ^> DGG Emote Text.
pause
