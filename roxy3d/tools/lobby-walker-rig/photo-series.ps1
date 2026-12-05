$ErrorActionPreference='Stop'
$out=(Resolve-Path 'roxy3d/qa-night/a23').Path
if(Test-Path "$out/hitch-realunlimited-B-validation.film.json"){
    & "$out/real.ps1" -MatchTrace
}
foreach($arm in 'A','B'){
    if(!(Test-Path "$out/pictures-$arm/auditorium-fade-up.png")){try{
        & "$out/open.ps1" $arm '30'
        node "$out/pictures.mjs" $arm
        if($LASTEXITCODE){throw "Native program picture check failed on $arm"}
    }finally{& "$out/close.ps1" -Photo}}
    foreach($framing in 'wide','close'){
        $label='frozen-'+$arm.ToLowerInvariant()+'-'+$framing
        if(Test-Path "$out/$label/pose.json"){continue}
        try{
            & "$out/open.ps1" $arm '30'
            node roxy3d/tools/lobby-walker-freeze.mjs $framing $label
            if($LASTEXITCODE){throw "Frozen comparison failed on $label"}
        }finally{& "$out/close.ps1" -Photo}
    }
}
