# Run from the Brief 16 worktree with its isolated portable A16 collection active.
param([switch]$OffOnly)
$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a16).Path
$portable=(Resolve-Path ../standby/roxy3d/qa-night/obs-portable).Path
$exe=(Resolve-Path (Join-Path $portable 'bin/64bit/obs64.exe')).Path
$config=Join-Path $portable 'config/obs-studio'
function Close-A16Obs {
    $id16=[int](Get-Content (Join-Path $out 'obs.pid'))
    $p=Get-Process -Id $id16 -ErrorAction SilentlyContinue
    if(-not $p){return}
    if($p.Path -ne $exe){throw 'Portable OBS PID mismatch'}
    $null=$p.CloseMainWindow()
    if(-not $p.WaitForExit(6000)) { Stop-Process -Id $id16 -ErrorAction Stop; $p.WaitForExit(4000) | Out-Null }
    for($i=0;$i -lt 24;$i++){
        $cef=@(Get-Process obs-browser-page -ErrorAction SilentlyContinue | Where-Object {$_.Path -like "$portable\*"})
        if(-not $cef.Count){return}
        Start-Sleep -Milliseconds 250
    }
    foreach($c in $cef){Stop-Process -Id $c.Id -ErrorAction Stop}
}
if(Get-Process blender -ErrorAction SilentlyContinue){throw 'GPU in use by Blender'}
if(-not $OffOnly) {
    node roxy3d/tools/cpu-research.mjs hardware-on 60 base capability
    if($LASTEXITCODE -ne 0){throw 'Hardware-on capability measurement failed'}
}
Close-A16Obs
$original=@{}
try {
    foreach($name in 'global.ini','user.ini'){
        $ini=Join-Path $config $name
        $original[$ini]=[IO.File]::ReadAllBytes($ini)
        $txt=[IO.File]::ReadAllText($ini)
        if($txt -notmatch 'BrowserHWAccel=true'){throw 'Expected accelerated A16 config'}
        [IO.File]::WriteAllText($ini,$txt.Replace('BrowserHWAccel=true','BrowserHWAccel=false'),[Text.UTF8Encoding]::new($false))
    }
    $p=Start-Process -FilePath $exe -WorkingDirectory (Split-Path $exe) -ArgumentList '--portable --multi --disable-shutdown-check --minimize-to-tray --collection A16 --profile A16 --remote-debugging-port=18783' -WindowStyle Hidden -PassThru
    $p.Id | Set-Content (Join-Path $out 'obs.pid')
    Start-Sleep -Seconds 7
    $log=Get-ChildItem (Join-Path $config 'logs') -File | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if(-not (Select-String -Quiet -LiteralPath $log.FullName -Pattern 'Browser Hardware Acceleration: false')){throw 'OBS startup log did not confirm software mode'}
    node roxy3d/tools/cpu-research.mjs hardware-off 60 base capability
    if($LASTEXITCODE -ne 0){throw 'Hardware-off capability measurement failed'}
} finally {
    Close-A16Obs
    foreach($ini in $original.Keys){[IO.File]::WriteAllBytes($ini,$original[$ini])}
}
