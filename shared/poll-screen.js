/* The moody lobby's Blender poll screen. All coordinates are logical stage pixels. */
window.createPollLayers = function ({ world, legacy, width, height, enabled, root: dir, clothDepth }) {
  // (dir: the lobby pack's own poll layers, manifest.brief104.layer_packs.poll; out10x9poll by default)
  const root = /^roxy3d\/[a-z0-9_-]+\/$/i.test(dir || '') ? dir : 'roxy3d/out10x9poll/';
  let manifest, layers, density, generation = 0, progress = 0, goal = 0, raf = 0, lit = false;
  let picture = [], frame = -1;
  let lowered = false;

  function paint() {
    if (!layers) return;
    const pose = Math.round(progress * 15);
    const hold = lit && goal === 1 && pose === 15;
    const on = enabled();
    if (clothDepth && lowered !== (on && pose > 0)) {
      lowered = on && pose > 0;
      clothDepth(lowered);
    }
    for (const layer of layers) {
      const { spec, el, art } = layer;
      const moving = spec.state === 'motion';
      el.hidden = !on || (moving ? hold : !hold);
      if (layer.fabric) {
        if (!el.hidden) drawFabric(layer, moving ? pose : 0);
      } else if (moving && frame !== pose) {
        art.style.backgroundPosition = `${-(pose % spec.columns) * spec.w}px ${-Math.floor(pose / spec.columns) * spec.h}px`;
      }
    }
    for (const el of picture) el.hidden = !on || !hold;
    frame = pose;
  }

  // Give each depth band native pixels from its neighbors around the join. The
  // front band's clip blends onto finished cloth and picture on the rear band.
  const bleed = 2;
  // Each band shows its cloth and picture from its join to 2 px past the next one, where the band in front takes
  // over. A hard clip-path there left a dark hairline in the wide shot: the join fell between device pixels and the
  // edge pixel was cut before the plus-lighter picture was added. A mask applies to the finished band instead, and
  // the front band fades in over the 2 px where both bands hold the same pixels (Claude, 10 Dec 2026).
  const bandMask = (fadeIn, under, w) => {
    if (!fadeIn && !under) return '';
    const stops = [fadeIn ? `transparent ${bleed}px, #000 ${bleed * 2}px` : '#000 0px',
      under ? `#000 ${w - bleed}px, transparent ${w}px` : '#000 100%'];
    const g = `linear-gradient(to right, ${stops.join(', ')})`;
    return `-webkit-mask-image:${g};mask-image:${g}`;
  };
  function drawFabric({ fabric, spec }, pose) {
    if (fabric.pose === pose) return;
    const { ctx, scale, sources, x, canvas } = fabric;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    for (const layer of sources) {
      const im = layer.img, k = im.naturalWidth / (spec.w * spec.columns);
      ctx.drawImage(im, ((pose % spec.columns) * spec.w + x - spec.x) * k,
        Math.floor(pose / spec.columns) * spec.h * k, canvas.width * k / scale, spec.h * k,
        0, 0, canvas.width, canvas.height);
    }
    fabric.pose = pose;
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
    const clips = manifest.picture.depth_clips;
    const joins = clips.slice(1).map(clip => clip.polygon_px[0][0]);
    // At the middle join the winter wall trim starts one pixel before the
    // nearer cloth band. Extend that band over the trim's exposed tip.
    if (clothDepth) joins[1] -= 1;
    const placed = specs.map(spec => {
      const el = document.createElement('div');
      el.className = 'poll-render-layer';
      el.dataset.layer = spec.name;
      fragment.append(el);
      if (!clothDepth || spec.band == null) {
        el.style.cssText = `position:absolute;pointer-events:none;left:${spec.x}px;top:${spec.y}px;width:${spec.w}px;height:${spec.h}px;z-index:${spec.z_index};background-repeat:no-repeat;background-size:${spec.w * spec.columns}px ${spec.h * spec.rows}px;mix-blend-mode:${spec.blend === 'plus-lighter' ? 'plus-lighter' : 'normal'}`;
        return { spec, el, art: el };
      }
      const left = joins[spec.band - 1], right = joins[spec.band];
      const x = left == null ? spec.x : left - bleed;
      const end = right == null ? spec.x + spec.w : right + bleed * 2;
      const canvas = document.createElement('canvas');
      canvas.style.cssText = `display:block;width:${end - x}px;height:${spec.h}px`;
      el.style.cssText = `position:absolute;pointer-events:none;left:${x}px;top:${spec.y}px;width:${end - x}px;height:${spec.h}px;z-index:${spec.z_index};isolation:isolate;${bandMask(left != null, right != null, end - x)}`;
      el.append(canvas);
      return { spec, el, fabric: { canvas, ctx: canvas.getContext('2d'), x, w: end - x } };
    });
    for (const { spec, fabric } of placed) {
      if (fabric) fabric.sources = placed.filter(layer => layer.spec.state === spec.state && Math.abs(layer.spec.band - spec.band) <= 1);
    }
    const [tl,tr,,bl] = manifest.picture.quad_px;
    const sources = [legacy.img, legacy.ms, legacy.cloth.querySelector('.pscr-film')];
    const copies = sources.map(() => []);
    picture = clips.map(clip => {
      const backing = clothDepth && placed.find(layer => layer.spec.name === clip.after);
      // Extend to both sides of the depth cut; the combined layer makes the cut.
      const slope = (tr[1] - tl[1]) / (tr[0] - tl[0]);
      const points = backing ? clip.polygon_px.map(([x, y], i) => {
        const shift = i === 0 || i === 3 ? Math.max(tl[0] - x, -bleed) : Math.min(tr[0] - x, bleed * 2);
        return [x + shift, y + shift * slope];
      }) : clip.polygon_px;
      const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
      // Rasterize every mapped copy from the same origin. A different fractional
      // origin in each clip can put a glyph on different sides of a device pixel.
      const x = backing?.spec.x ?? Math.min(...xs), y = backing?.spec.y ?? Math.min(...ys);
      const w = backing?.spec.w ?? Math.max(...xs) - x, h = backing?.spec.h ?? Math.max(...ys) - y;
      const pane = document.createElement('div');
      pane.className = 'poll-render-picture';
      pane.style.cssText = `position:absolute;pointer-events:none;left:${x - (backing ? backing.fabric.x : 0)}px;top:${y - (backing ? backing.spec.y : 0)}px;width:${w}px;height:${h}px;z-index:${clip.z_index};mix-blend-mode:plus-lighter;clip-path:polygon(${points.map(p => (p[0]-x)+'px '+(p[1]-y)+'px').join(',')})`;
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
      (backing ? backing.el : fragment).append(pane);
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
      layers.forEach((layer,i) => {
        layer.img = imgs[i];
        const fabric = layer.fabric;
        if (fabric) {
          fabric.scale = two ? 2 : 1;
          fabric.canvas.width = fabric.w * fabric.scale;
          fabric.canvas.height = layer.spec.h * fabric.scale;
          fabric.pose = -1;
        } else layer.art.style.backgroundImage = `url("${imgs[i].src}")`;
      });
      paint();
    } catch { /* Keep the current complete pack or the original CSS/SVG drawing. */ }
  }
  return { resolution, move, enabled: paint, lamp(on) { lit = !!on; paint(); } };
};
