param([Parameter(Mandatory)][int]$ObservedPid)
$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a23).Path
$portable=(Resolve-Path ../standby/roxy3d/qa-night/obs-portable).Path
$expected=(Resolve-Path "$portable/bin/64bit/obs64.exe").Path
if($ObservedPid -ne [int](Get-Content "$out/obs.pid")){throw 'Wrong tracked OBS PID'}
$p=Get-CimInstance Win32_Process -Filter "ProcessId=$ObservedPid"
if(!$p){return}
if($p.ExecutablePath -ne $expected -or $p.CommandLine -notmatch '--collection A23[AB]'){throw 'Wrong disposable OBS process'}
if(Get-Process vlc -ErrorAction SilentlyContinue){throw 'Recording rig still active'}
if(Get-Process obs-browser-page -ErrorAction SilentlyContinue | Where-Object Path -like "$portable\*"){throw 'CEF is still running'}
if(Get-NetTCPConnection -State Listen | Where-Object LocalPort -in 18787,18789){throw 'Photo OBS is still serving requests'}
Stop-Process -Id $ObservedPid
Wait-Process -Id $ObservedPid -Timeout 10 -ErrorAction SilentlyContinue
for($i=0;$i -lt 30;$i++){
    if(!(Get-CimInstance Win32_Process -Filter "ProcessId=$ObservedPid")){return}
    Start-Sleep -Milliseconds 250
}
throw 'Portable OBS did not close'
