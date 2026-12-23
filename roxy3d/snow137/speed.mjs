// node roxy3d/snow137/speed.mjs [git ref] : how fast the Blizzard's streaks really move, by place and time.
// The streak shader's own motion lines, taken out of shared/three-snow.js and run in JavaScript for 6,000 streaks.
import {readFileSync,writeFileSync} from 'node:fs'; import {execFileSync} from 'node:child_process';
const ref=process.argv[2], src=ref?execFileSync('git',['show',ref+':shared/three-snow.js'],{encoding:'utf8',maxBuffer:1e8}):readFileSync('shared/three-snow.js','utf8');
const gustSrc=src.match(/function snowGust\([^]*?\n}/)?.[0]||src.match(/const snowGust=(.*);/)[1].replace(/^blizzard=>/,'(t,blizzard)=>'); const T={MathUtils:{smoothstep:(x,a,b)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)}}}; const snowGust=Function('T','return '+gustSrc)(T);
const num=(re,d)=>{const m=src.match(re);return m?+m[1]:d};
const along=num(/p\+=flow\*\(-([\d.]+)\*s\.x/,0), curl=num(/p\+=flow\*\((?:-[\d.]+\*s\.x\+)?([\d.]+)\*c\.y\)/,num(/p\+=flow\*([\d.]+)\*c\+/,0));   // how far the front and the curl push a streak along its way
const fr=x=>x-Math.floor(x); let seed=1; const R=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const P=Array.from({length:6000},()=>[R()*30-10,R()*7,R()*26-9]); const dt=1/30; let wind=0,time=0; const rows=[],storm=[];
const step=(o,w,t)=>{const size=fr(o[1]*9.15),speed=.78+.64*fr(o[2]*9.31+o[1]*31.87),slope=.89+.11*fr(o[0]*37.81+o[1]*18.23); const m=(a,b)=>((a%b)+b)%b;
 const x=m((o[0]+10)*1.4+1.48*w*speed,42)-10,z=m((o[2]+9)*40/26-1.48*w*speed*slope,40)-9,y=m(1.51*o[1]-t*(.76+size*.45),10.57); const al=x-z,f=.10*al-.64*w+.13*y,c=.69*al+.8*(x+z)+1.4*y-.51*w;
 return [x,z,-along*Math.sin(f)+curl*Math.cos(c),speed]};
for(let i=0;i<30*60;i++){const g=snowGust(1000*i*dt+20000,1),rate=2.2+3.6*g; const w2=wind+rate*dt,t2=time+2*dt; let s=0,n=0; for(const o of P){const a=step(o,wind,time); if(a[0]<-6||a[0]>10||a[1]<10||a[1]>16)continue; const b=step(o,w2,t2); if(Math.abs(b[0]-a[0])>5||Math.abs(b[1]-a[1])>5)continue; s+=1.48*rate*a[3]+(b[2]-a[2])/dt; n++;} rows.push(s/n); storm.push(2.2+3.6*snowGust(1000*i*dt+20000,0)); wind=w2; time=t2;}
const st=a=>{const k=a.map((_,i)=>a.slice(Math.max(0,i-4),i+5).reduce((x,y)=>x+y)/a.slice(Math.max(0,i-4),i+5).length),m=k.reduce((x,y)=>x+y)/k.length;return `average ${m.toFixed(2)}, slowest ${Math.min(...k).toFixed(2)} (${Math.round(100*Math.min(...k)/m-100)}%), fastest ${Math.max(...k).toFixed(2)} (+${Math.round(100*Math.max(...k)/m-100)}%)`};
console.log((ref||'working copy')+'\n Blizzard, streaks over the street:',st(rows)+'\n Snowstorm wind:',st(storm)); writeFileSync('roxy3d/snow137/'+(ref?'before':'after')+'.json',JSON.stringify({blizzard:rows,storm}));
