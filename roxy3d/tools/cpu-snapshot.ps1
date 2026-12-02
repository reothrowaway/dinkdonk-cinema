# Snapshot the QA process group on demand. Thread and process times are scheduled
# CPU milliseconds from Windows, including native work outside Chromium traces.
param([int]$ObsId)
$ErrorActionPreference = 'Stop'
$obsPath = (Get-Process -Id $ObsId).Path
if (-not $obsPath -or -not $obsPath.EndsWith('\obs-portable\bin\64bit\obs64.exe', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Cannot verify the portable OBS executable for this PID'
}
$portable = (Get-Item -LiteralPath $obsPath).Directory.Parent.Parent.FullName + '\'
$raised = @{}
while ($null -ne ($line = [Console]::ReadLine())) {
    $rows = foreach ($proc in Get-Process -Name obs64,obs-browser-page -ErrorAction SilentlyContinue) {
        if ($proc.Id -ne $ObsId -and ($proc.ProcessName -ne 'obs-browser-page' -or
            -not $proc.Path -or -not $proc.Path.StartsWith($portable, [StringComparison]::OrdinalIgnoreCase))) { continue }
        $target = ($line -eq 'raise-obs' -and $proc.Id -eq $ObsId) -or
            ($line -eq 'raise-helpers' -and $proc.ProcessName -eq 'obs-browser-page')
        if ($target -and $proc.PriorityClass -eq 'Normal') {
            $proc.PriorityClass = 'AboveNormal'
            $raised[$proc.Id] = $proc.StartTime
        }
        if ($line -eq 'restore' -and $raised[$proc.Id] -eq $proc.StartTime -and $proc.PriorityClass -eq 'AboveNormal') {
            $proc.PriorityClass = 'Normal'
        }
        $threads = @{}
        foreach ($t in $proc.Threads) {
            try { $threads[[string]$t.Id] = $t.TotalProcessorTime.TotalMilliseconds } catch {}
        }
        [pscustomobject]@{ id=$proc.Id; name=$proc.ProcessName; cpu=$proc.TotalProcessorTime.TotalMilliseconds; threads=$threads; priority=[string]$proc.PriorityClass; rss=$proc.WorkingSet64 }
    }
    [Console]::WriteLine((ConvertTo-Json -InputObject @($rows) -Depth 4 -Compress))
}
