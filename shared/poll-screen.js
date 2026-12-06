/* The moody lobby's Blender poll screen. All coordinates are logical stage pixels. */
window.createPollLayers = function ({ world, legacy, width, height, enabled, root: dir }) {
  // (dir: the lobby pack's own poll layers, manifest.brief104.layer_packs.poll; out10tpoll by default)
  const root = /^roxy3d\/[a-z0-9_-]+\/$/i.test(dir || '') ? dir : 'roxy3d/out10tpoll/';
  let manifest, layers, density, generation = 0, progress = 0, goal = 0, raf = 0, lit = false;
  let picture = [], frame = -1;

  function paint() {
    if (!layers) return;
    const pose = Math.round(progress * 15);
    const hold = lit && goal === 1 && pose === 15;
    for (const { spec, el } of layers) {
      const moving = spec.state === 'motion';
      el.hidden = !enabled() || (moving ? hold : !hold);
      if (moving && frame !== pose) {
        el.style.backgroundPosition = `${-(pose % spec.columns) * spec.w}px ${-Math.floor(pose / spec.columns) * spec.h}px`;
      }
    }
    for (const el of picture) el.hidden = !enabled() || !hold;
    frame = pose;
  }

  function move(open, animate) {
    cancelAnimationFrame(raf);
    goal = Number(open);
    const from = progress, start = performance.now();
    const tick = (now) => {
      const distance = animate ? Math.min(Math.abs(goal - from), (now - start) / 2600) : Math.abs(goal - from);
      progress = distance >= Math.abs(goal - from) ? goal : from + Math.sign(goal - from) * distance;
      paint();
      if (progress !== goal) raf = requestAnimationFrame(tick);
    };
    tick(start);
  }

  // The card layout, clock, suggestions and film effects have one source DOM.
  // Update only the subtrees the poll changes, so a clock tick preserves card animations.
  function mirror(source, copies) {
    function peer(target, copy) {
      const path = [];
      for (let el = target; el !== source; el = el.parentNode) {
        if (!el.parentNode) return null;
        path.push(Array.prototype.indexOf.call(el.parentNode.childNodes, el));
      }
      for (let i = path.length - 1; i >= 0; i--) copy = copy?.childNodes[path[i]];
      return copy;
    }
    new MutationObserver((records) => {
      for (const change of records) {
        if (!source.contains(change.target)) continue;
        for (const copy of copies) {
          const dst = peer(change.target, copy);
          if (!dst) continue;
          if (change.type === 'childList') dst.replaceChildren(...Array.from(change.target.childNodes, n => n.cloneNode(true)));
          else if (change.type === 'characterData') dst.data = change.target.data;
          else if (change.target.hasAttribute(change.attributeName)) dst.setAttribute(change.attributeName, change.target.getAttribute(change.attributeName));
          else dst.removeAttribute(change.attributeName);
        }
      }
    }).observe(source, { subtree: true, childList: true, attributes: true, characterData: true });
  }

  function install(specs) {
    const fragment = document.createDocumentFragment();
    const placed = specs.map(spec => {
      const el = document.createElement('div');
      el.className = 'poll-render-layer';
      el.dataset.layer = spec.name;
      el.style.cssText = `position:absolute;pointer-events:none;left:${spec.x}px;top:${spec.y}px;width:${spec.w}px;height:${spec.h}px;z-index:${spec.z_index};background-repeat:no-repeat;background-size:${spec.w * spec.columns}px ${spec.h * spec.rows}px;mix-blend-mode:${spec.blend === 'plus-lighter' ? 'plus-lighter' : 'normal'}`;
      fragment.append(el);
      return { spec, el };
    });
    const [tl,tr,,bl] = manifest.picture.quad_px;
    const sources = [legacy.img, legacy.ms, legacy.cloth.querySelector('.pscr-film')];
    const copies = sources.map(() => []);
    picture = manifest.picture.depth_clips.map(clip => {
      const points = clip.polygon_px;
      const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
      const x = Math.min(...xs), y = Math.min(...ys);
      const pane = document.createElement('div');
      pane.className = 'poll-render-picture';
      pane.style.cssText = `position:absolute;pointer-events:none;left:${x}px;top:${y}px;width:${Math.max(...xs)-x}px;height:${Math.max(...ys)-y}px;z-index:${clip.z_index};mix-blend-mode:plus-lighter;clip-path:polygon(${points.map(p => (p[0]-x)+'px '+(p[1]-y)+'px').join(',')})`;
      const mapped = document.createElement('div');
      mapped.className = 'pscr lit';
      mapped.style.transform = 'matrix(' + [(tr[0]-tl[0])/width,(tr[1]-tl[1])/width,
        (bl[0]-tl[0])/height,(bl[1]-tl[1])/height,tl[0]-x,tl[1]-y].join(',') + ')';
      for (let i = 0; i < sources.length; i++) {
        const content = sources[i].cloneNode(true);
        mapped.append(content);
        copies[i].push(content);
      }
      pane.append(mapped);
      fragment.append(pane);
      return pane;
    });
    sources.forEach((source,i) => mirror(source,copies[i]));
    world.append(fragment);
    layers = placed;
    // The original DOM still receives poll updates for the four clipped views.
    // Detaching the original hardware also keeps panel toggles from redisplaying it.
    for (const el of [legacy.el, legacy.body, legacy.beam]) el.remove();
  }

  async function resolution(two) {
    if (density === two) return;
    density = two;
    const request = ++generation;
    try {
      if (!manifest) {
        const response = await fetch(root + 'manifest.json');
        if (!response.ok) throw Error('poll manifest unavailable');
        const m = await response.json();
        if (m.schema !== 'dinkdonk.pollscreen.layers.v1' || m.render_layers?.length !== 14 ||
            m.picture?.depth_clips?.length !== 4 || m.picture.quad_px?.length !== 4) throw Error('invalid poll pack');
        manifest = m;
      }
      const imgs = await Promise.all(manifest.render_layers.map(async spec => {
        async function load(file, k) {
          const im = new Image();
          im.src = root + file;
          await im.decode();
          if (im.naturalWidth !== spec.w*spec.columns*k || im.naturalHeight !== spec.h*spec.rows*k) throw Error('invalid poll sprite');
          return im;
        }
        if (two) {
          try { return await load(spec.file_2x, 2); } catch { /* use its 1x counterpart */ }
        }
        return load(spec.file, 1);
      }));
      if (request !== generation) return;
      if (!layers) install(manifest.render_layers);
      layers.forEach((layer,i) => { layer.el.style.backgroundImage = `url("${imgs[i].src}")`; });
      paint();
    } catch { /* Keep the current complete pack or the original CSS/SVG drawing. */ }
  }
  return { resolution, move, enabled: paint, lamp(on) { lit = !!on; paint(); } };
};
