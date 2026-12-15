param([ValidateSet("30","60","unlimited","close")][string]$rate)
$ErrorActionPreference='Stop'
$job=if($env:A37 -eq '1'){37}elseif($env:A36 -eq '1'){36}elseif($env:A35 -eq '1'){35}else{34}
$root=(New-Item -ItemType Directory -Force "cache/a$job/obs").FullName
$exe=(Resolve-Path ../standby/roxy3d/qa-night/obs-portable/bin/64bit/obs64.exe).Path
if($rate -eq 'close'){
  $obsId=[int](Get-Content "$root/obs.pid")
  $process=Get-Process -Id $obsId
  if($process.Path -ne $exe){throw 'wrong OBS'}
  & "$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" roxy3d/tools/glfloor-close.py $obsId
  if($LASTEXITCODE -or !$process.WaitForExit(30000)){throw 'QA exit failed'}
  Start-Sleep 2
  if(Get-Process obs-browser-page -ErrorAction SilentlyContinue){throw 'helpers still present'}
  return
}
if(Get-Process obs64,obs-browser-page,blender -ErrorAction SilentlyContinue){throw 'busy'}
if((Get-Content ../standby/WORKING-ON.md | Where-Object {$_ -notmatch "Codex job $job" -and $_ -match 'headless'}) -or (nvidia-smi | Select-String 'blender.exe')){throw 'gpu busy'}
if(!(Get-Content ../standby/WORKING-ON.md | Select-String "Codex job $job.*TIMING")){throw 'missing timing claim'}
if(netstat -ano -p tcp | Select-String ':1878[79] .*LISTENING'){throw 'port busy'}
$rules=(netsh advfirewall firewall show rule name=all verbose) -join "`n"
if(!($rules -split '(?m)^Rule Name:' | Where-Object { $_ -match [regex]::Escape($exe) -and $_ -match 'Action:\s+Block' -and $_ -match 'Enabled:\s+Yes' -and $_ -match 'Profiles:.*Private' -and $_ -match 'Direction:\s+In' })){throw 'check OBS block rule'}
node roxy3d/tools/glfloor-prepare.mjs $rate
if($LASTEXITCODE){throw 'prepare failed'}
$opts=@('--portable','--collection',"A$job",'--profile',"A$job",'--minimize-to-tray','--disable-shutdown-check','--disable-missing-files-check','--websocket_ipv4_only','--remote-debugging-address=127.0.0.1','--remote-debugging-port=18789','--remote-allow-origins=http://127.0.0.1:18789','--disable-features=MediaRouter,DialMediaRouteProvider,CastMediaRouteProvider')
if($rate -eq 'unlimited'){$opts+=@('--disable-frame-rate-limit','--disable-gpu-vsync')}
$proc=Start-Process -FilePath $exe -WorkingDirectory "$root/bin/64bit" -ArgumentList $opts -WindowStyle Hidden -PassThru
$proc.Id
[IO.File]::WriteAllText("$root/obs.pid",[string]$proc.Id)
for($i=0;$i -lt 100;$i++){
  if($proc.HasExited){throw 'OBS startup failed'}
  try{
    $tabs=Invoke-RestMethod 'http://127.0.0.1:18789/json/list' -TimeoutSec 1
    if(@($tabs | Where-Object url -like 'http://127.0.0.1:18782/*.html?*').Count -eq 1){break}
  } catch {}
  Start-Sleep -Milliseconds 400
}
$tcp=netstat -ano -p tcp
foreach($port in 18789){
  if(!($tcp | Select-String (':'+$port+' .*LISTENING\s+'+$proc.Id+'\s*$'))){throw 'listener PID mismatch'}
}
if(!($tcp | Select-String '127.0.0.1:18789 .*LISTENING')){throw 'check CDP bind'}
Write-Output "A$job ready"
