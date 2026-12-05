$ErrorActionPreference='Stop'
$out=(Resolve-Path 'roxy3d/qa-night/a24').Path
$ports=@(Get-NetTCPConnection -State Listen | Where-Object {$_.LocalPort -ge 18780 -and $_.LocalPort -le 18789})
if($ports.Count){throw 'QA ports already in use'}
if(Get-Process obs64,obs32,vlc -ErrorAction SilentlyContinue){throw 'OBS or VLC already open'}
if(!(Select-String -Quiet -LiteralPath ../standby/WORKING-ON.md -Pattern '^Astra job 24 \| TIMING \|')){throw 'Missing shared work reservation'}
function StartTracked([string]$tag,[string]$exe,[string]$arguments){
    $p=Start-Process -FilePath $exe -WorkingDirectory $PWD -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/$tag.out" -RedirectStandardError "$out/$tag.err"
    [IO.File]::WriteAllText("$out/$tag.pid",[string]$p.Id)
}
$relay=(Resolve-Path '../dist/pkg-trim/DinkDonk-Cinema/chat-relay/server.js').Path
$env:DGG_OBS_PORT='18781'
StartTracked 'relay' 'node' ('"'+$relay+'"')
$env:DGG_RELAY='127.0.0.1:18781'
$env:STANDBY_PORT='18780'
StartTracked 'server' 'node' 'standby-server.js'
StartTracked 'bridge' 'node' 'roxy3d/qa-night/a24/bridge.cjs'
$sampler=(Resolve-Path '../standby-obs33/roxy3d/tools/obs33-process-samples.ps1').Path
StartTracked 'telemetry' 'powershell' ('-NoProfile -ExecutionPolicy Bypass -File "'+$sampler+'" -OutputFile "'+$out+'/telemetry.jsonl"')
$adapter=@(Get-ChildItem 'HKLM:/SOFTWARE/Microsoft/DirectX' | ForEach-Object {Get-ItemProperty -LiteralPath $_.PSPath} | Where-Object Description -like 'NVIDIA GeForce RTX 3050*')
if($adapter.Count -ne 1){throw 'Expected one RTX adapter'}
$py=Join-Path $env:A24_PYTHON_ROOT 'python.exe'
StartTracked 'residency' $py ('"'+$out+'/residency.py" '+$adapter[0].AdapterLuid+' "'+$out+'/residency.jsonl"')
StartTracked 'board' 'powershell' ('-NoProfile -ExecutionPolicy Bypass -File "'+$out+'/board.ps1" -OutFile "'+$out+'/board.jsonl"')
Start-Sleep -Seconds 2
foreach($item in @(@('server',18780),@('relay',18781),@('bridge',18782))){
    $id=[int](Get-Content "$out/$($item[0]).pid")
    $socket=@(Get-NetTCPConnection -State Listen -LocalPort $item[1])
    if($socket.Count -ne 1 -or $socket[0].LocalAddress -ne '127.0.0.1' -or $socket[0].OwningProcess -ne $id){throw 'QA listener mismatch'}
}
