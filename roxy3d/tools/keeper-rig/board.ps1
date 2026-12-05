param([string]$OutFile)
$ErrorActionPreference='Stop'
$root = Split-Path $OutFile
while ($true) {
 $values = (& nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits) -split ','
 if ($values.Count -eq 3) {
  $row = @{wall=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds();usedMiB=[int]$values[0];totalMiB=[int]$values[1];gpuPercent=[int]$values[2];freeBytes=[IO.DriveInfo]::new('C').AvailableFreeSpace}
  [IO.File]::AppendAllText($OutFile,(ConvertTo-Json $row -Compress)+[char]10)
  if ($row.freeBytes -lt 10000000000) {[IO.File]::WriteAllText((Join-Path $root 'disk-stop'),'Below 10 GB');break}
 }
 Start-Sleep -Seconds 2
}