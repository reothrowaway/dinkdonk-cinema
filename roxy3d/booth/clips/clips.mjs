// Short recordings of somebody using the projectionist's booth, made in the PORTABLE test OBS with real chat, for Astra to
// examine (owner, 31 Dec 2026: "start making small videos that does some things like press buttons, walks around, use the
// camera, you know everything the user would do. Those videos are then examined by astra"). Never the owner's own OBS.
//   1. roxy3d/qa-night/obs-portable/bin/64bit: obs64.exe --portable --multi --disable-shutdown-check --minimize-to-tray --remote-debugging-port=9333
//   2. node clips.mjs <page url> <output folder> [clip names, comma separated]
// Everything goes in as real mouse and key events. A drawn pointer and a line at the top left say what the hand does next.
import fs from 'node:fs';
const [,,URL_,OUT,ONLY]=process.argv,sleep=t=>new Promise(r=>setTimeout(r,t)),W=2560,H=1440;
const t00=Date.now(),log=(...a)=>console.log(((Date.now()-t00)/1000).toFixed(1).padStart(6),...a);
fs.mkdirSync(OUT,{recursive:true});
// ---- OBS
const ws=new WebSocket('ws://127.0.0.1:4466');let id=0;const wait=new Map();
await new Promise((res,rej)=>{ws.onerror=()=>rej(Error('the test OBS is not running (port 4466)'));ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.op===0)ws.send(JSON.stringify({op:1,d:{rpcVersion:1}}));else if(m.op===2)res();else if(m.op===7){wait.get(m.d.requestId)?.(m.d);wait.delete(m.d.requestId);}};});
const obs=(requestType,requestData={})=>new Promise((res,rej)=>{const n=String(++id);wait.set(n,d=>d.requestStatus.result?res(d.responseData||{}):rej(Error(requestType+': '+d.requestStatus.comment)));ws.send(JSON.stringify({op:6,d:{requestType,requestId:n,requestData}}));});
for(const [c,n,v] of [['Output','Mode','Simple'],['SimpleOutput','StreamEncoder','nvenc'],['SimpleOutput','RecQuality','Stream'],['SimpleOutput','VBitrate',process.env.KBPS||'5000'],['SimpleOutput','RecFormat2','mp4'],['SimpleOutput','FilePath',OUT.replace(/\//g,'\\')]])await obs('SetProfileParameter',{parameterCategory:c,parameterName:n,parameterValue:v});
await obs('SetVideoSettings',{baseWidth:W,baseHeight:H,outputWidth:1920,outputHeight:1080,fpsNumerator:30,fpsDenominator:1});
// (only one copy of the cinema at a time: three use up the browser's six connections to the server and the hall stays empty)
for(const n of (await obs('GetInputList',{inputKind:'browser_source'})).inputs.map(i=>i.inputName))if(n!=='page')await obs('SetInputSettings',{inputName:n,inputSettings:{url:'about:blank'}});
await obs('SetInputSettings',{inputName:'page',inputSettings:{url:URL_,width:W,height:H,fps:30,fps_custom:true,reroute_audio:true}});await obs('SetCurrentProgramScene',{sceneName:'QA'});
// ---- the page inside it
let cdp,cid=0;const cw=new Map(),errors=[];
async function connect(){
  for(let i=0;i<60;i++){const t=(await fetch('http://127.0.0.1:9333/json').then(r=>r.json()).catch(()=>[])).find(t=>t.type==='page'&&t.url.startsWith(URL_.split('?')[0]));if(t){cdp=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>cdp.onopen=r);break;}await sleep(500);}
  if(!cdp)throw Error('page not found in the test OBS');
  cdp.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){cw.get(m.id)?.(m);cw.delete(m.id);}else if(m.method==='Runtime.exceptionThrown')errors.push('EXC '+(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text).slice(0,300));else if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push(m.params.args.map(a=>a.value??a.description).join(' ').slice(0,300));else if(m.method==='Log.entryAdded'&&m.params.entry.level==='error')errors.push(m.params.entry.text.slice(0,200)+' '+(m.params.entry.url||''));};
  await send('Runtime.enable');await send('Log.enable');
}
const send=(method,params={})=>new Promise((res,rej)=>{const n=++cid;cw.set(n,m=>m.error?rej(Error(method+': '+m.error.message)):res(m.result));cdp.send(JSON.stringify({id:n,method,params}));});
const ev=async s=>{const r=await send('Runtime.evaluate',{expression:s,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const until=async(s,ms,what)=>{const t=Date.now();while(Date.now()-t<ms){if(await ev(s))return true;await sleep(200);}log('  NOT IN TIME:',what||s);return false;};
// ---- a hand
const HAND=`(()=>{document.getElementById('hand')?.remove();const h=document.createElement('div');h.id='hand';h.style.cssText='position:fixed;inset:0;z-index:2147483647;pointer-events:none;font:600 34px Segoe UI';
 h.innerHTML='<div id=hl style="position:absolute;left:24px;top:20px;background:#000c;color:#fff;padding:9px 20px;border-radius:6px"></div><svg id=hp width=34 height=44 style="position:absolute;left:0;top:0;filter:drop-shadow(0 1px 2px #000)"><path d="M2 2v31l8-7 5 13 6-3-5-12h11z" fill="#fff" stroke="#000" stroke-width="2"/></svg><div id=hr style="position:absolute;width:44px;height:44px;margin:-22px;border:4px solid #ffd23f;border-radius:50%;opacity:0"></div>';document.documentElement.append(h);})()`;
let mx=W/2,my=H/2,held=0;
const mouse=(type,button='none',extra={})=>send('Input.dispatchMouseEvent',{type,x:mx,y:my,button,buttons:held,pointerType:'mouse',...extra});
const draw=(ring)=>ev(`hp.style.transform='translate(${mx}px,${my}px)';hr.style.left='${mx}px';hr.style.top='${my}px';hr.style.opacity=${ring??(held?1:0)};hr.style.borderColor='${held&2?'#4fc3ff':'#ffd23f'}'`);
const caption=t=>{log('  ',t);return ev(`hl.textContent=${JSON.stringify(t)}`);};
async function move(x,y,ms=500){const x0=mx,y0=my,t0=Date.now();for(;;){const k=Math.min(1,(Date.now()-t0)/ms),e=k*k*(3-2*k);mx=x0+(x-x0)*e;my=y0+(y-y0)*e;await mouse('mouseMoved');await draw();if(k===1)break;await sleep(14);}}
const B={left:1,right:2},down=async b=>{held|=B[b];await mouse('mousePressed',b,{clickCount:1});await draw(1);},up=async b=>{held&=~B[b];await mouse('mouseReleased',b,{clickCount:1});await draw();};
const click=async()=>{await down('left');await sleep(110);await up('left');};
const wheel=async(d,n=1)=>{for(let i=0;i<n;i++){await mouse('mouseWheel','none',{deltaX:0,deltaY:d});await sleep(230);}};
const VK={KeyW:87,KeyA:65,KeyS:83,KeyD:68,KeyB:66,KeyC:67,Enter:13,Escape:27,Tab:9,ShiftLeft:16};
const key=(type,code)=>send('Input.dispatchKeyEvent',{type,code,key:code.startsWith('Key')?code[3].toLowerCase():code.replace('Left',''),windowsVirtualKeyCode:VK[code],...(type==='keyDown'&&code==='Enter'?{text:'\r'}:{})});
const tap=async c=>{await key('keyDown',c);await sleep(90);await key('keyUp',c);};
const type=async s=>{for(const ch of s){await send('Input.dispatchKeyEvent',{type:'keyDown',key:ch,text:ch,code:/[a-z]/i.test(ch)?'Key'+ch.toUpperCase():ch===' '?'Space':'',windowsVirtualKeyCode:ch.toUpperCase().charCodeAt(0),modifiers:/[A-Z!]/.test(ch)?8:0});await send('Input.dispatchKeyEvent',{type:'keyUp',key:ch});await sleep(130);}};
// look by dragging, as a person does: one radian is height/1.5 pixels
const look=()=>ev('__booth.look()'),turnTo=async(yaw,pitch=-.1,ms=700)=>{
  for(let i=0;i<4;i++){const l=await look();let dy=Math.atan2(Math.sin(yaw-l.yaw),Math.cos(yaw-l.yaw)),dp=pitch-l.pitch;if(Math.abs(dy)<.03&&Math.abs(dp)<.03)break;
    const px=Math.max(-1500,Math.min(1500,dy*H/1.5)),py=Math.max(-700,Math.min(700,dp*H/1.5));await move(W/2-px/2,H*.36-py/2,220);await down('left');await move(mx+px,my+py,Math.max(260,ms*Math.abs(px)/900));await up('left');await sleep(160);}
};
// walk there with the keys, turning first; stops at whatever stands in the way
async function walk(x,z,yaw,pitch){
  for(let i=0;i<3;i++){const l=await look(),dx=x-l.at[0],dz=z-l.at[1],d=Math.hypot(dx,dz);if(d<.25)break;await turnTo(Math.atan2(-dx,-dz));await key('keyDown','KeyW');const t=Date.now();let far=d;
    while(Date.now()-t<d/1.9*1000+900){await sleep(60);const p=(await look()).at,n=Math.hypot(x-p[0],z-p[1]);if(n<.2||n>far+.02)break;far=n;}await key('keyUp','KeyW');}
  const l=await look(),off=Math.hypot(x-l.at[0],z-l.at[1]);if(off>.45)log('  STOPPED SHORT by',off.toFixed(2),'m at',l.at.map(v=>v.toFixed(2)).join());
  if(yaw!=null)await turnTo(yaw,pitch);
}
const K=W/1920;
async function to(name,ms){const p=await ev(`__booth.where(${JSON.stringify(name)})`);const x=p[0]*SCALE,y=p[1]*SCALE;if(!(x>10&&x<W-10&&y>10&&y<H-10))log('  OUT OF VIEW:',name,x|0,y|0);await move(x,y,ms);await sleep(260);}
const press=async(name,say_)=>{await caption(say_||'Click: '+name);await to(name);await click();await sleep(700);const t=await ev('__booth.said()');if(t)log('     says:',t);};
const dragBy=async(name,dx,dy,say_)=>{await caption(say_);await to(name);await down('left');await move(mx+dx,my+dy,900);await sleep(200);await up('left');await sleep(500);};
const zoomAt=async(x,y,ms,say_)=>{await caption(say_);await move(x,y,450);await down('right');await sleep(ms);await up('right');await sleep(700);};
let SCALE=1;const seat=async()=>{await caption('Key B: open the booth');await tap('KeyB');await until('__booth.on',9000,'booth opens');await sleep(2300);},shut=async()=>{await caption('Key B: close the booth');await tap('KeyB');await until('!__booth.on',6000,'booth closes');await sleep(1600);};
const stand=async()=>{await caption('Key C: stand up');await tap('KeyC');await sleep(1200);};
const CLIPS={
  async desk(){await seat();const home0=await look();await caption('Drag: look around');await turnTo(.75,-.2);await sleep(400);await turnTo(-.6,-.25);await sleep(400);await turnTo(home0.yaw,home0.pitch);await sleep(500);
    await press('Pre-show');await sleep(900);await press('Seating');await press('Audience: wave');await sleep(1500);await press('Audience: phone lights');await sleep(1500);
    await dragBy('Storm speed',0,-90,'Drag: wind speed slider up');await caption('Wheel over: Filter for the auditorium');await to('Filter for the auditorium');await wheel(-100,2);await sleep(1600);await wheel(100,2);await sleep(700);
    await press('House lights');await sleep(1700);await press('House lights');await sleep(1200);await shut();},
  async zoom(){await seat();await zoomAt(2440,400,2400,'Hold right click: the PC');await zoomAt(1200,560,2400,'Hold right click: the audience');await zoomAt(560,1160,2200,'Hold right click: left side of the desk');
    await caption('Short right click: stays zoomed');await move(2000,1240,450);await down('right');await sleep(90);await up('right');await sleep(1700);await move(1700,900,500);await sleep(700);await caption('Short right click: back');await down('right');await sleep(90);await up('right');await sleep(1200);
    await caption('Mouse from the desk to the audience and back: the focus follows');await move(1250,1200,600);await sleep(900);await move(1250,480,600);await sleep(1300);await move(1250,1200,600);await sleep(1200);},
  async walk(){await seat();await stand();await caption('W A S D and dragging: around the room');await walk(12.4,17.9,-1.57,-.1);await sleep(900);await walk(11.0,18.6,3.14,-.12);await sleep(900);await walk(8.6,18.7,3.14,-.12);await sleep(700);await walk(6.4,18.6,2.4,-.12);await sleep(700);await walk(6.0,17.0,1.57,-.12);await sleep(700);
    await caption('Into the platters and the projector: they are solid');await walk(7.0,17.3);await sleep(300);await walk(6.0,16.4,-1.4,-.05);await sleep(900);await caption('Keys S, A, D: backwards and sideways');for(const k of ['KeyS','KeyD','KeyA']){await key('keyDown',k);await sleep(800);await key('keyUp',k);await sleep(150);}
    await walk(8.6,18.7);await walk(9.9,17.7,.6,-.05);await sleep(900);await caption('Key C: sit down');await tap('KeyC');await sleep(2200);},
  async show(){await seat();await stand();await caption('Walk to the event racks');await walk(12.75,16.75,-1.57,-.13);await sleep(500);await press('Show: Glorp');await until('/ready/i.test(__booth.walls.info.show()?.state||"")',20000,'show ready');await sleep(900);for(let i=0;i<4;i++){await press('Run the loaded show',i?'Refused, so once more: Run the loaded show':undefined);if(await until('!__booth.on',5000,'booth closes for the show'))break;await caption('Wait until the hall is free');await sleep(6000);}await caption('The show runs, the booth has closed');await sleep(11000);
    await fetch(new URL('/ctl/cmd',URL_),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({page:'auditorium',cmd:'labAgents',value:'stop'})});await caption('Show stopped from the panel');await sleep(4000);await seat();},
  async walls(){await seat();await stand();await caption('Walk to the lens bench');await walk(8.6,18.7);await walk(6.0,17.75,1.57,-.38);await sleep(400);await press('Screen always green');await sleep(1200);await press('Screen always green');
    await caption('Walk to the announcement desk');await walk(5.7,18.7,3.14,-.42);await sleep(300);await press('Announcement');await caption('Type: Merry Christmas chat!, then Enter');await type('Merry Christmas chat!');await sleep(500);await tap('Enter');await sleep(1600);
    await caption('Walk back to the window to see it');await walk(8.6,18.7);await walk(9.95,17.7,.05,-.05);await sleep(3000);await caption('Key C: sit down');await tap('KeyC');await sleep(2500);
    await fetch(new URL('/ctl/cmd',URL_),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({page:'auditorium',cmd:'houseNotice',withdraw:true})});await sleep(1500);},
  async binoculars(){await seat();await stand();await caption('Walk to the binoculars by the window');await walk(10.5,17.3,0,.02);await press('Binoculars','Click: take the binoculars');await sleep(1700);await caption('Drag: search the audience');for(const [dx,dy] of [[-260,-40],[340,60],[-150,120]]){await move(W/2,H/2,200);await down('left');await move(W/2+dx,H/2+dy,1100);await up('left');await sleep(700);}
    await caption('Wheel: closer, then wider');await wheel(-100,4);await sleep(1300);await wheel(100,5);await sleep(1000);await caption('Click: hang them back');await click();await sleep(2200);},
  async hall(){await seat();await stand();await caption('Walk to the stairs right of the window');await walk(12.4,17.2,0,-.35);await sleep(900);await walk(12.4,15.6,-1.57,-.5);await sleep(900);await caption('Down the stairs');await walk(15.3,15.55,0,-.02);await caption('The secret door opens by itself');await sleep(1200);await walk(15.3,14.0,0,-.1);await sleep(1600);
    await turnTo(.7,-.08);await sleep(1400);await caption('Down the aisle');await walk(15.3,9.0,.5,-.05);await sleep(1300);await walk(15.3,3.9,1.1,.05);await sleep(1300);await caption('Along the front row, look up at the screen and back at the audience');await walk(9.6,3.9,0,.25);await sleep(1600);await turnTo(3.1,.12);await sleep(2200);await turnTo(-1.5,.15);await sleep(1500);
    await caption('Into the seats: they are solid');await walk(9.6,5.6);await sleep(400);await walk(3.65,3.9,3.1,.1);await caption('Up the other aisle');await walk(3.65,12.6,-1.2,-.1);await sleep(1600);await turnTo(-2.6,.1);await sleep(1300);await caption('Key C: straight back to the desk');await tap('KeyC');await sleep(2600);},
  async lights(){await seat();await stand();await caption('Walk to the light switches by the window');await walk(11.35,16.7,.03,-.1);for(const n of ['work','half','low','show'])await press('Booth lights: '+n);await sleep(1200);await caption('Look around in the dark');await turnTo(-1.3,-.1);await sleep(1300);await turnTo(1.2,-.1);await sleep(1300);await caption('Key C: sit down, lights still off');await tap('KeyC');await sleep(3000);await press('Film');await sleep(3500);await press('Seating');await sleep(1500);
    await stand();await walk(11.35,16.7,.03,-.1);await press('Booth lights: full');await sleep(1800);},
  async cataclysm(){await seat();await press('Cataclysm key');await press('Cataclysm guard','Click: lift the red cover');await press('Cataclysm');await caption('The cataclysm, seen from the desk');await sleep(9000);await press('Repair everything');await sleep(9000);},
  async lobby(){await seat();await press('Cut to the lobby');await sleep(3500);await caption('In the lobby: key B');await tap('KeyB');await until('__booth.on',12000,'booth opens from the lobby');await sleep(3000);await press('City view');await sleep(3500);await caption('');await until('1',10);},
};
await connect();await until('!!(window.RoomLoading?.stats.readyAt&&!document.querySelector("#room-loading")&&window.__booth)',90000,'page ready');await ev(HAND);await draw();
log('page ready');await ev('__booth.ready()');
await until(`(async()=>{const s=await (await fetch('/ctl/state')).json();return (s.screens||[]).some(e=>e.obs&&e.house?.occupied>75)})()`,60000,'hall full');
SCALE=W/1920;{const p=await ev(`(async()=>{__booth.enter('seat');await new Promise(r=>setTimeout(r,900));const p=__booth.where('Film');const s=document.querySelector('canvas').getBoundingClientRect().width;__booth.leave();return [...p,s,innerWidth]})()`);log('where Film',p);SCALE=p[2]/1920>1.2&&p[0]<1300&&p[0]>W/2?1:W/1920;}
const list=(ONLY||Object.keys(CLIPS).join()).split(',');
for(const n of list){
  log('CLIP',n);const e0=errors.length;await caption('Clip: '+n);await move(W/2,H*.62,200);await sleep(1200);await obs('StartRecord');await sleep(900);
  try{await CLIPS[n]();}catch(e){log('  FAILED',String(e.stack).slice(0,300));}
  await sleep(500);held=0;const o=await obs('StopRecord');const f=OUT+'/'+n+'.mp4';for(let i=0;i<20;i++){await sleep(700);try{fs.rmSync(f,{force:true});fs.renameSync(o.outputPath,f);break;}catch{}}log('  ->',f,(fs.statSync(f).size/1e6).toFixed(1)+' MB','errors',errors.length-e0,[...new Set(errors.slice(e0))].slice(0,4));
  if(await ev('__booth.on'))await ev('__booth.leave()');await sleep(1200);
}
const st=await obs('GetStats');log('OBS render missed',st.renderSkippedFrames,'/',st.renderTotalFrames,'output skipped',st.outputSkippedFrames,'/',st.outputTotalFrames);
await obs('SetInputSettings',{inputName:'page',inputSettings:{url:'about:blank'}});process.exit(0);
