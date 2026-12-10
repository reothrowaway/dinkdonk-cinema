@echo off
rem Starts the services the DINK DONK screens need (chat relay, standby server, OBS bridge), each in its own window.
rem Anything already running is left alone, so running this twice is harmless. OBS, the control panel and VLC (the
rem movie) are yours to open.
title DINK DONK start-up
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js is not installed: https://nodejs.org/ & pause & exit /b 1)

call :listening 18765
if errorlevel 1 (
  call :startRelay
) else (
  echo Chat relay          already running
)
call :listening 18770 && (echo Standby server      already running) || (
  echo Standby server      starting
  start "Standby screens (:18770)" /d "%~dp0" start-standby.bat
)
call :listening 18790 && (echo OBS bridge          already running) || (
  echo OBS bridge          starting
  start "OBS bridge (:18790)" /d "%~dp0" start-obs-bridge.bat
)
rem OBS and the control panel are opened by hand (owner, 29 Nov 2026): this script only starts the services.
echo.
echo OBS and the control panel are not opened here. Control panel: http://127.0.0.1:18770/control.html
echo Phones/tablets only: node lan-proxy.js   (not needed for OBS)
timeout /t 8 >nul
exit /b 0

:startRelay
setlocal
rem The relay moved to Desktop\Projects\customchat (10 Dec 2026); the old Desktop\customchat path stays as a fallback.
set "relayStart=%USERPROFILE%\Desktop\Projects\customchat\destinygg-obs-overlay\start-windows.bat"
if not exist "%relayStart%" set "relayStart=%USERPROFILE%\Desktop\customchat\destinygg-obs-overlay\start-windows.bat"
if not exist "%relayStart%" set "relayStart=%~dp0..\dist\DinkDonk-Cinema\chat-relay\start-windows.bat"
if not exist "%relayStart%" (
  echo Chat relay          missing
  echo Extract DinkDonk-Cinema.zip into "%~dp0..\dist" and run this launcher again.
  exit /b 1
)
echo Chat relay          starting
explorer.exe "%relayStart%"
exit /b 0

:listening
netstat -ano | findstr /r /c:":%1 .*LISTENING" >nul
exit /b %errorlevel%
