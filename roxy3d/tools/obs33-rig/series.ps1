param([string]$Mode,[int]$First=1,[int]$Last=16)
$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a22).Path
$order=@('32','33','33','32')
if($Mode -eq 'realunlimited' -and $First -eq 1){& "$out/verify-traces.ps1"}
for($index=$First;$index -le $Last;$index++){
    $arm=$order[($index-1)%4]
    $label='{0}-{1:d2}-{2}' -f $Mode,$index,$arm
    if(Test-Path "$out/$label.json"){continue}
    $stress=$null
    try {
        & "$out/obs-cycle.ps1" open $arm $Mode
        if($Mode -like 'real*'){
            $vlcId=[int](Get-Content "$out/vlc.pid")
            $vlc=@(Get-Process vlc -ErrorAction SilentlyContinue)
            if($vlc.Count -ne 1 -or $vlc[0].Id -ne $vlcId){throw 'QA VLC identity changed'}
            Start-Sleep -Seconds 12
        }
        if($Mode -eq 'stress'){
            $load=(Resolve-Path ../standby-cpu/roxy3d/tools/cpu-stress.mjs).Path
            $stress=Start-Process -FilePath node -ArgumentList ('"'+$load+'"') -WindowStyle Hidden -PassThru
            $stressStart=[DateTime]::UtcNow
            [IO.File]::WriteAllText("$out/stress.pid",[string]$stress.Id)
        }
        node roxy3d/tools/obs33-block.mjs $arm $Mode $label
        if($LASTEXITCODE){throw "Block failed: $label"}
        if($stress){
            $stress.Refresh()
            if($stress.HasExited){throw "CPU stress helper exited during $label"}
            $seconds=([DateTime]::UtcNow-$stressStart).TotalSeconds
            $cores=[Environment]::ProcessorCount
            $sample=@{logicalProcessors=$cores;seconds=$seconds;cpuSeconds=$stress.CPU;machinePercent=100*$stress.CPU/($seconds*$cores)}
            [IO.File]::WriteAllText("$out/$label.load.json",(ConvertTo-Json $sample -Compress))
        }
        if($Mode -like 'real*'){
            $py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
            & $py "$out/check-record.py" $label $arm
            if($LASTEXITCODE){throw "Recording validation failed: $label"}
        }
    }finally{
        if($stress -and !$stress.HasExited){Stop-Process -Id $stress.Id}
        & "$out/obs-cycle.ps1" close $arm $Mode
    }
}
if($Mode -eq 'stress' -and $Last -eq 16){& "$out/budget.ps1"}
