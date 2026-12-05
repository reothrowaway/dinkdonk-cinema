param([Parameter(Mandatory)][string]$Movie)
$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a23).Path
if(Get-Process obs64,obs32,vlc -ErrorAction SilentlyContinue){throw 'Owner OBS or VLC already open'}
$film=(Get-Item -LiteralPath $Movie).FullName
$private=Join-Path $out 'vlc'
$pref=Join-Path $env:APPDATA 'vlc/vlcrc'
if(Test-Path "$private/original"){
    if((Get-FileHash "$private/original").Hash -ne (Get-FileHash $pref).Hash){throw 'The VLC preferences changed between attempts'}
}else{
    New-Item $private -ItemType Directory -Force | Out-Null
    Copy-Item -LiteralPath $pref -Destination "$private/original"
}
Copy-Item -LiteralPath $pref -Destination "$private/vlcrc"
$qtPref=Join-Path $env:APPDATA 'vlc/vlc-qt-interface.ini'
if((Test-Path -LiteralPath $qtPref) -and !(Test-Path "$private/original-qt.ini")){Copy-Item -LiteralPath $qtPref -Destination "$private/original-qt.ini"}
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
& $py "$out/real-profile.py"
if($LASTEXITCODE){throw 'Recording profile setup failed'}
$ff=(Get-Item '../standby-obs33/roxy3d/qa-night/a22/ffmpeg-qa.exe').FullName
& $py -c "import re,subprocess,sys; p=subprocess.run([sys.argv[1],'-nostdin','-hide_banner','-i',sys.argv[2]],capture_output=True); assert re.search(rb'Video: hevc[^\r\n]*3840x2160',p.stderr), 'Expected 4K HEVC input'" $ff $film
if($LASTEXITCODE){throw 'Expected 4K HEVC input'}
if(Get-Process obs64,obs32,vlc -ErrorAction SilentlyContinue){throw 'An application was opened during setup'}
$vlc="$env:ProgramFiles/VideoLAN/VLC/vlc.exe"
$vlcArgs=@('--config',('"'+$private+'/vlcrc"'),'--no-one-instance','--loop','--gain=0','--no-volume-save','--no-qt-recentplay','--no-qt-updates-notif','--avcodec-hw=d3d11va','--extraintf=','--http-host=127.0.0.1','--http-port=18786',('"'+$film+'"'))
$vlcArgs=@('--verbose=2','--file-logging',('--logfile="'+$private+'/playback.log"'))+$vlcArgs
$normalAppData=$env:APPDATA
try{
    $env:APPDATA=$private
    $p=Start-Process -FilePath $vlc -ArgumentList $vlcArgs -WindowStyle Hidden -PassThru
}finally{$env:APPDATA=$normalAppData}
[IO.File]::WriteAllText("$out/vlc.pid",[string]$p.Id)
$edge="${env:ProgramFiles(x86)}/Microsoft/Edge/Application/msedge.exe"
$p=Start-Process -FilePath $edge -ArgumentList @('--headless=new','--disable-background-networking','--enable-gpu-rasterization','--remote-debugging-address=127.0.0.1','--remote-debugging-port=18784',('--user-data-dir="'+$out+'/chat"'),'https://www.destiny.gg/embed/chat') -WindowStyle Hidden -PassThru
[IO.File]::WriteAllText("$out/chat.pid",[string]$p.Id)
$guard=(Resolve-Path "$out/recguard.mjs").Path
try{
    $env:A23_PRIVATE=$out
    $p=Start-Process -FilePath node -ArgumentList @(('"'+$guard+'"'),('"'+$out+'/guard-shots"'),'10','4','25') -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/guard.out" -RedirectStandardError "$out/guard.err"
}finally{$env:APPDATA=$normalAppData}
[IO.File]::WriteAllText("$out/guard.pid",[string]$p.Id)
node "$out/chat-check.mjs"
if($LASTEXITCODE){throw 'Isolated DGG chat browser did not load'}
