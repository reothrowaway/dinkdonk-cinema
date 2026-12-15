// The page's frame rate cap (owner, 15 Dec 2026: "a default 30fps cap, just like the anything else scene, with the
// option for 60 and uncapped on the control panel"). Loaded first in <head>, before any other script, it paces every
// requestAnimationFrame callback of the page (the room loop, the WebGL room, transitions, looks, the loading card) to
// the cap, so the whole page steps at a steady rate the way the club's frame() limiter does. 30 by default; the
// control panel's Scene settings "Frame rate" (fps: 30, 60, 0 = uncapped) changes it live through
// FpsCap.fromSettings(); ?fps=<0|10-240> in the screen link wins over the panel (tests: ?fps=0 = uncapped).
// It steps on whole display frames (vsync in a browser, OBS's own source clock in OBS), so pacing stays even on any
// refresh rate. CSS animations and video run on the browser's own clock and are not paced here.
(() => {
  'use strict';
  if (window.FpsCap) return;
  const DEFAULT = 30;
  const parse = (v) => {
    if (v === null || v === undefined || v === '') return null;
    const n = Math.round(Number(v));
    return Number.isFinite(n) && (n === 0 || (n >= 10 && n <= 240)) ? n : null;
  };
  const fromUrl = parse(new URLSearchParams(location.search).get('fps'));
  let cap = fromUrl ?? DEFAULT;
  const nativeRaf = window.requestAnimationFrame.bind(window);
  let queue = new Map(), nextId = 0, pending = 0, due = 0, last = 0, frame = 1000 / 60;
  // the display's own frame interval (vsync in a browser, the source clock in OBS): the low end of the last 64 native
  // intervals, so slow page frames under load don't count as a slower display
  const deltas = new Float64Array(64);
  let filled = 0, slot = 0;
  function pump(t) {
    pending = 0;
    const d = t - last; last = t;
    if (d > 0.5 && d < 100) {
      deltas[slot] = d; slot = (slot + 1) & 63; if (filled < 64) filled++;
      if ((slot & 15) === 0 && filled >= 16) {
        const sorted = Array.from(deltas.subarray(0, filled)).sort((a, b) => a - b);
        frame = sorted[Math.floor(filled * 0.1)];
      }
    }
    if (cap > 0) {
      // step on whole display frames: 30 on a 144 Hz screen = every 5th refresh (28.8 fps, even) instead of 4/5 judder
      const iv = Math.max(1, Math.round(1000 / cap / frame)) * frame;
      if (t < due - frame * 0.5) { pending = nativeRaf(pump); return; }   // not this display frame
      due = due + iv > t ? due + iv : t + iv * 0.5;                        // steady steps; resync after a long gap
    }
    const run = queue;
    queue = new Map();   // callbacks queued while these run wait for the next step, as with the native rAF
    for (const cb of run.values()) {
      try { cb(t); } catch (e) { setTimeout(() => { throw e; }); }
    }
  }
  window.requestAnimationFrame = (cb) => {
    const id = ++nextId;
    queue.set(id, cb);
    if (!pending) pending = nativeRaf(pump);
    return id;
  };
  window.cancelAnimationFrame = (id) => { queue.delete(id); };
  window.FpsCap = {
    get cap() { return cap; },
    get fromUrl() { return fromUrl !== null; },
    set(n) { const v = parse(n); if (v !== null) { cap = v; due = 0; } return cap; },
    // the panel's value (undefined = the panel was reset: back to the default); ignored when the link has ?fps=
    fromSettings(v) { if (fromUrl === null) this.set(v === undefined ? DEFAULT : v); return cap; },
  };
})();
