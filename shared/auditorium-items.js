// Draft 15 overlays. Keep native artwork until a complete density has decoded.
window.createAuditoriumItems = function (stage) {
  const ns = 'http://www.w3.org/2000/svg';
  const base = 'roxy3d/out10taud/';
  const counts = {phone:1, glasses:1, vendor:7, ices:3, serving:3, beam:1, 'port-on':1, 'port-body':1};
  const litterSizes = {kernels:[15,7], box:[12,6.5], cup:[10,5], wrapper:[5,3], napkin:[5,3.2]};
  for (const kind of Object.keys(litterSizes)) counts['litter-' + kind] = 4;
  const svg = (tag, attrs = {}) => {
    const node = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    return node;
  };
  const sheets = {}, images = {}, densities = new Map();
  const tiles = new Set(); let house = '0';
  // pick (optional, 29 Nov 2026): only the tiles it accepts change now (the page's fade goes screen row by screen row,
  // so a frame redraws only its rows); without it every tile changes at once, as before.
  function setHouse(value, pick) {
    if (!pick && value === house) return;
    house = value;
    for (const root of tiles) {
      if (!root.isConnected) { if (root.dataset.seen) tiles.delete(root); continue; }
      root.dataset.seen = '1';
      if (root.audHouse === value || (pick && !pick(root))) continue;
      root.audHouse = value;
      root.style.setProperty('--aud-house', value);
    }
  }
  let ready = false, desired = 1, current = 0, pending = [], failed = false;
  const defs = svg('defs');
  let manifest;
  function readManifest() {
    return manifest ??= fetch(base + 'manifest.json').then(validateManifest);
  }
  async function validateManifest(response) {
    if (!response.ok) throw Error('missing auditorium pack');
    const data = await response.json();
    if (data.draft !== '15' || data.version !== 1) throw Error('wrong auditorium pack');
    for (const [key, count] of Object.entries(counts)) {
      const spec = data.sheets[key];
      if (!spec || spec.columns !== count || spec.rows !== 2 || spec.row_names.join() !== 'lit,dark' ||
          spec.cell.length !== 2 || !spec.cell.every(n => Number.isInteger(n) && n > 0) ||
          spec.file !== key+'.png' || spec.file_2x !== key+'@2x.png') throw Error('invalid sheet ' + key);
      if (['beam','port-body','port-on'].includes(key) &&
          (spec.rect?.length !== 4 || !spec.rect.every(Number.isInteger) ||
           spec.rect[2] !== spec.cell[0] || spec.rect[3] !== spec.cell[1])) throw Error('invalid placement ' + key);
      sheets[key] = spec;
    }
  }
  function load(scale) {
    if (!densities.has(scale)) densities.set(scale, readManifest().then(() => Promise.all(Object.entries(sheets).map(async ([key,s]) => {
      const image = new Image();
      image.src = base + (scale === 2 ? s.file_2x : s.file);
      await image.decode();
      if (image.naturalWidth !== scale*s.columns*s.cell[0] || image.naturalHeight !== scale*2*s.cell[1]) throw Error(key);
      return [key,image];
    }))));
    return densities.get(scale);
  }
  async function resolution(two) {
    desired = two ? 2 : 1;
    const scale = desired;
    if (scale === current || failed) return;
    let loaded;
    try { loaded = await load(scale); }
    catch {
      if (desired !== scale) return;
      if (scale === 2) return resolution(false);
      if (!ready) { failed = true; pending = []; }
      return;
    }
    if (desired !== scale || current === scale) return;
    for (const [key, image] of loaded) {
      const s = sheets[key];
      if (!images[key]) {
        images[key] = svg('image', {id:'aud-sheet-'+key, width:s.cell[0]*s.columns, height:s.cell[1]*2});
        defs.append(images[key]);
      }
      images[key].setAttribute('href',image.src);
    }
    current = scale;
    if (ready) return;
    const library = svg('svg',{width:0,height:0,'aria-hidden':'true'});
    library.style.position = 'absolute';
    library.append(defs); stage.append(library);
    ready = true;
    stage.dataset.audItems = 'ready';
    for (const fn of pending) fn();
    pending = [];
  }
  function whenReady(fn) { if (ready) fn(); else if (!failed) pending.push(fn); }
  function tile(key, col = 0, attrs = {}) {
    const [w,h] = sheets[key].cell;
    const root = svg('svg',{width:w,height:h,viewBox:'0 0 '+w+' '+h,preserveAspectRatio:'none',...attrs});
    // the house level lives on each tile, not on the stage: an inherited custom property on the stage restyled
    // every element of the room on every frame of a lights fade (flicker check 29 Nov 2026)
    root.style.setProperty('--aud-house', house);
    root.audHouse = house;
    tiles.add(root);
    root.style.overflow = 'hidden';
    root.style.isolation = 'isolate';
    for (const row of [0,1]) root.append(svg('use',{href:'#aud-sheet-'+key,x:-col*w,y:-row*h,
      class:row ? 'aud-down' : 'aud-up'}));
    return root;
  }
  function port(beam) {
    whenReady(() => {
      const [x,y,w,h] = sheets['port-body'].rect;
      const body = tile('port-body');
      Object.assign(body.style,{position:'absolute',left:x+'px',top:y+'px',width:w+'px',height:h+'px',zIndex:69969,pointerEvents:'none'});
      beam.before(body);
      for (const key of ['beam','port-on']) {
        const [x,y,width,height] = sheets[key].rect;
        const rect = {x,y,width,height};
        const mask = svg('mask',{id:'aud-mask-'+key,maskUnits:'userSpaceOnUse',...rect});
        mask.style.maskType = 'alpha';
        mask.append(tile(key,0,{x,y}));
        beam.querySelector('defs').append(mask);
        const lit = svg('rect',{...rect,fill:'var(--aud-film,white)',mask:'url(#aud-mask-'+key+')'});
        if (key !== 'beam') { beam.append(lit); continue; }
        // The beam picture does not fade out at the edges of its rectangle. The painted 2D room hid them; over the 3D
        // room they showed as a hard vertical and horizontal edge in the haze (QA round 83). Feather the far sides.
        const fx = Math.min(160, width * .22), fy = Math.min(120, height * .22);
        let parent = beam;
        for (const [dir, f, a, b] of [['x', fx, x, x + width], ['y', fy, y, y + height]]) {
          const id = 'aud-feather-' + dir;
          const grad = svg('linearGradient',{id: id + '-g', gradientUnits:'userSpaceOnUse',
            x1: dir === 'x' ? a : 0, x2: dir === 'x' ? b : 0, y1: dir === 'y' ? a : 0, y2: dir === 'y' ? b : 0});
          const span = b - a;
          // (the left side is where the beam leaves the projector port: kept solid)
          const stops = dir === 'x' ? [[0, 1], [Math.max(.55, 1 - f / span), 1], [1, 0]]
            : [[0, 0], [Math.min(.45, f / span), 1], [Math.max(.55, 1 - f / span), 1], [1, 0]];
          for (const [o, c] of stops)
            grad.append(svg('stop',{offset:o,'stop-color':'#fff','stop-opacity':c}));
          const m = svg('mask',{id, maskUnits:'userSpaceOnUse', ...rect});
          m.style.maskType = 'alpha';
          m.append(svg('rect',{...rect, fill:'url(#' + id + '-g)'}));
          beam.querySelector('defs').append(grad, m);
          const g = svg('g',{mask:'url(#' + id + ')'});
          parent.append(g);
          parent = g;
        }
        parent.append(lit);
      }
      beam.querySelector('#pbeams').setAttribute('display','none');
      beam.querySelector('#pportc').setAttribute('display','none');
      beam.style.mixBlendMode = 'plus-lighter';
    });
  }
  return {resolution, whenReady, port, litterSizes, house: setHouse, get ready(){return ready;},
    litter(kind, variant) { return tile('litter-'+kind,variant%4,{class:'litter aud-litter'}); },
    phone(el) {
      if (el.dataset.audPhone) return;
      el.dataset.audPhone = 'pending';
      whenReady(() => { el.append(tile('phone')); el.dataset.audPhone = 'ready'; });
    },
    glasses(root) {
      whenReady(() => { root.replaceChildren(tile('glasses',0,{x:-36,y:-16})); root.classList.add('aud-glasses'); });
    },
    vendor(root) {
      const stock = [...root.querySelectorAll('.cola,.corn')];
      whenReady(() => {
        const parts = [tile('vendor')];
        stock.forEach((item,i) => {
          if (root.contains(item)) parts.push(tile('vendor',i+1,{class:item.getAttribute('class')}));
        });
        root.setAttribute('viewBox','0 0 60 32');
        root.replaceChildren(...parts,tile('vendor',6));
      });
    },
    ices(root,stock) {
      whenReady(() => {
        stock.removeAttribute('transform'); stock.replaceChildren(tile('ices',1));
        root.replaceChildren(tile('ices'),stock,tile('ices',2));
      });
    },
    serving(cup,spoon,scoop) {
      whenReady(() => {
        const width = 38*33/42, box = {x:-width/2,y:-23,width,height:33};
        cup.replaceChildren(tile('serving',0,box));
        scoop.replaceChildren(tile('serving',2,box)); spoon.replaceChildren(tile('serving',1,box),scoop);
      });
    }
  };
};
