param([ValidateSet('32','33')][string]$Arm)
$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a22).Path
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
foreach($mode in @('real30','realunlimited')){
    if((Test-Path "$out/trace-$Arm-$mode.film.json") -and ($mode -ne 'real30' -or (Test-Path "$out/pictures-$Arm/observations.json"))){continue}
    try{
        & "$out/obs-cycle.ps1" open $Arm $mode
        Start-Sleep -Seconds 12
        if(!(Test-Path "$out/trace-$Arm-$mode.film.json")){
            node roxy3d/tools/obs33-trace.mjs $Arm $mode
            if($LASTEXITCODE){throw 'Real-load trace failed'}
            & $py "$out/check-record.py" "trace-$Arm-$mode" $Arm
            if($LASTEXITCODE){throw 'Trace recording verification failed'}
        }
        if($mode -eq 'real30'){
            node "$out/pictures.mjs" $Arm
            if($LASTEXITCODE){throw 'Picture check failed'}
        }
    }finally{
        & "$out/obs-cycle.ps1" close $Arm $mode
    }
}
