param([ValidateSet('open','close')][string]$Action,[ValidateSet('32','33')][string]$Arm,[string]$Mode='30')
$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a22).Path
$portable=if($Arm -eq '32'){'obs-portable'}else{'obs33-portable'}
$root=(Resolve-Path "../standby/roxy3d/qa-night/$portable").Path
$bin=Join-Path $root 'bin/64bit'
$exe=(Resolve-Path "$bin/obs64.exe").Path
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
if($Action -eq 'close'){
    $pidPath="$out/obs$Arm.pid"
    if(!(Test-Path $pidPath)){return}
    $obsId=[int](Get-Content $pidPath)
    $proc=Get-Process -Id $obsId -ErrorAction SilentlyContinue
    if(!$proc){return}
    if($proc.Path -ne $exe){throw 'Portable OBS PID belongs to another executable'}
    & $py "$out/close-qa.py" $obsId
    if($LASTEXITCODE){throw 'Could not close the verified QA collection'}
    if(!$proc.WaitForExit(30000)){throw 'QA OBS did not exit'}
    for($i=0;$i -lt 50;$i++){
        $helpers=@(Get-Process obs-browser-page -ErrorAction SilentlyContinue | Where-Object Path -like "$root\*")
        if(!$helpers.Count){return}
        Start-Sleep -Milliseconds 200
    }
    throw 'CEF processes remained after closing OBS'
}
if(Get-Process obs64,obs32 -ErrorAction SilentlyContinue){throw 'OBS already open'}
if([IO.DriveInfo]::new('C').AvailableFreeSpace -lt 10000000000){throw 'Disk stop'}
if($Mode -notlike 'real*' -and (Get-Process vlc -ErrorAction SilentlyContinue)){throw 'VLC open for quiet-rig measurement'}
if(!(Test-Path "$root/portable_mode.txt")){throw 'Missing portable marker'}
$profileText=(netsh advfirewall show currentprofile) -join "`n"
$profileMatch=[regex]::Match($profileText,'(?im)^(Domain|Private|Public) Profile Settings:')
if(!$profileMatch.Success){throw 'Unable to verify the active Windows firewall profile'}
$activeProfile=$profileMatch.Groups[1].Value
$firewall=(netsh advfirewall firewall show rule name=all verbose) -join "`n"
$exact='(?im)^Program:[ \t]+'+[regex]::Escape($exe)+'[ \t]*\r?$'
$covered=@($firewall -split '(?m)^Rule Name:' | Where-Object {
    $_ -match $exact -and $_ -match '(?im)^Enabled:\s+Yes\s*$' -and $_ -match '(?im)^Direction:\s+In\s*$' -and
    $_ -match '(?im)^Action:\s+Block\s*$' -and $_ -match "(?im)^Profiles:[^\r\n]*\b$activeProfile\b"
})
if(!$covered.Count){throw 'Portable OBS inbound block rule does not cover this profile'}
$sceneFile=Join-Path $root 'config/obs-studio/basic/scenes/A22.json'
# The owner copy carries optional personal Lua entries unrelated to the two scenes.
# Keep post-load script callbacks out of both QA applications.
$env:A22_SCENE=$sceneFile
$env:A22_MODE=$Mode
node -e "const fs=require('fs'),p=process.env.A22_SCENE,s=JSON.parse(fs.readFileSync(p)),mode=process.env.A22_MODE;if(s.name!=='A22')throw Error('wrong scene');delete s.modules['scripts-tool'];s.current_program_scene=s.current_scene='DinkDonk Cinema';for(const source of s.sources.filter(s=>s.id==='browser_source')){source.settings.fps_custom=mode!=='60';source.settings.fps=/unlimited|stress/.test(mode)?1000:mode==='60'?60:30}fs.writeFileSync(p,JSON.stringify(s));"
if($LASTEXITCODE){throw 'Scene preparation failed'}
$opts=@('--portable','--collection','A22','--profile','A22','--minimize-to-tray','--disable-shutdown-check','--disable-missing-files-check','--websocket_ipv4_only','--remote-debugging-address=127.0.0.1','--remote-debugging-port=18789','--remote-allow-origins=http://127.0.0.1:18789','--disable-features=MediaRouter,DialMediaRouteProvider,CastMediaRouteProvider')
if($Mode -match 'unlimited|stress'){$opts+=@('--disable-frame-rate-limit','--disable-gpu-vsync')}
if($env:A22_TILE_BUDGET -eq '1024'){$opts+='--force-gpu-mem-available-mb=1024'}
if($Arm -eq '33'){$env:OBS_PLUGINS_PATH="$out/plugins"}
$proc=Start-Process -FilePath $exe -WorkingDirectory $bin -WindowStyle Hidden -PassThru -ArgumentList $opts
[IO.File]::WriteAllText("$out/obs$Arm.pid",[string]$proc.Id)
for($i=0;$i -lt 120;$i++){
    if($proc.HasExited){throw "OBS $Arm quit at startup"}
    try {
        $tabs=Invoke-RestMethod 'http://127.0.0.1:18789/json/list' -TimeoutSec 1
        if(@($tabs | Where-Object url -like 'http://127.0.0.1:18780/*.html?*').Count -ge 2){break}
    }catch{}
    Start-Sleep -Milliseconds 300
}
$listeners=@(Get-NetTCPConnection -State Listen)
$cef=@(Get-Process obs-browser-page -ErrorAction SilentlyContinue | Where-Object Path -like "$root\*" | Select-Object -ExpandProperty Id)
if($listeners | Where-Object {$_.OwningProcess -in $cef -and $_.LocalAddress -notin @('127.0.0.1','::1')}){throw 'New non-loopback CEF listener'}
if(!($listeners | Where-Object {$_.OwningProcess -eq $proc.Id -and $_.LocalPort -eq 18789 -and $_.LocalAddress -eq '127.0.0.1'})){throw 'QA debugger ownership or binding mismatch'}
if(!($listeners | Where-Object {$_.OwningProcess -eq $proc.Id -and $_.LocalPort -eq 18787})){throw 'QA websocket ownership mismatch'}
Write-Output "OBS $Arm PID $($proc.Id), $Mode"
