// node recguard.mjs <shots dir> [minFreeGB=15] [maxFileGB=4] [maxMinutes=25]   (2 Dec 2026, Claude)
// Watchdog for the private portable OBS recording rig. Every 10 s it checks free
// space on C: and the recording OBS reports; it sends StopRecord (never anything else) when free space falls under
// minFreeGB, the recording file passes maxFileGB, or one recording runs longer than maxMinutes. Every 60 s it saves
// OBS's program output as a JPEG into <shots dir> for visual checking. It reads
// the temporary credential from the job directory and never logs it.
import { readFileSync, writeFileSync, statSync, mkdirSync } from 'node:fs';
import { execSync } from 'node:child_process';
import { createHash } from 'node:crypto';
const [dir, minFree = '15', maxFile = '4', maxMin = '25'] = process.argv.slice(2);
mkdirSync(dir, { recursive: true });
const cfg={server_port:18787,server_password:readFileSync(process.env.A23_PRIVATE+'/auth.tmp','utf8')};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (s) => console.log(`${new Date().toTimeString().slice(0, 8)} ${s}`);
const freeGB = () => { try { return +execSync('powershell -NoProfile -Command "[math]::Round((Get-PSDrive C).Free/1GB,1)"').toString().trim(); } catch { return NaN; } };
async function connect() {
  const ws = new WebSocket(`ws://127.0.0.1:${cfg.server_port}`,'obswebsocket.json');
  let id = 0; const pend = new Map(); let ready, fail;
  const ok = new Promise((r, j) => { ready = r; fail = j; setTimeout(() => j(new Error('connect timed out')), 8000); });
  ws.addEventListener('error', () => fail(new Error('no OBS')));
  ws.addEventListener('close', () => { fail(new Error('closed')); for (const r of pend.values()) r({}); pend.clear(); });
  ws.addEventListener('message', (e) => {
    const m = JSON.parse(e.data);
    if (m.op === 0) {
      const d = { rpcVersion: 1 };
      if (m.d.authentication) { const { challenge, salt } = m.d.authentication;
        const secret = createHash('sha256').update(cfg.server_password + salt).digest('base64');
        d.authentication = createHash('sha256').update(secret + challenge).digest('base64'); }
      ws.send(JSON.stringify({ op: 1, d }));
    } else if (m.op === 2) ready();
    else if (m.op === 7 && pend.has(m.d.requestId)) { pend.get(m.d.requestId)(m.d); pend.delete(m.d.requestId); }
  });
  await ok;
  const req = (t, d = {}) => new Promise((r, j) => { const i = String(++id);
    const to = setTimeout(() => { pend.delete(i); j(new Error(`${t} timed out`)); }, 8000);
    pend.set(i, (v) => { clearTimeout(to); r(v); }); ws.send(JSON.stringify({ op: 6, d: { requestType: t, requestId: i, requestData: d } })); });
  return { ws, req };
}
let obs = null, recSince = 0, lastShot = 0, bytes0 = 0; // OBS 32 carries outputBytes over between recordings: measure from each start
for (;;) {
  try {
    if (!obs) { obs = await connect(); log('connected to OBS'); obs.ws.addEventListener('close', () => { obs = null; log('OBS closed'); }); }
    const st = (await obs.req('GetRecordStatus')).responseData || {};
    const free = freeGB();
    if (st.outputActive) {
      if (!recSince) { recSince = Date.now(); bytes0 = st.outputDuration > 15000 ? 0 : (st.outputBytes || 0); }
      const path = (await obs.req('GetRecordDirectory')).responseData?.recordDirectory;
      const mins = (Date.now() - recSince) / 60000, gb = Math.max(0, (st.outputBytes || 0) - bytes0) / 1e9;
      let why = '';
      if (free < +minFree) why = `free space ${free} GB < ${minFree}`;
      else if (gb > +maxFile) why = `recording ${gb.toFixed(2)} GB > ${maxFile}`;
      else if (mins > +maxMin) why = `recording ${mins.toFixed(1)} min > ${maxMin}`;
      if (why) { await obs.req('StopRecord'); log(`STOPPED RECORDING: ${why}`); recSince = 0; }
      else log(`recording ${st.outputTimecode} ${gb.toFixed(2)} GB, C: free ${free} GB${path ? '' : ''}`);
    } else { recSince = 0; log(`not recording, C: free ${free} GB`); }
    if (Date.now() - lastShot > 60000) {
      lastShot = Date.now();
      const sc = (await obs.req('GetCurrentProgramScene')).responseData?.currentProgramSceneName;
      const r = (await obs.req('GetSourceScreenshot', { sourceName: sc, imageFormat: 'jpg', imageWidth: 1280, imageCompressionQuality: 80 })).responseData;
      if (r?.imageData) { const f = `${dir}/obs-${new Date().toISOString().slice(11, 19).replace(/:/g, '')}.jpg`; writeFileSync(f, Buffer.from(r.imageData.split(',')[1], 'base64')); writeFileSync(`${dir}/latest.txt`, `${f}\n${sc}\n`); log(`screenshot ${f} (${sc})`); }
    }
  } catch (e) { if (obs) { log(`error ${e.message}`); try { obs.ws.close(); } catch {} } obs = null; }
  await sleep(10000);
}
