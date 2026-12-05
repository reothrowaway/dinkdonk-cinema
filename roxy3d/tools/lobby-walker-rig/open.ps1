param([ValidateSet('A','B')][string]$Arm='A',[ValidateSet('30','60','unlimited')][string]$Rate='30')
$ErrorActionPreference='Stop'
$out=(Resolve-Path 'roxy3d/qa-night/a23').Path
$root=(Resolve-Path '../standby/roxy3d/qa-night/obs-portable').Path
$bin=Join-Path $root 'bin/64bit'
$exe=(Resolve-Path "$bin/obs64.exe").Path
if(Get-Process obs64,obs32 -ErrorAction SilentlyContinue){throw 'OBS already open'}
if([IO.DriveInfo]::new('C').AvailableFreeSpace -lt 10000000000){throw 'Disk stop'}
$usageLog=Get-Item "$out/usage-watch.log"
if(((Get-Date)-$usageLog.LastWriteTime).TotalMinutes -gt 6){
    $usage=(& bash roxy3d/tools/codex-usage.sh) -join ' '
}else{$usage=Get-Content -LiteralPath $usageLog.FullName -Tail 1}
if($usage -notmatch 'weekly used:\s*([\d.]+)%'){throw 'Weekly usage unavailable'}
if([double]$Matches[1] -ge 95){throw 'Weekly usage pause threshold'}
if(!(Test-Path "$root/portable_mode.txt") -or (Get-Item $exe).VersionInfo.ProductVersion -ne '32.2.2'){throw 'Wrong portable OBS'}
if((Get-Content ../standby/WORKING-ON.md | Where-Object {$_ -notlike 'Astra job 23 |*' -and $_ -match 'TIMING|headless'}) -or ((nvidia-smi) -match 'blender\.exe')){throw 'GPU reservation conflict'}
if(@(Get-NetTCPConnection -State Listen | Where-Object LocalPort -eq 18789).Count){throw 'Debugger port in use'}
$env:A23_ARM=$Arm
$env:A23_RATE=$Rate
$env:A23_PRIVATE=$out
$env:A23_AUTH=[IO.File]::ReadAllText("$out/auth.tmp")
node -e "const fs=require('fs'),p=require('path'),name='A23'+process.env.A23_ARM,r=process.env.A23_RATE,s=JSON.parse(fs.readFileSync('roxy3d/qa-night/a23/'+name+'.json'));if(s.name!==name)throw Error('wrong collection');for(const i of s.sources.filter(x=>x.id==='browser_source'))Object.assign(i.settings,{fps_custom:r!=='60',fps:r==='unlimited'?1000:Number(r)});fs.writeFileSync(p.join('../standby/roxy3d/qa-night/obs-portable/config/obs-studio/basic/scenes',name+'.json'),JSON.stringify(s));"
if($LASTEXITCODE){throw 'Preparation failed'}
$opts=@('--portable','--collection',"A23$Arm",'--profile',"A23$Arm",'--minimize-to-tray','--disable-shutdown-check','--disable-missing-files-check','--remote-debugging-address=127.0.0.1','--remote-debugging-port=18789','--remote-allow-origins=http://127.0.0.1:18789','--disable-features=MediaRouter,DialMediaRouteProvider,CastMediaRouteProvider')
if($Rate -eq 'unlimited'){$opts+=@('--disable-frame-rate-limit','--disable-gpu-vsync')}
$proc=Start-Process -FilePath $exe -WorkingDirectory $bin -WindowStyle Hidden -PassThru -ArgumentList $opts
[IO.File]::WriteAllText("$out/obs.pid",[string]$proc.Id)
for($i=0;$i -lt 60;$i++){
    if($proc.HasExited){throw 'Portable OBS exited'}
    try{$targets=Invoke-RestMethod 'http://127.0.0.1:18789/json/list' -TimeoutSec 1
        if(@($targets | Where-Object url -like 'http://127.0.0.1:18780/*-qa.html?*').Count -ge 2){break}
    }catch{}
    Start-Sleep -Milliseconds 400
}
$ours=@($proc.Id)+@(Get-Process obs-browser-page -ErrorAction SilentlyContinue | Where-Object Path -like "$root\*" | Select-Object -ExpandProperty Id)
$sockets=@(Get-NetTCPConnection -State Listen | Where-Object OwningProcess -in $ours)
if($sockets | Where-Object LocalAddress -notin @('127.0.0.1','::1')){throw 'Non-loopback listener'}
if(!($sockets | Where-Object {$_.LocalPort -eq 18789 -and $_.OwningProcess -eq $proc.Id})){throw 'Missing QA debugger'}
if(@($targets | Where-Object url -like 'http://127.0.0.1:18780/*-qa.html?*').Count -ne 2){throw 'Missing QA targets'}
$sockets | Format-Table LocalAddress,LocalPort,OwningProcess
$continuous=$Rate -ne '30' -or (Test-Path "$out/30-08-A.json") -or (Test-Path "$out/recordings")
if($continuous){
    $oldId=[int](Get-Content "$out/telemetry.pid")
    $old=Get-CimInstance Win32_Process -Filter "ProcessId=$oldId"
    if($old){
        if($old.Name -ne 'powershell.exe' -or $old.CommandLine -notmatch 'obs33-process-samples\.ps1|[\\/]a23[\\/](continuous|real-sampler)\.ps1'){throw 'Sampler identity mismatch'}
        Stop-Process -Id $oldId
        Wait-Process -Id $oldId -ErrorAction SilentlyContinue
    }
    $runningVlc=Get-Process vlc -ErrorAction SilentlyContinue
    # Once the extra matched-crowd visits have begun the RTX decoder is warm.
    # The per-PID gate below verifies the continuous counter set before use.
    $laterReal=Test-Path "$out/realunlimited-10-B.film.json"
    $samplerName=if($runningVlc -and !$laterReal){'real-sampler.ps1'}else{'continuous.ps1'}
    $sample=Start-Process -FilePath powershell -ArgumentList ('-NoProfile -ExecutionPolicy Bypass -File "'+$out+'/'+$samplerName+'" -OutputFile "'+$out+'/telemetry.jsonl"') -WindowStyle Hidden -PassThru -RedirectStandardError "$out/continuous.err"
    [IO.File]::WriteAllText("$out/telemetry.pid",[string]$sample.Id)
    for($i=0;$i -lt 25;$i++){
        if($sample.HasExited){throw 'Resource sampler stopped'}
        $last=Get-Content "$out/telemetry.jsonl" -Tail 1
        if($last -match ('"'+$proc.Id+'":') -and $last -match '"gpu-process"'){break}
        Start-Sleep -Seconds 1
    }
    if($last -notmatch ('"'+$proc.Id+'":')){throw 'Missing samples for the new portable OBS PID'}
    if($runningVlc){
        $vlcId=[int](Get-Content "$out/vlc.pid")
        for($i=0;$i -lt 45;$i++){
            $last=Get-Content "$out/telemetry.jsonl" -Tail 1 | ConvertFrom-Json
            if($last.processes.([string]$vlcId).engines.videodecode -gt 0 -and $last.processes.([string]$proc.Id)){break}
            Start-Sleep -Seconds 1
        }
        if(!($last.processes.([string]$vlcId).engines.videodecode -gt 0)){throw 'VLC decoder missing from timing telemetry'}
    }
}
