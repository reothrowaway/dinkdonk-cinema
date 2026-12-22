// The filters' names and the timed change, used by both rooms' pages (page-look.js) and the settings (settings.js, control
// panel), so all agree on the one shown now. The filters themselves are in three-looks.js.
// (owner, 22 Dec 2026: the thirteen color looks are gone, the club's twelve took their place)
((root, factory) => {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.CinemaLookDirector = api;
})(globalThis, () => {
  'use strict';
  const looks = { neon: 'Neon lines', comic: 'Comic book', heat: 'Heat camera', pocket: 'Pocket console', rave: 'Rave trails', cctv: 'Security camera',
    code: 'Code rain', starry: 'Starry night', glass: 'Stained glass', flood: 'Flooded cinema', money: 'Banknote', silent: 'Silent film' };
  const names = Object.keys(looks);
  const nameOf = (p) => (Object.hasOwn(looks, p) ? looks[p] : 'no filter');
  function hash(text) {
    let n = 2166136261;
    for (let i = 0; i < text.length; i++) n = Math.imul(n ^ text.charCodeAt(i), 16777619);
    return n >>> 0;
  }
  function shuffled(seed, block) {
    let n = hash(seed + '/' + block);
    const order = [...names];
    for (let i = order.length - 1; i > 0; i--) {
      n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
      const j = Math.floor((n / 4294967296) * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    return order;
  }
  function intervalMs(settings) {
    return Math.min(600, Math.max(5, Math.round(Number(settings.filterSeconds) || 30))) * 1000;
  }
  function untilNextPreset(room, settings, seed, now) {
    const interval = intervalMs(settings);
    return interval - (now + hash(seed + '/' + room + '/offset') % interval) % interval;
  }
  function choosePreset(room, settings = {}, seed = '', nowMs = Date.now()) {
    // (owner, 17 Dec 2026: off by default; the timed change runs only when it is switched on)
    if (settings.filterDirector !== true) return Object.hasOwn(looks, settings.cinemaFilter) ? settings.cinemaFilter : 'off';
    const interval = intervalMs(settings);
    const key = seed + '/' + room;
    const slot = Math.floor((nowMs + hash(key + '/offset') % interval) / interval);
    const block = Math.floor(slot / names.length), pos = slot - block * names.length;
    const order = shuffled(key, block);
    // a swap at the start leaves the last entry unchanged for the following block
    if (pos < 2 && order[0] === shuffled(key, block - 1).at(-1)) [order[0], order[1]] = [order[1], order[0]];
    return order[pos];
  }
  return { choosePreset, untilNextPreset, looks, nameOf };
});
