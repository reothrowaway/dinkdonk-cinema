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
        $visitStart=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
        node "$out/block.mjs" $arm $Leg $label
        if($LASTEXITCODE){throw "Block failed: $label"}
        if($real){
            & $py "$out/check-record.py" $label '32'
            if($LASTEXITCODE){throw "Recording validation failed: $label"}
        }
        Start-Sleep -Seconds 3
        $visit=Get-Content "$out/$label.json" -Raw | ConvertFrom-Json
        $samples=@(Get-Content "$out/board.jsonl" -Tail 1500 | ForEach-Object {$_ | ConvertFrom-Json} | Where-Object {$_.wall -ge $visitStart -and $_.wall -le $visit.end})
        if(!$samples.Count -or $null -eq $samples[-1].blender -or $samples[-1].wall -lt $visit.end-10000){throw "Missing GPU overlap evidence for $label"}
        $starts=@(if(Test-Path "$out/blender-events.jsonl"){Get-Content "$out/blender-events.jsonl" | Where-Object {[long]$_ -ge $visitStart -and [long]$_ -le $visit.end}})
        $overlap=$starts.Count -gt 0 -or @($samples | Where-Object blender).Count -gt 0
        $record=@{label=$label;start=$visitStart;end=$visit.end;samples=$samples.Count;blenderOverlap=$overlap}
        [IO.File]::AppendAllText("$out/visit-gpu.jsonl",(ConvertTo-Json $record -Compress)+[char]10)
        if($overlap){
            $archive=New-Item -ItemType Directory -Path "$out/overlap-$label-$visitStart"
            foreach($f in Get-ChildItem -LiteralPath $out -File | Where-Object {$_.Name.StartsWith($label+'.') -or $_.Name.StartsWith($label+'-')}){Move-Item -LiteralPath $f.FullName -Destination $archive.FullName}
            if($real){
                $journal=[IO.File]::ReadAllLines("$out/recordings.jsonl")
                [IO.File]::WriteAllLines("$out/recordings.jsonl",[string[]]@($journal | Where-Object {($_|ConvertFrom-Json).label -ne $label}))
            }
            $index--
        }
    }finally{& "$out/close.ps1"}
}
