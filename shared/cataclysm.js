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

// ---- once it has settled (owner, 24 Dec 2026) ----
// "The lobby, after the cataclysm settles, should also shake every once in a while": the last aftershock that has begun.
const AFTER = { from: 101, every: 44 };
export function aftershock(t) {
  const k = Math.floor((t - AFTER.from) / AFTER.every);
  for (const n of [k, k - 1]) if (n >= 0) {
    const at = AFTER.from + n * AFTER.every + hash(n * 3.1 + 5) * 23;
    if (t >= at) return { n, at, s: t - at, strength: .55 + .42 * hash(n * 7.7 + 2), length: 3.2 + 1.8 * hash(n * 5.3 + 1) };
  }
  return null;
}
// "some dust and debry falls from the ceiling every once in a while": the last trickle, its number picks the place.
export function trickle(t) {
  const k = Math.floor((t - 96) / 13);
  for (const n of [k, k - 1]) if (n >= 0) { const at = 96 + n * 13 + hash(n * 2.3 + 11) * 9; if (t >= at) return { n, s: t - at }; }
  return null;
}
// where it comes down: x and z in the room's own units; in the auditorium the aisle, the front and along the walls
export function dropAt(n, hall) {
  const a = hash(n * 7.13 + (hall ? 40 : 0)), b = hash(n * 3.77 + 9), c = hash(n * 1.31 + 4);
  if (!hall) return c < .3 ? [.5 + 12 * a, .35 + .5 * b] : c < .45 ? [.4 + .5 * a, .6 + 7.6 * b] : [4.2 + 8.3 * a, .7 + 7.6 * b];
  return c < .4 ? [4.4 + 11.5 * a, .7 + 1.7 * b] : c < .7 ? [3.15 + .55 * a, 3.4 + 10 * b] : c < .85 ? [.5 + 1.2 * a, 2.6 + 11 * b] : [5 + 10 * a, 3.2 + 10.5 * b];
}
// "every once in a while a military helicopter zooming by really fast": the last one that came, its number, which way.
export function flyby(t) {
  const k = Math.floor((t - 63) / 53);
  for (const n of [k, k - 1]) if (n >= 0) { const at = 63 + n * 53 + hash(n * 4.9 + 3) * 26; if (t >= at) return { n, s: t - at, way: n < 4 ? n : Math.floor(hash(n * 8.3) * 4) }; }
  return null;
}
// The current tries to come back and dies again: a few uneven steps, about one a second, never a strobe.
function trying(s, seed, length) {
  if (s < 0 || s > length) return 0;
  const x = s * 2.2, step = Math.floor(x), into = x - step, end = 1 - ramp(s, length - .5, length);
  const level = n => n < 0 ? 0 : n === 0 || hash(n * 1.7 + seed) < .58 ? .34 + .5 * hash(n + seed * 3.3) : .03;
  return (level(step - 1) + (level(step) - level(step - 1)) * clamp(into * 4.5)) * end;
}
// section: 0 roof sign, 1 house and auditorium, 2 front, 3 street. With every aftershock, and now and then by itself.
function revive(t, section, after) {
  if (t < 60) return 0;
  let v = after && section < 3 ? trying(after.s - .35 - .5 * section, after.n * 5.1 + section * 9.7, 2.6 + hash(after.n + section) * 1.2) : 0;
  const every = [17, 23, 29, 41][section], k = Math.floor((t - 60) / every), seed = k * 3.7 + section * 13.1;
  if (hash(seed) < [.72, .62, .5, .4][section]) v = Math.max(v, trying(t - 60 - k * every - hash(seed + 2) * (every - 5), seed, 1.3 + 2 * hash(seed + 4)));
  return v;
}
// "make the marquee still be functional": it hangs on another fuse. Back on after the blackout, with a dip now and then.
function board(t) {
  if (t < 33.4) return failing(t, 2);
  if (t < 35.6) return Math.max(trying(t - 33.4, 4.4, 2.6), ramp(t, 35, 35.6));
  const k = Math.floor(t / 7.3), s = t - k * 7.3 - hash(k * 1.9) * 6;
  return hash(k * 4.1 + 3) < .55 && s > 0 && s < .5 ? 1 - .7 * Math.sin(s / .5 * Math.PI) : 1;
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
  const after = m.after = mended ? null : aftershock(t);
  m.trickle = mended ? null : trickle(t);
  m.hall = !mended && event.hall && now >= event.hall ? (now - event.hall) / 1000 : -1;   // seconds since the hallway came down
  m.warned = !mended && !!event.hall;   // it is about to, or has
  m.fly = mended || r >= 0 ? null : flyby(t);
  const off = r >= 0 ? clamp(1 - r * 1.6) : 1;
  m.power = [0, 1, 2, 3].map(i => mended ? ramp(r, TIMES.back + i * .9, TIMES.back + i * .9 + .5) * (r < TIMES.back + i * .9 + .9 && hash(Math.floor(r * 4) + i) < .35 ? .35 : 1) : Math.max(failing(t, i), revive(t, i, after) * off));
  m.board = mended ? m.power[2] : board(t) * off;
  m.red = mended ? 0 : t < TIMES.red ? 0 : clamp((t - TIMES.red) * 4) * (t < TIMES.red + .9 && Math.floor((t - TIMES.red) * 5) === 1 ? .2 : 1) * (r >= 0 ? clamp(1 - r * 1.6) : 1);
  let shake = 0;
  if (!mended) for (const [at, strength, length] of JOLTS) if (t >= at && t < at + length) {
    const x = (t - at) / length;
    shake += strength * Math.min(1, x * 14) * (1 - x) ** 1.4;
  }
  if (!mended && t > 1.5 && t < TIMES.jolt) shake += .10 * ramp(t, 1.5, 7);   // felt before it is seen
  // the ground never quite rests until it is over, and then come the aftershocks
  if (!mended && t > TIMES.jolt && t < TIMES.calm) shake += .11;   // (then still, so that a room nobody moves in can rest)
  if (after && after.s < after.length) { const x = after.s / after.length; shake += after.strength * Math.min(1, x * 9) * (1 - x) ** 1.3; }
  if (event.hall && !mended) { const x = (now - event.hall) / 1000 + .5; if (x > 0 && x < 3.4) shake += .95 * Math.min(1, x * 5) * (1 - x / 3.4) ** 1.2; }   // it goes with a jolt
  if (m.fly && m.fly.s < 1.8) shake += .16 * Math.sin(m.fly.s / 1.8 * Math.PI);   // (its rotor)
  if (r >= 0 && !mended) shake += .35 * Math.sin(clamp(r / TIMES.swap) * Math.PI);
  m.shake = shake;
  m.sway = mended ? 0 : clamp((t - 1) / 6) * Math.max(t < TIMES.calm ? 1 : Math.max(.12, 1 - (t - TIMES.calm) / 20), after ? ramp(after.s, 0, .6) * Math.max(0, 1 - after.s / 14) : 0);   // hanging things
  m.crack = mended ? 0 : ramp(t, TIMES.jolt, TIMES.open);
  m.open = mended ? 0 : clamp((t - TIMES.open) / (TIMES.opened - TIMES.open));
  m.near = mended ? 0 : clamp((t - TIMES.near) / (TIMES.nearDone - TIMES.near));
  m.lava = mended ? 0 : ramp(t, TIMES.lava, TIMES.lavaDone);
  m.heat = mended ? 0 : ramp(t, TIMES.open + 1, TIMES.opened + 1);
  m.smoke = mended ? 0 : ramp(t, TIMES.open + 3, TIMES.lava);
  m.dusk = r < 0 ? 1 : 1 - .997 * ramp(r, .15, 1.1) * (1 - ramp(r, 1.95, 2.9));   // Repair: even the lava's light goes, nothing is seen while things are put back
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
    set(ev) { if (Number.isFinite(ev?.now)) offset = ev.now - Date.now(); event = ev?.at ? { at: ev.at, repair: ev.repair || 0, hall: ev.hall || 0 } : null; },
    now: () => moment(event, Date.now() + offset),
    get event() { return event; },
    // tests: jump to a second of the event
    jump(t, repair, hall) { const n = Date.now() + offset; event = { at: n - t * 1000, repair: repair === undefined || repair === null ? 0 : n - repair * 1000, hall: hall === undefined ? 0 : n - hall * 1000 }; },
    stop() { event = null; },
  };
}
