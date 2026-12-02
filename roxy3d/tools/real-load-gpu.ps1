param([Parameter(Mandatory)][string]$OutputFile)
$ErrorActionPreference = 'Stop'
$adapter = @(Get-ChildItem 'HKLM:/SOFTWARE/Microsoft/DirectX' | ForEach-Object {
    Get-ItemProperty -LiteralPath $_.PSPath
} | Where-Object Description -like 'NVIDIA GeForce RTX 3050*')
if ($adapter.Count -ne 1) { throw 'Expected one RTX 3050' }
$luid = 'luid_0x{0:x8}_0x{1:x8}_' -f ($adapter[0].AdapterLuid -shr 32), ($adapter[0].AdapterLuid -band 0xffffffffL)
$counters = '\GPU Process Memory(*)\Dedicated Usage','\GPU Engine(*)\Utilization Percentage'
while ($true) {
    # Re-expand wildcard instances as Edge/VLC processes start and stop.
    Get-Counter $counters -SampleInterval 2 -MaxSamples 5 -ErrorAction SilentlyContinue | ForEach-Object {
        $groups = @{}
        $byPid = @{}
        $names = @{}
        Get-Process -Name obs64,obs-browser-page,vlc,msedge -ErrorAction SilentlyContinue | ForEach-Object {
            $names[[int]$_.Id] = $_.ProcessName
        }
        foreach ($sample in $_.CounterSamples) {
            if ($sample.Status -gt 1 -or $sample.InstanceName -notmatch "^pid_(\d+)_${luid}") { continue }
            $processId = [int]$Matches[1]
            $group = $names[$processId]
            if (!$group) { continue }
            if (!$groups.ContainsKey($group)) { $groups[$group] = @{} }
            $values = $groups[$group]
            if ($sample.Path.EndsWith('\dedicated usage')) {
                $values['MiB'] += $sample.CookedValue / 1MB
                $byPid["$group/$processId"] = $sample.CookedValue / 1MB
            } elseif ($sample.InstanceName -match '_engtype_(.+)$') {
                $values[$Matches[1]] += $sample.CookedValue
            }
        }
        $entry = @{wall=([DateTimeOffset]$_.Timestamp).ToUnixTimeMilliseconds(); groups=$groups; dedicatedMiB=$byPid}
        [IO.File]::AppendAllText($OutputFile,(ConvertTo-Json $entry -Depth 4 -Compress) + [Environment]::NewLine)
    }
}
