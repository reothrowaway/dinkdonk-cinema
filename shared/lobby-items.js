// Approved fixtures and street art for out10t. Each page keeps its own clocks,
// feature switches and depth-sorted hosts, including the unmodified fallback.
window.createLobbyItems = function ({ world, menus, gnome, birds, props, bridge, plate }) {
  const dir = 'roxy3d/out10titems/';
  const id = (name) => document.getElementById(name);
  const manifest = fetch(dir + 'manifest.json').then((r) => {
    if (!r.ok) throw Error('items manifest');
    return r.json();
  });
  const nodes = [], beams = [], flyers = [], signs = [];
  let defs, clocks, pictures, density, request = 0, installed = false;
  let body, tv, pavement, lastPlate, lastSpot, lastMenu;

  function paint(el, key) {
    if (el.dataset.item === key && el.dataset.density === String(density)) return;
    el.style.backgroundImage = 'url("' + pictures.get(key).src + '")';
    el.dataset.item = key;
    el.dataset.density = density;
  }
  function sprite(key, parent, before = null) {
    const s = defs[key], [x,y,w,h] = s.rect, [cols,rows] = s.grid || [1,1];
    const el = document.createElement('div');
    el.setAttribute('aria-hidden','true');
    Object.assign(el.style, { position:'absolute', pointerEvents:'none', left:x+'px', top:y+'px',
      width:w+'px', height:h+'px', backgroundRepeat:'no-repeat', backgroundSize:(cols*w)+'px '+(rows*h)+'px',
      mixBlendMode:s.blend === 'plus-lighter' ? s.blend : 'normal' });
    if (typeof s.depth === 'number') el.style.zIndex = s.depth;
    parent.insertBefore(el,before);
    nodes.push(el);
    paint(el,key);
    return el;
  }
  function cell(el, n) {
    if (el.dataset.cell === String(n)) return;
    const s=defs[el.dataset.item], cols=s.grid[0];
    el.style.backgroundPosition = -(n%cols)*s.rect[2]+'px '+(-Math.floor(n/cols)*s.rect[3])+'px';
    el.dataset.cell=n;
  }
  let idle = false;   // (lobby ?keep=1) the loop stops while the lobby is quiet (window.DD_QUIET); wake() restarts it
  function tick(now) {
    if (window.DD_QUIET) { idle = true; return; }
    if (pavement) {
      const key='bridge-'+plate().split('/').pop().replace(/(@2x)?\.png$/, '');
      if (key !== lastPlate && pictures.has(key)) { paint(pavement,key); lastPlate=key; }
    }
    const k=Math.floor(Date.now()/clocks.menu.period_ms)%2;
    if (k!==lastMenu) {
      for (const [el,key] of signs) paint(el,key+(k ? '-alternate' : ''));
      lastMenu=k;
    }
    if (gnome?.emote && gnome.el.dataset.spot !== lastSpot) {
      const key=Object.keys(defs).find((s)=>defs[s].spot?.join(',') === gnome.el.dataset.spot);
      if (key) {
        if (!body) {
          body=sprite(key,gnome.el,gnome.el.firstChild);
          Object.assign(body.style,{left:'-17px',top:'-25px',zIndex:'auto'});
          gnome.el.classList.add('rendered-gnome');
        }
        paint(body,key);
        lastSpot=gnome.el.dataset.spot;
      }
    }
    if (tv) {
      const phase=now/1000/clocks.tv.seconds%1;
      cell(tv,clocks.tv.start_fractions.findLastIndex((t)=>t<=phase));
    }
    for (const [i,pair] of beams.entries()) {
      const timing=clocks.beams;
      const t=(now/1000+(i ? timing.second_offset_seconds : 0))/timing.one_way_seconds[i];
      const angle=(1-Math.cos(Math.PI*t))*.5*(timing.frames_each-1), a=Math.floor(angle);
      cell(pair[0],a); cell(pair[1],Math.min(a+1,timing.frames_each-1));
      pair[0].style.opacity=String(1-(angle-a)); pair[1].style.opacity=String(angle-a);
    }
    for (const [i,el] of flyers.entries()) {
      const flight=birds[i].flight, ms=flight?.currentTime-flight?.effect.getTiming().delay;
      const duration=clocks.pigeons.bus_flight_ms[i];
      const pose=!(ms>=0 && ms<duration) ? 0 : ms<180 ? Math.floor(ms/45)
        : ms>duration-180 ? Math.min(4,Math.floor((duration-ms)/36)) : 4+Math.floor((ms-180)*.03)%6;
      cell(el,i*10+pose);
    }
    requestAnimationFrame(tick);
  }
  function install() {
    const stage=world.parentNode;
    if (!bridge) pavement=sprite('bridge-base',stage,world);
    if (props) for (const key of ['payphone','gumball']) sprite(key,world);
    const poster=document.querySelector('.items-j6');
    if (poster) {
      const art=sprite('j6',poster.parentNode,poster);
      art.style.zIndex='auto';
    }
    for (const [i,b] of menus.entries()) for (const old of b.els || []) {
      const name=i===0 ? 'soda' : 'nachos', el=sprite(name,world,old);
      const [x,,w]=defs[name].rect;
      const left=Math.max(0,Number(old.dataset.sliceLeft)-x);
      const right=Math.max(0,x+w-Number(old.dataset.sliceRight));
      el.style.clipPath='inset(0 '+right+'px 0 '+left+'px)';
      el.style.zIndex=old.style.zIndex;
      signs.push([el,name]);
    }
    if (document.querySelector('#skyfx .sbeam')) {
      sprite('haze',stage,world);
      for (const key of ['beam-a','beam-b']) beams.push([sprite(key,world),sprite(key,world)]);
    }
    if (document.querySelector('#skyfx .ltv')) {
      const life=id('lifefx');
      tv=sprite('tv-flicker',life,life.firstChild);
      tv.style.zIndex='auto';
    }
    for (const b of birds) {
      const bird=sprite('pigeon-fly',b.el);
      Object.assign(bird.style,{left:'-16px',top:'-25px',zIndex:'auto'});
      flyers.push(bird);
    }
    const css=document.createElement('style');
    css.textContent='.lobby-items-ready .items-j6 {background:none!important} '+
      '.lobby-items-ready .items-j6>:not(.stk),.lobby-items-ready .menut,.lobby-items-ready .items-fixture,'+
      '.lobby-items-ready .rendered-gnome>i,.lobby-items-ready .pigeon>i,.lobby-items-ready .items-haze,'+
      '.lobby-items-ready #skyfx .sbeam,.lobby-items-ready #skyfx .ltv {display:none!important} '+
      (bridge ? '' : '.lobby-items-ready .items-bridge {display:none!important}');
    document.head.append(css);
    document.body.classList.add('lobby-items-ready');
    installed=true;
    tick(performance.now());
  }
  let wanted;
  return { wake() { if (idle && !window.DD_QUIET) { idle = false; requestAnimationFrame(tick); } },
    async resolution(two) {
    const k=two ? 2 : 1;
    if (wanted===k) return;
    wanted=k;
    const token=++request;
    try {
      const m=await manifest, next=new Map();
      if(m.version!==1 || !m.layers || !m.animation) throw Error('items version');
      const required=['payphone','gumball','j6','soda','soda-alternate','nachos','nachos-alternate',
        'haze','beam-a','beam-b','tv-flicker','pigeon-fly','bridge-base','bridge-lit_bg','bridge-lit_bg_dry',
        ...Array.from({length:7},(_,i)=>'gnome-'+(i+1))];
      if (required.some((key)=>!m.layers[key]) || !m.animation.tv?.start_fractions?.length ||
          !m.animation.beams?.one_way_seconds?.length || !m.animation.pigeons?.bus_flight_ms?.length ||
          !m.animation.menu?.period_ms) throw Error('incomplete lobby items');
      await Promise.all(Object.entries(m.layers).map(async ([key,s])=>{
        const im=new Image();
        im.src=dir+(two ? s.file_2x : s.file);
        await im.decode();
        const [w,h]=s.rect.slice(2), [cols,rows]=s.grid || [1,1];
        if(im.naturalWidth!==k*w*cols || im.naturalHeight!==k*h*rows) throw Error('items size');
        next.set(key,im);
      }));
      if (token!==request) return;
      pictures=next; density=k; defs=m.layers; clocks=m.animation;
      if (installed) for (const el of nodes) paint(el,el.dataset.item);
      else install();
    } catch {
      // All existing drawings stay visible until a complete density decodes.
      if (token===request && two && !installed) this.resolution(false);
    }
  } };
};
