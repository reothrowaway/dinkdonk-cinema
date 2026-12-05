param([Parameter(Mandatory)][string]$OutputFile)
$ErrorActionPreference='Stop'
$adapter=@(Get-ChildItem 'HKLM:/SOFTWARE/Microsoft/DirectX' | ForEach-Object {
    Get-ItemProperty -LiteralPath $_.PSPath
} | Where-Object Description -like 'NVIDIA GeForce RTX 3050*')
if($adapter.Count -ne 1){throw 'Expected one NVIDIA RTX 3050'}
$luid='luid_0x{0:x8}_0x{1:x8}_' -f ($adapter[0].AdapterLuid -shr 32), ($adapter[0].AdapterLuid -band 0xffffffffL)
$counters='\GPU Engine(*)\Utilization Percentage','\GPU Process Memory(*)\Dedicated Usage'
while($true){
    $names=@{}
    $tracked=@(Get-CimInstance Win32_Process -Filter "Name='obs64.exe' OR Name='obs-browser-page.exe' OR Name='vlc.exe' OR Name='msedge.exe'")
    $edgeIds=@()
    $pidPath=Join-Path (Split-Path -Parent $OutputFile) 'chat.pid'
    if(Test-Path -LiteralPath $pidPath){
        $edgeId=[int](Get-Content -LiteralPath $pidPath)
        if($tracked | Where-Object {$_.ProcessId -eq $edgeId -and $_.Name -eq 'msedge.exe' -and $_.CommandLine -match 'a24[/\\]chat'}){
            $edgeIds=@($edgeId)
            do{
                $before=$edgeIds.Count
                $edgeIds+=@($tracked | Where-Object {$_.Name -eq 'msedge.exe' -and $_.ParentProcessId -in $edgeIds -and $_.ProcessId -notin $edgeIds} | Select-Object -ExpandProperty ProcessId)
            }while($edgeIds.Count -gt $before)
        }
    }
    foreach($p in $tracked){
        $role=$p.Name
        if($p.Name -eq 'msedge.exe'){
            if($p.ProcessId -notin $edgeIds){continue}
            $role='chat-browser'
            if($p.CommandLine -match '--type=([^"\s]+)'){$role='chat-'+$Matches[1]}
        }
        if($p.Name -eq 'obs-browser-page.exe' -and $p.CommandLine -match '--type=([^"\s]+)'){$role=$Matches[1]}
        $names[[int]$p.ProcessId]=$role
    }
    Get-Counter $counters -SampleInterval 1 -MaxSamples 18 -ErrorAction SilentlyContinue | ForEach-Object {
        $rows=@{}
        $engine3D=@{}
        foreach($p in Get-Process -Name obs64,obs-browser-page,vlc,msedge -ErrorAction SilentlyContinue){
            if($names.ContainsKey($p.Id)){$rows[$p.Id]=@{role=$names[$p.Id];cpu=$p.CPU;engines=@{}}}
        }
        foreach($sample in $_.CounterSamples){
            if($sample.Status -gt 1 -or $sample.InstanceName -notmatch "^pid_(\d+)_${luid}"){continue}
            $idSample=[int]$Matches[1]
            if($sample.InstanceName -match '_eng_(\d+)_engtype_3d$'){$engine3D[$Matches[1]]+=$sample.CookedValue}
            if(!$rows.ContainsKey($idSample)){continue}
            if($sample.Path.EndsWith('\dedicated usage')){$rows[$idSample].MiB=$sample.CookedValue/1MB}
            elseif($sample.InstanceName -match '_engtype_(.+)$'){$rows[$idSample].engines[$Matches[1]]+=$sample.CookedValue}
        }
        $result=[ordered]@{}
        foreach($key in $rows.Keys){$result[[string]$key]=$rows[$key]}
        $entry=@{wall=([DateTimeOffset]$_.Timestamp).ToUnixTimeMilliseconds();processes=$result}
        if($engine3D.Count){$entry.rtx3d=($engine3D.Values | Measure-Object -Maximum).Maximum}
        [IO.File]::AppendAllText($OutputFile,(ConvertTo-Json $entry -Depth 6 -Compress)+[char]10)
    }
}
