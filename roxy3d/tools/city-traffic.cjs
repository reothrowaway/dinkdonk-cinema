// City view traffic (shared/three-city.js, streetLife): works out start times for the cars on the quieter streets, so that no
// two cars meet on a crossing or run up on each other. Run `node roxy3d/tools/city-traffic.cjs` and paste the rows into QUIET.
// It holds a copy of the avenue's and the first streets' timetable: change it there too when that changes. 22 Dec 2026, Claude.
const J=-16.25,A=-38.25,L=144,V=[];const add=(ax,c,dir,o,start,stop,speed)=>V.push({ax,c,dir,o,start,stop,speed});
for(let i=0;i<6;i++)for(const dir of [-1,1]){const t=i*24,lag=dir<0?.45:0;
 for(const o of [0,3.55,5.8,8.52,10.2]){if(o===8.52&&i%2)continue;add('x',A,dir,J,t+o+lag,!o,4.2);}
 for(const o of [14,17.42,19.5])add('z',J,dir,A,t+o+lag,o===14,4.2);
 for(const [z,o] of [[-60.25,6],[-16.25,8.4],[-16.25,16.8],[34.25,5.5],[34.25,14.3],[78.25,3.8]]){const d=dir<0&&o<10?1.42:lag;if(o>10&&(i+dir)%3===0)continue;add('x',z,dir,J,t+o+d,false,3.45);}}
const ramp=t=>{const a=Math.max(0,Math.min(1.6,t));return a*a/3.2+Math.max(0,t-1.6);};
const dist=(v,t)=>v.stop?v.speed*(ramp(t)-ramp(-5-t))-3.8:v.speed*t;
const at=(v,p)=>{const want=(p-v.o)*v.dir;let a=-72,b=72;if(dist(v,a)>want||dist(v,b)<want)return null;for(let i=0;i<40;i++){const m=(a+b)/2;dist(v,m)<want?a=m:b=m;}return v.start+a;};
const gap=(a,b)=>{const d=(((a-b)%L)+L)%L;return Math.min(d,L-d);};
function worst(v,list){let w=99;for(const o of list){if(o===v)continue;if(o.ax===v.ax){if(o.c===v.c&&o.dir===v.dir){const p=v.o;const a=at(v,p),b=at(o,p);if(b!==null)w=Math.min(w,gap(a,b)/2.6);}}
  else{const a=at(v,o.c),b=at(o,v.c);if(a!==null&&b!==null)w=Math.min(w,gap(a,b));}}return w;}
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const S=[['z',-156.25],['z',-128.25],['z',-100.25],['z',-72.25],['z',-44.25],['z',26.8],['z',54.8],['z',82.8],['z',110.8],['z',138.8],
 ['x',-148.25],['x',-126.25],['x',-104.25],['x',-82.25],['x',12.05],['x',56.25],['x',100.25],['x',122.25],['x',144.25]];
const base=Math.min(...V.map(v=>worst(v,V)));console.log('// smallest gap today',base.toFixed(2),'s');
const out=[];let low=99;
for(const [ax,c] of S){const row=[];for(const dir of [-1,1]){const r=[];for(let k=0;k<5;k++){let best=null,bw=-1;
  for(let n=0;n<260;n++){const start=+((k*L/5+rnd()*L/5*.86+(dir<0?9:0))%L).toFixed(1);const v={ax,c,dir,o:ax==='x'?J:A,start,stop:false,speed:3.45};const w=worst(v,V);if(w>bw){bw=w;best=v;}if(w>1.7)break;}
  V.push(best);r.push(best.start);low=Math.min(low,bw);}row.push(r);}out.push(`[${ax==='x'?1:0},${c},${row.map(r=>'['+r+']').join(',')}]`);}
console.log('// smallest gap of the new cars',low.toFixed(2),'s, vehicles',V.length);console.log(out.join(',\n'));
