import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {makeFocus,SPREAD} from './three-focus.js';
import {WELL,hallFloor,stairFloor} from './three-booth-hall.js';
import {loadBoothTexture} from './three-booth-textures.js';
import {makeTerminal,makeScreen,makeDisplay} from './three-booth-crt.js';
import {wallControls} from './three-booth-walls.js';

// The projectionist's booth (queue 157, owner 30 Dec 2026). A 1990s booth (owner's pick N3, "The Cue Bench"): room, console,
// PC, projector and the equipment along the walls are modelled in Blender (roxy3d/booth); shared/three-booth-walls.js knows what the wall controls do.
// Two modes: seated (look around, the console) and standing (walk, the niche controls along the walls).
// The booth hangs behind the hall's back wall and looks at the real room through the glass. Coordinates are the hall's:
// x = u, z = v (the screen is at 0, the back wall at 14.9), y in metres.
//   B            booth on / off        C or Space   stand up / sit down
//   drag         look around           W A S D      walk (standing)
//   click        use a control         drag a knob, dial or slider, or turn the wheel over it: change its value
//   binoculars   click them on the wall: drag looks, the wheel zooms, a click or the right button hangs them back
//   right button zoom in on what is under the pointer: hold it, or click it once to stay and once more to go back
const F=4.2, D=F+.56, X0=4.4, X1=14.4, Z0=15.1, Z1=20.4, TOP=F+2.75;
const SEAT=new T.Vector3(9.55,5.75,16.52), GLASS={x0:8.80,x1:10.42,y0:4.98,y1:6.62};
// The model is built around the desk. In the hall it stands DX further right: the desk and its window are on the screen's middle (hall x 9.40;
// owner, 31 Dec 2026: "make the projectionist window centered with the auditorium, not the projector window").
// Everything in this file is in the booth's own coordinates; `project` and the hall's camera take the hall's.
const DX=-.16;
// ---- building blocks ----
const solids=[];   // merged into one mesh: [x,y,z,w,h,d,color]
function box(...a){solids.push(a);}
const shade=[.8,.8,1.12,.6,1,.72];   // +x -x +y -y +z -z: flat faces that can be told apart without a light
function paint(g,color){
  const c=new T.Color(color),n=g.attributes.normal,a=new Float32Array(n.count*3);
  for(let i=0;i<n.count;i++){
    const v=[n.getX(i),n.getY(i),n.getZ(i)],k=v.findIndex(e=>Math.abs(e)>.5),s=shade[Math.max(0,k)*2+(v[Math.max(0,k)]<0?1:0)];
    a[3*i]=c.r*s;a[3*i+1]=c.g*s;a[3*i+2]=c.b*s;
  }
  g.setAttribute('color',new T.BufferAttribute(a,3));
  return g;
}
const flat=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide});
function solidMesh(){
  const pos=[],col=[];
  for(const [x,y,z,w,h,d,color] of solids){
    const g=paint(new T.BoxGeometry(w,h,d),color).toNonIndexed().translate(x,y,z);
    pos.push(...g.attributes.position.array);col.push(...g.attributes.color.array);
  }
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  g.setAttribute('color',new T.Float32BufferAttribute(col,3));
  return new T.Mesh(g,flat);
}
export function mountBooth(world,hall,q){
  const {api,win}=hall,{flight,scene}=world,page=win.DD_AUD,doc=win.document,stage=hall.win.document.getElementById('stage');
  const audRoot=world.audRoot.getObjectByName('audRoot'),ref=audRoot.getObjectByName('RoomCamera');
  audRoot.updateWorldMatrix(true,false);
  const booth=new T.Group();booth.name='Booth';booth.visible=false;
  booth.applyMatrix4(audRoot.matrixWorld);booth.position.x+=DX;
  const controls=[],walls=[];                                          // walls: footprints nobody walks through [x0,x1,z0,z1]

  // ---- the room ----
  // dark board behind the modelled floor and walls: nothing shines through a joint
  for(const [x,y,z,w,h,d] of [[9.4,F-.09,18.30,10.4,.02,4.6],[8.47,F-.09,15.44,8.55,.02,1.1],[9.4,TOP+.07,17.75,10.4,.02,5.7],[X0-.09,F+1.4,17.75,.02,3,5.7],[X1+.09,F+1.4,18.30,.02,3,4.6],[X1+.09,6.17,15.44,.02,1.9,1.1],[9.4,F+1.4,Z1+.09,10.4,3,.02],
    [6.29,F+1.4,14.97,3.78,3,.02],[8.45,F+.48,14.97,.6,.98,.02],[8.45,6.36,14.97,.6,1.28,.02],[8.75,F+1.4,14.97,.10,3,.02],[12.41,F+1.4,14.97,3.98,3,.02],[9.62,F+.38,14.97,1.7,.78,.02],[9.62,6.8,14.97,1.7,.36,.02]])box(x,y,z,w,h,d,0x050403);
  walls.push([8.5,10.95,14,16.05],[9.24,9.86,16.69,17.34],              // the desk, the chair
    [7.40,8.72,14,17.20],[6.42,7.48,16.82,17.88],                        // the projector with its cables, the film platters
    [4.71,6.09,19.70,21],[10.60,12.30,19.66,21],[4,5.09,17.10,18.64],[4.84,6.43,14,15.74],[13.95,15,17.94,19.36],[13.62,15,16.08,17.46],[12.62,14.18,19.70,21],[4,4.74,18.80,20.02],[4,4.84,15,16.86],[6.33,7.97,19.72,21],[11.03,12.0,14,15.70],[10.24,10.90,19.80,21],[WELL.first+.02,X1+1,14,WELL.z1]);                                               // print, people, lenses, habits, ropes, shows, cues, weather, breakers, tube, dressing (queue hangs on the wall)
  const reels=[],{x0,x1,y0,y1}=GLASS;

  const cmd=(body)=>fetch('/ctl/cmd',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:AbortSignal.timeout(3500)})
    .then(r=>r.ok?null:r.json().then(j=>j.error||'refused')).catch(()=>'no answer').then(e=>{if(e)say(e,4500);setTimeout(refresh,700);return !e;});
  const aud=(body)=>cmd({...body,page:'auditorium'});
  let state=null;
  // The page reports a change a moment later. Until it does (4 s at most) a switch keeps what was chosen, so a second press flips it back.
  const chosen={};
  const flag=(key,read)=>{const c=chosen[key],now=read();if(c&&(c.on===now||performance.now()>c.until))delete chosen[key];return chosen[key]?chosen[key].on:!!now;};
  const flip=(key,read,run)=>{const on=!flag(key,read);chosen[key]={on,until:performance.now()+4000};const done=run(on);
    Promise.resolve(done).then(ok=>{if(ok===false&&chosen[key]?.on===on)delete chosen[key];});return done;};   // (refused: back to what is true)
  const quake=on=>{chosen.quake={on,until:performance.now()+4000};
    return cmd({page:'lobby',cmd:'cataclysm',on}).then(ok=>{if(ok&&on)unlocked=0;if(!ok&&chosen.quake?.on===on)delete chosen.quake;return ok;});};
  const autoScenes=()=>show().auto,autoDirector=()=>dir().on;
  // a scene that was just chosen counts at once, on its key, the monitor and the signs; the page reports it a moment later
  const show=()=>{const p=state?.preshow||{},w=chosen.phase;if(!w)return p;if(w.on===p.phase&&(!w.shot||w.shot===p.shot)||performance.now()>w.until){delete chosen.phase;return p;}return {...p,phase:w.on,shot:w.shot||p.shot};},dir=()=>state?.director||{};

  const dark=()=>show().lightsDown??stage.classList.contains('lights-down'),hallId=()=>state?.id;
  // the scene settings: { page: { key: value } }, the defaults with what was changed
  let settings=null;
  const option=(page,key)=>settings?.[page]?.[key],setting=(page,key,value)=>cmd({cmd:'setting',page,key,value});
  const chat=[];win.SB?.on?.('msg',()=>{chat.push(performance.now());if(chat.length>4000)chat.splice(0,2000);});

  // ---- the console: what each control does ----
  // on()      its lamp or its up position        act()     a press
  // get()/set(v) with min, max, step             a value; `both` rooms get it
  // Everything keeps the name the model gives it (roxy3d/booth/console.py).
  const latch=(key,read,run)=>({on:()=>flag(key,read),act:()=>flip(key,read,run)});
  const film=()=>show().phase==='film',scene_=(on,act,phase,shot)=>({on,act:()=>{if(phase)chosen.phase={on:phase,shot,until:performance.now()+4000};const mine=chosen.phase;return Promise.resolve(act()).then(ok=>{if(ok===false&&chosen.phase===mine)delete chosen.phase;return ok;});}});
  const snow=v=>({on:()=>option('lobby','morerain')===v||false,act:()=>setting('lobby','morerain',v)});
  const range=(pages,key,min,max,step,fmt)=>({min,max,step,fmt,get:()=>option(pages[0],key),set:v=>Promise.all(pages.map(p=>setting(p,key,v)))});
  // a film shot takes the camera: the booth closes first, and only when the shot can really start
  const shot=value=>({act:()=>{
    if(value!=='stop'){
      const t=win.DD_SHOTS?.state?.();if(t?.reason)return say('Film shot: needs '+t.reason,4000);
      if(!['t1','t3r'].includes(value))return say('This shot continues another one: run T1 or T3 R first, then use the panel',4500);
      leave();
    }
    return aud({cmd:'shot',value,id:hallId()});}});
  const SCREENS=['auto','upnext','loading','audience','film'],SCREEN_NAMES=['automatic','up next','the feature will begin','in the audience','the film'];
  const react=value=>({act:()=>state?.reaction?.ready===false?say(({wave:'The wave',phones:'Phone lights',ovation:'The ovation',lost:'Wrong row'})[value]+': not yet, '+(state.reaction.note?'"'+state.reaction.note+'" is still going':'the audience is busy'),4500):aud({cmd:'crowdAction',value,id:hallId()})}),
    onBreak=()=>flag('break',()=>show().intermissionRemaining!=null),
    pause=minutes=>({act:()=>{if(minutes&&onBreak())return say('End the intermission first');
      const on=!!minutes;chosen.break={on,until:performance.now()+4000};return aud({cmd:'intermission',minutes}).then(ok=>{if(!ok&&chosen.break?.on===on)delete chosen.break;return ok;});}});
  const seconds=v=>v<90?Math.round(v)+' s':(v/60).toFixed(v%60?1:0)+' min',times=v=>(+v).toFixed(2).replace(/0$/,'')+'x';
  const FILTERS=['off','neon','comic','heat','pocket','rave','cctv','code','starry','glass','flood','money','silent'],
    FILTER_NAMES=['Off','Neon lines','Comic book','Heat camera','Pocket console','Rave trails','Security camera','Code rain','Starry night','Stained glass','Flooded cinema','Banknote','Silent film'];
  let unlocked=0,lifted=false;                                        // the cataclysm: key, then the red cover, then the switch
  const quaking=()=>{const m=window.__quake?.now?.();return !!m&&!(m.repair>=0);},free_=()=>performance.now()<unlocked||flag('quake',quaking);
  const DESK={
    'Snow':snow(2),'Snowstorm':snow(4),'Blizzard':snow(6),
    'City view':latch('city',()=>option('lobby','cityview'),on=>setting('lobby','cityview',on)),
    'Timed events: lobby':latch('timedL',()=>option('lobby','timedEvents'),on=>setting('lobby','timedEvents',on)),
    'Timed events: auditorium':latch('timedA',()=>option('auditorium','timedEvents'),on=>setting('auditorium','timedEvents',on)),
    'Cinema screen':{min:0,max:4,step:1,wrap:true,fmt:v=>SCREEN_NAMES[v],get:()=>Math.max(0,SCREENS.indexOf(show().screen)),set:v=>aud({cmd:'screen',value:SCREENS[v]})},
    'Filter for the auditorium':{min:0,max:12,step:1,wrap:true,fmt:v=>FILTER_NAMES[v],get:()=>Math.max(0,FILTERS.indexOf(option('auditorium','cinemaFilter'))),set:v=>setting('auditorium','cinemaFilter',FILTERS[v])},
    'Wide shot':{act:()=>aud({cmd:'wide'})},'Follow the next arrival':{on:()=>!!dir().wantNext,act:()=>aud({cmd:'next'})},'Follow someone now':{act:()=>aud({cmd:'random'})},
    'Push to the screen':{act:()=>aud({cmd:'camera',value:'screen'})},'Ease out':{act:()=>aud({cmd:'camera',value:'out'})},
    'Automatic director':latch('director',autoDirector,on=>aud({cmd:'director',on})),
    'Follow someone every':{min:30,max:1800,step:10,curve:2.4,fmt:seconds,get:()=>dir().every,set:value=>aud({cmd:'every',value})},
    'Follow zoom':{min:1.2,max:3,step:.1,fmt:times,get:()=>dir().zoom,set:value=>aud({cmd:'zoom',value})},
    'Film shot T1: into the film':shot('t1'),'Film shot T2: out of the film':shot('t2'),'Film shot T3: back to the room':shot('t3'),
    'Film shot T3 reversed: over the heads':shot('t3r'),'Film shot T2 reversed: into the film':shot('t2r'),'Stop the film shot':shot('stop'),
    'Audience: wave':react('wave'),'Audience: phone lights':react('phones'),'Audience: standing ovation':react('ovation'),'Audience: wrong row':react('lost'),
    'Intermission: 5 minutes':pause(5),'Intermission: 10 minutes':pause(10),'Intermission: 15 minutes':pause(15),'End the intermission':pause(0),
    'Start the loaded event':{act:()=>walls_['Run the loaded show'].act()},'Stop the event':{act:()=>aud({cmd:'labAgents',value:'stop',id:hallId()})},
    'Seating':scene_(()=>show().phase==='seating',()=>aud({cmd:'phase',value:'seating'}),'seating'),
    'Pre-show':scene_(()=>show().phase==='dim',()=>aud({cmd:'phase',value:'dim'}),'dim'),
    'Film':scene_(()=>film()&&show().shot!=='movie',()=>aud({cmd:'phase',value:'film'}),'film','push'),
    'Film, no zoom':scene_(()=>film()&&show().shot==='movie',()=>aud({cmd:'movie'}),'film','movie'),
    'Credits':{act:()=>aud({cmd:'house',value:'up'}).then(()=>aud({cmd:'camera',value:'out'}))},
    'After the film':scene_(()=>show().phase==='up',()=>aud({cmd:'phase',value:'up'}),'up'),
    'Automatic scenes':latch('scenes',autoScenes,on=>aud({cmd:'phaseAuto',on})),
    'Storm speed':range(['lobby'],'stormspeed',.1,2,.05,times),'Crowd limit outside':range(['lobby'],'crowd',0,60,1,v=>v?Math.max(4,v)+' people':'no limit'),
    'Walking speed':range(['lobby','auditorium'],'walkspeed',.5,2,.05,times),'Chat bubble time':range(['auditorium','lobby'],'bubtime',2,30,.5,v=>v+' s'),
    'Fly to the lobby':{act:()=>{leave();hall.fly({reverse:true});}},'Cut to the lobby':{act:()=>{leave();hall.cut('lobby');}},
    'Cataclysm key':{on:free_,act(){if(flag('quake',quaking))return say('The cataclysm is running: hit Repair to end it');
      if(free_()){unlocked=0;lifted=false;return say('Cataclysm locked');}unlocked=performance.now()+20000;say('Cataclysm unlocked for 20 seconds: lift the red cover',4000);}},
    'Cataclysm guard':{on:()=>lifted,act(){lifted=!lifted;say(lifted?free_()?'The switch is free':'Cover open. The switch is dead until the key is turned':'Cover closed');}},
    'Cataclysm':{on:()=>flag('quake',quaking),act(){
      if(!lifted)return DESK['Cataclysm guard'].act();
      if(flag('quake',quaking))return say('The cataclysm is running: hit Repair to end it');
      if(!free_())return say('Locked: turn the key first');
      return quake(true);}},
    'Repair everything':{act(){if(!flag('quake',quaking))return say('Nothing is broken');lifted=false;return quake(false);}},
    'City view zoom':range(['lobby'],'cityz',.08,.5,.01,v=>Math.round(v*100)+' %'),
    'House lights':{on:()=>!flag('house',dark),act:()=>flip('house',dark,down=>aud({cmd:'house',value:down?'down':'up'}))},
    // meters (0 to 1) and lamps
    'Binoculars':{act:()=>takeGlasses(true)},
    'Seats filled':{meter:()=>{const h=state?.house;return h?.capacity?h.occupied/h.capacity:0;},fmt:()=>state?.house?state.house.occupied+' of '+state.house.capacity:'?'},
    'Chat speed':{meter:()=>Math.log10(1+perMinute())/Math.log10(301),fmt:()=>perMinute()+' messages a minute'},
    'Film download':{meter:()=>show().download?.available?show().download.progress||0:0,fmt:()=>show().download?.available?Math.round(100*(show().download.progress||0))+' %':'no download'},
  };
  // the green monitor: only what is true right now
  const cells=k=>'\u2588'.repeat(Math.round(k*18)).padEnd(18,'\u2591');
  const screenLines=()=>{
    const h=state?.house,p=show(),phase={seating:'SEATING',dim:'PRE-SHOW',film:'FILM RUNNING',up:'AFTER THE FILM'}[p.phase]||'...',next=win.DD_FLY?.title?.()||window.DD_FLY?.title?.()||'';
    const left=p.intermissionRemaining,event=state?.agents?.active||api.agents?.active;
    return [
      ['SEATS ',cells(h?.capacity?h.occupied/h.capacity:0),h?h.occupied+'/'+h.capacity:'-'],
      ['CHAT  ',cells(Math.log10(1+perMinute())/Math.log10(301)),perMinute()+'/MIN'],
      p.download?.available?['LOAD  ',cells(p.download.progress||0),Math.round(100*(p.download.progress||0))+'%']:null,
      ['NEXT  ',next||'NO FILM LISTED',''],
      ['SCENE ',left?'INTERMISSION '+Math.floor(left/60)+':'+String(Math.floor(left%60)).padStart(2,'0'):flag('quake',quaking)?'*** CATACLYSM ***':event?'SPECIAL EVENT':phase,page.linked?.()?'OBS OK':''],
    ].filter(Boolean);
  };
  // the equipment along the walls: shared/three-booth-walls.js knows what each control does
  const walls_=wallControls({cmd,aud,setting,option,latch,range,say,api,get state(){return state;}});
  const opened={},open_=name=>name==='Cataclysm'?lifted:performance.now()<(opened[name]||0),touched={},tubes_=[];
  const LEDS={green:[[.04,1.3,.10],[.012,.030,.014]],red:[[1.7,.05,.02],[.045,.007,.005]],amber:[[1.6,.62,.02],[.045,.020,.005]]};
  const info=walls_.info,on_=(c,yes='ON',no='OFF')=>c?.on?.()?yes:no,last_=station=>{const t=touched[station];if(!t||performance.now()>t.until)return null;if(t.no)return [t.name.toUpperCase(),'NOT NOW'];const c=t.c,v=c.get?value(c):null;return [t.name.toUpperCase(),c.get?(v==null?'?':String(c.fmt(v)).toUpperCase()):c.needs?String(c.text?.()||'').toUpperCase():c.on?on_(c):'OK'];};
  const LAMPS={'lamp shows':{on:()=>info.show()?.state==='ready'},'lamp queue':{on:()=>!!info.queue()},'lamp films':{on:()=>!!info.films()?.open},
    'bar queue':{meter:()=>{const h=state?.house;return h?.queueLimit?h.waiting/h.queueLimit:0;},fmt:()=>(state?.house?.waiting??'?')+' waiting outside'},
    'bar sleepers':{meter:()=>sleepers()/(state?.house?.occupied||1),fmt:()=>sleepers()+' asleep'},
    'bar films':{meter:()=>{const f=info.films();return f?f.counts.inBuilder/f.settings.cap:0;},fmt:()=>{const f=info.films();return f?f.counts.inBuilder+' of '+f.settings.cap+' films':'?';}}};
  const sleepers=()=>(state?.chatters||[]).filter(c=>c.dozingSince).length,clip=(t,n)=>String(t||'').normalize('NFC').replace(/[^\x20-\x7e\p{L}\p{N}]/gu,'').trim().slice(0,n);
  // what the small displays say: a list of lines
  const TEXTS={
    'display shows':()=>{const s=info.show();return last_('shows')||(s?[s.name.toUpperCase(),s.playing?'PLAYING':s.issue?s.issue.toUpperCase():s.state==='preparing'?'LOADING':'READY']:['NO SHOW LOADED','PRESS A SHOW KEY']);},
    'display events':()=>last_('ropes')||['LOBBY '+on_({on:()=>option('lobby','timedEvents')},'AUTO','MANUAL'),'HALL  '+on_({on:()=>option('auditorium','timedEvents')},'AUTO','MANUAL')],
    'display people':()=>entry?.c.station==='people'?[entry.c.label?.toUpperCase()||'',entry.s+'_']:last_('people')||[(state?.house?.occupied??'-')+' SEATED',sleepers()+' ASLEEP'],
    'display queue':()=>[String(Math.min(999,state?.house?.waiting??0)).padStart(3,'0')],
    'display cues':()=>[{seating:'SEATING',dim:'PRE-SHOW',film:'FILM RUNNING',up:'AFTER FILM'}[show().phase]||'STANDBY',clip(win.DD_FLY?.title?.()||window.DD_FLY?.title?.()||'NO FILM LISTED',40).toUpperCase()],
    'display films':()=>{const f=info.films();return f?[f.open?'SUGGESTIONS OPEN':'SUGGESTIONS CLOSED',f.counts.inBuilder+'/'+f.settings.cap+' IN  '+f.counts.bench+' BENCH']:['NO ANSWER'];},
    'display rules':()=>last_('tube')||['HOUSE RULES','OK'],
    'display print':()=>entry?.c.station==='print'?[entry.s.slice(-18)+'_']:[ticker(clip(show().noticeText,120)||clip(option('lobby','marquee1'),60)||'WELCOME TO DINK DONK CINEMA')],
    'display weather':()=>last_('weather')||[({2:'SNOW',4:'SNOWSTORM',6:'BLIZZARD'}[option('lobby','morerain')]||'CLEAR'),'WIND '+(+(option('lobby','stormspeed')||1)).toFixed(1)+'X'],
    'display filters':()=>last_('lenses')||['LOBBY '+(FILTER_NAMES[FILTERS.indexOf(option('lobby','cinemaFilter'))]||'Off').toUpperCase(),'HALL  '+(FILTER_NAMES[FILTERS.indexOf(option('auditorium','cinemaFilter'))]||'Off').toUpperCase()],
    'display power':()=>last_('breakers')||[(option('lobby','fps')||'MAX')+' FPS',flag('quake',quaking)?'DAMAGE!':'ALL OK'],
    'display habits':()=>last_('habits')||['HOUSE HABITS',(state?.house?.occupied??'-')+' GUESTS'],
    'display clock':()=>{const d=new Date();return [String(d.getHours()).padStart(2,'0')+(Math.floor(performance.now()/500)%2?':':' ')+String(d.getMinutes()).padStart(2,'0')];},
  };
  const ticker=text=>{const t=clip(text,120).toUpperCase()+'     ';if(t.length<=25)return t.trim();const k=Math.floor(performance.now()/220)%t.length;return (t+t).slice(k,k+20);};
  // the tubes: (ctx, width, height, put) draws, returns a key that changes when the picture has to be drawn again
  const SCREENS_OF={
    'crt seats':{key:()=>{const r=info.roster();return (r?.roster||[]).filter(p=>p.seat).length+'|'+(glasses.last||'')+'|'+(entry?.s||'')+Math.floor(performance.now()/600)%2;},paint(ctx,W,H,put){
      const rows=api.state?.layout?.rows||[],taken=new Map((info.roster()?.roster||[]).filter(p=>p.seat).map(p=>{const [row,,x]=p.seat.split(':');return [row+':'+(+x).toFixed(1),p.nick];})),want=(entry?.s||glasses.last||'').toLowerCase(),blink=Math.floor(performance.now()/600)%2;
      const all=rows.flatMap(r=>Object.values(r.seat_u_by_block||{}).flat().map(u=>[r,u]));if(!all.length)return put('WAITING FOR THE HALL',2,2);
      const us=all.map(e=>e[1]),lo=Math.min(...us),hi=Math.max(...us),vs=rows.map(r=>r.v),near=Math.min(...vs),back=Math.max(...vs),sx=(W*.86)/(hi-lo),sy=(H*.60)/(back-near);let who='';
      put('SEATING PLAN',1,0);put(taken.size+'/'+all.length,34,0);ctx.fillStyle='#777';ctx.fillRect(W*.28,H*.115,W*.44,5);
      for(const [r,u] of all){const x=W*.07+(u-lo)*sx,y=H*.19+(r.v-near)*sy,nick=taken.get(r.row+':'+(+u).toFixed(1)),hit=nick&&want&&nick.toLowerCase().startsWith(want);if(hit&&!who)who=nick+'  ROW '+r.row;
        const w=sx*.42,h=sy*.62;ctx.strokeStyle=ctx.fillStyle=hit?'#fff':nick?'#9a9a9a':'#5a5a5a';ctx.lineWidth=2;if(nick&&!(hit&&blink))ctx.fillRect(x-w/2,y-h/2,w,h);else ctx.strokeRect(x-w/2,y-h/2,w,h);}
      put(who?'> '+clip(who,38):'TYPE A NAME AT THE KEYS',1,20);}},
    'crt films':{key:()=>{const f=info.films();return f?f.rev+'|'+f.open:'';},paint(ctx,W,H,put){
      const f=info.films();put('MOVIE SUGGESTIONS',1,0);if(!f)return put('NO ANSWER FROM THE LIST',1,3);
      put(f.open?'OPEN':'CLOSED',37,0);put('ROUND '+f.round+'   '+f.counts.inBuilder+' OF '+f.settings.cap+' IN   '+f.counts.bench+' BENCH',1,2);
      const list=(f.items||[]).filter(i=>!['rejected','removed'].includes(i.status)).slice(-14);if(!list.length)put('NOTHING YET. CHAT TYPES '+clip(f.settings.cmd,12).toUpperCase(),1,5);
      list.forEach((i,k)=>{put(String(k+1).padStart(2)+' '+clip(info.title(i),28),1,4+k);put(clip(i.nick,11),32,4+k);});}},
    'crt cast':{key:()=>JSON.stringify(info.show())||'none',paint(ctx,W,H,put){
      const s=info.show();put('EVENT PLAYBACK',1,0);if(!s){put('NO SHOW LOADED',1,4);put('PRESS A SHOW KEY',1,6);return;}
      put(s.name.toUpperCase(),1,3);put(s.playing?'PLAYING':s.issue?s.issue.toUpperCase().slice(0,40):s.state==='preparing'?'LOADING...':'READY TO RUN',1,5);
      let y=8;s.roles.forEach((role,i)=>put((role+':').toUpperCase().padEnd(14)+(s.cast[i]||'ANYONE'),1,y++));y++;
      for(const [k,v] of Object.entries(s.options))if(!['name','roles'].includes(k)&&typeof v!=='object'&&y<21)put(k.toUpperCase().slice(0,16).padEnd(17)+(v===true?'ON':v===false?'OFF':String(v).toUpperCase()),1,y++);}},
  };
  const perMinute=()=>{const now=performance.now();while(chat.length&&chat[0]<now-60000)chat.shift();return chat.length;};
  // a value somebody is changing stays theirs until the page has it
  const held={};
  const value=c=>{const h=held[c.name],now=c.get();if(h&&performance.now()>h.until&&!(change?.c===c))delete held[c.name];return held[c.name]?held[c.name].v:now;};
  function put_(c,v,quietly){
    v=T.MathUtils.clamp(+(Math.round((v-c.min)/c.step)*c.step+c.min).toFixed(4),c.min,c.max);
    const h=held[c.name]||={};if(value(c)===v&&h.v===v)return;
    h.v=v;h.until=performance.now()+5000;
    clearTimeout(h.timer);h.timer=setTimeout(()=>{h.sent=performance.now();h.until=h.sent+5000;const v=h.v;Promise.resolve(c.set(v)).then(ok=>{if((ok===false||Array.isArray(ok)&&ok.includes(false))&&held[c.name]===h&&h.v===v)delete held[c.name];});},Math.max(0,220-(performance.now()-(h.sent||-1e4))));
    if(!quietly)tell(c,1800);
  }
  const part=c=>{const v=value(c);return v==null?.5:((v-c.min)/(c.max-c.min))**(1/(c.curve||1));};
  const unpart=(c,k)=>c.min+(c.max-c.min)*T.MathUtils.clamp(k,0,1)**(c.curve||1);
  function tell(c,ms=900){
    if(c.cover)c=controls.find(e=>e.name===c.cover)||c;
    if(c.station)touched[c.station]={name:c.label||c.name,c,until:performance.now()+5000};
    const extra=c.kind==='bar'?': '+c.fmt():c.get?': '+(value(c)==null?'?':c.fmt(value(c))):['toggle','rocker','lens'].includes(c.kind)&&c.on?(c.on()?': on':c.kind==='lens'?'':': off'):'';
    const note=c.note?.();say(c.name+extra+(c.needs&&c.text?.()?': '+c.text():'')+(note?'   '+note:''),ms);
  }

  booth.add(solidMesh());
  booth.traverse(o=>{if(o.isMesh)o.frustumCulled=false;});
  scene.add(booth);booth.updateMatrixWorld(true);

  // ---- the model (roxy3d/booth: built and baked in Blender). Its light is in its textures: cube root of the linear colour / 4.
  let art=null,terminal=null;
  // a row of green LED blocks behind a dark window; `level` 0 to 1
  const barMat=n=>new T.ShaderMaterial({uniforms:{level:{value:0},n:{value:n}},
    vertexShader:'varying vec2 at;void main(){at=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`uniform float level,n;varying vec2 at;void main(){float x=at.x*n,k=floor(x),f=fract(x);if(f<.09||f>.91)discard;
      float lit=step(k+.5,level*n),e=smoothstep(.09,.2,f)*smoothstep(.91,.8,f)*smoothstep(0.,.14,at.y)*smoothstep(1.,.86,at.y);
      gl_FragColor=vec4(mix(vec3(.010,.016,.008),vec3(.012,.60,.004)*(.40+.32*e),lit),1.);}`});
  const haloMat=()=>new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{lit:{value:0}},
    vertexShader:'varying vec2 at;void main(){at=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float lit;varying vec2 at;void main(){vec2 d=max(abs(at)-.26,0.)/.74;float k=max(0.,1.-length(d));gl_FragColor=vec4(vec3(.95,.36,.03)*.62*k*k*lit,0.);}'});
  // the lit lens: a bulb behind milky plastic, yellow in the middle and amber at the rim
  const hotMat=()=>new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{lit:{value:0}},
    vertexShader:'varying vec2 at;void main(){at=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float lit;varying vec2 at;void main(){float d=length(at*vec2(.92,1.)),r=max(abs(at.x),abs(at.y));vec3 c=mix(vec3(2.3,1.12,.0),vec3(1.30,.36,.0),smoothstep(.15,1.15,d));gl_FragColor=vec4(c*(.75+.25*lit)*smoothstep(1.02,.90,r)+c*.55*smoothstep(.90,1.02,r),min(lit,1.));}'});
  // The room's own light (owner, 31 Dec 2026: "light switches in the wall ... five different levels ... from fully lit up ... to fully obscure like when
  // there's a movie playing"): how much the tubes give, and the small lamps, the projector and the hall. The picture `dim` says what each spot keeps.
  // The room opens at LOW (owner, 31 Dec 2026: "make the default light ... like the second to last").
  const LIGHTS=[['full',1,1],['work',.52,1],['half',.24,1],['low',.085,.9],['show',.016,.72]],START=3,light={at:START,tubes:{value:LIGHTS[START][1]},lamps:{value:LIGHTS[START][2]},power:{value:1},red:{value:0},since:-1e9};
  const lightsTo=i=>{if(light.at===i)return;light.since=LIGHTS[i][1]>LIGHTS[light.at][1]?performance.now():-1e9;light.at=i;};
  const LIGHT_KEYS=Object.fromEntries(LIGHTS.map(([n],i)=>['Booth lights: '+n,{on:()=>light.at===i,act:()=>lightsTo(i)}]));
  const none=new T.DataTexture(new Uint8Array([58,58,58,255]),1,1);none.needsUpdate=true;
  const baked=(map,both=false,dim=null)=>{
    const m=new T.MeshBasicMaterial({map,side:both?T.DoubleSide:T.FrontSide});
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,{dim:{value:dim||none},tubes:light.tubes,lamps:light.lamps,power:light.power,red:light.red});
      s.fragmentShader='uniform sampler2D dim;uniform float tubes,lamps,power,red;\n'+s.fragmentShader.replace('#include <map_fragment>',`vec3 baked=texture2D(map,vMapUv).rgb;
        float keeps=texture2D(dim,vMapUv).r;keeps*=keeps;diffuseColor.rgb*=baked*baked*baked*4.*((keeps*lamps+(1.-keeps)*tubes)*(.06+.94*power)+red*vec3(.30,.018,.010));`);};
    m.customProgramCacheKey=()=>'booth';
    return m;
  };
  const ofTheHall=map=>{const m=new T.MeshBasicMaterial({map});m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','vec3 baked=texture2D(map,vMapUv).rgb;diffuseColor.rgb*=baked*baked*baked*4.;');};m.customProgramCacheKey=()=>'booth hall';return m;};
  let hallSide=null;                                                  // the auditorium's missing walls: they dim with its lights
  async function loadArt(){
    const dir=new URL('roxy3d/three/booth/',document.baseURI),names=['far','desk','console','controls','machine','reels',...[1,2,3,4,5,6,7,8].map(n=>'wall'+n),...[1,2,3,4].map(n=>'wall'+n+'c'),'stairs','stairsc','hall'],loader=new GLTFLoader();
    const parts=(await Promise.all(names.map(async name=>{
      const known=/^(wall|stairs|hall)/.test(name)?await fetch(new URL(name+'.json',dir)).then(r=>r.ok):true;if(!known)return null;   // (a wall that is not built yet)
      const [gltf,map,info]=await Promise.all([loader.loadAsync(new URL(name+'.glb',dir).href),loadBoothTexture(world.renderer,dir,name),
        fetch(new URL(name+'.json',dir)).then(r=>r.json())]);
      const meshes=[];gltf.scene.updateMatrixWorld(true);
      gltf.scene.traverse(o=>{if(o.isMesh){o.frustumCulled=false;meshes.push([o.userData.name||o.parent?.userData.name||o.name,o]);}});
      const dim=name==='hall'?null:await new T.TextureLoader().loadAsync(new URL(name+'-dim.webp',dir).href).catch(()=>null);
      if(dim){dim.format=T.RedFormat;dim.flipY=false;dim.colorSpace=T.NoColorSpace;dim.anisotropy=4;}
      return {name,map,dim,info,meshes};
    }))).filter(Boolean);
    const by=Object.fromEntries(parts.map(p=>[p.name,p]));
    for(const [,o] of by.hall?.meshes||[]){o.material=hallSide=ofTheHall(by.hall.map);booth.add(o);}   // (what the hall's own camera never sees)
    for(const name of ['far','desk','console','machine','stairs',...[1,2,3,4,5,6,7,8].map(n=>'wall'+n)])for(const [,o] of by[name]?.meshes||[]){o.material=baked(by[name].map,false,by[name].dim);booth.add(o);}
    const find=(set,name)=>by[set]?.meshes.find(([n])=>n===name)?.[1];
    for(const [n,p] of Object.entries({...by.controls.info.pivots,...by.console.info.pivots,...by.stairsc?.info.pivots})){
      if(!p.kind)continue;
      if(p.atlas&&!by[p.atlas+'c'])continue;
      if(p.kind==='crt'&&SCREENS_OF[n]){const t=makeScreen(p,SCREENS_OF[n]);tubes_.push(t);booth.add(t.mesh);continue;}
      if(p.kind==='text'){const t=makeDisplay(p,TEXTS[n]||(()=>[]));tubes_.push(t);booth.add(t.mesh);continue;}
      if(p.kind==='crt'){terminal=makeTerminal(p,{win,rows:screenLines});booth.add(terminal.mesh);world.renderer.initTexture(terminal.texture);continue;}
      const covers_=n.endsWith(' cover')?n.slice(0,-6):null,does=covers_?{on:()=>open_(covers_),act:()=>use(controls.find(e=>e.name===covers_)),cover:covers_}:DESK[n]||walls_[n]||LAMPS[n]||LIGHT_KEYS[n]||(p.kind==='door'?{act:()=>say('The door opens by itself'),label:n}:null);
      if(!does){console.warn('[booth] no use for',n);continue;}
      const g=new T.Group(),c={name:n,kind:p.kind,r:p.r||0,top:p.top||0,sweep:p.sweep,travel:p.travel,g,press:0,at:null,atlas:p.atlas,...does};
      g.position.set(p.x,p.y,p.z);g.rotation.set(p.lean,p.ry||0,0,'YXZ');booth.add(g);
      if(p.kind==='lamp'){c.mesh=new T.Mesh(new T.SphereGeometry(p.r,14,8).scale(1,.6,1),new T.MeshBasicMaterial());c.color=p.color;g.add(c.mesh);}
      else if(p.kind==='bar'){c.mesh=new T.Mesh(new T.PlaneGeometry(p.w,p.h).rotateX(-Math.PI/2),barMat(p.n));c.mesh.frustumCulled=false;g.add(c.mesh);}
      else{
        const set=p.atlas?p.atlas+'c':'controls',o=find(set,n);if(!o)throw Error('booth: no mesh for '+n);
        o.material=p.kind==='door'?ofTheHall(by[set].map):baked(by[set].map,true,by[set].dim);c.mesh=o;g.add(o);
        if(p.kind==='lens'){c.halo=new T.Mesh(new T.PlaneGeometry(p.w*3.8,p.w*3.8).rotateX(-Math.PI/2),haloMat());c.halo.position.y=p.top+.003;c.halo.frustumCulled=false;c.halo.renderOrder=5;g.add(c.halo);
          c.hot=new T.Mesh(new T.PlaneGeometry(p.w*.92,p.w*.92).rotateX(-Math.PI/2),hotMat());c.hot.position.y=p.top-.00005;c.hot.frustumCulled=false;c.hot.renderOrder=4;o.add(c.hot);}
      }
      if(p.kind==='grab')glasses.c=c;
      c.n=p.kind==='grab'?new T.Vector3(0,0,1):new T.Vector3(0,1,0).applyEuler(g.rotation);controls.push(c);
    }
    for(const n of Object.keys(DESK))if(!controls.some(c=>c.name===n))console.warn('[booth] the model lacks',n);
    const missing=Object.keys(walls_).filter(n=>!controls.some(c=>c.name===n));if(missing.length)console.info('[booth] wall controls without a model:',missing.length);
    for(const [n,p] of Object.entries(by.reels.info.parts)){             // rollers, platters: turn round their own axis
      const o=find('reels',n),g=new T.Group();if(!o)continue;
      o.material=baked(by.reels.map,true,by.reels.dim);g.position.set(p.x,p.y,p.z);g.add(o);g.userData={axis:p.spin||'x',speed:2*Math.PI/((p.speed||8)*1000)};booth.add(g);reels.push(g);
    }
    for(const p of parts){world.renderer.initTexture(p.map);if(p.dim)world.renderer.initTexture(p.dim);}
    booth.updateMatrixWorld(true);
  }

  // ---- camera ----
  const lens=new T.PerspectiveCamera(60,16/9,.06,140),eye=SEAT.clone(),home=SEAT.clone();
  const start=()=>({yaw:0,pitch:-.48});
  let on=false,standing=false,look=start(),aim=start(),saved=null,last=0,lift=0;
  // zoom: the spot under the pointer stays under it while the lens closes in
  const WIDE=60,TIGHT=21,zoom={want:0,k:0,x:0,y:0,to:new T.Vector3(),down:0,moved:0,sticky:false},turn=[0,0];
  const lensDir=(x,y,fov)=>{const t=Math.tan(fov*Math.PI/360);return [x*t*lens.aspect,y*t,-1];};
  function facing(fov,k){                                               // yaw and pitch that show `to` at the pointer, or a little further in if that is near the edge
    const at=(v,most)=>v+(T.MathUtils.clamp(v,-most,most)-v)*k,[cx,cy]=lensDir(at(zoom.x,.45),at(zoom.y,.42),fov),d=zoom.to,n=Math.hypot(cx,cy,1),pitch=Math.asin(T.MathUtils.clamp(d.y*n/Math.hypot(cy,1),-1,1))-Math.atan2(cy,1);
    return [Math.atan2(d.x,d.z)-Math.atan2(cx,cy*Math.sin(pitch)-Math.cos(pitch)),pitch];
  }
  // the binoculars: `want` 1 = at the eyes, `k` how far they have come; the operator leans to the glass
  const glasses={want:0,k:0,fov:12,to:12,c:null,at:new T.Vector3(9.42,5.82,15.64),from:null,names:[],read:0,who:null,home:null};
  const q1=new T.Quaternion(),q2=new T.Quaternion(),quarter=new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),Math.PI/2);
  function takeGlasses(on_){
    if(!glasses.c||!!glasses.want===on_)return;
    glasses.want=on_?1:0;zoom.want=zoom.k=0;zoom.sticky=false;hover=null;drag=change=null;
    unwind();
    if(on_){glasses.from={yaw:aim.yaw,pitch:aim.pitch};glasses.to=12;aim={yaw:standing?0:T.MathUtils.clamp(aim.yaw*.3,-.3,.3),pitch:-.47};say('Drag to look, turn the wheel to zoom, click to hang them back',4200);}
    else{aim={...glasses.from};look={...glasses.from};glasses.who=null;say('',0);words.textContent='';}
  }
  // two dark tubes in front of the picture
  const tubes=doc.createElement('canvas');tubes.width=1920;tubes.height=1080;tubes.style.cssText='position:absolute;inset:0;width:100%;height:100%;z-index:99990;pointer-events:none;opacity:0;display:none';stage.append(tubes);
  {
    const t=tubes.getContext('2d');t.fillStyle='#020202';t.fillRect(0,0,1920,1080);t.globalCompositeOperation='destination-out';
    for(const x of [735,1185]){const f=t.createRadialGradient(x,540,440,x,540,512);f.addColorStop(0,'rgba(0,0,0,1)');f.addColorStop(.55,'rgba(0,0,0,.93)');f.addColorStop(1,'rgba(0,0,0,0)');t.fillStyle=f;t.beginPath();t.arc(x,540,512,0,7);t.fill();}
    t.globalCompositeOperation='destination-over';const f=t.createRadialGradient(960,540,380,960,540,760);f.addColorStop(0,'rgba(0,4,10,0)');f.addColorStop(1,'rgba(0,4,10,.55)');t.fillStyle=f;t.fillRect(0,0,1920,1080);
  }
  const blink=doc.createElement('div');blink.style.cssText='position:absolute;inset:0;background:#020202;z-index:99991;pointer-events:none;opacity:0';stage.append(blink);
  // who sits where, for the name of the one in the middle
  async function readSeats(now){
    if(now-glasses.read<4000)return;glasses.read=now;
    try{
      const {roster}=await (await fetch('/ctl/room-roster?page=auditorium',{cache:'no-store',signal:AbortSignal.timeout(3500)})).json(),rows=api.state?.layout?.rows||[],u=Math.sqrt(5400);
      glasses.names=(roster||[]).flatMap(p=>{const [id,,x]=String(p.seat||'').split(':'),row=rows.find(e=>e.row===id);return row&&x?[{nick:p.nick,at:new T.Vector3(+x,((row.floor_zpx_world||0)+62)/u,row.v)}]:[];});
    }catch{}
  }
  const focus=makeFocus(world.renderer,world.roomDepth);
  let sharp=1/.95,sharpAt=.95;                                        // the focus: 1/m, eased, and the distance it goes to
  const keys=new Set(),vp=new T.Matrix4(),v=new T.Vector3(),m=new T.Matrix4(),inv=new T.Matrix4();
  const rad=.24,free=(x,z)=>x>X0+.4&&x<X1-.4&&z>Z0+.45&&z<Z1-.4&&!walls.some(([a,b,c,d])=>x>a-rad&&x<b+rad&&z>c-rad&&z<d+rad);
  // the floor under somebody, from where their feet are now: the room, the stairs, the hall. null = nobody can stand there
  const door={k:0,want:0,c:null,told:false},feet=()=>home.y-1.66,below=()=>standing&&feet()<F-.12,inHall=()=>home.z<WELL.wall+.05&&below();
  function floorAt(x,z){
    const at=feet(),all=[z>Z0&&free(x,z)?F:null,stairFloor(x,z,door.k>.55),z<WELL.wall?hallFloor(x+DX,z):null].filter(h=>h!==null&&Math.abs(h-at)<.42);
    return all.length?all.reduce((a,b)=>Math.abs(b-at)<Math.abs(a-at)?b:a):null;
  }
  function drive(now){
    const dt=Math.min(.1,Math.max(0,(now-last)/1000));last=now;
    look.yaw+=(aim.yaw-look.yaw)*(1-Math.exp(-16*dt));look.pitch+=(aim.pitch-look.pitch)*(1-Math.exp(-16*dt));
    if(standing){
      const fw=(keys.has('KeyW')||keys.has('ArrowUp'))-(keys.has('KeyS')||keys.has('ArrowDown')),st=(keys.has('KeyD')||keys.has('ArrowRight'))-(keys.has('KeyA')||keys.has('ArrowLeft'));
      if(fw||st){
        const s=(keys.has('ShiftLeft')?3.2:1.9)*dt/Math.hypot(fw,st),dx=(-Math.sin(look.yaw)*fw+Math.cos(look.yaw)*st)*s,dz=(-Math.cos(look.yaw)*fw-Math.sin(look.yaw)*st)*s;
        let h=floorAt(home.x+dx,home.z);if(h!==null){home.x+=dx;home.y=h+1.66;}h=floorAt(home.x,home.z+dz);if(h!==null){home.z+=dz;home.y=h+1.66;}
      }
    }
    eye.lerp(glasses.want?glasses.at:home,1-Math.exp(-9*dt));
    // the secret door: it opens for whoever comes near, from either side, and falls shut behind them
    door.want=standing&&below()&&Math.hypot(home.x-15.31,home.z-14.95)<(door.want?1.7:1.35)?1:0;
    door.k+=(door.want-door.k)*(1-Math.exp(-(door.want?5:2.6)*dt));
    if(inHall()&&!door.told){door.told=true;say('The secret door: it opens again when you come back. C: straight to the desk',5200);}
    // the tubes: they stutter for a moment when they come on
    const lit_=LIGHTS[light.at],age=now-light.since,stutter=age<620&&lit_[1]>.2&&Math.sin(age*.055)+Math.sin(age*.021+1)<-.35?.35:1;
    light.tubes.value+=(lit_[1]*stutter-light.tubes.value)*(1-Math.exp(-(age<620?26:7)*dt));light.lamps.value+=(lit_[2]-light.lamps.value)*(1-Math.exp(-5*dt));
    if(hallSide)hallSide.color.setScalar(1-.70*world.uniforms.down.value);
    glasses.k=T.MathUtils.clamp(glasses.k+(glasses.want?dt/.55:-dt/.40),0,1);
    const inside=glasses.k>.82;                                       // from here on the picture is the one in the tubes
    glasses.fov+=(glasses.to-glasses.fov)*(1-Math.exp(-8*dt));
    zoom.k+=(zoom.want-zoom.k)*(1-Math.exp(-9*dt));if(Math.abs(zoom.want-zoom.k)<.002)zoom.k=zoom.want;
    const fov=2*Math.atan(Math.tan(WIDE*Math.PI/360)*(Math.tan(TIGHT*Math.PI/360)/Math.tan(WIDE*Math.PI/360))**zoom.k)*180/Math.PI;
    turn[0]=turn[1]=0;
    if(zoom.k){const a=facing(fov,zoom.k),b=facing(WIDE,0);turn[0]=Math.atan2(Math.sin(a[0]-b[0]),Math.cos(a[0]-b[0]));turn[1]=a[1]-b[1];}
    const angle=inside?glasses.fov:fov;if(lens.fov!==angle){lens.fov=angle;lens.updateProjectionMatrix();}
    sharp+=(1/sharpAt-sharp)*(1-Math.exp(-7*dt));
    // nobody holds seven-power glasses quite still
    const shake=inside?.0011*Math.sqrt(glasses.fov/9):0,t_=now/1000,sx=shake*(Math.sin(t_*1.7)+.6*Math.sin(t_*3.1+1)+.25*Math.sin(t_*7.3)),sy=shake*(Math.sin(t_*1.3+2)+.6*Math.sin(t_*2.7)+.25*Math.sin(t_*8.1+1));
    const quake=window.__quake?.now?.()||null,jolt=quake?.shake?window.__quakeTremor?.(quake,.7)||[0,0]:[0,0],power=quake?quake.power[1]:1;
    light.power.value+=(power-light.power.value)*(1-Math.exp(-22*dt));light.red.value=quake?.red||0;
    under_.style.opacity=quake&&quake.dusk<1?quake.dusk.toFixed(3):'';
    lens.position.copy(eye);lens.position.x+=jolt[0]*.0016;lens.position.y+=jolt[1]*.0016;lens.rotation.set(look.pitch+turn[1]+sy,look.yaw+turn[0]+sx,0,'YXZ');lens.updateMatrix();
    const g=glasses.c;
    if(g){                                                            // from the hook to the eyes and back
      const e=glasses.k*glasses.k*(3-2*glasses.k);
      if(!glasses.home)glasses.home={p:g.g.position.clone(),q:g.g.quaternion.clone()};
      q1.setFromRotationMatrix(lens.matrix);q2.copy(q1).multiply(quarter);
      v.set(0,-.012-.05*(1-e),-.135).applyMatrix4(lens.matrix);
      g.g.position.lerpVectors(glasses.home.p,v,e);g.g.quaternion.slerpQuaternions(glasses.home.q,q2,e);g.g.visible=!inside;
    }
    tubes.style.display=inside?'':'none';tubes.style.opacity=inside?'1':'0';
    scene.userData.freeView=inside||inHall()?4:true;api.soft=inside||inHall()?1:zoom.k;
    blink.style.opacity=String(+T.MathUtils.clamp(Math.min((glasses.k-.62)/.16,(1-glasses.k)/.12),0,1).toFixed(2));
    if(inside&&glasses.want){
      readSeats(now);
      let best=null,near=.55;
      for(const n of glasses.names){const [x,y]=project(n.at.x,n.at.y,n.at.z);if(v.z>1)continue;const d=Math.hypot(x-960,y-540)/540;if(d<near){near=d;best=n.nick;}}
      if(best!==glasses.who){glasses.who=best;if(best)glasses.last=best;if(best&&now-(glasses.told||0)>300){glasses.told=now;say(best,2400);}}
    }
    for(const r of reels)r.rotation[r.userData.axis]=-now*r.userData.speed;
    // the console: every piece eases to where its state wants it
    const ease=1-Math.exp(-16*dt),slow=1-Math.exp(-5*dt);
    for(const c of controls){
      c.press=Math.max(0,c.press-dt*3.4);
      const flick=Math.sin(Math.min(1,c.press)*Math.PI),lit=c.on?.()?1:0;
      let to=0;
      switch(c.kind){
        case 'push':to=flick*c.travel;break;
        case 'lens':to=Math.max(flick,lit*.45)*c.travel;c.glow=(c.glow||0)+(lit-(c.glow||0))*ease;break;
        case 'toggle':to=-.36*(c.on?lit*2-1:flick*2-1);break;
        case 'rocker':to=.20*(c.on?lit:flick);break;
        case 'house':to=lit?-.38:-.02;break;                              // (further down its grip would leave the picture)
        case 'key':to=-lit*Math.PI/2;break;
        case 'guard':to=-lit*1.75;break;
        case 'lamp':to=lit;break;
        case 'door':to=-door.k*1.75;break;
        case 'turn':to=-(part(c)*2-1)*c.sweep;break;
        case 'slide':to=(1-2*part(c))*c.travel;break;
        case 'bar':to=T.MathUtils.clamp(c.meter(),0,1);break;
      }
      c.at=c.at===null?to:c.at+(to-c.at)*(c.kind==='bar'||c.kind==='house'||c.kind==='guard'?slow*1.4:ease);
      const o=c.mesh;
      if(c.kind==='bar'){o.material.uniforms.level.value=c.at;continue;}
      if(c.kind==='lamp'){const [hot,cold]=LEDS[c.color]||LEDS.green;o.material.color.setRGB(...hot.map((h,i)=>cold[i]+(h-cold[i])*c.at));continue;}
      if(c.kind==='door'){o.rotation.y=c.at;o.material.color.setScalar(1.12*(1-.70*world.uniforms.down.value));continue;}
      if(c.kind==='grab'){const k=c===hover?1.5:1;o.material.color.setRGB(k,k,k);continue;}
      if(c.kind==='push'||c.kind==='lens')o.position.y=-c.at;else if(c.kind==='slide')o.position.z=c.at;else if(c.kind==='turn'||c.kind==='key'||c.kind==='door')o.rotation.y=c.at;else o.rotation.x=c.at;
      const k=(c===hover?1.35:1)*(c.kind==='lens'?.60:1),w=c.glow||0;
      o.material.color.setRGB(k,k,k);
      if(c.halo){c.halo.material.uniforms.lit.value=w;c.halo.visible=w>.02;c.hot.material.uniforms.lit.value=w*(c===hover?1.25:1);c.hot.visible=w>.02;}
    }
    terminal?.draw(now);for(const t of tubes_)t.draw(now);
    booth.updateMatrixWorld(true);
  }
  // where a control can be touched, in the booth: its foot, middle and top as it stands now
  const spot=(c,k)=>{const o=c.mesh||c.g;return point2.set(0,c.top*k,0).applyMatrix4(o.matrixWorld).sub(booth.position);};
  const point2=new T.Vector3();
  function place(){
    ref.matrixAutoUpdate=false;ref.matrix.copy(lens.matrix);ref.matrix.elements[12]+=DX;ref.matrixWorldNeedsUpdate=true;
    ref.projectionMatrix.copy(lens.projectionMatrix);ref.projectionMatrixInverse.copy(lens.projectionMatrixInverse);ref.near=lens.near;ref.far=lens.far;
    vp.multiplyMatrices(lens.projectionMatrix,inv.copy(ref.matrix).invert());
  }
  const project=(x,y,z)=>{v.set(x,y,z).applyMatrix4(vp);return [960*(1+v.x),540*(1-v.y)];},here=(x,y,z)=>project(x+DX,y,z);
  // The slides are page elements behind the picture: their matrix puts them on the screen's place in this view.
  function slides(){
    const s=api.state?.layout?.screen||api.layoutScreen;if(!s)return null;
    const u=Math.sqrt(5400),[a,b]=s.u,[low,high]=s.zpx_world.map(e=>e/u),e=vp.elements,col=(x,y,z,w)=>[0,1,2,3].map(i=>e[i]*x+e[i+4]*y+e[i+8]*z+e[i+12]*w);
    const A=col((b-a)/960,0,0,0),B=col(0,(low-high)/540,0,0),P=col(a,high,s.v,1),f=([x,y,,w])=>[960*(w+x),540*(w-y),0,w];
    const depth=[0,960].flatMap(x=>[0,540].map(y=>P[3]+x*A[3]+y*B[3])),most=Math.max(...depth);
    if(most<.1)return 'matrix3d(0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1)';
    const k=1/(P[3]>.1?P[3]:most);
    return 'matrix3d('+[...f(A),...f(B),0,0,1/k,0,...f(P)].map(n=>(n*k).toFixed(9)).join(',')+')';
  }
  const bubbles=doc.getElementById('bubbles'),slidesEl=doc.getElementById('preshow'),under_=slidesEl;
  const soften=(e,px)=>{px=px<.6?0:Math.round(px*2)/2;if(!e||e._soft===px)return;e._soft=px;e.style.filter=px?'blur('+px+'px)':'';};
  const DOF=q.get('dof')==='0'?0:1,blur=()=>[DOF*(.40+.60*zoom.k),DOF*(.16+.84*zoom.k)];   // behind the focus, in front of it
  const shotProject=page.shotProject;
  page.shotProject=(pos,rise=0)=>{
    if(!on)return shotProject(pos,rise);
    const [x,z,h]=pos,u=Math.sqrt(5400);
    v.set(x,h/u+rise/(u*(api.state?.layout?.camera?.k||1)),z).applyMatrix4(vp);
    return Math.abs(v.z)>1?null:[960*(1+v.x),540*(1-v.y)];
  };
  const read=api.read;
  let failed=false;
  api.read=()=>{
    const live=read();
    if(!on)return live;
    drive(performance.now());place();
    live.cam={x:960,y:540,z:1};api.layoutScreen=live.layout?.screen;
    page.freeView(true,slides());
    // the page's own layers go out of focus with the picture: the slides, and zoomed in the chat too
    const [behind]=blur(),b=SPREAD*1080*behind,far=(d)=>b*Math.max(0,sharp-1/d),show_=api.layoutScreen;
    if(glasses.k>.82){soften(slidesEl,0);soften(bubbles,0);}
    else if(show_){const [xa]=project(show_.u[0],3,show_.v),[xb]=project(show_.u[1],3,show_.v);soften(slidesEl,far(16)*1920/Math.max(80,Math.abs(xb-xa))*.55);}
    if(glasses.k<=.82)soften(bubbles,zoom.k>.1?far(9)*.55:0);
    // chat only through the glass
    if(glasses.k>.82||inHall())bubbles.style.clipPath='none';
    else{
      // the window as the lens sees it: the part in front of the lens, its foot behind the console's back
      m.copy(lens.matrix).invert();const at=(x,y,z)=>new T.Vector3(x,y,z).applyMatrix4(m),near=-.06,out=[];
      const q=[at(x0,y1,Z0),at(x1,y1,Z0),at(x1,y0,Z0),at(x0,y0,Z0)],flat=p=>{p=p.clone().applyMatrix4(lens.projectionMatrix);return [960*(1+p.x),540*(1-p.y)];};
      q.forEach((a,i)=>{const b=q[(i+1)%4];if(a.z<near)out.push(a);if(a.z<near!==b.z<near)out.push(a.clone().lerp(b,(near-a.z)/(b.z-a.z)));});
      let poly=out.map(flat);const hood=[at(x0,5.069,15.32),at(x1,5.069,15.32)];
      if(hood.every(p=>p.z<near)){const [[ax,ay],[bx,by]]=hood.map(flat),line=x=>ay+(by-ay)*(x-ax)/((bx-ax)||1);poly=poly.map(([x,y])=>[x,Math.min(y,Math.max(line(x),Math.min(...poly.map(p=>p[1])))) ]);}
      open_box=poly.length>2?poly:[];
      bubbles.style.clipPath=poly.length>2?'polygon('+poly.map(p=>p.map(n=>n.toFixed(0)+'px').join(' ')).join(',')+')':'inset(100%)';
    }
    const hide=glasses.k>.04&&glasses.k<=.82||glasses.k>0&&!glasses.want&&glasses.k<.9;
    if(hide!==hidden_){hidden_=hide;bubbles.style.opacity=hide?'0':'';}
    if(performance.now()-tidied>120){tidied=performance.now();tidy();}
    return live;
  };
  // a chat bubble shows only while (nearly) all of it lies in the window
  let tidied=0,hidden_=false,open_box=null;
  const outside=(poly,[x,y])=>{                                        // pixels beyond the window's nearest edge
    let far=-1e9,turn_=0;for(let i=0;i<poly.length;i++){const [a,b]=poly[i],[c,d]=poly[(i+1)%poly.length];turn_+=a*d-c*b;}
    for(let i=0;i<poly.length;i++){const [a,b]=poly[i],[c,d]=poly[(i+1)%poly.length],n=Math.hypot(c-a,d-b);if(n>1)far=Math.max(far,((x-a)*(d-b)-(y-b)*(c-a))/n*Math.sign(turn_));}
    return far;
  };
  function tidy(){
    const box=glasses.k>.82||inHall()?null:open_box,s=stage.getBoundingClientRect(),k=1920/(s.width||1920);
    for(const b of bubbles.children){
      let out=!!b._away;
      if(box){const q=b.getBoundingClientRect(),l=(q.left-s.left)*k,t=(q.top-s.top)*k,w=q.width*k,h=q.height*k;if(w>2&&!out)out=!box.length||[[l,t],[l+w,t],[l,t+h],[l+w,t+h]].some(c=>outside(box,c)>14);}
      const v=out?'hidden':'';if(b.style.visibility!==v)b.style.visibility=v;
    }
  }
  const prepare=hall.prepare;
  const draw=hall.draw;
  hall.draw=look_=>{draw(look_);if(on&&DOF&&glasses.k<=.82){sharpen(performance.now());focus.draw(lens,1/sharp,...blur());}};
  let filtered=null;
  const filterOnlyTheHall=()=>{
    const looks=world.looks;if(!looks||filtered===looks)return;filtered=looks;const present=looks.present;
    looks.present=now=>{present(now);if(on&&!below()&&glasses.k<=.82&&looks.picture)focus.keep(lens,looks.picture,14.96);};
  };
  hall.prepare=(...a)=>{filterOnlyTheHall();if(on&&(flight.part!=='aud'||flight.direction||api.agents?.active||win.DD_SHOTS?.active()))leave();return prepare(...a);};

  // ---- on and off, behind a shutter ----
  const el=(css,text='')=>{const e=document.createElement('div');e.style.cssText=css;e.textContent=text;document.body.append(e);return e;};
  const shutter=el('position:fixed;inset:0;background:#0b0908;z-index:2147483000;transform:scaleY(0);transform-origin:50% 0;pointer-events:none');
  const words=el('position:fixed;left:50%;bottom:1.35vw;transform:translateX(-50%);z-index:2147483001;padding:.47vw 1.04vw;border-radius:.36vw;background:#191512e6;color:#f4ead2;font:600 1.3vw Arial;pointer-events:none;opacity:0;transition:opacity .2s;white-space:nowrap');
  let quiet=0,sayUntil=0;
  function say(text,ms=2600){sayUntil=performance.now()+ms;label=false;words.textContent=text;words.style.opacity='1';clearTimeout(quiet);quiet=setTimeout(()=>{words.style.opacity='0';},ms);}
  const close=()=>Promise.race([shutter.animate([{transform:'scaleY(0)'},{transform:'scaleY(1)'}],{duration:170,easing:'ease-in',fill:'forwards'}).finished,new Promise(r=>setTimeout(r,450))]);   // (a hidden page plays no animations)
  const open=()=>shutter.animate([{transform:'scaleY(1)'},{transform:'scaleY(0)'}],{duration:260,delay:60,easing:'ease-out',fill:'both'});
  function enter(mode){
    if(on)return;
    saved={m:ref.matrix.clone(),p:ref.projectionMatrix.clone(),i:ref.projectionMatrixInverse.clone(),near:ref.near,far:ref.far,auto:ref.matrixAutoUpdate};
    on=true;last=performance.now();aim=start();look=start();stand(mode==='stand');eye.copy(home);
    api.free=true;scene.userData.freeView=true;booth.visible=true;refresh();
  }
  function leave(){
    if(!on)return;
    on=false;keys.clear();hover=null;api.free=false;scene.userData.freeView=false;booth.visible=false;zoom.want=zoom.k=0;zoom.sticky=false;glasses.want=glasses.k=0;if(entry){entry=null;say('',0);}tubes.style.display='none';blink.style.opacity='0';under_.style.opacity='';for(const b of bubbles.children)b.style.visibility='';drag=change=null;soften(bubbles,0);soften(slidesEl,0);page.freeView(false);bubbles.style.clipPath='';
    ref.matrix.copy(saved.m);ref.matrixAutoUpdate=saved.auto;ref.matrixWorldNeedsUpdate=true;ref.projectionMatrix.copy(saved.p);ref.projectionMatrixInverse.copy(saved.i);ref.near=saved.near;ref.far=saved.far;
    win.document.body.style.cursor='';
  }
  const unwind=()=>{const y=Math.atan2(Math.sin(look.yaw),Math.cos(look.yaw));aim.yaw+=y-look.yaw;look.yaw=y;};
  function stand(up){
    unwind();
    standing=up;if(up)home.set(9.7,F+1.66,18.1);else{home.copy(SEAT);aim=start();}
  }
  let busy=false;
  async function sit(){
    if(!below())return stand(false);if(busy)return;busy=true;
    try{await close();stand(false);eye.copy(home);look=start();open();}finally{busy=false;}
  }
  // the model (some hundred MB on the graphics card) comes the first time the booth is opened
  async function ready(){
    const may=await fetch('/ctl/settings',{cache:'no-store'}).then(r=>r.ok,()=>false);if(!may){say('The booth is staff only');return false;}   // (view-only copies)
    if(!art){say('Unlocking the booth...',60000);art=loadArt().then(()=>true,e=>{console.error('[booth] the model did not load',e);art=null;return false;});}
    const ok=await art;say(ok?'':'The booth did not load',ok?0:4000);return ok;
  }
  async function toggle(mode){
    if(busy)return;busy=true;
    try{
      if(on){await close();leave();open();return;}
      if(api.agents?.active||win.DD_SHOTS?.active()||flight.direction)return;
      const lobby=hall.room()!=='aud';
      if(lobby){                                                       // the shutter falls over the lobby, and only opens in the booth
        await close();
        try{hall.cut('aud');for(let i=0;i<100&&hall.room()!=='aud';i++)await new Promise(r=>setTimeout(r,100));}catch{}
        if(hall.room()!=='aud'||!await ready())return open();
        await new Promise(r=>setTimeout(r,250));enter(mode);open();return;
      }
      if(!await ready())return;
      if(api.agents?.active||win.DD_SHOTS?.active()||flight.direction||hall.room()!=='aud')return say('Not now: something is playing');
      await close();enter(mode);open();
    }finally{busy=false;}
  }

  // ---- input: drag looks, a click uses ----
  let hover=null,drag=null;
  let change=null,label=false;                                        // the value being dragged; the line at the bottom is only a hover label
  const ray=new T.Raycaster(),point=new T.Vector3(),dir_=new T.Vector3();
  const ndc=e=>{const b=world.renderer.domElement.getBoundingClientRect();return [(e.clientX-b.left)/b.width*2-1,1-(e.clientY-b.top)/b.height*2];};
  // what the pointer is on. Also finds how far away it is, for the focus.
  let pointer=[0,0];
  // (from the picture's own depth; through the glass the hall as a whole is sharp)
  const ahead_=new T.Vector3();let measured=0,reached=1;
  // where to focus: under the pointer. Zoomed in, a target near the edge moves further in: until the pointer moves, the focus stays on it.
  function aimed(){
    if(!zoom.want||Math.hypot(pointer[0]-zoom.x,pointer[1]-zoom.y)>.02)return pointer;
    const d=ahead_.copy(zoom.to).applyQuaternion(lens.quaternion.clone().invert()),t=Math.tan(lens.fov*Math.PI/360);
    return d.z<-.05?[-d.x/d.z/(t*lens.aspect),-d.y/d.z/t]:pointer;
  }
  function sharpen(now){
    if(now-measured<150||change||glasses.want)return;measured=now;
    const spot_=aimed().map(v=>T.MathUtils.clamp(v,-.98,.98));aimAt(spot_);
    const glass=!below()&&wallAt()===11?(Z0-eye.z)/dir_.z*Math.abs(dir_.dot(ahead_.set(0,0,-1).transformDirection(lens.matrix))):0;
    focus.measure(lens,...spot_)?.then(z=>{if(z&&on&&!change&&!glasses.want)sharpAt=glass&&z>glass?11:T.MathUtils.clamp(z,.3,30);});
  }
  function under(e){
    if(glasses.want)return null;
    const [x,y]=e?ndc(e):pointer;
    ray.ray.origin.copy(eye).add(booth.position);
    ray.ray.direction.set(...lensDir(x,y,lens.fov)).transformDirection(lens.matrix);dir_.copy(ray.ray.direction);
    if(below())return null;                                             // (on the stairs and in the hall there is nothing to press)
    const reach=standing?2.6:4;let best=null,least=1,far=reach;
    for(const c of controls){
      if(c.kind==='lamp'||c.kind==='bar'&&!c.fmt||c.n.dot(dir_)>-.05)continue;
      if(c.cover?false:c.covered&&!open_(c.name))continue;
      if(c.name==='Cataclysm'&&!lifted)continue;                       // (under its cover)
      for(const k of c.top?[.15,.6,1]:[0]){
        const p=spot(c,k).sub(eye),t=p.dot(dir_);if(t<.1||t>reach)continue;
        const miss=p.addScaledVector(dir_,-t).length()/(c.kind==='bar'?.075:Math.max(c.r*(k===1?.8:1),.012));
        if(miss<least){least=miss;best=c;far=t;}
      }
    }
    if(best){point.copy(spot(best,1));reached=far;}
    return best;
  }
  const aimAt=([x,y])=>dir_.set(...lensDir(x,y,lens.fov)).transformDirection(lens.matrix);
  // how far the ray goes until it meets the console, the desk, a wall, or the hall behind the glass
  function wallAt(){
    const d=dir_,hits=[],plane=(t,ok)=>{if(t>.05&&ok(eye.x+d.x*t,eye.y+d.y*t,eye.z+d.z*t))hits.push(t);};
    const face=(y,z,a,v0,v1)=>{const ny=Math.cos(a),nz=Math.sin(a),k=d.y*ny+d.z*nz;plane(((y-eye.y)*ny+(z-eye.z)*nz)/k,(px,py,pz)=>{const w=-(py-y)*Math.sin(a)+(pz-z)*Math.cos(a);return w>v0&&w<v1&&Math.abs(px-SEAT.x)<1.02;});};
    face(4.89,15.41,.2014,0,.5);face(4.892,15.404,1.2,-.165,0);
    plane((D-eye.y)/d.y,(px,py,pz)=>px>8.57&&px<10.9&&pz<16&&pz>Z0);const room=(px,py,pz)=>pz>Z0;
    plane((F-eye.y)/d.y,room);plane((TOP-eye.y)/d.y,room);plane((X0-eye.x)/d.x,room);plane((X1-eye.x)/d.x,room);plane((Z1-eye.z)/d.z,room);
    const t=(Z0-eye.z)/d.z;if(t>0){const px=eye.x+d.x*t,py=eye.y+d.y*t;hits.push(px>GLASS.x0&&px<GLASS.x1&&py>GLASS.y0&&py<GLASS.y1?11:t);}
    plane((15.42-eye.z)/d.z,(px,py)=>px>10.25&&px<10.95&&py>5.07&&py<5.75);          // the PC
    plane((8.65-eye.x)/d.x,(px,py,pz)=>pz<16.6&&pz>15.1&&py<5.8);                     // the projector
    return hits.length?Math.min(...hits.filter(t=>t>.3)):3;
  }
  function use(c){
    if(entry&&entry.c!==c){entry=null;say('',0);}
    if(c.cover)return c.act();
    if(c.guard&&!open_(c.name)){                                          // the first press lifts the cover (or only asks), the second one does it
      for(const k in opened)delete opened[k];opened[c.name]=performance.now()+7000;return say(c.ask+'   Press again to do it',6500);}
    c.press=1;
    if(c.needs){delete opened[c.name];return type(c);}
    if(c.get){const now=value(c);if(now!=null){const k=c.step>=1&&c.max<20?c.step:(c.max-c.min)/20;let to=now+k;if(to>c.max+1e-6)to=c.wrap?c.min:c.max;put_(c,to);}return;}
    if(c.kind==='bar')return tell(c,2000);
    delete opened[c.name];touched[c.station]={name:c.label||c.name,c,until:performance.now()+6000};
    const before=sayUntil,mark=touched[c.station],done=c.act?.();
    const wake=()=>{terminal?.wake();for(const t of tubes_)t.wake();};wake();
    Promise.resolve(done).then(ok=>{if(ok===false&&mark)mark.no=true;wake();});
    // the line shows the new state, not the one from before the press
    if(c.on&&c.kind!=='lens')setTimeout(()=>{if(on&&(label||sayUntil===before)&&!entry)tell(c,1500);},70);else if(label)tell(c,1500);
    return done;
  }
  // a finger on the control for as long as it is dragged
  function grip(e){
    const c=change.c,dx=e.clientX-change.x,dy=e.clientY-change.y,h=world.renderer.domElement.getBoundingClientRect().height;change.x=e.clientX;change.y=e.clientY;change.far+=Math.hypot(dx,dy);
    if(change.far<=5)return;
    const metre=h/(2*Math.tan(lens.fov*Math.PI/360)*change.t);            // pixels
    change.k=T.MathUtils.clamp(change.k+(c.kind==='slide'?-dy/(metre*2*c.travel*.85):(dx-dy)/(h*.45)),0,1);
    put_(c,unpart(c,change.k));
  }
  const stop=e=>{e.preventDefault();e.stopImmediatePropagation();};
  const limit=standingNow=>{aim.pitch=T.MathUtils.clamp(aim.pitch,-1.15,below()?1.2:.75);if(!standingNow)aim.yaw=T.MathUtils.clamp(aim.yaw,-1.75,1.75);if(glasses.want){aim.yaw=T.MathUtils.clamp(aim.yaw,-.62,.62);aim.pitch=T.MathUtils.clamp(aim.pitch,-.72,.12);}};
  const endZoom=()=>{zoom.want=0;zoom.sticky=false;};
  function startZoom(e){
    if(!zoom.want){
      [zoom.x,zoom.y]=ndc(e);zoom.to.set(...lensDir(zoom.x,zoom.y,lens.fov)).transformDirection(lens.matrix);
      // still on its way back from the last one: go on from here, with the wide view that has the new spot under the pointer
      if(zoom.k){const [y,p]=facing(WIDE,0);look={yaw:Math.atan2(Math.sin(y),Math.cos(y)),pitch:p};aim={...look};}
    }
    zoom.want=1;
  }
  function down(e){
    if(glasses.want){if(e.button===2)takeGlasses(false);else if(e.button===0)drag={x:e.clientX,y:e.clientY,far:0};return;}
    if(e.button===2){zoom.down=performance.now();zoom.was=zoom.sticky;startZoom(e);return;}
    if(e.button!==0)return;
    const c=under(e);
    if(c?.get&&value(c)!=null)change={c,x:e.clientX,y:e.clientY,far:0,k:part(c),t:reached};
    else drag={x:e.clientX,y:e.clientY,far:0};
    if(change&&entry)entry=null;
  }
  win.addEventListener('pointerdown',e=>{if(!on)return;stop(e);down(e);},true);
  win.addEventListener('pointerup',e=>{if(!on)return;stop(e);up(e);},true);
  win.addEventListener('pointermove',e=>{
    if(!on)return;
    pointer=ndc(e);
    if(e.button>=0){(e.buttons&[1,4,2][e.button]?down:up)(e);return;}     // (the browser tells of a second button this way)
    if(!(e.buttons&1))drag=change=null;
    if(!(e.buttons&2)&&!zoom.sticky)zoom.want=0;
    if(change)grip(e);
    else if(drag){
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.far+=Math.hypot(dx,dy);drag.x=e.clientX;drag.y=e.clientY;
      if(drag.far>5){const k=1.5*Math.tan(lens.fov*Math.PI/360)/Math.tan(WIDE*Math.PI/360)/world.renderer.domElement.getBoundingClientRect().height;aim.yaw+=dx*k;aim.pitch+=dy*k;limit(standing);under(e);}
    }else{
      hover=under(e);doc.body.style.cursor=glasses.want?'none':hover?'pointer':'grab';
      if(hover&&!entry&&(label||performance.now()>sayUntil)){tell(hover);label=true;}
    }
  },true);
  function up(e){
    if(glasses.want){const click=drag&&drag.far<=5;drag=null;if(click&&glasses.k>.9)takeGlasses(false);return;}
    if(e.button===2){if(performance.now()-zoom.down<260&&!zoom.was)zoom.sticky=true;else endZoom();return;}
    if(change){const {c,far}=change;change=null;if(far<=5){under(e);use(c);}return;}
    if(!drag)return;
    const click=drag.far<=5;drag=null;if(click){const c=under(e);if(c)use(c);}
  }
  win.addEventListener('contextmenu',e=>{if(on)stop(e);},true);
  win.addEventListener('wheel',e=>{
    if(!on)return;stop(e);
    if(glasses.want){glasses.to=T.MathUtils.clamp(glasses.to*(e.deltaY>0?1.16:1/1.16),5,18);return;}
    const c=under(e),way=-Math.sign(e.deltaY);
    if(c?.get&&value(c)!=null){entry=null;const big=c.max<20&&c.step>=1?1:1/40;put_(c,big===1?value(c)+way:unpart(c,part(c)+way*big)+way*c.step*.5);}
  },{capture:true,passive:false});
  const inField=e=>e.target?.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target?.tagName);
  // ---- entry: a name or a text for the control that was pressed ----
  let entry=null;
  const options=()=>{const all=entry?.c.choices?.()||[],t=entry.s.trim().toLowerCase();return all.map(o=>Array.isArray(o)?o:[o,o]).filter(o=>!t||String(o[1]).toLowerCase().startsWith(t)||String(o[0]).toLowerCase().startsWith(t));};
  function type(c){
    const why=c.blocked?.();if(why)return say(why);
    entry={c,s:c.needs==='chatter'?glasses.last||'':String(c.text?.()??''),at:-1};glasses.last='';showTyping();
  }
  function showTyping(){
    if(!entry)return;
    const o=entry.c.choices?options():[],hint=entry.at>=0&&o[entry.at]?o[entry.at][1]:o[0]?.[1];
    const long=entry.s.length>64;                                          // (one line: a long text shows its end)
    say((entry.c.ask_||entry.c.name)+': '+(long?'… '+entry.s.slice(-62):entry.s)+'_'+(hint&&String(hint).toLowerCase()!==entry.s.toLowerCase()?'   Tab: '+hint:'')+'   Enter = OK, Esc = cancel',600000);
  }
  function typed(e){
    if(e.type==='keyup')return;
    const o=entry.c.choices?options():[],c=entry.c;
    if(e.code==='Escape'){entry=null;return say('Cancelled',900);}
    if(e.code==='Enter'||e.code==='NumpadEnter'){
      const hit=entry.pick||o.find(x=>[x[0],x[1]].some(y=>String(y).toLowerCase()===entry.s.trim().toLowerCase()))||(o.length===1&&entry.s.trim()&&c.needs!=='chatter'?o[0]:null),value=hit?hit[0]:entry.s.trim();
      entry=null;say(c.name+': '+(hit?hit[1]:value||'empty'),2600);touched[c.station]={name:c.label||c.name,c,until:performance.now()+6000};return c.act?.(value);
    }
    if(['Tab','ArrowDown','ArrowUp'].includes(e.code)){if(o.length){entry.at=((entry.at<0&&e.code!=='ArrowUp'?-1:entry.at)+(e.code==='ArrowUp'?-1:1)+o.length)%o.length;entry.pick=o[entry.at];say(c.name+': '+entry.pick[1]+'   Enter = OK, Tab = next, Esc = cancel',600000);}return;}
    if(entry.pick&&(e.code==='Backspace'||e.key.length===1)){entry.s=e.code==='Backspace'?'':entry.s;entry.pick=null;entry.at=-1;}
    if(e.code==='Backspace')entry.s=e.ctrlKey?'':entry.s.slice(0,-1);
    else if(e.key.length===1&&!e.ctrlKey&&!e.metaKey&&entry.s.length<(c.length||60))entry.s+=e.key;
    showTyping();
  }
  function keyboard(e){
    if(e.type==='keyup')keys.delete(e.code);
    if(world.holdDraw){keys.clear();return;}                             // (a full-screen page over the room has the keyboard)
    if(on&&entry){stop(e);typed(e);return;}
    if(e.altKey||e.ctrlKey||e.metaKey||inField(e))return;
    if(e.type==='keyup'){keys.delete(e.code);return;}
    if(e.code==='KeyB'){stop(e);if(!e.repeat)toggle('seat');return;}
    if(!on)return;
    stop(e);
    if(e.repeat)return;
    if(glasses.want){if(['Escape','KeyC','Space'].includes(e.code))takeGlasses(false);return;}
    if(e.code==='KeyC'||e.code==='Space'){if(standing)sit();else stand(true);}
    else if(e.code==='Escape')toggle();
    else keys.add(e.code);
  }
  for(const w of new Set([window,win]))for(const type of ['keydown','keyup'])w.addEventListener(type,keyboard,true);
  for(const w of new Set([window,win]))w.addEventListener('blur',()=>setTimeout(()=>{
    if(document.hasFocus())return;                                      // (only from the page into the room's own frame: the first click does that)
    keys.clear();drag=change=null;if(!zoom.sticky)zoom.want=0;},0));

  // the panel's own state report, so both show the same
  async function refresh(){
    if(!on)return;
    try{
      const s=await (await fetch('/ctl/state?page=auditorium',{cache:'no-store',signal:AbortSignal.timeout(3500)})).json();
      // this page's own screen: with a preview open beside OBS there are several
      const halls=(s.screens||[]).filter(e=>e.preshow),me=win.worldHall?.worldState?.().id;
      state=halls.find(e=>me&&e.world?.id===me)||halls.find(e=>e.obs)||halls[0]||null;
      window.__boothState=s;
      if(!settings||performance.now()-settings.when>2500){
        const rec={auditorium:state,lobby:(s.screens||[]).find(e=>(e.page||'lobby')==='lobby'&&state?.world?.id&&e.world?.id===state.world.id)};
        const {schema,values}=await (await fetch('/ctl/settings',{cache:'no-store',signal:AbortSignal.timeout(3500)})).json(),all={when:performance.now()};
        for(const p of ['lobby','auditorium']){all[p]={};for(const d of schema[p]||[])all[p][d.key]=values?.[p]?.[d.key]??rec[p]?.urlSettings?.[d.key]??d.def;}
        settings=all;
      }
    }catch{}
  }
  setInterval(refresh,1000);
  const wanted=q.get('booth');
  if(wanted==='seat'||wanted==='stand')(async()=>{while(hall.room()!=='aud'||!window.RoomLoading?.stats.readyAt)await new Promise(r=>setTimeout(r,200));if(await ready())enter(wanted);})();
  world.booth=window.__booth={look:()=>({yaw:aim.yaw,pitch:aim.pitch,at:[home.x,home.z],feet:home.y-1.66,hall:inHall(),door:door.k}),
    where(name){const c=controls.find(e=>e.name===name);const p=spot(c,1);return here(p.x,p.y,p.z);},
    ready,desk:controls,does:DESK,said:()=>+words.style.opacity?words.textContent:'',glasses,takeGlasses,walls:walls_,light,lightsTo,state:()=>state,zoom,focusAt:()=>[1/sharp,sharpAt],value:n=>value(controls.find(c=>c.name===n)),settings:()=>settings,
    get on(){return on;},get standing(){return standing;},toggle,enter,leave,stand,controls,
    pose(p){if(p.at)home.set(p.at[0],p.y??F+1.66,p.at[1]);if(p.yaw!=null)aim.yaw=look.yaw=p.yaw;if(p.pitch!=null)aim.pitch=look.pitch=p.pitch;eye.copy(home);},
    press(name){const c=controls.find(e=>e.name===name);if(!c)throw Error('no control '+name);point.copy(spot(c,1));return use(c);}};
}
