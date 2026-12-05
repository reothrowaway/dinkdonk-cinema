$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a23).Path
$vlcPid=[int](Get-Content "$out/vlc.pid")
if((Get-Process vlc).Id -ne $vlcPid){throw 'VLC identity changed'}
$adapter=@(Get-ChildItem 'HKLM:/SOFTWARE/Microsoft/DirectX' | ForEach-Object {Get-ItemProperty -LiteralPath $_.PSPath} | Where-Object Description -like 'NVIDIA GeForce RTX 3050*')
if($adapter.Count -ne 1){throw 'Expected one NVIDIA adapter'}
$suffix='luid_0x{0:x8}_0x{1:x8}' -f ($adapter[0].AdapterLuid -shr 32), ($adapter[0].AdapterLuid -band 0xffffffffL)
$confirmed=0
for($attempt=0;$attempt -lt 15;$attempt++){
    $snapshot=@(Get-Counter '\GPU Engine(*)\Utilization Percentage' -ErrorAction SilentlyContinue)
    foreach($group in ($snapshot.CounterSamples | Where-Object {$_.InstanceName -match "^pid_${vlcPid}_" -and $_.Status -le 1} | Group-Object {($_.InstanceName -split '_phys_')[0]})){
        $decoder=@($group.Group | Where-Object InstanceName -like '*_engtype_videodecode')
        $peak=($decoder | Measure-Object CookedValue -Maximum).Maximum
        if($group.Name -eq "pid_${vlcPid}_$suffix" -and $peak -gt 0){$confirmed++}
        if($confirmed -ge 2){Write-Output "VLC hardware decode verified on the RTX adapter ($([math]::Round($peak,1))%).";return}
    }
    Start-Sleep -Seconds 4
}
throw 'VLC hardware decode was not measured on the NVIDIA adapter'
