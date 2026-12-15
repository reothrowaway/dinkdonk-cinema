// node roxy3d/tools/lobby-depth.mjs --check   (always checks, always native 2x)
// Default out10t + items, bridge off, poll open. PNG codec from room-depth.mjs.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { inflateSync, deflateSync, crc32 } from 'node:zlib';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

function readPng(file) {
  const b = readFileSync(file);
  let o = 8, w, h, ct;
  const idat = [];
  while (o < b.length) {
    const n = b.readUInt32BE(o), t = b.toString('ascii', o + 4, o + 8);
    if (t === 'IHDR') {
      w = b.readUInt32BE(o + 8); h = b.readUInt32BE(o + 12); ct = b[o + 17];
      if (b[o + 16] !== 8 || (ct !== 6 && ct !== 2) || b[o + 20] !== 0) throw new Error(`${file}: only RGB(A)8 non-interlaced`);
    }
    if (t === 'IDAT') idat.push(b.subarray(o + 8, o + 8 + n));
    o += 12 + n;
  }
  const raw = inflateSync(Buffer.concat(idat)), bpp = ct === 6 ? 4 : 3, s = w * bpp;
  const un = Buffer.alloc(w * h * bpp);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (s + 1)], r = y * (s + 1) + 1, d = y * s;
    for (let x = 0; x < s; x++) {
      const a = x >= bpp ? un[d + x - bpp] : 0, u = y ? un[d - s + x] : 0, c = x >= bpp && y ? un[d - s + x - bpp] : 0;
      let v = raw[r + x];
      if (f === 1) v += a; else if (f === 2) v += u; else if (f === 3) v += (a + u) >> 1;
      else if (f === 4) { const p = a + u - c, pa = Math.abs(p - a), pb = Math.abs(p - u), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? u : c; }
      un[d + x] = v & 255;
    }
  }
  if (bpp === 4) return { w, h, px: un };
  const px = Buffer.alloc(w * h * 4);
  for (let i = 0, j = 0; i < w * h; i++, j += 3) { px[i * 4] = un[j]; px[i * 4 + 1] = un[j + 1]; px[i * 4 + 2] = un[j + 2]; px[i * 4 + 3] = 255; }
  return { w, h, px };
}
function chunk(type, data) {
  const out = Buffer.alloc(12 + data.length);
  out.writeUInt32BE(data.length, 0); out.write(type, 4, 'ascii'); data.copy(out, 8);
  out.writeUInt32BE(crc32(Buffer.concat([Buffer.from(type, 'ascii'), data])), 8 + data.length);
  return out;
}
function writePng(file, { w, h, px }) {
  const s = w * 4, raw = Buffer.alloc(h * (s + 1));
  for (let y = 0; y < h; y++) {   // filter 1 (sub): the depth map is flat runs, sub compresses it well
    raw[y * (s + 1)] = 1;
    for (let x = 0; x < s; x++) raw[y * (s + 1) + 1 + x] = (px[y * s + x] - (x >= 4 ? px[y * s + x - 4] : 0)) & 255;
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 6;
  writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr),
    chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]));
}

const root = fileURLToPath(new URL('../', import.meta.url));
const packName=process.argv.includes('--xmas')?'out10x9':'out10t';
const dest = join(root, packName+'depth');
const json = (suffix, name='manifest') => JSON.parse(readFileSync(join(root, packName+suffix, name+'.json')));
const m=json(''), mq=json('m','marquee'), poll=json('poll'), items=json('items').layers;
// Precompute transparent margins common to ALL frames. No pack writes.
// Keep a one-texel transparent guard on every cut edge for bilinear sampling.
function bounds({root,readPng,packName,m,poll,items}){
  let total=0,saved=0;
  const result={},seen=new Set();
  function add(pack,s){
    if(!s?.file_2x)return;
    const file=pack+'/'+s.file_2x;
    if(seen.has(file))return;
    seen.add(file);
    const cols=s.columns||s.grid?.[0]||1,rows=s.rows||s.grid?.[1]||1;
    const {w,h,px}=readPng(join(root,file));
    if(w*h<16384)return;
    const cw=w/cols,ch=h/rows;
    assert(Number.isInteger(cw)&&Number.isInteger(ch),file);
    let l=cw,t=ch,r=0,b=0;
    for(let i=3;i<px.length;i+=4)if(px[i]){
      const x=(i>>2)%cw,y=Math.floor((i>>2)/w)%ch;
      l=Math.min(l,x);r=Math.max(r,x+1);t=Math.min(t,y);b=Math.max(b,y+1);
    }
    if(!r)l=t=0;
    l=Math.max(0,l-1);t=Math.max(0,t-1);
    r=Math.min(cw,r+1);b=Math.min(ch,b+1);
    const delta=w*h-(r-l)*(b-t)*cols*rows;
    total+=4*w*h;
    if(delta<w*h*.12||delta<8192)return;
    result[file]=[cols,rows,cw,ch,l,t,r-l,b-t];
    saved+=4*delta;
  }
  for(const s of poll.render_layers)if(s.state==='motion')add(packName+'poll',s);
  for(const s of m.prop_loops)add(packName,s);
  for(const key of ['beam-a','beam-b','haze','tv-flicker'])add(packName+'items',items[key]);
  for(const dirs of Object.values(m.vehicles))for(const base of Object.values(dirs)){
    for(const v of [base,base.door_open].filter(Boolean)){
      for(const key of ['light','light_indicator_only','light_brake','light_indicator'])add(packName,{file_2x:v[key+'_2x']});
      for(const s of [...v.slices||[],...v.roof_rain||[],v.spray,v.wake])add(packName,s);
    }
  }
  for(const s of [...m.door_anims||[],...Object.values(m.cat||{})])add(packName,s);
  const dir=join(root,'out10bounds');
  mkdirSync(dir,{recursive:true});
  writeFileSync(join(dir,packName+'-bounds.json'),JSON.stringify(result,null,0)+'\n');
  console.log(packName,Object.keys(result).length,total/1048576,saved/1048576);
}
if(process.argv.includes('--bounds')){
  bounds({root,readPng,packName,m,poll,items});
  process.exit(0);
}
const plate=readPng(join(root,packName,m.lit_bg_dry_2x));
const {w:W,h:H}=plate;
assert(W===3840 && H===2160 && m.brief95 && m.brief104);
const pieces=[];
function add(pack,s,role='fixed',extra={}) {
  const {name,x,y,w,h,z_index:z,file_2x:file}=s;
  assert([x,y,w,h,z].every(Number.isInteger) && z>=0 && (z<=65535||role==='festoon'), name);
  pieces.push({name,pack:packName+pack,file,x,y,w,h,z,role,...extra});
}
const tops=new Set(['restroom_closet_wall','partition_left','restroom_side_wall']);
function top(o,s){
  const [u,v,U,V]=s.footprint||o.footprint, H=s.height_px||o.height_px;
  const pts=[[u,v],[U,v],[U,V],[u,V]].map(([a,b])=>[900+60*(a-b),350+30*(a+b)-H]);
  const cx=(pts[0][0]+pts[2][0])/2, cy=(pts[0][1]+pts[2][1])/2;
  const polygon=pts.map(([x,y])=>{
    const f=1.5/Math.hypot(x-cx,y-cy);
    return [+(x+(x-cx)*f).toFixed(2),+(y+(y-cy)*f).toFixed(2)];
  });
  const xs=polygon.map(p=>p[0]),ys=polygon.map(p=>p[1]),x=Math.floor(Math.min(...xs)),y=Math.floor(Math.min(...ys));
  add('',{name:s.name+'_top',x,y,w:Math.ceil(Math.max(...xs))-x,h:Math.ceil(Math.max(...ys))-y,z_index:s.z_index},'fixed',{polygon});
}
for(const o of m.occluders){
  const children=o.depth_slices||[];
  const role=/^glass_(left|right)/.test(o.name)?'fade':o.name==='bridge_board'?'disabled':
    o.name==='christmas_festoon'?'festoon':o.name==='winter_trim_1313_3'?'poll-trim':o.name==='corridor_standee_1'?'poll-up':o.name==='entrance_neon'?'neon':'fixed';
  if(children.length) add('',{...o,z_index:Math.min(...children.map(s=>s.z_index))},role,{seam:true});
  for(const s of children.length?children:[o]){
    if(tops.has(o.name))top(o,s);
    add('',s,role,/occ_restroom_side_wall_01\.png$/.test(s.file)&&s.w===159&&s.h===99?{trim:true}:{});
  }
}
add('m',{...mq.parents.body,name:'marquee_body_whole',z_index:Math.min(...mq.render_layers.map(s=>s.z_index))},'fade',{seam:true});
for(const s of mq.render_layers)add('m',s,'fade');
for(const s of json('l','leader').render_layers)add('l',s);
for(const s of m.claw.chase_layers)add('',s,'light');
for(const s of json('ps','props').render_layers)add('ps',s,'light');
for(const s of poll.render_layers)add('poll',s,'poll',{grid:[s.columns,s.rows],state:s.state});
for(const [name,s] of Object.entries(items)){
  const [x,y,w,h]=s.rect;
  const base={name,x,y,w,h,file_2x:s.file_2x,z_index:s.depth};
  if(typeof s.depth==='string'){
    const [a,b]=name.startsWith('soda')?[1181.5,1286.5]:[1298.5,1407.5];
    for(const sl of m.occluders.find(o=>o.name==='partition_right').depth_slices){
      if(Math.min(b,sl.x+sl.w)-Math.max(a,sl.x)<1)continue;
      add('items',{...base,z_index:sl.z_index+1},'menu',{span:[sl.x,sl.x+sl.w]});
    }
  }else{
    const role=['payphone','gumball','j6'].includes(name)?'fixed':name==='bridge-base'?'patch':
      /^bridge-|^occ_bridge|^pigeon-\d/.test(name)?'unused':'animated';
    add('items',base,role,{grid:s.grid});
  }
}
// Sort stably by paint order. Bake the missing foreground color once above base+video.
// Fixed depth is independent of whether the source RGB already exists on the plate.
const N=W*H, color=Buffer.alloc(N*4), z1=new Uint16Array(N), z2=new Uint16Array(N);
const a1=new Float32Array(N),a2=new Float32Array(N),count=new Uint8Array(N);
const over=(a,b)=>a+b*(1-a);
function polyAlpha(p,x,y){
  let n=0;
  for(let j=0;j<4;j++)for(let i=0;i<4;i++){
    const u=x+(i+.5)/8,v=y+(j+.5)/8;
    if(p.every(([a,b],k)=>{const [c,d]=p[(k+1)%4];return (c-a)*(v-b)>=(d-b)*(u-a)}))n++;
  }
  return Math.round(255*n/16);
}
for(const s of pieces.toSorted((a,b)=>a.z-b.z)){
  const im=s.file?readPng(join(root,s.pack,s.file)):null;
  const [cols,rows]=s.grid||[1,1];
  if(im)assert(im.w===2*s.w*cols && im.h===2*s.h*rows,s.file+' '+im.w+'x'+im.h+' vs '+[2*s.w*cols,2*s.h*rows]);
  const c=s.check={visible:0,opaque:0,different:0,maxDelta:0,softDifferent:0};
  for(let y=0;y<2*s.h*rows;y++)for(let x=0;x<2*s.w*cols;x++){
    const X=s.x*2+x%(s.w*2), Y=s.y*2+y%(s.h*2);
    if(X<0||X>=W||Y<0||Y>=H||s.trim&&x>=286&&y>=20||s.span&&(X<s.span[0]*2||X>=s.span[1]*2))continue;
    const i=Y*W+X,p=i*4,t=im?(y*im.w+x)*4:p,px=im?.px||plate.px;
    const alpha=im?px[t+3]:polyAlpha(s.polygon,X/2,Y/2);
    if(!alpha)continue;
    c.visible++;
    const d=Math.max(Math.abs(px[t]-plate.px[p]),Math.abs(px[t+1]-plate.px[p+1]),Math.abs(px[t+2]-plate.px[p+2]));
    if(alpha===255){c.opaque++;if(d)c.different++;c.maxDelta=Math.max(c.maxDelta,d)}
    else if(d)c.softDifferent++;
    if(s.role!=='fixed')continue;
    const a=alpha/255,b=color[p+3]/255*(1-a);
    for(let k=0;k<3;k++)color[p+k]=Math.round((px[t+k]*a+color[p+k]*b)/(a+b));
    color[p+3]=Math.round(255*(a+b));
    if(z1[i]!==s.z){
      if(a1[i]){z2[i]=z1[i];a2[i]=over(a1[i],a2[i])}
      z1[i]=s.z;a1[i]=0;count[i]++;
    }
    a1[i]=over(a,a1[i]);
  }
  s.matchesOpaque=c.opaque?c.different===0:null;
  s.matchesPlate=c.visible?!c.different&&!c.softDifferent:null;
}
mkdirSync(dest,{recursive:true});
for(const [name,z,a] of [['_depth',z1,a1],['_depth2',z2,a2]]){
  const px=Buffer.alloc(N*4);
  for(let i=0;i<N;i++){px[4*i]=z[i]>>8;px[4*i+1]=z[i]&255;px[4*i+2]=Math.round(a[i]*255);px[4*i+3]=255}
  const out=join(dest,name+'@2x.png');
  writePng(out,{w:W,h:H,px});
  assert(readPng(out).px.equals(px));
}
writePng(join(dest,'foreground@2x.png'),{w:W,h:H,px:color});
const fixed=pieces.filter(s=>s.role==='fixed'), sum=k=>fixed.reduce((n,s)=>n+s.check[k],0);
const stats={pieces:pieces.length,fixed:fixed.length,opaque:sum('opaque'),different:sum('different'),
  exact:fixed.filter(s=>s.matchesPlate).length,covered:count.filter(n=>n>0).length,
  overlap:count.filter(n=>n>1).length,threePlus:count.filter(n=>n>2).length,
  softOver:count.filter((n,i)=>n>1&&a1[i]<1).length};
const ids=test=>pieces.flatMap((s,i)=>test(s)?[i]:[]);
const result={plate:m.lit_bg_dry_2x,size:[W,H],stats,
  note:'Indices into pieces. Fixed mismatches are precomposited in foreground for this floor. Other active exceptions need sprites or separate DOM. Sheets count all grid cells against the same stage rect.',
  missingColor:ids(s=>s.role==='fixed'&&s.matchesPlate===false),
  sprites:ids(s=>!['fixed','disabled','unused'].includes(s.role)),pieces};
writeFileSync(join(dest,'pieces.json'),JSON.stringify(result,null,2)+'\n');
console.log(stats);
