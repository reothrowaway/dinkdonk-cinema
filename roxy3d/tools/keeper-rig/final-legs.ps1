$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a24).Path
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
function AssertDisk {
    if((Test-Path "$out/disk-stop") -or [IO.DriveInfo]::new('C').AvailableFreeSpace -lt 10000000000){throw 'Disk stop'}
}
function EnsurePairs([string]$Leg,[int]$Target,[int]$Last) {
    for($round=0;$round -le 3;$round++){
        AssertDisk
        & $py "$out/report.py"
        if($LASTEXITCODE){throw 'Report generation failed'}
        $pairs=& $py -c "import gzip,json,sys; print(len(json.load(gzip.open(sys.argv[1]))[sys.argv[2]]['pairs']))" "$out/counters.json.gz" $Leg
        if([int]$pairs -ge $Target){return}
        if($round -eq 3){Write-Output "$Leg has $pairs eligible pairs after three additional quartets";return}
        $first=$Last+1
        $Last+=4
        & "$out/series.ps1" $Leg $first $Last
    }
}
AssertDisk
foreach($last in '30-16-A','unlimited-16-A','60-04-A'){
    if(!(Test-Path "$out/$last.json")){throw "The quiet series has not completed $last"}
}
& "$out/series.ps1" 30 17 20
EnsurePairs '30' 8 20
EnsurePairs 'unlimited' 8 16
EnsurePairs '60' 1 4
if(Get-Process obs64,obs32,vlc -ErrorAction SilentlyContinue){throw 'Owner OBS or VLC is open'}
try {
    & "$out/open.ps1" B 30
    node "$out/bridge-lifecycle.mjs"
    if($LASTEXITCODE){throw 'Bridge lifecycle check failed'}
    node "$out/quiet-regressions.mjs"
    if($LASTEXITCODE){throw 'Late-wake or quiet video regression failed'}
    if(!(Test-Path "$out/behavior.json")){
        node "$out/behavior.mjs"
        if($LASTEXITCODE){throw 'Behavior check failed'}
    }
} finally {& "$out/close.ps1"}
AssertDisk
if(Get-Process obs64,obs32,vlc -ErrorAction SilentlyContinue){throw 'Owner OBS or VLC is open'}
try {
    & "$out/real-start.ps1" ([IO.File]::ReadAllText("$out/movie.private"))
    & "$out/probe-vlc.ps1"
    foreach($leg in 'real30','realunlimited'){
        & "$out/series.ps1" $leg 1 8
        EnsurePairs $leg 4 8
    }
} finally {
    & "$out/real-stop.ps1"
}
AssertDisk
& $py "$out/analyze-traces.py"
if($LASTEXITCODE){throw 'Trace analysis failed'}
& $py "$out/report.py"
if($LASTEXITCODE){throw 'Report generation failed'}
