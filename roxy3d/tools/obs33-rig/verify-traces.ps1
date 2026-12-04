$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a22).Path
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
foreach($arm in @('32','33')){
    foreach($mode in @('real30','realunlimited')){
        $stem="trace-$arm-$mode"
        $verified=$false
        foreach($pass in @('','-checked','-short')){
            $label="$stem$pass"
            if(!(Test-Path "$out/$label.film.json") -and $pass){
                try {
                    & "$out/obs-cycle.ps1" open $arm $mode
                    Start-Sleep -Seconds 12
                    $env:A22_TRACE_PASS=$pass
                    node roxy3d/tools/obs33-trace.mjs $arm $mode
                    if($LASTEXITCODE){throw "Trace failed: $label"}
                    & $py "$out/check-record.py" $label $arm
                    if($LASTEXITCODE){throw "Recording check failed: $label"}
                }finally{
                    Remove-Item Env:A22_TRACE_PASS -ErrorAction SilentlyContinue
                    & "$out/obs-cycle.ps1" close $arm $mode
                }
            }
            if(!(Test-Path "$out/$label.film.json")){continue}
            $null=& $py "$out/trace-check.py" "$out/$label"
            if($LASTEXITCODE -eq 0){
                [IO.File]::WriteAllText("$out/$stem.selected.txt",$label)
                $verified=$true
                break
            }
        }
        if(!$verified){throw "No complete trace windows for $stem"}
    }
}
