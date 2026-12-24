import {pollPicture} from './three-poll.js';
async function bitmap(url,backup){
  let res=await fetch(url);
  if(!res.ok&&backup&&backup!==url)res=await fetch(backup);
  if(!res.ok)throw Error('missing scenery '+url);
  return createImageBitmap(await res.blob(),{premultiplyAlpha:'premultiply'});
}
// Prepare the fixed inventory only. Keep the renderer, dynamic canvases,
// lights and atlas uploads out of the parallel shader wait.
export async function prepareScenery(state,lights){
  const {art,dir}=state,pack=dir.slice(0,-1)+'items/',pollRoot=dir.slice(0,-1)+'poll/';
  const json=async url=>(await fetch(url)).json();
  const [bounds,{layers,animation},{render_layers:poll}]=await Promise.all([
    json('roxy3d/out10bounds/'+state.pack+'-bounds.json'),json(pack+'manifest.json'),json(pollRoot+'manifest.json')
  ]);
  const entries=new Map();
  function add(list){
    for(const spec of list){
      if(!spec)continue;
      const url=spec.url||dir+(spec.file_2x||spec.file);
      if(!entries.has(url))entries.set(url,{specs:[],backup:spec.file&&dir+spec.file,snowman:spec===state.winter.snow?.specs.up});
      entries.get(url).specs.push(spec);
    }
  }
  add([...Object.values(art.cat||{}).filter(s=>s.file),
    art.items.wet_print]);
  const spray=[];
  for(const dirs of Object.values(art.vehicles||{}))for(const v of Object.values(dirs))spray.push(v.spray,v.wake);
  add([...spray,art.puddle_splash,...Object.values(art.tyre_spray||{})].filter(s=>s?.file));
  const gnomes=[];
  const itemList=[];
  for(const [key,p] of Object.entries(layers)){
    if(!/^(?:gnome-|pigeon-fly|soda|nachos|tv-flicker)/.test(key))continue;
    [p.x,p.y,p.w,p.h]=p.rect;
    [p.columns,p.rows]=p.grid||[1,1];
    p.url=pack+(p.file_2x||p.file);
    itemList.push(p);
    if(p.spot)gnomes.push(p);
  }
  const wc=art.wc_indicator;
  add([...itemList,wc?.occupied,wc?.vacant,state.sign].filter(Boolean));
  for(const p of poll)p.url=pollRoot+p.file_2x;
  add(poll.filter(p=>!p.name.startsWith('hold_')));
  const patches=state.overlays.filter(o=>!lights||(!o.dip&&o.layers[0]?.kind!=='window'));
  add(patches.flatMap(o=>o.layers));
  const loops=state.loops.filter(({p})=>!(lights&&p.name.startsWith('poster_bulbs_'))&&/^(popcorn_|menu_|soda_logo|tickets_letter_|poster_bulbs_|steam_)/.test(p.name));
  add(loops.map(l=>l.p));
  const winter=state.winter;
  if(winter.on)add([art.tv_yule,...winter.sheets.map(([,spec])=>spec),
    ...new Set(winter.train?.kinds.flat()||[]),...(winter.ice?.list||[]).map(i=>i.sh)]);
  const todo=entries.entries();
  async function worker(){
    for(const [url,entry] of todo){
      entry.bitmap=await bitmap(url,entry.backup);
    }
  }
  await Promise.all(Array.from({length:6},worker));
  return {bounds,layers,animation,gnomes,wc,poll,patches,loops,winter,entries};
}

// Motion records belong to the simulation. No per-frame style, animation
// or layout queries. Upload a sheet once and change just its texture rect.
export async function createScenery(gl,state,fail,room){
  const {art,dir,depth,P}=state;
  const textures=new Map(),assets=new Map(),canvases=new Map();
  let bytes=0,queue,stamp,fade;
  function upload(tex,image,mips=false){
    const first=!tex.handle;
    if(first)tex.handle=gl.createTexture();
    gl.activeTexture(gl.TEXTURE5);
    gl.bindTexture(gl.TEXTURE_2D,tex.handle);
    if(first){
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mips?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    }
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    if(tex.width===image.width&&tex.height===image.height){
      gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,image);
    }else{
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);
      bytes+=4*(image.width*image.height-(tex.width||0)*(tex.height||0));
      if(mips)bytes+=Math.ceil(4*(image.width*image.height-(tex.width||0)*(tex.height||0))/3);
      tex.width=image.width;tex.height=image.height;
    }
    if(mips)gl.generateMipmap(gl.TEXTURE_2D);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.activeTexture(gl.TEXTURE0);
    // Never synchronously drain the GPU queue inside an active frame.
    // The full initial upload is checked once before the first draw.
    return tex;
  }
  const blank=upload({},new OffscreenCanvas(1,1)).handle;
  const maxSize=gl.getParameter(gl.MAX_TEXTURE_SIZE);
  let boardDensity=3,pollDensity=2;
  // lettering painted before its font arrived is painted again
  document.fonts?.addEventListener?.('loadingdone',()=>{for(const tex of canvases.values())tex.version=null});
  function paint(key,version,w,h,draw,density=2){
    let tex=canvases.get(key);
    if(tex&&tex.version===version&&tex.density===density)return tex;
    if(!tex){
      tex={canvas:new OffscreenCanvas(Math.ceil(w*density),Math.ceil(h*density))};
      canvases.set(key,tex);
    }else if(tex.density!==density){
      tex.canvas.width=Math.ceil(w*density);
      tex.canvas.height=Math.ceil(h*density);
    }
    tex.density=density;
    const ctx=tex.canvas.getContext('2d');
    ctx.save();ctx.scale(density,density);ctx.clearRect(0,0,w,h);
    draw(ctx);ctx.restore();
    tex.version=version;
    return upload(tex,tex.canvas);
  }
  const {bounds,layers,animation,gnomes,wc,poll,patches,loops,winter,entries}=await state.scenery;
  delete state.scenery;
  function trimmed(b,url){
    const rect=bounds[url.slice('roxy3d/'.length)];
    if(!rect)return upload({},b);
    const [cols,rows,cw,ch,l,t,w,h]=rect;
    if(b.width!==cols*cw||b.height!==rows*ch)return upload({},b);
    const canvas=new OffscreenCanvas(w*cols,h*rows);
    const c=canvas.getContext('2d',{willReadFrequently:true});
    for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){
      c.drawImage(b,j*cw+l,i*ch+t,w,h,j*w,i*h,w,h);
    }
    const tex=upload({crop:{x:l/cw,y:t/ch,w:w/cw,h:h/ch}},canvas);
    canvas.width=canvas.height=1;
    return tex;
  }
  function load(url,b,snowman){
    try{
      if(!snowman)return trimmed(b,url);
      // The upright actor uses a prelit sheet. Scatter a little window
      // light along the right shoulder and snowball, keeping its alpha.
      const canvas=new OffscreenCanvas(b.width,b.height),ctx=canvas.getContext('2d');
      ctx.drawImage(b,0,0);
      ctx.scale(b.width/167,b.height/162);
      ctx.globalCompositeOperation='source-atop';
      for(const [x,y,r] of [[96,51,15],[102,75,22],[109,96,27]]){
        const rim=ctx.createRadialGradient(x,y,0,x,y,r);
        rim.addColorStop(0,'rgba(255,195,115,.59)');
        rim.addColorStop(.48,'rgba(255,211,154,.32)');
        rim.addColorStop(1,'rgba(255,215,164,0)');
        ctx.fillStyle=rim;ctx.fillRect(x-r,y-r,2*r,2*r);
      }
      return trimmed(canvas,url);
    }finally{b.close()}
  }
  for(const [url,entry] of entries){
    const tex=load(url,entry.bitmap,entry.snowman);
    textures.set(url,tex);
    for(const spec of entry.specs)assets.set(spec,{tex});
  }
  entries.clear();
  // Sheets first encountered during play still use the same URL cache.
  async function prepare(spec){
    const url=spec.url||dir+(spec.file_2x||spec.file);
    if(!textures.has(url))textures.set(url,bitmap(url,spec.file&&dir+spec.file)
      .then(b=>load(url,b,spec===winter.snow?.specs.up)));
    const a={};
    assets.set(spec,a);
    a.tex=await textures.get(url);
  }
  const whole={u0:0,v0:0,u1:1,v1:1};
  const sprites=[];
  // hard: the picture is opaque up to a slanted edge. The canvas has no multisampling, so its shader smooths that edge.
  let used=0,anchor,groundPlane,wall,stand,hard=false;
  function sprite(tex,x,y,w,h,z,alpha=1,plus=false,uv=whole,pose=null){
    if(!(alpha>0&&tex))return;
    const s=sprites[used++]??={};
    s.texture=tex.handle;s.x=x;s.y=y;s.w=w;s.h=h;s.z=z;
    s.alpha=alpha;s.plus=plus;s.uv=uv;s.pose=pose;s.anchor=anchor;
    s.onFloor=groundPlane;s.wall=wall;s.stand=stand;s.hard=hard;
    queue.push(s);
  }
  function sheet(s,x,y,z,k=0,alpha=1,plus=false,pose=null){
    if(!s||alpha<=0)return;
    const entry=assets.get(s);
    // one picture that doesn't load is left out and asked for again, the room goes on
    if(!entry){prepare(s).catch(error=>{
      console.warn('[cinema-3d] picture',String(error));
      textures.delete(s.url||dir+(s.file_2x||s.file));
      setTimeout(()=>assets.delete(s),15000);
    });return}
    const tex=entry.tex;
    if(!tex)return;
    const w=s.w||s.frame_width,h=s.h||s.frame_height;
    const cols=s.columns||1,rows=s.rows||Math.ceil((s.frames||1)/cols);
    const col=k%cols,row=Math.floor(k/cols);
    const dx=.5/tex.width,dy=.5/tex.height;
    const uv=cols*rows===1?whole:{u0:col/cols+dx,u1:(col+1)/cols-dx,v0:row/rows+dy,v1:(row+1)/rows-dy};
    const crop=tex.crop;
    if(crop)sprite(tex,x+w*crop.x,y+h*crop.y,w*crop.w,h*crop.h,z,alpha,plus,uv,pose);
    else sprite(tex,x,y,w,h,z,alpha,plus,uv,pose);
  }
  const ring=paint('ring',0,36,14,c=>{
    c.strokeStyle='rgba(200,225,255,.35)';c.beginPath();c.ellipse(18,7,17,6,0,0,Math.PI*2);c.stroke();
  });
  function ground(){
    for(let i=state.marks.length-1;i>=0;i--){
      const m=state.marks[i],age=Math.max(0,stamp-m.at)/(m.ring?480:7000);
      anchor=[m.x,m.y];
      if(m.ring){
        const p=1-(1-age)**1.65,k=.25+.85*p;
        sprite(ring,m.x-18*k,m.y-7*k,36*k,14*k,m.z,1-p);
      }else if(m.spec){
        sheet(m.spec,m.x-m.spec.anchor[0],m.y-m.spec.anchor[1],m.z,0,.95*(1-Math.max(0,(age-.3)/.7)**1.65));
      }
    }
  }
  function traffic(){
    for(const v of state.traffic){
      if(v.gone)continue;
      const [x,y]=anchor=P(v.u,v.lane);
      for(const fx of [v.wake,v.spray]){
        if(!fx||+fx.a<=0)continue;
        groundPlane=fx===v.wake;
        sheet(fx.spec,x-fx.spec.anchor[0],y-fx.spec.anchor[1],4,fx.k,+fx.a,true);
      }
    }
    groundPlane=false;anchor=null;
  }
  // The lamp atlas contains both sides of the restroom wall. Split
  // the transparent gap at source pixel 35, accounting for atlas trimming.
  function lamp(p){
    const tex=assets.get(p).tex;
    const {x=0,y=0,w=1,h=1}=tex.crop||{};
    const cut=(.5-x)/w;
    wall=3.132;
    sprite(tex,p.x+p.w*x,p.y+p.h*y,p.w*w*cut,p.h*h,p.z_index,1,false,{u0:0,u1:cut,v0:0,v1:1});
    wall=2.888;
    sprite(tex,p.x+p.w*.5,p.y+p.h*y,p.w*w*(1-cut),p.h*h,p.z_index,1,false,{u0:cut,u1:1,v0:0,v1:1});
  }
  // The winter package already supplies the four holiday menu textures.
  // Clip each placement to its source slice AND the trimmed texture.
  let menuState=0,placements=0,tvFrame=-1;
  function menusAndBirds(){
    wall=3.164;
    const which=menuState=Math.floor(Date.now()/animation.menu.period_ms)%2;
    placements=0;
    for(const [i,menu] of state.menus.entries()){
      const p=layers[(i?'nachos':'soda')+(which?'-alternate':'')];
      const tex=assets.get(p).tex;
      const crop=tex.crop||{x:0,y:0,w:1,h:1};
      const left=p.x+crop.x*p.w,width=p.w*crop.w;
      for(const s of menu.spans||[]){
        const a=Math.max(s.x,left),b=Math.min(s.x+s.w,left+width);
        if(b<=a)continue;
        placements++;
        sprite(tex,a,p.y+p.h*crop.y,b-a,p.h*crop.h,s.z_index+1,1,false,{u0:(a-left)/width,u1:(b-left)/width,v0:0,v1:1});
      }
    }
    wall=0;
    if(state.gnome?.emote){
      const p=gnomes.find(p=>p.spot[0]===state.gnome.u&&p.spot[1]===state.gnome.v);
      if(p){
        const [x,y]=P(state.gnome.u,state.gnome.v);
        anchor=[x,y];
        sheet(p,x-17,y-25,p.depth);
        queue.push({gnome:true,x,y,z:p.depth});
      }
    }
    anchor=null;
    const fly=layers['pigeon-fly'];
    for(const [i,b] of state.birds.entries()){
      // on their way to another roof (cinema-3d.html stepPigeons): up, across in an arc and down
      const trip=b.trip,gone=trip?(stamp-trip.at)/trip.ms:1;
      if(trip&&gone<1){   // (before it leaves it still sits where it was)
        const p=gone<0?0:ease(gone),up=trip.high*4*p*(1-p),x=trip.x+(b.x-trip.x)*p,y=trip.y+(b.y-trip.y)*p-up;
        const ms=Math.max(0,gone*trip.ms),left=trip.ms-ms,pose=gone<0?0:ms<180?Math.floor(ms/45):left<180?Math.min(4,Math.floor(left/36)):4+Math.floor(ms*.03)%6;
        stand=trip.stand+(b.stand-trip.stand)*p+up;anchor=[x,y];
        sprite(assets.get(fly).tex,-16,-25,32,34,120,1,false,{u0:pose/10,u1:(pose+1)/10,v0:(i%4)/4,v1:(i%4+1)/4},
          {x,y,sx:b.x<trip.x?-1:1,c:Math.cos(.16*Math.sin(ms*.004)),s:Math.sin(.16*Math.sin(ms*.004))});
        stand=0;
        continue;
      }
      const duration=animation.pigeons.bus_flight_ms[i%4],ms=stamp-(b.start??-Infinity);
      const pose=!(ms>=0&&ms<duration)?0:ms<180?Math.floor(ms/45)
        :ms>duration-180?Math.min(4,Math.floor((duration-ms)/36)):4+Math.floor((ms-180)*.03)%6;
      const t=ms>=0&&ms<duration?ms/duration:0;
      const path=[[0,0,0,0],[.08,-18,-46,-20],[.3,14,-84,12],[.6,-10,-70,-14],[.9,6,-26,8],[1,0,0,0]];
      const progress=ease(t),j=path.findIndex(k=>k[0]>progress);
      const l=path[j-1],r=path[j],u=(progress-l[0])/(r[0]-l[0]);
      const at=n=>l[n]+u*(r[n]-l[n]),a=at(3)*Math.PI/180;
      // (22 Dec 2026: stand is the height of the perch. Without it they sat on the ground behind the building, never to be seen.)
      stand=(b.stand||0)-at(2);
      anchor=[b.x+at(1),b.y+at(2)];
      // sitting: a peck or a look to the other side now and then
      const still=!t&&!pose,peck=still&&b.peckAt>stamp-420?Math.sin((stamp-b.peckAt)/420*Math.PI*3)*.22:0;
      sprite(assets.get(fly).tex,-16,-25,32,34,120,1,false,
        {u0:pose/10,u1:(pose+1)/10,v0:(i%4)/4,v1:(i%4+1)/4},
        {x:b.x+at(1),y:b.y+at(2),sx:b.side||1,c:Math.cos(a+peck),s:Math.sin(a+peck)});
      stand=0;
    }
  }
  // CSS ease-in-out cubic bezier for the bus-triggered flight.
  function ease(t){
    let lo=0,hi=1;
    for(let i=0;i<12;i++){
      const u=(lo+hi)/2;
      if(u*(1.26+u*(-.78+.52*u))<t)lo=u;else hi=u;
    }
    return lo*lo*(3-2*lo);
  }
  // Keep the street and snack bar letterforms at close-camera density.
  // Pose maps a rectangular source onto the two projected wall axes.
  function mapped(tex,tl,tr,bl,z,alpha=1,plus=false,a=0,b=1){
    const w=tr[0]-tl[0],h=bl[1]-tl[1];
    const pose={x:tl[0],y:tl[1],skewY:(tr[1]-tl[1])/w,skewX:(bl[0]-tl[0])/h};
    sprite(tex,w*a,0,w*(b-a),h,z,alpha,plus,{u0:a,v0:0,u1:b,v1:1},pose);
  }
  function lettering(){
    const mq=state.marquee;
    if(mq.quad&&mq.lines){
      const tex=paint('board',JSON.stringify(mq.lines),640,116,c=>{
        c.textAlign='center';c.textBaseline='middle';
        const rows=mq.lines.map((s,i)=>{
          const text=s.toUpperCase();
          let size=i?30:44;
          c.letterSpacing=(i?5:4)+'px';
          for(;;){
            c.font='600 '+size+'px Oswald, "Bebas Neue", "Arial Narrow", Impact, sans-serif';
            if(size<=(i?18:22)||c.measureText(text).width<=600)break;
            size-=2;
          }
          return {text,size,font:c.font,spacing:c.letterSpacing};
        });
        let y=58-(rows[0].size+rows[1].size+4)/2;
        for(const [i,r] of rows.entries()){
          c.font=r.font;c.letterSpacing=r.spacing;
          c.fillStyle=i?'#3a2a20':'#17120e';
          c.fillText(r.text,320,y+r.size/2,604);y+=r.size+4;   // (a title too long even in the smallest size gets narrower letters)
        }
      },boardDensity);
      // (it hangs crooked after the cataclysm, the letters with it: three-ruins.js)
      const q=mq.tilt?mq.quad.map(mq.tilt):mq.quad;
      wall=mq.tilt?10.2:10.155;
      mapped(tex,q[0],q[1],q[3],900,fade);
    }
    for(const l of state.leds){
      if(l.version!==l.key){l.version=l.key;l.tex=upload(l.tex||{},l.cv)}
      wall=l.surface;
      mapped(l.tex,...l.plane,901,1,true);
    }
    posters();wall=0;
  }
  function posters(){
    for(const s of state.signs){
      if(!s.plane||!s.src)continue;
      if(s.texSrc!==s.src){
        const src=s.texSrc=s.src;
        s.ready=false;
        fetch(src,{cache:'reload'}).then(r=>{if(!r.ok)throw Error();return r.blob()})
          .then(blob=>createImageBitmap(blob,{premultiplyAlpha:'premultiply'}))
          .then(b=>{
            try{
              if(s.src!==src)return;
              s.poster=upload(s.poster||{},b,true);
              const f=b.width/b.height/(100/150);
              s.crop=f>1?{u0:.5-.5/f,u1:.5+.5/f,v0:0,v1:1}:{u0:0,u1:1,v0:.5-.5*f,v1:.5+.5*f};
              s.ready=true;state.posterReady(s,true);
            }finally{b.close()}
          }).catch(()=>{
            if(s.src!==src)return;
            state.posterReady(s,false);
            // a slow poster host: ask again, less often each time (up to 10 min)
            s.again=s.againFor===src?Math.min(600000,s.again*2):30000;s.againFor=src;
            setTimeout(()=>{if(s.src===src&&!s.ready)s.texSrc=null},s.again);
          });
      }
      if(s.ready){
        wall=s.surface;
        const [tl,tr,bl]=s.plane,w=tr[0]-tl[0];
        hard=true;
        sprite(s.poster,0,0,w,bl[1]-tl[1],500,1,false,s.crop,{x:tl[0],y:tl[1],skewY:(tr[1]-tl[1])/w});
        hard=false;
      }
    }
  }
  function television(){
    wall=3.562;
    const p=state.props;
    hard=true;
    if(p.quad&&p.on&&p.tvAlert>=0){
      // The cataclysm's alert (owner, 23 Dec 2026: design C, color bars). Our own words, no agency's name or seal.
      const page=p.tvAlert,tex=paint('tv-alert',page,96,72,c=>{
        ['#c8c8c8','#c8c400','#00c4c4','#00c400','#c400c4','#c40000','#0000c4'].forEach((k,i)=>{c.fillStyle=k;c.fillRect(i*96/7,0,96/7+.5,72);});   // (big bars: at stream size they are what one sees)
        c.fillStyle='#050505';c.fillRect(0,31,96,35);
        c.fillStyle='#fff';c.textAlign='center';
        const lines=[['EMERGENCY','ALERT'],['THE GROUND','IS OPENING'],['REMAIN','SEATED'],['THE MOVIE','CONTINUES']][page%4];
        c.font=`900 ${page%4?16:17}px Arial`;c.fillText(lines[0],48,46,92);c.fillText(lines[1],48,62,92);
        c.fillStyle='rgba(0,0,0,.18)';for(let y=0;y<72;y+=3)c.fillRect(0,y,96,1);
      },3);
      mapped(tex,p.quad[0],p.quad[1],p.quad[3],p.tvZ);
    }else if(p.quad&&p.on&&p.tvYuleOn&&art.tv_yule){
      const [tl,tr,,bl]=p.quad, s=art.tv_yule;
      sheet(s,0,0,p.tvZ,p.tvYuleF||0,1,false,{x:tl[0],y:tl[1],
        sx:(tr[0]-tl[0])/s.frame_width,sy:(bl[1]-tl[1])/s.frame_height,
        skewY:(tr[1]-tl[1])/(tr[0]-tl[0]),skewX:(bl[0]-tl[0])/(bl[1]-tl[1])});
    }else if(p.quad&&p.on){
      const flip=p.tvLive&&p.glow%2===1;
      const tex=paint('tv',flip+'-'+p.tvLive,96,72,c=>{
        const bg=c.createLinearGradient(0,0,0,72);
        bg.addColorStop(0,'#2a55b8');bg.addColorStop(1,'#0d1f5c');
        c.fillStyle=bg;c.fillRect(0,0,96,72);
        c.save();c.translate(20,7);c.rotate(p.tvLive?(flip?1:-1)*.419:0);
        c.font='25px "Segoe UI Emoji"';c.fillText('🔔',-13,20);c.restore();
        c.fillStyle='#cfe0ff';c.font='900 11px Arial';c.textAlign='right';
        c.fillText('DGG',90,16);c.fillText('NEWS',90,28);
        c.fillStyle='#fff';c.fillRect(0,28,96,2);
        c.fillStyle=flip?'white':'#d81f2c';c.fillRect(0,30,96,35);
        c.fillStyle=flip?'#d81f2c':'white';c.font='900 15px Arial';c.letterSpacing='.5px';c.textAlign='center';
        c.fillText('BREAKING',48,46);c.fillText('NEWS',48,61);
        c.fillStyle='rgba(0,0,0,.2)';for(let y=0;y<72;y+=3)c.fillRect(0,y,96,1);
      },3);
      mapped(tex,p.quad[0],p.quad[1],p.quad[3],p.tvZ);
    }
    hard=false;
    wall=-.09;
    const stack=state.stickers;
    if(stack.length){
      const count=1+Math.floor(Date.now()/180000)%stack.length;
      const tex=paint('release',count,47.2,64,c=>{
        c.beginPath();c.moveTo(0,0);c.lineTo(47.2,0);c.lineTo(47.2,64);c.lineTo(22.3,64);c.lineTo(0,42.4);c.clip();
        c.font='700 3.6px Oswald, sans-serif';
        for(const [str,color,x,y,angle] of stack.slice(0,count)){
          const w=c.measureText(str).width+3.2;
          c.save();c.translate(x+w/2,y+2.5);c.rotate(angle*Math.PI/180);
          c.fillStyle=color;c.shadowColor='#0008';c.shadowBlur=4;c.fillRect(-w/2,-2.5,w,5);
          c.shadowBlur=0;c.fillStyle='#1a1205';c.fillText(str,1.6-w/2,1.5);c.restore();
        }
      },6);
      sprite(tex,0,0,47.2,64,3,1,false,whole,{x:767.8,y:291.3,skewY:-.47});
    }
    wall=0;
  }
  const cloth=state.cloth=document.createElement('canvas');
  cloth.id='gl-cloth';cloth.hidden=true;
  const w=cloth.width=504,h=cloth.height=576;
  const out=cloth.getContext('2d');
  for(const p of poll){
    if(!p.name.startsWith('hold_'))continue;
    const b=await createImageBitmap(await (await fetch(p.url)).blob());
    out.drawImage(b,0,0);b.close();
  }
  const fabric=upload({},cloth),picture=pollPicture(state.poll);
  // The slot center is v=.45 in the housing's local coordinates.
  const slot=.45+(room.housing?.position.z||0);
  function projection(){
    wall=slot+.002;
    if(state.hold){
      anchor=[995,343];
      sprite(fabric,870,200,252,288,1391);
      const tex=picture(paint,pollDensity);
      if(tex){
        wall=slot+.005;
        hard=true;
        sprite(tex,0,0,223.68,134.3,1392,1,false,whole,{x:883.26,y:219.985,skewY:.5});
        hard=false;
      }
      anchor=null;
    }
    for(const p of poll){
      wall=p.name.startsWith('projector_')?-.758:slot+.002;
      if(state.hold&&p.name.startsWith('projector_'))sheet(p,p.x,p.y,p.z_index,0,1,true);
      if(state.roll>=0&&p.state==='motion')sheet(p,p.x,p.y,p.z_index,state.roll);
    }
    wall=0;
  }
  // Street overlay changes are infrequent. Keep the start and end of
  // each transition so the renderer never needs a computed style.
  // The model takes its emission switches from the same records as the
  // sprite fallback. Do not cover those surfaces with phase-zero patches.
  room.lights?.connect(state,ease);
  const spill=paint('spill',0,150,96,c=>{
    c.scale(1,96/150);
    const g=c.createRadialGradient(75,75,0,75,75,75);
    g.addColorStop(0,'rgba(255,196,120,.55)');
    g.addColorStop(.55,'rgba(255,150,80,.18)');g.addColorStop(1,'transparent');
    c.fillStyle=g;c.fillRect(0,0,150,150);
  });
  const start=performance.now();
  // Local facade depths from the recessed pane faces, sign tubes,
  // door hardware and sill edges. The glint sits just ahead of the guests.
  const fronts={
    window_1_dark:8.763,window_2_dark:8.763,window_3_dark:8.763,
    window_4_lit:8.763,window_5_lit:8.763,window_6_lit:8.763,
    neon_pink_off:9.335,neon_video_off:9.263,
    door_cabge_open:8.934,door_noodles_open:8.892,
    dog_up:8.824,snarkers_up:8.803,snarkers_glint:8.806
  };
  // Poster sockets in the linked lobby now emit directly.
  function fixtures(){
    for(const l of loops){
      if(l.off)continue;
      const p=l.p;
      if(p.name.startsWith('steam_')){
        const i=Number(p.name.slice(6)),s=art.steam;
        anchor=[p.x+s.anchor[0]*p.w/s.frame_width,p.y+s.anchor[1]*p.h/s.frame_height];
        stand=i<2?3.59*73.484692:0;
      }else if(p.name.startsWith('poster_bulbs_')){
        const plane=state.signs[Number(p.name.split('_')[2])-1]?.surface;
        wall=(plane||.1)+.012;
      }else wall=p.parent==='partition_left'?-3.18:3.18;
      sheet(p,p.x,p.y,p.z_index??3,Math.max(0,l.frame),1,p.blend!=='source-over');
      anchor=null;wall=stand=0;
    }
    if(state.lifeOn){
      const tv=layers['tv-flicker'],phase=stamp/1000/animation.tv.seconds%1;
      tvFrame=Math.max(0,animation.tv.start_fractions.findLastIndex(t=>t<=phase));
      wall=8.77;
      sheet(tv,tv.x,tv.y,tv.depth,tvFrame);
      wall=0;
    }
  }
  function street(){
    for(const o of patches){
      const dt=Math.max(0,stamp-o.at);
      if(o.dip){
        const alpha=state.dipKeys.findLast(k=>k[0]<=dt/950)?.[1]||0;
        if(!alpha)continue;
        o.alpha=alpha;
      }else{
        const t=Math.min(1,dt/o.ms);
        o.alpha=o.from+(o.to-o.from)*(o.watchers?1-(1-t)**1.68:ease(t));
      }
      if(!o.alpha)continue;
      for(const p of o.layers){
        wall=fronts[p.name]??8.763;
        const glint=p.name==='snarkers_glint',t=(stamp-start)/5300%1;
        const alpha=glint?t<.05?1:t>=.46&&t<.49?.8:0:1;
        sheet(p,p.x,p.y,3,0,o.alpha*alpha,glint);
      }
    }
    wall=0;groundPlane=true;
    for(let i=state.spills.length-1;i>=0;i--){
      const e=state.spills[i],t=Math.max(0,stamp-e.at)/1400;
      const u=1-(1-t)**1.68,a=u<.25?4*u:(1-u)/.75,k=u<.25?.6+.4*a:1.1-.1*a;
      sprite(spill,e.x-75*k,e.y-48*k,150*k,96*k,3,a,true);
    }
    groundPlane=false;
  }
  function christmas(){
    for(const el of winter.train?.els||[]){
      const c=el.glCar;
      if(c){anchor=c.feet;stand=c.stand;sheet(c.spec,c.x,c.y,c.z);}
    }
    for(const [el,spec] of winter.sheets){
      if(!el.glAt||el.style.visibility==='hidden')continue;
      const {x,y,angle,sy}=el.glAt,[ax,ay]=spec.anchor;
      anchor=el.iceFeet||[x,y];stand=(el.iceFeet||el===winter.snow?.el)?0:3.59*73.484692;
      const snow=winter.snow;
      const k=snow?.state==='rebuild'&&el===snow.el?Math.min(1,snow.t/.7):1;
      const scale=k<.7?.15+.97*k/.7:1.12-.12*(k-.7)/.3;
      sheet(spec,-ax,-ay,+el.style.zIndex,el.glFrame,1,false,
        {x,y,c:Math.cos(angle),s:Math.sin(angle),sx:scale,sy:sy*scale});
    }
    for(const s of winter.shadows){
      if(s.el.style.visibility==='hidden')continue;
      const {x,y}=s.el.glAt||s;
      groundPlane=true;anchor=[x,y];stand=s.el===winter.snow?.shadow?0:3.59*73.484692;
      const tex=paint('shadow'+s.w,0,s.w,11,c=>{
        c.scale(s.w,11);
        const g=c.createRadialGradient(.5,.5,0,.5,.5,.5);
        g.addColorStop(0,'rgba(12,16,34,.4)');g.addColorStop(1,'rgba(12,16,34,0)');
        c.fillStyle=g;c.fillRect(0,0,1,1);
      });
      sprite(tex,x-s.w/2,y-6,s.w,11,+s.el.style.zIndex);
    }
    groundPlane=false;stand=0;anchor=null;
    for(const el of state.gifts){
      const g=el.glGift;
      if(g){const [ax,ay]=art.items.gift_floor.anchor;anchor=[g.x+ax,g.y+ay];}
      if(g)sheet(art.items.gift_floor,g.x,g.y,g.z,0,Math.min(1,(stamp-g.at)/300));
    }
  }
  // Match the eight CSS puffs in the rainy fight. Sort them at the cloud's
  // world depth so the witnesses keep their usual occlusion and name tags.
  function dust(cloud){
    if(!cloud)return;
    const alpha=cloud.fade?Math.min(1,1-(stamp-cloud.fade)/400):1;
    if(alpha<=0)return;
    const {x,y,z,tc,puffs}=cloud;
    anchor=[x,y];
    for(const [i,p] of puffs.entries()){
      const w=parseFloat(p.style.width),h=parseFloat(p.style.height);
      const tex=paint('puff'+w,0,w+24,h+24,c=>{
        c.beginPath();c.ellipse(12+w/2,12+h/2,w/2,h/2,0,0,2*Math.PI);
        const a=12+w*.38,b=12+h*.32;
        const g=c.createRadialGradient(a,b,0,a,b,Math.hypot(w*.62,h*.68));
        g.addColorStop(0,'#fbf7ee');g.addColorStop(.55,'#e2d8c4');g.addColorStop(1,'#b9ac93');
        c.fillStyle=g;c.shadowColor='rgba(0,0,0,.35)';c.shadowBlur=12;c.shadowOffsetY=4;c.fill();
      });
      const phase=tc*(6+i*.9)+i*1.7,k=1+Math.sin(phase*1.7)*.1;
      const cx=x-85+parseFloat(p.style.left)+w/2+Math.sin(phase)*4;
      const cy=y-104+parseFloat(p.style.top)+h/2+Math.cos(phase*1.3)*3;
      sprite(tex,cx-(w+24)*k/2,cy-(h+24)*k/2,(w+24)*k,(h+24)*k,z,alpha);
    }
  }
  function collect(items,t,cam,manual){
    used=0;queue=items;stamp=t;fade=manual?1:cam.mqa??1;
    // Redraw the actual type at the new density. Hysteresis keeps spring
    // overshoot from reallocating textures on consecutive frames.
    const zoom=manual?room.controls.zoomScale:cam.z;
    const close=room.flight?.approach?room.flight.row>330&&room.flight.row<690:zoom>(boardDensity>3?2.1:2.55);
    boardDensity=close&&!state.hold&&maxSize>=3840?6:3;
    pollDensity=close&&state.hold&&zoom>(pollDensity>2?4.6:5.5)?Math.min(4,Math.floor(maxSize/1180)):2;
    // The closed poll and the flight bypass their usual paint calls.
    for(const key of ['poll','board']){
      const tex=canvases.get(key);
      if(!tex||tex.density<=(key==='poll'?pollDensity:boardDensity))continue;
      gl.deleteTexture(tex.handle);
      bytes-=tex.width*tex.height*4;
      tex.width=tex.height=0;
      canvases.delete(key);
      tex.canvas.width=tex.canvas.height=1;
    }
    anchor=null;wall=stand=0;groundPlane=false;
    // Flight uses the live board, titles and full-resolution posters.
    if(room.flight?.row){fade=1;lettering();return;}
    for(const n of state.npcs){
      if(!n.spec)continue;
      const [x,y]=anchor=P(n.u,n.v);
      sheet(n.spec,x-n.spec.anchor[0],y-n.spec.anchor[1],depth(n.u,n.v),Math.max(0,n.f));
    }
    traffic();
    groundPlane=true;ground();groundPlane=false;
    anchor=null;
    if(state.sign&&state.life.sign){
      const p=state.sign;
      anchor=[p.x+p.anchor[0],p.y+p.anchor[1]];
      sheet(p,p.x,p.y,p.z_index);
    }
    for(const s of state.shots){
      if(s.spec.opening_world)continue;
      const [ax,ay]=s.spec.anchor||[0,0];
      anchor=[s.x+ax,s.y+ay];
      sheet(s.spec,s.x,s.y,s.z,Math.floor(s.t*(s.spec.fps||24)),1,s.additive);
    }
    anchor=null;
    dust(state.cloud());
    anchor=null;
    if(winter.on)christmas();
    anchor=null;stand=0;
    const indicator=state.wc.busy?wc?.occupied:wc?.vacant;
    if(indicator)lamp(indicator);
    wall=0;
    lettering();television();projection();street();fixtures();menusAndBirds();
  }
  // Only what hangs on a wall, without the crowd or the floor: posters, board, menus, TV, poll. For a view that draws
  // the lobby scene itself while the page's own drawing is on hold.
  function onWalls(t){
    const list=[];
    used=0;queue=list;stamp=t;fade=1;anchor=null;wall=stand=0;groundPlane=false;
    const indicator=state.wc.busy?wc?.occupied:wc?.vacant;
    if(indicator)lamp(indicator);
    wall=0;
    lettering();television();projection();street();fixtures();menusAndBirds();
    return list.filter(s=>s.wall&&s.texture);
  }
  if(gl.getError()!==gl.NO_ERROR)throw Error('scenery upload');
  return {collect,onWalls,blank,upload,stats:()=>({textures:textures.size,bytes,posters:state.signs.filter(s=>s.ready).length,
    detail:[canvases.get('board')?.width,canvases.get('poll')?.width],
    menuState,placements,tvFrame,loops:loops.map(l=>[l.p.name,l.off?-1:l.frame]),
    windows:state.overlays.filter(o=>o.alpha>0).flatMap(o=>o.layers.map(p=>p.name))})};
}
