// Motion records belong to the simulation. No per-frame style, animation
// or layout queries. Upload a sheet once and change just its texture rect.
export async function createScenery(gl,state,fail){
  const {art,dir,depth,P}=state;
  const textures=new Map(),assets=new Map(),canvases=new Map();
  let bytes=0,queue,stamp,fade;
  function upload(tex,image){
    const first=!tex.handle;
    if(first)tex.handle=gl.createTexture();
    gl.activeTexture(gl.TEXTURE5);
    gl.bindTexture(gl.TEXTURE_2D,tex.handle);
    if(first){
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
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
      tex.width=image.width;tex.height=image.height;
    }
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.activeTexture(gl.TEXTURE0);
    if(first&&gl.getError()!==gl.NO_ERROR)throw Error('scenery upload');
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
  async function load(url,backup){
    let res=await fetch(url);
    if(!res.ok&&backup&&backup!==url)res=await fetch(backup);
    if(!res.ok)throw Error('missing scenery '+url);
    const b=await createImageBitmap(await res.blob(),{premultiplyAlpha:'premultiply'});
    try{return upload({},b)}finally{b.close()}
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
  function sprite(tex,x,y,w,h,z,alpha=1,plus=false,uv=whole,pose=null){
    if(alpha>0&&tex)queue.push({texture:tex.handle,x,y,w,h,z,alpha,plus,uv,pose});
  }
  function sheet(s,x,y,z,k=0,alpha=1,plus=false){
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
    sprite(tex,x,y,w,h,z,alpha,plus,uv);
  }
  const ring=paint('ring',0,36,14,c=>{
    c.strokeStyle='rgba(200,225,255,.35)';c.beginPath();c.ellipse(18,7,17,6,0,0,Math.PI*2);c.stroke();
  });
  function ground(){
    let prints=0;
    for(let i=state.marks.length-1;i>=0;i--){
      const m=state.marks[i],age=Math.max(0,stamp-m.at)/(m.ring?480:7000);
      if(age>=1||(!m.ring&&++prints>30)){state.marks.splice(i,1);continue}
      if(m.ring){
        const p=1-(1-age)**1.65,k=.25+.85*p;
        sprite(ring,m.x-18*k,m.y-7*k,36*k,14*k,m.z,1-p);
      }else if(m.spec){
        sheet(m.spec,m.x-m.spec.anchor[0],m.y-m.spec.anchor[1],m.z,0,.95*(1-Math.max(0,(age-.3)/.7)**1.65));
      }
    }
  }
  function leaves(){
    const [x,y,w,h]=state.box;
    for(const l of state.front.leaves){
      if(!l.points)continue;
      const tex=paint(l,state.front.p,w,h,c=>{
        const [[ax,ay],[bx,by]]=l.points;
        c.translate(-x,-y);
        function line(k,z){c.lineTo(ax+k*(bx-ax),ay+k*(by-ay)-z)}
        function fill(height,color){
          c.beginPath();line(0,0);line(1,0);line(1,height);line(0,height);c.closePath();
          c.fillStyle=color;c.fill();
        }
        fill(state.frontHeight,'rgba(150,182,220,.13)');
        const path=new Path2D();
        path.moveTo(ax,ay);path.lineTo(bx,by);path.lineTo(bx,by-state.frontHeight);path.lineTo(ax,ay-state.frontHeight);path.closePath();
        fill(13,'rgba(22,24,32,.9)');
        c.strokeStyle='rgba(215,232,255,.22)';c.lineWidth=2;
        c.beginPath();line(.25,120);line(.62,32);c.stroke();
        c.strokeStyle='rgba(200,204,214,.9)';c.lineWidth=2.4;c.lineCap='round';
        c.beginPath();line(.12,64);line(.88,64);c.stroke();
        c.strokeStyle='rgba(18,20,27,.95)';c.lineWidth=3.2;c.lineJoin='round';c.stroke(path);
      });
      sprite(tex,x,y,w,h,l.z,.5+.5*fade);
    }
  }
  await warm([...state.loops.map(l=>l.p),...Object.values(art.cat||{}).filter(s=>s.file),
    ...art.door_anims||[],art.items.wet_print]);
  function collect(items,t,cam){
    queue=items;stamp=t;fade=cam.mqa??1;
    const dip=state.neon();
    const pink=dip?1-(dip.keys.findLast(([at])=>at<=(t-dip.t)/950)?.[1]||0):1;
    for(const l of state.loops){
      const p=l.p;
      if(l.off)continue;
      const opacity=p.mqfade||/^wet_glass_/.test(p.name)?fade:/^wet_entrance_neon/.test(p.name)?pink:1;
      sheet(p,p.x,p.y,p.z_index??3,Math.max(0,l.frame),opacity,p.blend!=='source-over');
    }
    for(const n of state.npcs){
      if(!n.spec)continue;
      const [x,y]=P(n.u,n.v);
      sheet(n.spec,x-n.spec.anchor[0],y-n.spec.anchor[1],depth(n.u,n.v),Math.max(0,n.f));
    }
    for(const s of state.shots)sheet(s.spec,s.x,s.y,s.z,Math.floor(s.t*(s.spec.fps||24)),1,s.additive);
    ground();leaves();
  }
  return {collect,blank,stats:()=>({textures:textures.size,bytes})};
}
