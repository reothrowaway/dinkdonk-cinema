// Emote text overlay (emote-text.html, emote-text-dock.html): DGG's emote list and emote CSS through this server
// (/dgg/emotes.json, /dgg/emotes.css), drawn as DGG chat draws them: <span class="emote NAME">, sprite-sheet
// animations included. Size comes from CSS zoom, not transform, so emotes that animate `transform` keep their size.
// Animations that DGG plays on hover loop here all the time (same idea as loopEmotes in shared/core.js).
window.EmoteText = (() => {
  const info = new Map();   // prefix -> { h: frame height px }
  let names = [];
  const listeners = [];
  const style = document.createElement('style');
  // emotes sit directly in a .text node, as in DGG chat, so DGG's combo rules (.text > .emote.A + .emote.B) work
  style.textContent = `.emote.et-e { display: inline-block; position: relative; vertical-align: middle; }
.emote.et-e, .emote.et-e::before, .emote.et-e::after { animation-iteration-count: infinite !important; }`;
  document.head.append(style);

  async function loadList() {
    try {
      const list = await (await fetch('/dgg/emotes.json', { cache: 'no-store' })).json();
      info.clear();
      for (const e of list) if (e?.prefix) info.set(e.prefix, { h: e.image?.[0]?.height || 32 });
      names = [...info.keys()];
      listeners.forEach((f) => f());
      return true;
    } catch { setTimeout(loadList, 5000); return false; }
  }
  let cssLink = null;
  function loadCss() {
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = '/dgg/emotes.css?t=' + Date.now();
    link.onload = () => { cssLink?.remove(); cssLink = link; loopRules(link); listeners.forEach((f) => f()); };
    link.onerror = () => { link.remove(); setTimeout(loadCss, 30000); };
    document.head.append(link);
  }
  const loopStyle = document.createElement('style');
  document.head.append(loopStyle);
  function loopRules(link) {
    let rules = [];
    try { rules = [...(link.sheet?.cssRules || [])]; } catch { return; }
    const out = [];
    for (const r of rules) {
      const m = /^\.emote\.([A-Za-z0-9_-]+):hover$/.exec(r.selectorText || '');
      if (!m || !r.style?.animationName || r.style.animationName === 'none') continue;
      const counts = (r.style.animationIterationCount || '').split(',').map((c) => c.trim());
      const iter = counts.length && counts.includes('infinite') ? counts.map((c) => (c === '1' ? '1' : 'infinite')).join(', ') : 'infinite';
      out.push(`.emote.et-e.${m[1]} { animation: ${r.style.animation} !important; animation-iteration-count: ${iter} !important; }`);
    }
    loopStyle.textContent = out.join('\n');
  }
  const ready = loadList();
  loadCss();
  setInterval(() => { loadList(); loadCss(); }, 30 * 60 * 1000);   // DGG adds emotes now and then

  // one emote; height = its DGG chat height x zoom, or a fixed px height with { px }
  function el(name, { zoom = 1, px = 0 } = {}) {
    const s = document.createElement('span');
    s.className = 'emote et-e ' + name;
    s.title = name;
    s.style.zoom = px ? px / (info.get(name)?.h || 32) : zoom;
    return s;
  }
  const base = (word) => word.split(':')[0];   // "PEPE:wide" shows the plain emote
  const isEmote = (word) => !!word && info.has(base(word));
  // text with emotes into a node
  function render(node, text, opts) {
    node.textContent = '';
    node.classList.add('text');
    for (const part of text.split(/(\s+)/)) {
      if (isEmote(part)) node.append(el(base(part), opts));
      else if (part) node.append(document.createTextNode(part));
    }
  }
  return { ready, el, render, isEmote, names: () => names, onChange: (f) => listeners.push(f) };
})();
