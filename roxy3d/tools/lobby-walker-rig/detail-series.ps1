$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a23).Path
foreach($arm in 'A','B'){
    if(Test-Path "$out/details-$arm/observations.json"){continue}
    try{
        & "$out/open.ps1" $arm '30'
        node "$out/detail-pictures.mjs" $arm
        if($LASTEXITCODE){throw "Detail pictures failed on $arm"}
    }finally{& "$out/close.ps1" -Photo}
}
