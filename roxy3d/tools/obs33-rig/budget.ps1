$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a22).Path
$order=@('32','33','33','32')
$score=@{'32'=@{frames=0;ms=0};'33'=@{frames=0;ms=0}}
for($i=1;$i -le 4;$i++){
    $arm=$order[$i-1]
    $label='realunlimited-{0:d2}-{1}' -f $i,$arm
    $visit=Get-Content -Raw "$out/$label.json" | ConvertFrom-Json
    foreach($row in $visit.rows){
        $score[$arm].frames+=$row.frames
        $score[$arm].ms+=$row.ms
    }
}
$faster=if($score['33'].frames/$score['33'].ms -gt $score['32'].frames/$score['32'].ms){'33'}else{'32'}
$variants=@('default','1024','1024','default')
for($i=1;$i -le $variants.Count;$i++){
    $variant=$variants[$i-1]
    $label='budget-{0:d2}-{1}-{2}' -f $i,$variant,$faster
    if((Test-Path "$out/$label.json") -and (Test-Path "$out/$label.limit.json")){continue}
    try {
        $env:A22_TILE_BUDGET=$variant
        & "$out/obs-cycle.ps1" open $faster unlimited
        if(!(Test-Path "$out/$label.json")){
            node roxy3d/tools/obs33-block.mjs $faster unlimited $label
            if($LASTEXITCODE){throw "Tile-budget visit failed: $label"}
        }
        node roxy3d/tools/obs33-tile-limit.mjs $label
        if($LASTEXITCODE){throw "Chromium tile limit unverified: $label"}
    }finally{
        Remove-Item Env:A22_TILE_BUDGET -ErrorAction SilentlyContinue
        & "$out/obs-cycle.ps1" close $faster unlimited
    }
}
