$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a22).Path
if(Get-Process obs64,obs32 -ErrorAction SilentlyContinue){throw 'Close the QA OBS by PID before teardown'}
function StopTracked([string]$tag,[string]$exe,[string]$marker){
    $file="$out/$tag.pid"
    if(!(Test-Path $file)){return}
    $tracked=[int](Get-Content $file)
    $p=Get-CimInstance Win32_Process -Filter "ProcessId=$tracked"
    if(!$p){return}
    if($p.Name -ne $exe -or !$p.CommandLine.Contains($marker)){throw "PID mismatch for $tag"}
    Stop-Process -Id $tracked
    Wait-Process -Id $tracked -Timeout 10 -ErrorAction SilentlyContinue
}
StopTracked 'guard' 'node.exe' 'recguard.mjs'
if(Test-Path "$out/chat.pid"){
    $edgeId=[int](Get-Content "$out/chat.pid")
    $edge=Get-CimInstance Win32_Process -Filter "ProcessId=$edgeId"
    if($edge){
        if($edge.Name -ne 'msedge.exe' -or !$edge.CommandLine.Contains("$out/chat")){throw 'Wrong Edge profile'}
        node --input-type=module -e "import {rpc} from './roxy3d/tools/walker-audit-cdp.mjs';const v=await(await fetch('http://127.0.0.1:18784/json/version')).json();const c=await rpc(v.webSocketDebuggerUrl);await c.call('Browser.close').catch(()=>{});c.close()"
        Wait-Process -Id $edgeId -Timeout 15 -ErrorAction SilentlyContinue
    }
}
StopTracked 'vlc' 'vlc.exe' (Join-Path $out 'vlc')
if(Test-Path "$out/vlc/original"){
    $pref=Join-Path $env:APPDATA 'vlc/vlcrc'
    if((Get-FileHash "$out/vlc/original").Hash -ne (Get-FileHash -LiteralPath $pref).Hash){
        if(Get-Process vlc -ErrorAction SilentlyContinue){throw 'Another VLC is open'}
        Copy-Item -LiteralPath "$out/vlc/original" -Destination $pref -Force
    }
    if((Get-FileHash "$out/vlc/original").Hash -ne (Get-FileHash -LiteralPath $pref).Hash){throw 'VLC preference restore mismatch'}
}
if(Test-Path "$out/vlc/original-qt.ini"){
    $qtPref=Join-Path $env:APPDATA 'vlc/vlc-qt-interface.ini'
    if((Get-FileHash "$out/vlc/original-qt.ini").Hash -ne (Get-FileHash -LiteralPath $qtPref).Hash){
        if(Get-Process vlc -ErrorAction SilentlyContinue){throw 'Another VLC is open'}
        Copy-Item -LiteralPath "$out/vlc/original-qt.ini" -Destination $qtPref -Force
    }
    if((Get-FileHash "$out/vlc/original-qt.ini").Hash -ne (Get-FileHash -LiteralPath $qtPref).Hash){throw 'VLC Qt preference restore mismatch'}
}
