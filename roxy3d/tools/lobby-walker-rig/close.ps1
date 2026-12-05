param([switch]$Photo)
$ErrorActionPreference='Stop'
$out=(Resolve-Path 'roxy3d/qa-night/a23').Path
$idFile=Join-Path $out 'obs.pid'
if(!(Test-Path $idFile)){return}
$obsId=[int][IO.File]::ReadAllText($idFile)
$p=Get-Process -Id $obsId -ErrorAction SilentlyContinue
if(!$p){return}
$exe=(Resolve-Path '../standby/roxy3d/qa-night/obs-portable/bin/64bit/obs64.exe').Path
if($p.Path -ne $exe){throw 'Portable OBS PID mismatch'}
$py="$env:USERPROFILE/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
& $py "$out/close-qa.py" $obsId
if($LASTEXITCODE){throw 'The A23-specific close failed'}
if(!$p.WaitForExit(45000)){
    if(!$Photo){throw 'Portable OBS did not exit'}
    & "$out/finish-closed-obs.ps1" $obsId
}
$root=(Resolve-Path '../standby/roxy3d/qa-night/obs-portable').Path
for($i=0;$i -lt 50;$i++){
  if(!(Get-Process obs-browser-page -ErrorAction SilentlyContinue | Where-Object Path -like "$root\*")){return}
  Start-Sleep -Milliseconds 200
}
throw 'Portable CEF remained'
