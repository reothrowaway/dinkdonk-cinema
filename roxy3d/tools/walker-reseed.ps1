# Restore the recorded real-chat room before an A20 block. Everyone leaves clears
# the authoritative roster, including audience members still visible on the page.
$ErrorActionPreference = 'Stop'
$out = (Resolve-Path 'roxy3d/qa-night/a20').Path
$private = (Get-Content "$out/private.txt" -Raw).Trim()
$pidFile = Join-Path $private 'server.pid'
$serverPid = [int](Get-Content $pidFile)
$process = Get-CimInstance Win32_Process -Filter "ProcessId=$serverPid"
$listener = @(Get-NetTCPConnection -LocalPort 18780 -State Listen)
if ($listener.Count -ne 1 -or $listener[0].OwningProcess -ne $serverPid -or
    $process.Name -ne 'node.exe' -or $process.CommandLine -notmatch 'standby-server\.js') {
    throw 'The A20 server PID and listener must match before restoring the QA seed'
}
Stop-Process -Id $serverPid -Force
Wait-Process -Id $serverPid -ErrorAction SilentlyContinue
Copy-Item -LiteralPath '../standby-perf60/cache/room-state-18773.json' -Destination 'cache/room-state-18780.json' -Force
$env:STANDBY_PORT = '18780'
$env:DGG_RELAY = '127.0.0.1:18781'
$server = Start-Process -FilePath node -ArgumentList 'standby-server.js' -WorkingDirectory $PWD -WindowStyle Hidden -PassThru -RedirectStandardOutput "$private/room.out" -RedirectStandardError "$private/room.err"
[IO.File]::WriteAllText($pidFile, [string]$server.Id)
for ($attempt = 0; $attempt -lt 35; $attempt++) {
    try {
        $room = Invoke-RestMethod 'http://127.0.0.1:18780/ctl/room-state' -TimeoutSec 2
        if ($room.auditorium.seated -ge 130) { return }
    } catch { }
    Start-Sleep -Milliseconds 200
}
throw 'The QA server did not restore its full-house seed'
