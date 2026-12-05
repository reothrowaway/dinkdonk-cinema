$ErrorActionPreference='Stop'
$out=(Resolve-Path 'roxy3d/qa-night/a24').Path
$portable=(Resolve-Path '../standby/roxy3d/qa-night/obs-portable').Path
$cfg=Join-Path $portable 'config/obs-studio'
if(Get-Process obs64 -ErrorAction SilentlyContinue | Where-Object Path -like "$portable\*"){& "$out/close.ps1"}
foreach($entry in @(
  @('bridge','node.exe','a24[\\/]bridge\.cjs',18782),
  @('server','node.exe','standby-server\.js',18780),
  @('relay','node.exe','DinkDonk-Cinema[\\/]chat-relay[\\/]server\.js',18781),
  @('telemetry','powershell.exe','obs33-process-samples\.ps1|a24[\\/](continuous|real-sampler)\.ps1',0),
  @('board','powershell.exe','a24[\\/]board\.ps1',0),
  @('residency','python.exe','a24[\\/]residency\.py',0)
)){
    $jobPid=[int](Get-Content "$out/$($entry[0]).pid")
    $p=Get-CimInstance Win32_Process -Filter "ProcessId=$jobPid"
    if(!$p){continue}
    if($p.Name -ne $entry[1] -or $p.CommandLine -notmatch $entry[2]){throw "PID mismatch for $($entry[0])"}
    if($entry[3] -and !(Get-NetTCPConnection -State Listen -LocalPort $entry[3] | Where-Object OwningProcess -eq $jobPid)){throw 'Listener identity changed'}
    Stop-Process -Id $jobPid
    Wait-Process -Id $jobPid -ErrorAction SilentlyContinue
}
foreach($name in 'user.ini','global.ini','plugin_config/obs-websocket/config.json'){
    $source=Join-Path "$out/original" $name
    $dest=Join-Path $cfg $name
    Copy-Item -LiteralPath $source -Destination $dest -Force
    if((Get-FileHash $source).Hash -ne (Get-FileHash $dest).Hash){throw 'Portable configuration restore mismatch'}
}
function RemoveOwned([string]$root,[string]$name){
    $base=(Resolve-Path -LiteralPath $root).Path
    $path=[IO.Path]::GetFullPath([IO.Path]::Combine($base,$name))
    if(!$path.StartsWith($base+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Outside QA cleanup root'}
    if(!(Test-Path -LiteralPath $path)){return}
    if((Resolve-Path -LiteralPath $path).Path -ne $path){throw 'Unexpected resolved target'}
    $item=Get-Item -LiteralPath $path -Force
    if($item.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Unexpected reparse point'}
    if($item.PSIsContainer){
        if(Get-ChildItem -LiteralPath $path -Recurse -Force -Attributes ReparsePoint){throw 'Nested reparse point'}
        Remove-Item -LiteralPath $path -Recurse -Force
    }else{Remove-Item -LiteralPath $path -Force}
}
foreach($arm in 'A','B'){
    foreach($name in "basic/scenes/A24$arm.json","basic/scenes/A24$arm.json.bak","basic/profiles/A24$arm"){RemoveOwned $cfg $name}
    RemoveOwned $out "A24$arm.json"
}
if((Test-Path "$out/recordings") -and (Get-ChildItem "$out/recordings" -File)){throw 'A recording still requires validation or disposal'}
foreach($name in 'auth.tmp','original','movie.private','vlc','chat','guard-shots','pre-record'){RemoveOwned $out $name}
foreach($name in 'room-state-18780.json','ctl-settings-18780.json','dinkdonk-18780.json','movie-suggest-18780.json'){
    RemoveOwned (Resolve-Path 'cache').Path $name
}
foreach($name in (Get-Content -LiteralPath "$out/hydrated.json" -Raw | ConvertFrom-Json)){
    if($name -notin 'transition.webm','transition-camera.json'){throw 'Unknown hydrated asset'}
    $jobFile=Join-Path 'roxy3d/fly/transition' $name
    if(Test-Path $jobFile){
        if((Get-FileHash $jobFile).Hash -ne (Get-FileHash (Join-Path '../standby/roxy3d/fly/transition' $name)).Hash){throw 'Fly asset changed since hydration'}
        RemoveOwned (Resolve-Path 'roxy3d/fly/transition').Path $name
    }
}
$listeners=@(Get-NetTCPConnection -State Listen | Where-Object {$_.LocalPort -ge 18780 -and $_.LocalPort -le 18789})
if($listeners.Count){throw 'QA ports still occupied'}
$remaining=@(Get-CimInstance Win32_Process | Where-Object {
    ($_.Name -in 'obs64.exe','obs-browser-page.exe' -and $_.ExecutablePath -like "$portable\*") -or
    ($_.Name -in 'vlc.exe','msedge.exe' -and $_.CommandLine -and $_.CommandLine.Contains($out))
})
if($remaining.Count){throw 'QA applications remain'}
Write-Output 'Portable configuration restored by hash, job PIDs closed, QA listeners clear.'
