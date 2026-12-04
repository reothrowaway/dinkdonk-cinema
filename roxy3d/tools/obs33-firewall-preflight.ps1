# Read-only inventory for the English-language Windows QA host.
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $PortableRoot
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $PortableRoot).Path
$obs = Get-Item -LiteralPath (Join-Path $root 'bin/64bit/obs64.exe')
$browser = Get-Item -LiteralPath (Join-Path $root 'core/obs-browser/obs-browser-page.exe')
$websocket = Get-Item -LiteralPath (Join-Path $root 'core/obs-websocket/obs-websocket.dll')
$profile = netsh advfirewall show currentprofile
if ($LASTEXITCODE -ne 0 -or !($profile -match '^InboundUserNotification\s+')) {
    throw 'Unable to read the current firewall profile and notification policy.'
}
$profile | Select-String 'Profile Settings:|^State\s+|^Firewall Policy\s+|^InboundUserNotification\s+' |
    ForEach-Object Line

$inventory = (netsh advfirewall firewall show rule name=all verbose) -join "`n"
if ($LASTEXITCODE -ne 0 -or $inventory -notmatch '(?m)^Program:\s+') {
    throw 'Unable to read program rules from the firewall inventory.'
}
$rules = $inventory -split '(?m)^Rule Name:'
foreach ($program in @($obs, $browser)) {
    $pattern = '(?im)^Program:[ \t]+' + [regex]::Escape($program.FullName) + '[ \t]*\r?$'
    $matchesForProgram = @($rules | Where-Object { $_ -match $pattern })
    Write-Output ("{0} {1}, exact-path rules: {2}" -f $program.Name, $program.VersionInfo.FileVersion, $matchesForProgram.Count)
    foreach ($rule in $matchesForProgram) {
        ($rule -split "`n") | Select-String '^(Enabled|Direction|Profiles|Action|Protocol|LocalPort):' |
            ForEach-Object Line
    }
}
Write-Output ("obs-websocket.dll SHA-256: " + (Get-FileHash -LiteralPath $websocket.FullName).Hash)
