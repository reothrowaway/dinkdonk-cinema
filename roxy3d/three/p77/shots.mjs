// Parity screenshots for the owner: regular rooms vs the 3D world, same server, same room, real chat.
// node shots.mjs <name> <path?query> [spots-json]   spots: [[label,x,y,z],...] (lobby director look, stage px)
import {chromium} from '../p1/node_modules/playwright-core/index.mjs';
import fs from 'node:fs';
const [name, path, spotsJson] = process.argv.slice(2);
const dir = import.meta.dirname + '/out/', base = 'http://127.0.0.1:18771';
fs.mkdirSync(dir, {recursive: true});
const sleep = t => new Promise(r => setTimeout(r, t));
const log = (...a) => { const s = JSON.stringify(a); fs.appendFileSync(dir + name + '.log', s + '\n'); console.log(s); };
const prof = import.meta.dirname + '/profile-' + name;
let ctx;
try {
  ctx = await chromium.launchPersistentContext(prof, {
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: false,
    viewport: {width: 1920, height: 1080}, deviceScaleFactor: 2, timeout: 60000,
    ignoreDefaultArgs: ['--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding'],
    args: ['--window-position=-32000,-32000', '--window-size=1920,1080', '--disable-background-mode'],
  });
  const p = ctx.pages()[0];
  p.on('pageerror', e => log('exception', e.message.slice(0, 160)));
  p.on('console', m => { if (m.type() === 'error' && !m.text().includes('f_decodeMap')) log('error', m.text().slice(0, 200)); });
  await p.goto(base + path, {waitUntil: 'load'});
  // wait for the loading card to go, then let chat fill the room
  const t0 = Date.now();
  while (Date.now() - t0 < 150000) {
    const up = await p.evaluate(() => { const c = document.getElementById('room-loading'); return !!c && getComputedStyle(c).display !== 'none' && getComputedStyle(c).opacity !== '0'; }).catch(() => true);
    if (!up) break;
    await sleep(1000);
  }
  log('revealed after', Math.round((Date.now() - t0) / 1000), 's');
  await sleep(45000);
  await p.screenshot({path: dir + name + '-wide.png'});
  log('wide');
  for (const [label, x, y, z] of JSON.parse(spotsJson || '[]')) {
    await p.evaluate(([x, y, z]) => window.__doors.look(x, y, z), [x, y, z]);
    await sleep(5000);
    await p.screenshot({path: dir + name + '-zoom-' + label + '.png'});
    log('zoom', label);
  }
} catch (e) { log('fail', String(e).slice(0, 300)); }
finally { await ctx?.close(); fs.rmSync(prof, {recursive: true, force: true}); }
