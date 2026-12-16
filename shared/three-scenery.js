// Motion records belong to the simulation. No per-frame style, animation
// or layout queries. Upload a sheet once and change just its texture rect.
export async function createScenery(gl,state,fail){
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
  function paint(key,version,w,h,draw,density=2){
    let tex=canvases.get(key);
    if(tex&&tex.version===version)return tex;
    if(!tex){
      tex={canvas:new OffscreenCanvas(Math.ceil(w*density),Math.ceil(h*density))};
      canvases.set(key,tex);
    }
    const ctx=tex.canvas.getContext('2d');
    ctx.save();ctx.scale(density,density);ctx.clearRect(0,0,w,h);
    draw(ctx);ctx.restore();
    tex.version=version;
    return upload(tex,tex.canvas);
  }
  const bounds=await (await fetch('roxy3d/out10bounds/'+state.pack+'-bounds.json')).json();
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
  async function load(url,backup){
    let res=await fetch(url);
    if(!res.ok&&backup&&backup!==url)res=await fetch(backup);
    if(!res.ok)throw Error('missing scenery '+url);
    const b=await createImageBitmap(await res.blob(),{premultiplyAlpha:'premultiply'});
    try{return trimmed(b,url)}finally{b.close()}
  }
  function prepare(spec){
    if(!spec||assets.has(spec))return;
    const url=spec.url||dir+(spec.file_2x||spec.file);
    if(!textures.has(url))textures.set(url,load(url,spec.file&&dir+spec.file));
    const a={};
    assets.set(spec,a);
    return textures.get(url).then(tex=>a.tex=tex);
  }
  async function warm(list){
    // Bound the number of large concurrency-sensitive image decodes.
    let index=0;
    async function worker(){while(index<list.length)await prepare(list[index++])}
    await Promise.all(Array.from({length:6},worker));
  }
  const whole={u0:0,v0:0,u1:1,v1:1};
  let anchor,groundPlane,overlay,vehicle;
  function sprite(tex,x,y,w,h,z,alpha=1,plus=false,uv=whole,pose=null){
    if(alpha>0&&tex)queue.push({texture:tex.handle,x,y,w,h,z,alpha,plus,uv,pose,anchor,onFloor:groundPlane,overlay,vehicle});
  }
  function sheet(s,x,y,z,k=0,alpha=1,plus=false,pose=null){
    if(!s||alpha<=0)return;
    const entry=assets.get(s);
    if(!entry){prepare(s)?.catch(fail);return}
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
    let prints=0;
    for(let i=state.marks.length-1;i>=0;i--){
      const m=state.marks[i],age=Math.max(0,stamp-m.at)/(m.ring?480:7000);
      if(age>=1||(!m.ring&&++prints>30)){state.marks.splice(i,1);continue}
      anchor=[m.x,m.y];
      if(m.ring){
        const p=1-(1-age)**1.65,k=.25+.85*p;
        sprite(ring,m.x-18*k,m.y-7*k,36*k,14*k,m.z,1-p);
      }else if(m.spec){
        sheet(m.spec,m.x-m.spec.anchor[0],m.y-m.spec.anchor[1],m.z,0,.95*(1-Math.max(0,(age-.3)/.7)**1.65));
      }
    }
  }
  await warm([...Object.values(art.cat||{}).filter(s=>s.file),
    art.items.wet_print]);
  const lamps=new Map(),vehicles=[];
  for(const dirs of Object.values(art.vehicles||{}))for(const base of Object.values(dirs)){
    for(const v of [base,base.door_open].filter(Boolean)){
      vehicles.push(...v.slices||[v],...v.roof_rain||[],v.spray,v.wake);
      for(const k of ['light','light_indicator_only','light_brake','light_indicator']){
        if(v[k])lamps.set(v[k],{file:v[k],file_2x:v[k+'_2x'],w:v.w||base.w,h:v.h||base.h});
      }
    }
  }
  await warm([...vehicles,...lamps.values(),...state.police||[],art.puddle_splash,...Object.values(art.tyre_spray||{})].filter(s=>s?.file));
  function traffic(){
    for(const v of state.traffic){
      if(v.gone)continue;
      const [x,y]=P(v.u,v.lane),left=x-v.ax,top=y-v.ay;
      groundPlane=true;anchor=[x,y];
      let zTop=0;
      sheet(lamps.get(v.lights[v.lightMode][0]),left,top,4,0,1,true);
      if(v.indOnly&&v.signalling)sheet(lamps.get(v.indKey),left,top,4,0,1,true);
      // The visible side of the car is half a lane-width closer than
      // its axle. Mount all slices along that edge and level the wheels.
      groundPlane=false;
      const half=v.spec.width_tiles/2;
      anchor=[x-60*half,y+30*half];
      vehicle=true;
      for(const {p,rr} of v.parts){
        const z=depth(v.u+(p.du||0),v.lane);
        zTop=Math.max(zTop,z);
        sheet(p,left+p.x,top+p.y,z);
        if(rr)sheet(rr.spec,left+rr.spec.x,top+rr.spec.y,z,Math.max(0,rr.k),1,true);
      }
      vehicle=false;
      anchor=[x,y];
      for(const fx of [v.wake,v.spray]){
        if(!fx||+fx.a<=0)continue;
        groundPlane=fx===v.wake;
        sheet(fx.spec,x-fx.spec.anchor[0],y-fx.spec.anchor[1],fx===v.wake?4:zTop+1,fx.k,+fx.a,true);
      }
      for(const siren of state.sirens)if(siren.v===v){
        const red=Math.floor(stamp/250)%2===0;
        for(const {p} of siren.pcs||[]){
          const road=p.name.endsWith('_road'),lens=p.name.endsWith('_lens');
          if((road||lens)&&p.name.startsWith('red')!==red)continue;
          groundPlane=road;
          sheet(p,x+p.dx,y+p.dy,road?4:zTop+(lens?3:2),0,1,p.blend==='plus-lighter');
        }
      }
    }
  }
  const pack=dir.slice(0,-1)+'items/';
  const {layers,animation}=await (await fetch(pack+'manifest.json')).json();
  const gnomes=[];
  const itemList=[];
  for(const [key,p] of Object.entries(layers)){
    if(!/^(?:gnome-|pigeon-fly|soda|nachos)/.test(key))continue;
    [p.x,p.y,p.w,p.h]=p.rect;
    [p.columns,p.rows]=p.grid||[1,1];
    p.url=pack+(p.file_2x||p.file);
    itemList.push(p);
    if(p.spot)gnomes.push(p);
  }
  const wc=art.wc_indicator;
  await warm([...itemList,wc?.occupied,wc?.vacant,state.sign].filter(Boolean));
  function menusAndBirds(manual){
    const which=Math.floor(Date.now()/animation.menu.period_ms)%2;
    for(const [i,menu] of (manual?[]:state.menus).entries()){
      const p=layers[(i?'nachos':'soda')+(which?'-alternate':'')];
      const tex=assets.get(p).tex;
      for(const s of menu.spans||[]){
        const a=Math.max(s.x,p.x),b=Math.min(s.x+s.w,p.x+p.w);
        if(b>a)sprite(tex,a,p.y,b-a,p.h,s.z_index+1,1,false,{u0:(a-p.x)/p.w,u1:(b-p.x)/p.w,v0:0,v1:1});
      }
    }
    overlay=false;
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
      const duration=animation.pigeons.bus_flight_ms[i],ms=stamp-(b.start??-Infinity);
      const pose=!(ms>=0&&ms<duration)?0:ms<180?Math.floor(ms/45)
        :ms>duration-180?Math.min(4,Math.floor((duration-ms)/36)):4+Math.floor((ms-180)*.03)%6;
      const t=ms>=0&&ms<duration?ms/duration:0;
      const path=[[0,0,0,0],[.08,-18,-46,-20],[.3,14,-84,12],[.6,-10,-70,-14],[.9,6,-26,8],[1,0,0,0]];
      const progress=ease(t),j=path.findIndex(k=>k[0]>progress);
      const l=path[j-1],r=path[j],u=(progress-l[0])/(r[0]-l[0]);
      const at=n=>l[n]+u*(r[n]-l[n]),a=at(3)*Math.PI/180;
      anchor=[b.x,b.y];
      sprite(assets.get(fly).tex,-16,-25,32,34,120,1,false,
        {u0:pose/10,u1:(pose+1)/10,v0:i/4,v1:(i+1)/4},
        {x:b.x+at(1),y:b.y+at(2),c:Math.cos(a),s:Math.sin(a)});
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
      const tex=paint('board',mq.lines,640,116,c=>{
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
          c.fillText(r.text,320,y+r.size/2);y+=r.size+4;
        }
      },3);
      for(const {a,b,z} of mq.spans)mapped(tex,mq.quad[0],mq.quad[1],mq.quad[3],z,fade,false,a,b);
    }
    for(const l of state.leds){
      if(l.version!==l.key){l.version=l.key;l.tex=upload(l.tex||{},l.cv)}
      mapped(l.tex,...l.plane,901,1,true);
    }
    posters(true);
  }
  function posters(draw){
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
          }).catch(()=>{if(s.src===src)state.posterReady(s,false)});
      }
      if(draw&&s.ready){
        const [tl,tr,bl]=s.plane,w=tr[0]-tl[0];
        sprite(s.poster,0,0,w,bl[1]-tl[1],500,1,false,s.crop,{x:tl[0],y:tl[1],skewY:(tr[1]-tl[1])/w});
      }
    }
  }
  function television(){
    const p=state.props;
    if(p.quad&&p.on&&p.tvYuleOn&&art.tv_yule){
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
  }
  const pollRoot=dir.slice(0,-1)+'poll/';
  const poll=(await (await fetch(pollRoot+'manifest.json')).json()).render_layers;
  const cloth=state.cloth=document.createElement('canvas');
  cloth.id='gl-cloth';cloth.hidden=true;
  const w=cloth.width=504,h=cloth.height=576;
  const out=cloth.getContext('2d');
  for(const p of poll){
    p.url=pollRoot+p.file_2x;
    if(!p.name.startsWith('hold_')){await prepare(p);continue}
    const b=await createImageBitmap(await (await fetch(p.url)).blob());
    out.drawImage(b,0,0);b.close();
  }
  state.world.append(cloth);
  function projection(){
    for(const p of poll){
      if(state.hold&&p.name.startsWith('projector_'))sheet(p,p.x,p.y,p.z_index,0,1,true);
      if(state.roll>=0&&p.state==='motion')sheet(p,p.x,p.y,p.z_index,state.roll);
    }
  }
  // Street overlay changes are infrequent. Keep the start and end of
  // each transition so the renderer never needs a computed style.
  await warm(state.overlays.flatMap(o=>o.layers));
  const spill=paint('spill',0,150,96,c=>{
    c.scale(1,96/150);
    const g=c.createRadialGradient(75,75,0,75,75,75);
    g.addColorStop(0,'rgba(255,196,120,.55)');
    g.addColorStop(.55,'rgba(255,150,80,.18)');g.addColorStop(1,'transparent');
    c.fillStyle=g;c.fillRect(0,0,150,150);
  });
  const start=performance.now();
  function street(){
    for(const o of state.overlays){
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
        const glint=p.name==='snarkers_glint',t=(stamp-start)/5300%1;
        const alpha=glint?t<.05?1:t>=.46&&t<.49?.8:0:1;
        sheet(p,p.x,p.y,3,0,o.alpha*alpha,glint);
      }
    }
    for(let i=state.spills.length-1;i>=0;i--){
      const e=state.spills[i],t=Math.max(0,stamp-e.at)/1400;
      if(t>=1){state.spills.splice(i,1);continue}
      const u=1-(1-t)**1.68,a=u<.25?4*u:(1-u)/.75,k=u<.25?.6+.4*a:1.1-.1*a;
      sprite(spill,e.x-75*k,e.y-48*k,150*k,96*k,3,a,true);
    }
  }
  const winter=state.winter;
  if(winter.on)await warm([art.tv_yule,...winter.sheets.map(([,spec])=>spec),
    ...new Set(winter.train?.kinds.flat()||[]),...(winter.ice?.list||[]).map(i=>i.sh)]);
  function christmas(){
    for(const el of winter.train?.els||[]){
      const c=el.glCar;
      if(c)sheet(c.spec,c.x,c.y,c.z);
    }
    for(const [el,spec] of winter.sheets){
      if(!el.glAt||el.style.visibility==='hidden')continue;
      const {x,y,angle,sy}=el.glAt,[ax,ay]=spec.anchor;
      const snow=winter.snow;
      const k=snow?.state==='rebuild'&&el===snow.el?Math.min(1,snow.t/.7):1;
      const scale=k<.7?.15+.97*k/.7:1.12-.12*(k-.7)/.3;
      sheet(spec,-ax,-ay,+el.style.zIndex,el.glFrame,1,false,
        {x,y,c:Math.cos(angle),s:Math.sin(angle),sx:scale,sy:sy*scale});
    }
    for(const s of winter.shadows){
      if(s.el.style.visibility==='hidden')continue;
      const {x,y}=s.el.glAt||s;
      const tex=paint('shadow'+s.w,0,s.w,11,c=>{
        c.scale(s.w,11);
        const g=c.createRadialGradient(.5,.5,0,.5,.5,.5);
        g.addColorStop(0,'rgba(12,16,34,.4)');g.addColorStop(1,'rgba(12,16,34,0)');
        c.fillStyle=g;c.fillRect(0,0,1,1);
      });
      sprite(tex,x-s.w/2,y-6,s.w,11,+s.el.style.zIndex);
    }
    for(const el of state.gifts){
      const g=el.glGift;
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
    queue=items;stamp=t;fade=cam.mqa??1;
    vehicle=overlay=groundPlane=false;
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
    // Job 48. Keep the existing page-driven art for the registered angle.
    // The exported model already contains the fixed scenery and fixtures.
    overlay=true;
    if(!manual){

      if(winter.on)christmas();
      lettering();television();projection();street();
      const indicator=state.wc.busy?wc?.occupied:wc?.vacant;
      if(indicator)sheet(indicator,indicator.x,indicator.y,indicator.z_index??902,0,1,indicator.blend==='plus-lighter');

    }
    if(manual)posters(false);
    menusAndBirds(manual);
  }
  if(gl.getError()!==gl.NO_ERROR)throw Error('scenery upload');
  return {collect,blank,stats:()=>({textures:textures.size,bytes,posters:state.signs.filter(s=>s.ready).length})};
}
