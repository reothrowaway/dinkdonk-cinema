param(
    [Parameter(Mandatory)][string]$RunDirectory,
    [Parameter(Mandatory)][string]$Movie
)
$ErrorActionPreference = 'Stop'
$run = (Resolve-Path -LiteralPath $RunDirectory).Path
$film = (Get-Item -LiteralPath $Movie).FullName
$config = (Get-Item -LiteralPath (Join-Path $run 'vlcrc')).FullName
$pidFile = Join-Path $run 'vlc.pid'
$old = [int](Get-Content -LiteralPath $pidFile)
$instance = Get-CimInstance Win32_Process -Filter "ProcessId=$old"
if ($instance -and ($instance.Name -ne 'vlc.exe' -or !$instance.CommandLine.Contains($config))) {
    throw 'The VLC process is not using the private QA configuration'
}
$others = @(Get-Process vlc -ErrorAction SilentlyContinue | Where-Object Id -ne $old)
if ($others.Count) { throw 'Another VLC instance is open' }
if ($instance) {
    Stop-Process -Id $old
    for ($i=0; $i -lt 32 -and (Get-Process -Id $old -ErrorAction SilentlyContinue); $i++) {
        Start-Sleep -Milliseconds 250
    }
}
if (Get-Process vlc -ErrorAction SilentlyContinue) { throw 'VLC is still open' }
$exe = Join-Path $env:ProgramFiles 'VideoLAN/VLC/vlc.exe'
$options = @('--config',('"' + $config + '"'),'--no-one-instance','--loop','--gain=0',
    '--no-volume-save','--no-qt-recentplay','--no-qt-updates-notif','--avcodec-hw=d3d11va',('"' + $film + '"'))
$player = Start-Process -FilePath $exe -ArgumentList $options -PassThru
[IO.File]::WriteAllText($pidFile,[string]$player.Id)
Start-Sleep -Seconds 3
if ($player.HasExited) { throw 'VLC exited during startup' }
Write-Output ("QA VLC PID " + $player.Id)
