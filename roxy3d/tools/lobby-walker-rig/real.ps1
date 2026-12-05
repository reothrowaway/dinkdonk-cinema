param([switch]$ProbeOnly,[switch]$MatchTrace)
$ErrorActionPreference='Stop'
$out=(Resolve-Path 'roxy3d/qa-night/a23').Path
if(Get-Process obs64,obs32,vlc -ErrorAction SilentlyContinue){throw 'Owner OBS or VLC already running'}
if([IO.DriveInfo]::new('C').AvailableFreeSpace -lt 10000000000){throw 'Disk stop'}
$matchesNeeded=@{}
$extraQuartet=$false
if($MatchTrace){
    $prior=Get-Content "$out/pairs.json" -Raw | ConvertFrom-Json
    $extraQuartet=$prior.realunlimited.matched.Count -lt 4 -and !(Test-Path "$out/realunlimited-12-A.film.json")
    foreach($leg in 'real30','realunlimited'){
        $a=(Get-Content "$out/hitch-$leg-A/return-cut-frames.json" -Raw | ConvertFrom-Json).walkers
        $b=(Get-Content "$out/hitch-$leg-B/return-cut-frames.json" -Raw | ConvertFrom-Json).walkers
        if([math]::Abs($a-$b)/$a -gt .15 -and !(Test-Path "$out/hitch-$leg-A-matched-validation.film.json")){$matchesNeeded[$leg]=$b}
    }
    if(!$matchesNeeded.Count -and !$extraQuartet){return}
}
try{
    & "$out/real-start.ps1" ([IO.File]::ReadAllText("$out/movie.private"))
    & "$out/probe-vlc.ps1"
    if($ProbeOnly){return}
    if($extraQuartet){& "$out/series.ps1" 'realunlimited' 9 12}
    foreach($leg in 'real30','realunlimited'){
        if($MatchTrace -and !$matchesNeeded.ContainsKey($leg)){continue}
        if(!$MatchTrace){& "$out/series.ps1" $leg 1 8}
        foreach($arm in 'A','B'){
            if($MatchTrace -and $arm -ne 'A'){continue}
            $run="hitch-$leg-$arm"
            $extra=@()
            if($MatchTrace){$run+='-matched';$extra=@('matched',[string]$matchesNeeded[$leg])}
            if(Test-Path "$out/$run-validation.film.json"){continue}
            if((Get-Content ../standby/WORKING-ON.md | Where-Object {$_ -notlike 'Astra job 23 |*' -and $_ -match 'TIMING|headless'}) -or ((nvidia-smi) -match 'blender\.exe')){throw 'GPU reservation conflict'}
            try{
                & "$out/open.ps1" $arm ($leg -replace '^real','')
                Start-Sleep -Seconds 12
                node "$out/hitches.mjs" $arm $leg @extra
                if($LASTEXITCODE){throw "Trace failed on $leg $arm"}
                $py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
                & $py "$out/check-record.py" "$run-validation" '32'
                if($LASTEXITCODE){throw "Trace recording validation failed on $leg $arm"}
            }finally{& "$out/close.ps1"}
        }
    }
}finally{
    & "$out/real-stop.ps1"
    foreach($arm in 'A','B'){
        $name="A23$arm"
        $saved=Join-Path "$out/pre-record" $name
        if(Test-Path "$saved/basic.ini"){
            $dst=(Resolve-Path "../standby/roxy3d/qa-night/obs-portable/config/obs-studio/basic/profiles/$name").Path
            Copy-Item -LiteralPath "$saved/basic.ini" -Destination "$dst/basic.ini" -Force
            Copy-Item -LiteralPath "$saved/scene.json" -Destination "$out/$name.json" -Force
        }
    }
}
