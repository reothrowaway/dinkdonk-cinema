import * as T from 'three';

// The booth's green monochrome monitor (owner, 30 Dec 2026: "I like the green monochrome PC too"). A real text screen: the state of
// the house on top, the chat below, line by line as it comes in. p = the glass from the model: middle, size, how far it bulges.
const COLS=44,ROWS=22,W=1024,H=768,cw=W*.92/COLS,ch=H*.92/ROWS;
// A green tube: the picture on the curved glass, scan lines, a haze round the letters, the lamp mirrored in it.
function tube(p,texture){
  const g=new T.PlaneGeometry(p.w,p.h,24,18),at=g.attributes.position;
  for(let i=0;i<at.count;i++){const x=at.getX(i)/(p.w/2),y=at.getY(i)/(p.h/2);at.setZ(i,p.bulge*(1-(x*x+y*y)/2)-p.bulge);}
  const mat=new T.ShaderMaterial({uniforms:{text:{value:texture},t:{value:0},size:{value:new T.Vector2(p.w/2,p.h/2)}},
    vertexShader:'varying vec2 at;varying vec3 n,e;void main(){at=uv;vec4 q=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-q.xyz;gl_Position=projectionMatrix*q;}',
    fragmentShader:`uniform sampler2D text;uniform float t;uniform vec2 size;varying vec2 at;varying vec3 n,e;void main(){
      vec2 c=at*2.-1.;vec2 q=abs(c)*size-size+.021;float edge=smoothstep(.0205,.0165,length(max(q,0.))+min(max(q.x,q.y),0.)),l=texture2D(text,at).r,line=.80+.20*sin(at.y*768.*1.5708);
      line=mix(line,.9,clamp(fwidth(at.y)*500.,0.,1.));                 // (scan lines fade before they would flicker)
      float haze=textureLod(text,at,4.).r*.22+textureLod(text,at,6.).r*.20,roll=.96+.04*sin(at.y*5.-t*2.2);
      vec3 green=vec3(.055,1.,.12);
      // the tube light over the desk, mirrored in the curved glass: it slides as the viewer moves
      vec3 N=normalize(n),E=normalize(e);vec2 m=(c-vec2(-.50,.62)-(N.xy-E.xy)*.35)/vec2(.24,.055);float glare=.16*exp(-dot(m,m))+.02*exp(-dot(m,m)*.12);
      gl_FragColor=vec4((green*(l*1.05*line+haze)*roll*(1.-.18*dot(c,c))+vec3(.0022,.0060,.0030)+vec3(.80,.92,1.)*glare)*edge,1.);}`});
  const mesh=new T.Mesh(g,mat);mesh.frustumCulled=false;mesh.position.set(p.x,p.y,p.z);mesh.rotation.set(p.lean||0,p.ry||0,0,'YXZ');
  return {mesh,mat};
}
const sheet=()=>{
  const canvas=document.createElement('canvas');canvas.width=W;canvas.height=H;
  const texture=new T.CanvasTexture(canvas);texture.colorSpace=T.NoColorSpace;texture.generateMipmaps=true;texture.minFilter=T.LinearMipmapLinearFilter;texture.anisotropy=8;
  return {canvas,texture,ctx:canvas.getContext('2d')};
};

/** Another tube of the booth. what = {key(): the picture's content as a string, paint(ctx, width, height, put)}; put(text, column, line) writes in 44 columns by 22 lines. */
export function makeScreen(p,what){
  const {texture,ctx}=sheet(),{mesh,mat}=tube(p,texture);let was=null,last=-1e9;
  const put=(text,col,row,bright=1)=>{ctx.fillStyle='rgba(255,255,255,'+bright+')';let i=0;for(const c of String(text)){if(c!==' '&&col+i<COLS)ctx.fillText(c,W*.04+(col+i)*cw,H*.04+(row+.5)*ch,cw*1.15);i++;}};
  return {mesh,wake(){last=-1e9;},draw(now){
    mat.uniforms.t.value=now/1000%1000;if(now-last<400)return;last=now;
    const key=what.key();if(key===was)return;was=key;
    ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);ctx.textBaseline='middle';ctx.font='700 '+(ch*.86)+'px Consolas, "Courier New", monospace';
    try{what.paint(ctx,W,H,put);}catch(e){console.warn('[booth] screen',e);}
    texture.needsUpdate=true;
  }};
}

// A lettered display: green fluorescent, amber, red LED dots, or black on a lit green-yellow LCD. lines() gives its text.
const STYLES={vfd:[[.05,.95,.42],[.0015,.0040,.0030],0],amber:[[1.25,.46,.02],[.0040,.0022,.0010],0],led:[[1.6,.045,.015],[.0060,.0012,.0010],1],lcd:[[.012,.020,.006],[.150,.235,.030],0]};
// the red signs have real 5 x 7 dot letters: five columns each, the lowest bit on top, from the space to the Z
const DOTS=('0000000000 00005f0000 0007000700 147f147f14 242a7f2a12 2313086462 3649562050 0000070000 001c224100 0041221c00 2a1c7f1c2a 08083e0808 0050300000 0808080808 0000606000 2010080402 '+
  '3e5149453e 00427f4000 4261514946 2141454b31 1814127f10 2745454539 3c4a494930 0171090503 3649494936 064949291e 0036360000 0056360000 0814224100 1414141414 0041221408 0201510906 324979413e '+
  '7e1111117e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e4149497a 7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e 7f09090906 3e4151215e 7f09192946 '+
  '4649494931 01017f0101 3f4040403f 1f2040201f 3f4038403f 6314081463 0708700807 6151494543').split(' ').map(g=>g.match(/../g).map(h=>parseInt(h,16)));
export function makeDisplay(p,lines){
  const px=26,canvas=document.createElement('canvas');canvas.width=p.cols*px;canvas.height=p.rows*px*1.75;
  const ctx=canvas.getContext('2d'),texture=new T.CanvasTexture(canvas),[ink,back,dots]=STYLES[p.style]||STYLES.vfd;texture.colorSpace=T.NoColorSpace;texture.anisotropy=8;
  const mat=new T.ShaderMaterial({uniforms:{text:{value:texture},ink:{value:new T.Vector3(...ink)},back:{value:new T.Vector3(...back)},grid:{value:new T.Vector2(p.cols*6,p.rows*10)},dots:{value:dots}},
    vertexShader:'varying vec2 at;void main(){at=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform sampler2D text;uniform vec3 ink,back;uniform vec2 grid;uniform float dots;varying vec2 at;void main(){
      float l=texture2D(text,at).r;
      if(dots>.5){vec2 g=at*grid,c=(floor(g)+.5)/grid;float on=smoothstep(.35,.60,textureLod(text,c,0.).r),d=length(fract(g)-.5),w=max(fwidth(g.x),fwidth(g.y));l=mix(on*smoothstep(.46,.30,d),on*.62,clamp(w*1.6-.4,0.,1.));}
      gl_FragColor=vec4(mix(back,ink,l),1.);}`});
  const g=new T.Group(),mesh=new T.Mesh(new T.PlaneGeometry(p.w,p.h).rotateX(-Math.PI/2),mat);mesh.frustumCulled=false;g.add(mesh);g.position.set(p.x,p.y,p.z);g.rotation.set(p.lean||0,p.ry||0,0,'YXZ');
  let was=null,last=-1e9;
  return {mesh:g,wake(){last=-1e9;},draw(now){
    if(now-last<(p.style==='led'?110:300))return;last=now;
    // too long for its line: it wanders
    let rows=(lines()||[]).slice(0,p.rows).map(t=>{t=String(t);if(t.length<=p.cols)return t;const w=t+'   ',k=Math.floor(now/320)%w.length;return (w+w).slice(k,k+p.cols);});const key=rows.join('\n');if(key===was)return;was=key;
    ctx.fillStyle='#000';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.fillStyle='#fff';ctx.textBaseline='middle';ctx.textAlign='center';ctx.font='700 '+px*1.55+'px Consolas, "Courier New", monospace';
    const h=canvas.height/p.rows;rows.forEach((t,r)=>{const from=p.rows===1?(p.cols-t.length)/2:0;[...t].forEach((c,i)=>{if(c===' ')return;
      const g=p.style==='led'&&DOTS[c.normalize('NFD').toUpperCase().charCodeAt(0)-32];
      if(g)g.forEach((bits,x)=>{for(let y=0;y<7;y++)if(bits>>y&1)ctx.fillRect(((from+i)*6+x)*px/6-.3,(r*10+1+y)*h/10-.3,px/6+.6,h/10+.6);});
      else ctx.fillText(c,(from+i+.5)*px,(r+.52)*h,px*1.02);});});
    texture.needsUpdate=true;
  }};
}

export function makeTerminal(p,{win,rows}){
  const canvas=document.createElement('canvas');canvas.width=W;canvas.height=H;
  const ctx=canvas.getContext('2d'),texture=new T.CanvasTexture(canvas),log=[];
  texture.colorSpace=T.NoColorSpace;texture.generateMipmaps=true;texture.minFilter=T.LinearMipmapLinearFilter;texture.anisotropy=8;
  const {mesh,mat}=tube(p,texture);
  const clean=s=>String(s||'').normalize('NFC').replace(/[^\x20-\x7e\p{L}\p{N}]/gu,'').trim();
  function say(nick,text){
    if(!clean(text))return;
    let line=clean(nick)+': '+clean(text);
    const out=[];while(line&&out.length<3){let k=COLS-2;if(line.length>k){const b=line.lastIndexOf(' ',k);if(b>20)k=b;}out.push(line.slice(0,k));line=line.slice(k).trim();}
    if(line)out[2]=out[2].slice(0,COLS-5)+'...';
    log.push(...out.map((l,i)=>(i?'  ':'>')+l));if(log.length>40)log.splice(0,log.length-40);dirty=true;
  }
  win.SB?.on?.('msg',m=>say(m.nick||m.user,m.text||m.data||m.message));
  let dirty=true,last=-1e9,was='';
  return {mesh,texture,say,wake(){last=-1e9;},   // (something was just pressed: don't wait for the next turn)
    /** at most four times a second, and only when something changed */
    draw(now){
      mat.uniforms.t.value=now/1000%1000;
      if(now-last<250)return;last=now;
      const d=new Date(),blink=Math.floor(now/500)%2,top=rows(),key=JSON.stringify(top)+d.getMinutes()+blink;
      if(!dirty&&key===was)return;was=key;dirty=false;
      ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);ctx.save();ctx.translate(W*.04,H*.04);ctx.textBaseline='middle';ctx.font='700 '+(ch*.86)+'px Consolas, "Courier New", monospace';
      const put=(text,col,row,bright=1)=>{ctx.fillStyle='rgba(255,255,255,'+bright+')';let i=0;for(const c of text){
        const x=(col+i++)*cw,y=(row+.5)*ch;if(c==='\u2588')ctx.fillRect(x+1,y-ch*.34,cw-2.5,ch*.68);else if(c==='\u2591'){ctx.globalAlpha=.22;ctx.fillRect(x+1,y-ch*.34,cw-2.5,ch*.68);ctx.globalAlpha=1;}
        else if(c!==' ')ctx.fillText(c,x,y,cw*1.15);}};
      const clock=String(d.getHours()).padStart(2,'0')+(blink?':':' ')+String(d.getMinutes()).padStart(2,'0');
      ctx.fillStyle='#fff';ctx.fillRect(-4,0,COLS*cw+8,ch);ctx.save();ctx.globalCompositeOperation='destination-out';put('DINK DONK CINEMA  HOUSE CONTROL',1,0);put(clock,COLS-6,0);ctx.restore();ctx.globalCompositeOperation='destination-over';ctx.fillStyle='#000';ctx.fillRect(-W,-H,3*W,3*H);ctx.globalCompositeOperation='source-over';
      top.forEach(([a,b,c],i)=>{put(a,0,i+2,.8);put(clean(b)===b.trim()?b.slice(0,c?COLS-7-c.length:COLS-7):b,6,i+2);put(c||'',COLS-(c||'').length,i+2);});
      const y0=top.length+3;put('-'.repeat(COLS),0,y0,.45);put(' CHAT ',3,y0);
      const room=ROWS-y0-2,lines=log.slice(-room);lines.forEach((l,i)=>put(l,0,y0+1+i,l[0]==='>'?.95:.8));if(blink)put('\u2588',0,Math.min(ROWS-1,y0+1+lines.length));
      ctx.restore();texture.needsUpdate=true;
    }};
}
