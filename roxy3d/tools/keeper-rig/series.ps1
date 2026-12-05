param([ValidateSet('30','60','unlimited','real30','realunlimited')][string]$Leg,[int]$First,[int]$Last)
$ErrorActionPreference='Stop'
$out=(Resolve-Path 'roxy3d/qa-night/a24').Path
$order=@('A','B','B','A')
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
for($index=$First;$index -le $Last;$index++){
    $arm=$order[($index-1)%4]
    $label='{0}-{1:d2}-{2}' -f $Leg,$index,$arm
    $real=$Leg.StartsWith('real')
    if((Test-Path "$out/$label.json") -and (!$real -or (Test-Path "$out/$label.film.json"))){continue}
    if((Test-Path "$out/disk-stop") -or [IO.DriveInfo]::new('C').AvailableFreeSpace -lt 10000000000){throw 'Disk stop'}
    if($real){
        $vlcId=[int](Get-Content "$out/vlc.pid")
        $vlc=@(Get-Process vlc -ErrorAction SilentlyContinue)
        if($vlc.Count -ne 1 -or $vlc[0].Id -ne $vlcId){throw 'VLC identity changed'}
    }elseif(Get-Process vlc -ErrorAction SilentlyContinue){throw 'VLC open on the quiet rig'}
    if(Test-Path "$out/$label.json"){throw "Recording validation pending: $label"}
    try {
        & "$out/open.ps1" $arm ($Leg -replace '^real','')
        node "$out/block.mjs" $arm $Leg $label
        if($LASTEXITCODE){throw "Block failed: $label"}
        if($real){
            & $py "$out/check-record.py" $label '32'
            if($LASTEXITCODE){throw "Recording validation failed: $label"}
        }
    }finally{& "$out/close.ps1"}
}
