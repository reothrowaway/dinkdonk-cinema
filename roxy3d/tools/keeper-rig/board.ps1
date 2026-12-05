param([string]$OutFile)
$ErrorActionPreference='Stop'
$root = Split-Path $OutFile
try {
 Register-WmiEvent -Query "SELECT * FROM Win32_ProcessStartTrace WHERE ProcessName='blender.exe'" -SourceIdentifier A24Blender | Out-Null
 $hasEvents=$true
}catch{$hasEvents=$false}
$seenBlender=@{}
function SampleBlender {
 $running=[Diagnostics.Process]::GetProcessesByName('blender')
 foreach($proc in $running){
  try {
   $started=([DateTimeOffset]$proc.StartTime).ToUnixTimeMilliseconds()
   if(!$seenBlender.ContainsKey($started)){
    $seenBlender[$started]=$true
    [IO.File]::AppendAllText((Join-Path $root 'blender-events.jsonl'),[string]$started+[char]10)
   }
  }finally{$proc.Dispose()}
 }
 return ($running.Length -gt 0)
}
$lastUsage = [DateTime]::MinValue
while ($true) {
 foreach($event in @(if($hasEvents){Get-Event -SourceIdentifier A24Blender -ErrorAction SilentlyContinue})){
  $started=[DateTimeOffset]::new([DateTime]::FromFileTimeUtc([long]$event.SourceEventArgs.NewEvent.TIME_CREATED)).ToUnixTimeMilliseconds()
  [IO.File]::AppendAllText((Join-Path $root 'blender-events.jsonl'),[string]$started+[char]10)
  Remove-Event -EventIdentifier $event.EventIdentifier
 }
 $values = (& nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits) -split ','
 if ($values.Count -eq 3) {
  $row = @{wall=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds();usedMiB=[int]$values[0];totalMiB=[int]$values[1];gpuPercent=[int]$values[2];freeBytes=[IO.DriveInfo]::new('C').AvailableFreeSpace}
  $row.blender=SampleBlender
  [IO.File]::AppendAllText($OutFile,(ConvertTo-Json $row -Compress)+[char]10)
  if ($row.freeBytes -lt 10000000000) {[IO.File]::WriteAllText((Join-Path $root 'disk-stop'),'Below 10 GB');break}
 }
 if(([DateTime]::UtcNow-$lastUsage).TotalMinutes -ge 5){
  $usage=(& bash roxy3d/tools/codex-usage.sh) -join ' '
  if($usage -match 'weekly used: ([\d.]+)%'){
   [IO.File]::AppendAllText((Join-Path $root 'usage-watch.log'),[DateTime]::UtcNow.ToString('o')+' weekly used: '+$Matches[1]+'%'+[char]10)
  }
  $lastUsage=[DateTime]::UtcNow
 }
 for($sample=0;$sample -lt 20;$sample++){Start-Sleep -Milliseconds 100;[void](SampleBlender)}
}
