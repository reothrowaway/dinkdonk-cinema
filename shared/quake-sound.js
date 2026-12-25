// The cataclysm's sound (queue 147, owner 25 Dec 2026: "the thing that's lacking rn, is ambient sound"). Two files, picked by the
// owner from Astra's drafts: quake-unfolds.mp3 (M2 "Steel under load", 100 s, cut to the event's own seconds) and quake-after.mp3
// (A1 and B2 together, 5:22), which takes over between 92 and 100 s and goes round until Repair. Both follow the server's clock
// (shared/cataclysm.js), so a screen that joins late is in the right place.
const FILES = { unfold: 'quake-unfolds.mp3', after: 'quake-after.mp3' };
const TAKE = 92, TAKEN = 100;   // the loop fades in while the first file fades itself out
const JOIN = 3;                 // seconds the loop's end and its beginning lie over each other
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

// now(): the event's moment or null · volume(): 0..1 · hidden(): nobody sees this page · film(): a film is on in the auditorium
export function quakeSound({ now, volume, hidden, film }) {
  const urls = {}, tried = {}, voices = {};
  let timer = 0, gain = 0, idle = 0, last = 0, blocked = false, again = 0;
  function load(name) {
    if (urls[name] || performance.now() < (tried[name] || 0)) return;
    tried[name] = Infinity;
    fetch(new URL(FILES[name], import.meta.url)).then(r => { if (!r.ok) throw new Error(r.status); return r.blob(); })
      .then(b => { urls[name] = URL.createObjectURL(new Blob([b], { type: 'audio/mpeg' })); })   // (from memory: it can start anywhere, on any server)
      .catch(e => { tried[name] = performance.now() + 5000; console.warn('[cataclysm] sound', e.message); });
  }
  function voice(id, file) {
    if (voices[id]) return voices[id];
    if (!urls[file]) { load(file); return null; }
    const el = new Audio(urls[file]); el.preload = 'auto'; el.volume = 0;
    return voices[id] = { el, soft: 0, starting: false };
  }
  // one player at `at` seconds, `level` loud; off by more than `loose` seconds it jumps, with a short fade; in between it is nudged
  function play(id, file, at, level, loose, dt) {
    const v = voice(id, file); if (!v) return;
    const el = v.el; v.used = true;
    if (el.readyState < 1 || at >= el.duration) return;
    if (el.paused) {
      if (v.starting || blocked && performance.now() < again) return;
      v.soft = 0; el.currentTime = at; el.volume = 0; v.starting = true;
      el.play().then(() => { blocked = false; }, e => { if (e.name === 'NotAllowedError') wait(); }).finally(() => { v.starting = false; });
      return;
    }
    if (!el.seeking) {
      const off = at - el.currentTime;
      if (Math.abs(off) > loose) { v.soft = 0; el.volume = 0; el.currentTime = at; return; }
      const rate = loose < 1 && Math.abs(off) > .04 ? 1 + clamp(off * .08, -.008, .008) : 1;
      if (el.playbackRate !== rate) el.playbackRate = rate;
      v.soft = Math.min(1, v.soft + dt / .25);
    }
    el.volume = clamp(level * gain * v.soft, 0, 1);
  }
  // A browser window plays no sound before the first click or key in it; OBS has no such rule. So: try again every second. (Listening
  // for the click missed those in the auditorium, which is a frame of its own, and then stayed silent for good: owner, 25 Dec 2026.)
  let hint = null;
  function wait() { blocked = true; again = performance.now() + 1000; }
  function tell(on) {   // only where it can help: a normal window that somebody looks at
    if (on === !!hint || on && window.obsstudio) return;
    if (!on) { hint.remove(); hint = null; return; }
    hint = document.createElement('div'); hint.textContent = '\u{1F507} Click anywhere for sound';
    hint.style.cssText = 'position:fixed;left:50%;bottom:72px;transform:translateX(-50%);z-index:99999;pointer-events:none;padding:8px 16px;border-radius:8px;background:rgba(10,8,14,.82);color:#f3e6cf;font:600 15px/1.2 system-ui,sans-serif';
    document.body.append(hint);
  }
  function step() {
    const t0 = performance.now(), dt = Math.min(1, (t0 - last) / 1000); last = t0;
    const m = now(), away = hidden(), over = !m || m.repair >= 0;
    if (away) gain = 0;
    else {
      const want = over ? 0 : volume() * (film() ? .65 : 1), most = dt / (over ? 1.1 : .8);   // (Repair: it goes with the light)
      gain += clamp(want - gain, -most, most);
    }
    for (const v of Object.values(voices)) v.used = false;
    if (m && !m.mended && (gain > 0 || !over && !away && volume() > 0)) {
      const t = m.t;
      if (t < TAKEN) play('unfold', 'unfold', t, 1, .2, dt);
      if (t > 45) load('after');
      const long = voices.after0?.el.duration || voices.after1?.el.duration || 322;
      if (t >= TAKE) {
        const round = long - JOIN, s = t - TAKE, k = Math.floor(s / round), at = s - k * round, x = Math.min(1, at / JOIN) * Math.PI / 2;
        const come = Math.sin(clamp((t - TAKE) / (TAKEN - TAKE), 0, 1) * Math.PI / 2);
        play('after' + k % 2, 'after', at, k ? Math.sin(x) : come, 1.5, dt);
        if (k && at < JOIN) play('after' + (k + 1) % 2, 'after', round + at, Math.cos(x), 1.5, dt);
      }
    }
    for (const v of Object.values(voices)) if (!v.used && !v.el.paused) { v.el.volume = 0; v.el.pause(); }
    tell(blocked && !over && !away && volume() > 0);
    idle = m ? 0 : idle + dt;
    if (idle > 4) {   // it is over: nothing runs and nothing is kept until the next one
      clearInterval(timer); timer = 0; gain = 0;
      for (const id of Object.keys(voices)) { voices[id].el.removeAttribute('src'); delete voices[id]; }
      for (const f of Object.keys(urls)) { URL.revokeObjectURL(urls[f]); delete urls[f]; delete tried[f]; }
    }
  }
  return {
    // the event began, changed or was heard of
    wake() { idle = 0; if (volume() > 0) load('unfold'); if (!timer) { last = performance.now(); timer = setInterval(step, 50); } },
    state: () => ({ running: !!timer, blocked, gain: +gain.toFixed(3), voices: Object.fromEntries(Object.entries(voices).map(([k, v]) => [k, { at: +v.el.currentTime.toFixed(2), on: !v.el.paused, volume: +v.el.volume.toFixed(3), rate: v.el.playbackRate }])) }),
  };
}
