# Run from the Brief 16 worktree with its isolated portable A16 collection active.
$ErrorActionPreference='Stop'
$out=(Resolve-Path roxy3d/qa-night/a16).Path
$binary="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$profile=Join-Path $out 'edge-profile'
if(Get-NetTCPConnection -LocalPort 18785 -State Listen -ErrorAction SilentlyContinue){throw '18785 busy'}
if(Get-Process blender -ErrorAction SilentlyContinue){throw 'GPU in use by Blender'}
$argsEdge=@('--headless=new','--enable-automation','--no-first-run','--no-default-browser-check','--ignore-gpu-blocklist',
    '--enable-gpu-rasterization','--disable-renderer-backgrounding','--autoplay-policy=no-user-gesture-required',
    '--hide-scrollbars','--disable-gpu-vsync','--disable-frame-rate-limit','--window-size=2560,1440',
    '--remote-debugging-port=18785',('--user-data-dir="'+$profile+'"'),'about:blank')
$edge=Start-Process -FilePath $binary -ArgumentList $argsEdge -WindowStyle Hidden -PassThru
$edgeStart=$edge.StartTime
$edge.Id | Set-Content (Join-Path $out 'edge.pid')
try {
    for($i=0;$i -lt 50;$i++){
        try {$version=Invoke-RestMethod http://127.0.0.1:18785/json/version;break}catch{Start-Sleep -Milliseconds 250}
    }
    if(-not $version.webSocketDebuggerUrl){throw 'Headless QA Edge did not start'}
    foreach($load in 'normal','stress'){
        $variants=if($load -eq 'normal'){@('base','matrix','hidden')}else{@('hidden','matrix','base')}
        foreach($v in $variants){
            node roxy3d/tools/cpu-research.mjs "ab-edge-$load-$v" edge $v bench
            if($LASTEXITCODE -ne 0){throw "Stopped at edge $load $v"}
        }
    }
} finally {
    # Ask only this private browser to exit, then check every PID it reported.
    @'
import { writeFileSync } from 'node:fs';

const version = await (await fetch('http://127.0.0.1:18785/json/version')).json();
const socket = new WebSocket(version.webSocketDebuggerUrl);
await new Promise((resolve, reject) => {
  socket.onopen = resolve;
  socket.onerror = reject;
});
let sequence = 0;
async function request(method) {
  const id = ++sequence;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error('Timed out waiting for ' + method)), 5000);
    socket.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      if (m.id !== id) return;
      clearTimeout(timer);
      if (m.error) reject(Error(m.error.message));
      else resolve(m.result);
    };
    socket.send(JSON.stringify({ id, method }));
  });
}
try {
  const args = (await request('Browser.getBrowserCommandLine')).arguments;
  if (!args.some(arg => arg.includes('qa-night') && arg.includes('edge-profile'))) {
    throw Error('Unexpected browser profile');
  }
  const { processInfo } = await request('SystemInfo.getProcessInfo');
  writeFileSync('roxy3d/qa-night/a16/edge-pids.json', JSON.stringify(processInfo.map(p => p.id)));
  await request('Browser.close');
} finally { socket.close(); }
'@ | node --input-type=module
    $edge.WaitForExit(10000) | Out-Null
    if(-not $edge.HasExited){$edge.Kill();$edge.WaitForExit(5000) | Out-Null}
    if(Test-Path (Join-Path $out 'edge-pids.json')){
        foreach($id16 in (Get-Content (Join-Path $out 'edge-pids.json') -Raw | ConvertFrom-Json)){
            $p=Get-Process -Id $id16 -ErrorAction SilentlyContinue
            if ($p -and $p.Path -eq $binary -and $p.StartTime -ge $edgeStart.AddSeconds(-1)) {
                Stop-Process -Id $id16 -ErrorAction Stop
            }
        }
    }
}
