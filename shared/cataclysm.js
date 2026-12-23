// The cataclysm (queue 140, owner 23 Dec 2026: "everything starts shaking, fissures open on the street ... swallow some
// cars, smoke and some lava ... lights start to flicker and go out, the emergency red lights come back on ... general panic").
// One clock for both rooms: the server keeps {at, repair} and every screen works out the moment from them, so a reload or a
// late screen joins at the right place. It stays wrecked until Repair (panel): the power dies for two seconds, everything is
// put back in the dark, and the lights return one section after the other.
export const TIMES = { jolt: 8, open: 18, opened: 27, flicker: 21, dark: 30, red: 31.2, near: 36, nearDone: 50, lava: 52, lavaDone: 74, calm: 92,
  // after Repair
  swap: 1.5, back: 2.4, whole: 7 };
export const JOLTS = [[8, 1, 3.4], [18, 1.15, 5], [30, .5, 1.6], [36, 1.1, 3.4], [41, .8, 2.4], [46.5, 1, 3], [55, .55, 2.6], [66, .45, 2.4], [80, .3, 2]];   // second, strength, length

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const ramp = (t, a, b) => { const x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x); };
const hash = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };

// Failing lights: at most about two dips a second, never a strobe.
function failing(t, section) {
  const from = TIMES.flicker + section * 1.7, end = TIMES.dark - [0, 1.6, .7, 2.6][section];
  if (t > 4.6 && t < 5.5) return 1 - .5 * Math.sin((t - 4.6) / .9 * Math.PI);   // one dip, long before anybody worries
  if (t < from) return t > TIMES.jolt && t < TIMES.jolt + 1.4 ? 1 - .45 * Math.sin((t - TIMES.jolt) / 1.4 * Math.PI) : 1;
  if (t >= end) return Math.max(0, 1 - (t - end) * 5) * .6;
  const step = Math.floor(t * 2.1 + section * 3.7), low = hash(step + section * 31) < .2 + .55 * (t - from) / (end - from);
  const into = (t * 2.1 + section * 3.7) % 1, target = low ? .12 + .2 * hash(step * 3) : .78 + .22 * hash(step * 7);
  const last = hash(step - 1 + section * 31) < .2 + .55 * (t - from) / (end - from) ? .2 : .9;
  return last + (target - last) * clamp(into * 5);
}

// Everything the rooms need to draw at `now` (server time, ms).
export function moment(event, now) {
  if (!event?.at) return null;
  const t = (now - event.at) / 1000;
  if (t < 0) return null;
  const r = event.repair ? (now - event.repair) / 1000 : -1;
  if (r > TIMES.whole) return null;
  const mended = r >= TIMES.swap;
  const m = { t, repair: r, mended, wreck: !mended };
  m.power = [0, 1, 2, 3].map(i => mended ? ramp(r, TIMES.back + i * .9, TIMES.back + i * .9 + .5) * (r < TIMES.back + i * .9 + .9 && hash(Math.floor(r * 4) + i) < .35 ? .35 : 1) : failing(t, i));
  m.red = mended ? 0 : t < TIMES.red ? 0 : clamp((t - TIMES.red) * 4) * (t < TIMES.red + .9 && Math.floor((t - TIMES.red) * 5) === 1 ? .2 : 1) * (r >= 0 ? clamp(1 - r * 1.6) : 1);
  let shake = 0;
  if (!mended) for (const [at, strength, length] of JOLTS) if (t >= at && t < at + length) {
    const x = (t - at) / length;
    shake += strength * Math.min(1, x * 14) * (1 - x) ** 1.4;
  }
  if (!mended && t > 1.5 && t < TIMES.jolt) shake += .10 * ramp(t, 1.5, 7);   // felt before it is seen
  // the ground never quite rests until it is over, and grumbles now and then after that
  if (!mended && t > TIMES.jolt && t < TIMES.calm) shake += .11;   // (then still, so that a room nobody moves in can rest)
  if (!mended && t > TIMES.calm) { const k = Math.floor(t / 47), at = k * 47 + hash(k) * 30, x = (t - at) / 2.2; if (x > 0 && x < 1) shake += .28 * Math.sin(x * Math.PI); }
  if (r >= 0 && !mended) shake += .35 * Math.sin(clamp(r / TIMES.swap) * Math.PI);
  m.shake = shake;
  m.sway = mended ? 0 : clamp((t - 1) / 6) * (t < TIMES.calm ? 1 : Math.max(.12, 1 - (t - TIMES.calm) / 20));   // hanging things
  m.crack = mended ? 0 : ramp(t, TIMES.jolt, TIMES.open);
  m.open = mended ? 0 : clamp((t - TIMES.open) / (TIMES.opened - TIMES.open));
  m.near = mended ? 0 : clamp((t - TIMES.near) / (TIMES.nearDone - TIMES.near));
  m.lava = mended ? 0 : ramp(t, TIMES.lava, TIMES.lavaDone);
  m.heat = mended ? 0 : ramp(t, TIMES.open + 1, TIMES.opened + 1);
  m.smoke = mended ? 0 : ramp(t, TIMES.open + 3, TIMES.lava);
  m.dusk = r < 0 ? 1 : 1 - .965 * ramp(r, .2, 1.15) * (1 - ramp(r, 2.15, 2.9));   // Repair: even the lava's light goes, nothing is seen while things are put back
  m.alarm = !mended && t >= TIMES.red - .6 && r < 0;
  return m;
}

// The camera's offset in stage pixels: two slow swings with a rough edge, no jitter from frame to frame.
export function tremor(m, strength = 1) {
  if (!m || !m.shake || !strength) return [0, 0];
  const t = m.t, k = m.shake * strength;
  const x = Math.sin(t * 31.7) * .55 + Math.sin(t * 19.3 + 1.1) * .7 + Math.sin(t * 47.9 + .4) * .22;
  const y = Math.sin(t * 27.1 + 2.2) * .6 + Math.sin(t * 41.3) * .32 + Math.sin(t * 14.9 + .7) * .6;
  return [x * 7.5 * k, y * 6 * k];
}

// The page's own side: keeps the server's event and answers with the moment.
export function clock() {
  let event = null, offset = 0;
  return {
    set(ev) { if (Number.isFinite(ev?.now)) offset = ev.now - Date.now(); event = ev?.at ? { at: ev.at, repair: ev.repair || 0 } : null; },
    now: () => moment(event, Date.now() + offset),
    get event() { return event; },
    // tests: jump to a second of the event
    jump(t, repair) { const n = Date.now() + offset; event = { at: n - t * 1000, repair: repair === undefined ? 0 : n - repair * 1000 }; },
    stop() { event = null; },
  };
}
