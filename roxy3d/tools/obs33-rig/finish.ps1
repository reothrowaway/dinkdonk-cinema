$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a22).Path
if(Get-Process obs64,obs32,vlc -ErrorAction SilentlyContinue){throw 'An application is still open'}
if(@(Get-ChildItem "$out/recordings" -File).Count){throw 'Recording cleanup incomplete'}
$quietId=[int](Get-Content "$out/quiet.pid")
if(Get-Process -Id $quietId -ErrorAction SilentlyContinue){throw 'Quiet driver still running'}
foreach($pref in @(@('vlcrc','original'),@('vlc-qt-interface.ini','original-qt.ini'))){
    if((Get-FileHash "$out/vlc/$($pref[1])").Hash -ne (Get-FileHash "$env:APPDATA/vlc/$($pref[0])").Hash){throw 'VLC preference hash changed'}
}
$helpers=@(
    @('bridge','node.exe','roxy3d/qa-night/a22/bridge.cjs',18782),
    @('server','node.exe','standby-server.js',18780),
    @('relay','node.exe','DinkDonk-Cinema\chat-relay\server.js',18781),
    @('telemetry','powershell.exe','obs33-process-samples.ps1',0),
    @('residency','python.exe','real-load-residency.py',0)
)
foreach($item in $helpers){
    $jobPid=[int](Get-Content "$out/$($item[0]).pid")
    $process=Get-CimInstance Win32_Process -Filter "ProcessId=$jobPid"
    if(!$process){continue}
    if($process.Name -ne $item[1] -or !$process.CommandLine.Contains($item[2])){throw "PID mismatch for $($item[0])"}
    if($item[3] -and !(Get-NetTCPConnection -State Listen -LocalPort $item[3] | Where-Object OwningProcess -EQ $jobPid)){throw 'Listener identity changed'}
    Stop-Process -Id $jobPid
    Wait-Process -Id $jobPid -Timeout 10 -ErrorAction SilentlyContinue
}
$qa32=(Resolve-Path ../standby/roxy3d/qa-night/obs-portable/config/obs-studio).Path
$qa33=(Resolve-Path ../standby/roxy3d/qa-night/obs33-portable/config/obs-studio).Path
foreach($file in @('user.ini','global.ini','plugin_config/obs-websocket/config.json')){
    $original=Join-Path "$out/original32" $file
    $destination=Join-Path $qa32 $file
    Copy-Item -LiteralPath $original -Destination $destination -Force
    if((Get-FileHash $original).Hash -ne (Get-FileHash $destination).Hash){throw "Portable OBS 32 restore failed: $file"}
}
function RemoveJobPath([string]$root,[string]$relative){
    $base=(Resolve-Path -LiteralPath $root).Path
    $candidate=[IO.Path]::GetFullPath([IO.Path]::Combine($base,$relative))
    if(!$candidate.StartsWith($base+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Cleanup outside the job root'}
    if(!(Test-Path -LiteralPath $candidate)){return}
    $resolved=(Resolve-Path -LiteralPath $candidate).Path
    if($candidate -ne $resolved){throw 'Unexpected resolved cleanup path'}
    $info=Get-Item -LiteralPath $resolved -Force
    if($info.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Unexpected reparse point'}
    if($info.PSIsContainer){
        if(Get-ChildItem -LiteralPath $resolved -Recurse -Force -Attributes ReparsePoint){throw 'Unexpected nested reparse point'}
        Remove-Item -LiteralPath $resolved -Recurse -Force
    }else{Remove-Item -LiteralPath $resolved -Force}
}
foreach($file in @('basic/scenes/A22.json','basic/scenes/A22.json.bak','basic/profiles/A22')){RemoveJobPath $qa32 $file}
# Keep 33 portable and configured for an isolated 30 fps collection. Discard its run credential.
$env:A22_RESTORE=$qa33
$env:A22_REFERENCE="$out/quiet-33/scene.json"
node -e "const fs=require('fs'),p=process.env.A22_RESTORE,s=JSON.parse(fs.readFileSync(process.env.A22_REFERENCE));if(s.name!=='A22')throw Error('wrong QA collection');delete s.modules['scripts-tool'];s.current_program_scene=s.current_scene='DinkDonk Cinema';for(const source of s.sources.filter(x=>x.id==='browser_source'))Object.assign(source.settings,{fps_custom:true,fps:30});fs.writeFileSync(p+'/basic/scenes/A22.json',JSON.stringify(s));fs.writeFileSync(p+'/plugin_config/obs-websocket/config.json',JSON.stringify({server_enabled:false,server_port:18787,auth_required:true,first_load:false,alerts_enabled:false}));"
if($LASTEXITCODE){throw 'OBS 33 cleanup failed'}
Copy-Item -LiteralPath "$out/quiet-33/basic.ini" -Destination "$qa33/basic/profiles/A22/basic.ini" -Force
foreach($file in @('basic/scenes/A22.json.bak','basic/profiles/A22/recordEncoder.json','plugin_config/obs-websocket/config.json.bak')){RemoveJobPath $qa33 $file}
foreach($private in @('chat','vlc','original32','quiet-32','quiet-33','guard-shots')){RemoveJobPath $out $private}
$listeners=@(Get-NetTCPConnection -State Listen | Where-Object {$_.LocalPort -ge 18780 -and $_.LocalPort -le 18789})
if($listeners.Count){throw 'A QA port is still listening'}
$remaining=@(Get-CimInstance Win32_Process | Where-Object {
    ($_.Name -in @('obs64.exe','obs-browser-page.exe') -and ($_.ExecutablePath -like '*\qa-night\obs-portable\*' -or $_.ExecutablePath -like '*\qa-night\obs33-portable\*')) -or
    ($_.Name -in @('msedge.exe','vlc.exe') -and ([string]$_.CommandLine).Contains($out))
})
if($remaining.Count){throw 'QA application processes remain'}
Write-Output 'Verified cleanup: QA ports and processes clear, recording directory empty, VLC and OBS 32 preferences restored; OBS 33 portable left at 30 fps with websocket disabled.'
