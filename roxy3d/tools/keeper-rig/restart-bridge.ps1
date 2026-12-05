$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a24).Path
$tracked=[int](Get-Content "$out/bridge.pid")
$p=Get-CimInstance Win32_Process -Filter "ProcessId=$tracked"
if($p.Name -ne 'node.exe' -or $p.CommandLine -notmatch 'a24[\\/]bridge\.cjs'){throw 'Bridge identity mismatch'}
Stop-Process -Id $tracked
Wait-Process -Id $tracked -ErrorAction SilentlyContinue
$stamp=[DateTime]::UtcNow.Ticks
$p=Start-Process -FilePath node -WorkingDirectory $PWD -ArgumentList 'roxy3d/qa-night/a24/bridge.cjs' -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/bridge-$stamp.out" -RedirectStandardError "$out/bridge-$stamp.err"
[IO.File]::WriteAllText("$out/bridge.pid",[string]$p.Id)