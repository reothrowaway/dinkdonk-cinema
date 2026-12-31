// What the stations along the booth's walls do (queue 157): every function of control.html that the console (DESK in
// three-booth.js) does not have. Behavior only: no looks, no geometry, no three.js.
//
//   import {wallControls,NOT_YET} from './three-booth-walls.js';
//   const WALLS=wallControls({cmd,aud,setting,option,latch,range,say,get state(){return state;},api});
//
// ctx, with the names and meaning they have in three-booth.js:
//   cmd(body), aud(body)      POST /ctl/cmd (aud: page 'auditorium'); say() shows a refusal; resolves to true when it was taken
//   setting(page,key,value)   write a scene setting, null = back to the screen link's value
//   option(page,key)          read one, undefined until the settings are there
//   latch(key,read,run), range(pages,key,min,max,step,fmt)      as for DESK
//   say(text,ms)              the line at the bottom of the picture
//   state                     the auditorium screen's record of /ctl/state: a getter (or a function that returns it)
//   api                       the hall's api (only api.agents: is a special event running here)
// `leave` and `hall` are not needed. Also read: window.__boothState (three-booth.js: the whole /ctl/state, for the lobby's record).
// The rest is fetched here, at most every 2 s and only while somebody looks at a control: /ctl/room-state,
// /ctl/room-roster, /ms/state.json, /dd/draft.json, /dgg/emotes.json.
//
// An entry is what DESK has: {on,act} a switch or a button, {get,set,min,max,step,fmt,wrap?,curve?} a value or a choice. Plus
//   station   where it belongs (an id of STATIONS)            label    short, for a sign
//   keys      the scene settings it covers, 'page.key'        undo()   back to the screen link's value (the panel's arrow)
//   needs     'text' | 'chatter': act(value) wants a text, or a nick ('' = a random guest where that makes sense)
//   length    the longest text                                text()   the text it has now
//   choices() what can be picked for act: [[value,label], ...]
//   guard     true: it destroys something, ask first; `ask` is the question
//   rule      the movie suggestions rule it changes (movie-suggest.js SCHEMA)
//   blocked() why it can't be used now, '' when it can. act and set check it themselves and say it
//   note()    its live status in a few words, '' when there is none

// The panel functions that are not in the table, and why.
export const NOT_YET=[
  ['Event cue list (add, order, remove, GO, skip, start over)','the list lives in the browser that has the panel open (localStorage dinkdonk.show-caller.v1, concepts/cinema-mods/cue-desk.js); OBS has its own storage. It has to move to the server first. The single events work: station ropes'],
  ['Watch arrival (say when a guest walks in)','the names watched are kept in the open panel page only, and only with the arrivals queue on'],
  ['Seating plan (the map of the seats)','a drawing, not a command: the seat model needs /ctl/room-roster?page=auditorium and the layout file. Find a chatter and Step out are in the table'],
  ['Movie suggestions as a list (filters, posters, scores, reasons)','a view of /ms/state.json without a command; the two commands on a film are in the table'],
  ['Install your poll script','a link that installs a userscript in the streamer\'s own browser; the booth can\'t do that'],
  ['Rehearse without an audience (Ratatouille)','a link to kernel/preview.html, a page of its own'],
  ['Fly / switch to the auditorium','the panel has them for a source that shows the lobby; the booth only opens in the auditorium'],
  ['Search and browse the special events, previous, next','panel navigation; in the booth every show is a tin'],
  ['Lobby / Auditorium page switch, open and folded cards','panel layout; the booth has one control per room instead'],
  ['Now tiles and status lines (people, scene, film, poll, screens, shots, jannies)','read only: no command behind them; some are in note()'],
];

const ROPES={
  lobby:{'black-hole':'Black Hole',mirrorball:'Mirrorball','infinity-foyer':'Infinity Foyer','glyph-cascade':'Glyph Cascade','yee-vs-pepe':'PEPE vs. YEE',
    'restroom-gag':'Restroom',quickdraw:'Quickdraw',aristortle:'Aristortle','marquee-photo':'Marquee photo'},
  auditorium:{'aisle-vendor':'Aisle vendor','popcorn-run':'Popcorn run','popcorn-pass':'Pass the popcorn','beach-ball':'Beach ball','interval-ices':'Ice creams','phone-check':'Phone Check'},
};
// The fourteen shows: their roles and the options the panel gives them, with the panel's defaults.
const SHOWS={
  agent:{name:'Men in Black',roles:[],music:true,sound:true,soft:false},
  dig:{name:'Minecraft',roles:['Miner'],music:true,sound:true,respawn:false},
  kiss:{name:'Kiss Cam',roles:['Guest'],music:false,sound:true,side:'left'},
  western:{name:'Western Showdown',roles:['Pepe','Yee'],music:true,sound:true,winner:-1},
  kernel:{name:'Ratatouille',roles:['MovieCritic'],music:true,sound:true,voice:true,memory:''},
  ufo:{name:'Glorp',roles:['Guest'],sound:true},
  nope:{name:'NOPE',roles:['Guest'],music:true,sound:true},
  tunnel:{name:'Inception',roles:['Guest'],music:true,track:'time'},
  cctv:{name:'Paranormal Activity',roles:['Guest'],music:true,sound:true,scare:false},
  horizon:{name:'Truman Show',roles:['Guest'],music:true,sound:true,voice:true},
  'dune-training':{name:'Dune',roles:['Trainee','Instructor'],music:true,sound:true,voice:true},
  oz:{name:'Wizard of Oz',roles:['Guest'],music:true,sound:true},
  sorting:{name:'Sorting Hat',roles:['Guest 1','Guest 2','Guest 3'],sound:true,voice:true,count:1,change:false,house0:'',house1:'',house2:''},
  heist:{name:'Golden Heist',roles:['Operative','Accomplice'],sound:true},
};
const CLIPS=[['','Shuffle all six'],['rvZdVqdrkN4','Destiny\'s New Coat'],['bfSB-T4dCug','Telling a joke'],['GbP9e5UV7qI','10.5g Shrooms Trip'],
  ['YqWWjJFFkZE','Outpaced him, intellectually'],['nel1PuR0y4g','Vaush has cold hands'],['nO2_XFbG7-Y','It\'s because you\'re yelling']];
const FILTERS=[['off','Off'],['neon','Neon lines'],['comic','Comic book'],['heat','Heat camera'],['pocket','Pocket console'],['rave','Rave trails'],['cctv','Security camera'],
  ['code','Code rain'],['starry','Starry night'],['glass','Stained glass'],['flood','Flooded cinema'],['money','Banknote'],['silent','Silent film']];
// the Yee emotes that have a Pepe version (control.html YEE_LOOKS, shared/room.js PEPE_OF)
const YEES=new Set(['YEE','diNoThanks','YeeMODS','YeeLaugh','YeeSmug','nathanYee','TeddYEE','ComfYEE','diNOWAY','YEEHAW','FeelsPeekMan','KYEK','YAM']);

export function wallControls(ctx){
  const {cmd,aud,setting,option,latch,range,say,api}=ctx,L='lobby',A='auditorium';
  const now=()=>(typeof ctx.state==='function'?ctx.state():ctx.state)||null,preshow=()=>now()?.preshow||{},agents=()=>now()?.agents||{};
  const screens=()=>window.__boothState?.screens||[];
  // Each world posts two records; the lobby's one belongs to the same world as ours.
  const lobby=()=>{const all=screens().filter(s=>(s.page||L)===L),id=now()?.world?.id;return all.find(s=>id&&s.world?.id===id)||all[0]||null;};
  const token=()=>globalThis.crypto?.randomUUID?.()||'booth-'+Date.now().toString(36)+Math.random().toString(36).slice(2);
  const same=(a,b)=>String(a).toLowerCase()===String(b).toLowerCase();

  // ---- what the server knows, read when a control asks for it ----
  const ROOM='/ctl/room-state?sleepers=1',ROSTER='/ctl/room-roster?page=auditorium',FILMS='/ms/state.json',POLL='/dd/draft.json',EMOTES='/dgg/emotes.json';
  const reads={};
  function fetched(url){
    const r=reads[url]||={at:-1e9,data:null,run:null};
    return r.run||=fetch(url,{cache:'no-store',signal:AbortSignal.timeout(3500)}).then(a=>a.ok?a.json():null).catch(()=>null)
      .then(data=>{r.data=data;r.at=performance.now();r.run=null;return data;});
  }
  const look=(url,ms=2000)=>{if(performance.now()-(reads[url]?.at??-1e9)>ms)fetched(url);return reads[url].data;};
  const fresh=url=>reads[url]?.data&&performance.now()-reads[url].at<5000?reads[url].data:fetched(url);
  // after a command: what we have is old, and so is an answer still on its way
  const again=url=>{const r=reads[url];if(r)r.at=-1e9;return r?.run?r.run.then(()=>fetched(url)):fetched(url);};
  const room=()=>look(ROOM),queue=()=>room()?.lobby?.queue||null,house=()=>room()?.auditorium||{},films=()=>look(FILMS);

  // ---- sending ----
  // like cmd, for the commands whose answer matters: the answer, or null after saying what went wrong
  const ask=(body,url='/ctl/cmd')=>fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:AbortSignal.timeout(3500)})
    .then(async r=>{const j=await r.json().catch(()=>null);if(!r.ok||j?.error||j?.ok===false){say(j?.error||'refused');return null;}return j||{};}).catch(()=>{say('no answer');return null;});
  const lob=body=>cmd({...body,page:L});
  const line=body=>cmd({cmd:'lobbyQueue',page:L,...body}).then(ok=>{again(ROOM);return ok;});
  const film=body=>ask(body,'/ms/cmd').then(j=>{again(FILMS);return !!j;});

  // ---- the table ----
  const table={};
  // `from`: what has to be known before a press can be judged
  function add(station,name,label,{from=[],...e}){
    if(table[name])throw Error('booth walls: '+name+' twice');
    const {act,set,blocked}=e,stopped=()=>{const why=blocked?.();if(why)say(why);return !!why;};
    if(act)e.act=async value=>{await Promise.all([].concat(from).map(fresh));return stopped()?false:act(value);};
    if(set&&blocked)e.set=value=>stopped()?false:set(value);
    table[name]={station,label,...e};
  }
  // a choice out of [[value,label], ...]: get and set work with its place in the list
  const dial=(options,read,write)=>({min:0,max:options.length-1,step:1,wrap:true,fmt:i=>options[i]?.[1]??'?',set:i=>write(options[i][0]),
    get(){const v=read();return v==null?undefined:Math.max(0,options.findIndex(o=>String(o[0])===String(v)));}});
  const covers=(pages,key)=>({keys:pages.map(p=>p+'.'+key)}),back=(pages,key)=>({undo:()=>Promise.all(pages.map(p=>setting(p,key,null)))});
  // scene settings. `card`: the ones on a card of their own; the panel has no undo for them
  const NAMES={[L]:'lobby',[A]:'auditorium'};
  const value=(station,name,label,page,key,min,max,step,fmt,more={})=>add(station,name,label,{...range([page],key,min,max,step,fmt),...covers([page],key),...(more.card?{}:back([page],key)),...more});
  const pick=(station,name,label,page,key,options,more={})=>add(station,name,label,{...dial(options,()=>option(page,key),v=>setting(page,key,v)),...covers([page],key),...(more.card?{}:back([page],key)),...more});
  const flick=(station,name,label,page,key,more={})=>add(station,name,label,{...latch('wall '+page+'.'+key,()=>!!option(page,key),on=>setting(page,key,on)),...covers([page],key),...(more.card?{}:back([page],key)),...more});
  const both=run=>{for(const page of [L,A])run(page,NAMES[page],page===L?' (lobby)':' (hall)');};
  const seconds=v=>v<90?+(+v).toFixed(1)+' s':(v/60).toFixed(v%60?1:0)+' min',times=v=>+(+v).toFixed(2)+'x',percent=v=>Math.round(v*100)+' %';

  // ---- shows: the event shelf ----
  let chosen=null,starting=false;
  const cast={},opts={};
  for(const [id,s] of Object.entries(SHOWS)){opts[id]={...s};cast[id]=s.roles.map(()=>'');}
  const preload=()=>agents().preload||{state:'idle'},running=()=>!!(agents().active||api?.agents?.active);
  const loaded=()=>chosen||(Object.hasOwn(SHOWS,preload().id)?preload().id:null);
  const playing=()=>{const a=agents();return !a.active?null:a.feature||(a.mining?'dig':a.kissing?'kiss':'agent');};
  const broken=()=>window.__quake?.now?.()?'Repair the cataclysm first':'';
  const idle=()=>running()?'A special event is playing':starting?'An event is starting':'';
  const shelf=()=>idle()||(loaded()?'':'Take a tin from the shelf first');
  // who can play in a show: [nick, what the panel says about them, team or janitor]
  function pool(id,role=0){
    const a=agents();
    if(id==='kiss')return (a.kissSeats||[]).map(p=>[p.nick,p.label]);
    if(id==='dig')return (a.miners||[]).map(n=>[n,'']);
    if(id==='tunnel')return (a.tunnelPlayers||[]).map(([n,row,emote])=>[n,emote+', row '+row]);
    if(id==='heist')return (a.heistPlayers||[]).map(([n,row,emote])=>[n,emote+', row '+row]);
    if(id==='dune-training')return (a.dunePlayers||a.players||[]).map(([n,row,emote,staff])=>[n,emote+', '+(staff===true?row:'row '+row),staff===true]);
    if(id==='western')return (a.westernPlayers||a.players||[]).filter(p=>p[3]===SHOWS.western.roles[role]).map(([n,row,emote,,asleep])=>[n,emote+', row '+row+(asleep?', asleep':'')]);
    return (a.players||[]).filter(p=>!['ufo','nope'].includes(id)||!/^glorp$/i.test(p[2])).map(([n,row,emote])=>[n,emote+', row '+row]);
  }
  // why the show can't start now, as the panel's Run button (updateFeature, updateKiss, updateOnStream)
  function issue(id){
    const a=agents(),named=cast[id].slice(0,id==='sorting'?opts.sorting.count:undefined),picked=named.filter(Boolean),heist=id==='heist';
    if(broken())return broken();
    if(idle())return idle();
    if(!a.ready)return a.note||'Waiting for the auditorium';
    if(now().world?.room!=='aud')return 'Show the auditorium first';
    if(!(heist?a.canPlayHeist:a.canPlay))return heist&&!['seating','dim'].includes(a.phase)?'Choose Seating or Pre-show first':!heist&&a.phase!=='seating'?'Choose Seating first':'Wait for the current event or camera move';
    if(id==='agent')return '';
    if(!a.shows?.includes(id))return 'Waiting for the event';
    if(id==='tunnel'&&!a.canTunnel)return 'Wait for the tunnel to become available';
    if(id==='dig'&&!a.digReady)return a.digError||'Loading the mining assets';
    const pools=named.map((n,i)=>pool(id,i)),wrong=named.findIndex((n,i)=>n&&!pools[i].some(p=>p[0]===n));
    if(wrong>=0)return named[wrong]+' can\'t play '+SHOWS[id].roles[wrong]+' now: choose somebody else';
    if(new Set(picked).size!==picked.length)return 'Choose different guests';
    if(id==='western'){const none=pools.findIndex(p=>!p.length);return none<0?'':'No '+SHOWS.western.roles[none]+' is seated';}
    if(id==='kernel')return a.capacity>0&&a.occupied>=a.capacity&&!pools[0].length?'Full house: needs an awake guest':'';
    if(id==='dune-training')return pools[0].filter(p=>!p[2]&&!picked.includes(p[0])).length<named.length-picked.length?'Choose a janitor or seat more guests':'';
    if(pools[0].length<(id==='kiss'?1:named.length))return id==='tunnel'?'Needs a seated guest with an eligible emote':'Needs more seated guests';
    if(id==='kiss'&&named[0]&&!a.kissSeats.find(p=>p.nick===named[0])[opts.kiss.side])return 'Nobody sits to the '+opts.kiss.side+' of '+named[0];
    return '';
  }
  // the command of the panel's Run button
  function order(id){
    const o=opts[id],[first='',second='']=cast[id],music=o.music!==false,sound=o.sound!==false;
    if(id==='agent')return {cmd:'labAgents',value:'run',soft:o.soft,sound,music};
    if(id==='dig')return {cmd:'labDig',nick:first,respawn:o.respawn,sound,music:music?'local':false};
    if(id==='kiss'){const p=first&&agents().kissSeats.find(e=>e.nick===first);return {cmd:'labKiss',...(p?{side:o.side,nick:p.nick,seat:p.label,partner:p[o.side]}:{random:true}),sound,music};}
    if(id==='tunnel')return {cmd:'labFeature',show:id,first,emote:first?agents().tunnelPlayers.find(p=>p[0]===first)[2]:'',music,track:o.track};
    return {cmd:'labFeature',...(id==='sorting'?{sortChange:o.change,sortSlots:cast.sorting.slice(0,o.count).map((name,i)=>({name,house:o['house'+i]}))}:{}),
      show:id,first:id==='sorting'?'':first,second,memory:opts.kernel.memory,music,winner:opts.western.winner,sound,voice:o.voice!==false,scare:!!o.scare};
  }
  const report=()=>api?.agents?.status?.()||agents();                     // (our own page's: the booth closes when the show begins, and with it `state`)
  async function start(){
    const id=loaded(),why=issue(id);if(why){say(why);return false;}
    starting=true;
    try{
      const request=token();say('Starting '+SHOWS[id].name);
      const j=await ask({request,page:A,id:now().id,...order(id)});if(!j)return false;
      if(!j.screens){say('No open screen answered');return false;}
      for(let i=0;i<15;i++){
        await new Promise(r=>setTimeout(r,300));
        const p=report().preload;
        if(p?.request===request&&p.state==='error'){say(p.message||'The event did not start',5000);return false;}
        if(report().active)return true;
      }
      say('Start not confirmed: check the auditorium and try again');return false;
    }finally{starting=false;}
  }
  async function prepare(id){
    const o=opts[id],j=await ask({cmd:'labPrepare',show:id,page:A,id:now()?.id,request:token(),...(id==='tunnel'?{music:o.music,track:o.track}:id==='nope'?{music:o.music}:{})});
    if(j&&!j.screens)say('Waiting for the auditorium');return !!j?.screens;
  }
  const inHand=id=>preload().id===id&&['preparing','ready'].includes(preload().state);
  for(const [id,s] of Object.entries(SHOWS))add('shows','Show: '+s.name,s.name,{on:()=>playing()===id||loaded()===id,blocked:()=>idle()||broken(),
    note:()=>playing()===id?agents().note||'Playing':loaded()!==id?'':inHand(id)?(preload().state==='ready'?'Assets ready':'Preparing assets'):preload().id===id&&preload().state==='error'?preload().message||'Preparation failed':'Loads on run',
    act(){chosen=id;say(s.name+(issue(id)?': '+issue(id):' is on the arm'));return prepare(id);}});
  add('shows','Run the loaded show','Run',{blocked:shelf,note:()=>loaded()?issue(loaded())||'Ready':'',act:start});
  add('shows','Preload the show','Preload',{on:()=>!!loaded()&&inHand(loaded()),blocked:shelf,act(){
    const id=loaded();if(!inHand(id))return broken()?say(broken()):prepare(id);
    return aud({cmd:'labUnload',show:id,id:now()?.id,request:token(),preloadRequest:preload().request});}});
  add('shows','Retry the mining assets','Retry assets',{blocked:()=>agents().digError&&!running()?'':'Nothing to retry',act:()=>aud({cmd:'labRetryDig',id:now()?.id})});
  add('shows','Release MovieCritic','Release critic',{blocked:()=>idle()||(agents().testCount?'':'MovieCritic is not in the hall'),act:()=>aud({cmd:'labTestClear',id:now()?.id,request:token()})});
  // the options work on the show that is loaded; each show keeps its own
  const has=key=>()=>shelf()||(SHOWS[loaded()][key]===undefined?SHOWS[loaded()].name+' has no such option':'');
  const own=key=>{const id=loaded();return id&&SHOWS[id][key]!==undefined?opts[id][key]:undefined;};
  const toggle=(name,label,key)=>add('shows',name,label,{on:()=>!!own(key),blocked:has(key),act(){const o=opts[loaded()];o[key]=!o[key];say(label+': '+(o[key]?'on':'off'));}});
  const wheel=(name,label,key,options)=>add('shows',name,label,{...dial(options,()=>own(key),v=>{opts[loaded()][key]=v;}),blocked:has(key)});
  toggle('Show music','Music','music');toggle('Show sound effects','Effects','sound');toggle('Show dialogue','Dialogue','voice');
  toggle('Men in Black: gentle flash','Gentle flash','soft');toggle('Minecraft: the miner respawns','Respawn','respawn');
  toggle('Paranormal Activity: jump scare','Jump scare','scare');toggle('Sorting Hat: keep the house emotes','Keep emotes','change');
  wheel('Western Showdown: winner','Winner','winner',[[-1,'Random winner'],[0,'Pepe wins'],[1,'Yee wins']]);
  wheel('Ratatouille: flashback clip','Clip','memory',CLIPS);
  wheel('Inception: soundtrack','Soundtrack','track',[['time','Time'],['destabilization','Destabilization']]);
  wheel('Kiss Cam: which neighbor','Neighbor','side',[['left','Left'],['right','Right']]);
  wheel('Sorting Hat: guests','Guests','count',[[1,'1 guest'],[2,'2 guests'],[3,'3 guests']]);
  for(let i=0;i<3;i++){
    wheel('Sorting Hat: house '+(i+1),'House '+(i+1),'house'+i,[['','Random house'],['PEPE','PEPE'],['YEE','YEE']]);
    const role=()=>loaded()?SHOWS[loaded()].roles[i]:undefined;
    add('shows','Cast ticket '+(i+1),'Ticket '+(i+1),{needs:'chatter',on:()=>!!(loaded()&&cast[loaded()][i]),blocked:()=>shelf()||(role()?'':SHOWS[loaded()].name+(i?' has no role '+(i+1):' casts itself')),
      text:()=>loaded()?cast[loaded()][i]||'':'',note:()=>role()?role()+': '+(cast[loaded()][i]||'random'):'',
      choices:()=>role()?[['','Random'],...pool(loaded(),i).map(([n,about])=>[n,about?n+' ('+about+')':n])]:[],
      act(nick=''){const id=loaded(),who=pool(id,i).find(p=>same(p[0],nick||''));if(nick&&!who)return say(nick+' can\'t play '+role()+' now');
        cast[id][i]=who?.[0]||'';
        if(id==='kiss'&&who){const p=agents().kissSeats.find(e=>e.nick===who[0]);if(!p[opts.kiss.side])opts.kiss.side=p.left?'left':'right';}
        say(role()+': '+(cast[id][i]||'random'));}});
  }

  // ---- ropes: one per timed event ----
  const screenOf=page=>page===A?now():lobby();
  // '' when the room can start it now (the panel's list of reasons)
  function waits(page,kind){
    const s=screenOf(page),info=s?.timedShow;
    if(!info)return 'Room offline';
    if(page===L&&!['seating','up'].includes(preshow().phase))return 'The auditorium must be in Seating or After the film';
    if(info.event||info.cue?.state==='waiting')return 'An event is playing or queued';
    return info.eligibility?.[kind]??'Reload the browser source';
  }
  const underWay=(page,kind)=>{const i=screenOf(page)?.timedShow;return i?.event===kind||i?.cue?.kind===kind&&['waiting','playing'].includes(i.cue.state);};
  async function ring(page,kind){
    const why=waits(page,kind),j=await ask({page,cmd:'runEvent',event:kind,requestId:token()});if(!j)return false;
    say(!j.screens?'No '+NAMES[page]+' screen is open':ROPES[page][kind]+(why?' called. It waits up to 90 s: '+why:' called'),3500);return !!j.screens;
  }
  both((page,where)=>{
    const offline=()=>screenOf(page)?.timedShow?'':'No '+where+' screen is open';
    for(const [kind,name] of Object.entries(ROPES[page]))add('ropes','Event: '+name,name,{on:()=>underWay(page,kind),blocked:offline,note:()=>underWay(page,kind)?'':waits(page,kind)||'Ready',act:()=>ring(page,kind)});
    const ready=()=>Object.keys(ROPES[page]).filter(k=>waits(page,k)==='');
    add('ropes','Random event: '+where,'Random '+where,{blocked:()=>offline()||(ready().length?'':'No '+where+' event is ready'),note:()=>ready().length+' ready',act(){const r=ready();return ring(page,r[Math.floor(Math.random()*r.length)]);}});
  });

  // ---- people ----
  // everybody the screens report, the auditorium first
  const crowd=()=>[now(),lobby()].flatMap(s=>(s?.chatters||[]).map(c=>({...c,page:s.page||L}))),person=nick=>crowd().find(c=>same(c.nick,nick));
  const people=filter=>()=>crowd().filter(filter).sort((a,b)=>a.nick.localeCompare(b.nick)).map(c=>[c.nick,c.nick+' ('+[c.emote,c.status].filter(Boolean).join(', ')+')']);
  const chatter=(name,label,filter,run,more={})=>add('people',name,label,{needs:'chatter',choices:people(filter),act(nick){const c=nick&&person(nick);if(!c)return say(nick?nick+' is not here':'Pick a chatter first');return run(c);},...more});
  chatter('Follow a chatter','Follow',c=>c.status!=='waiting outside',c=>c.status==='waiting outside'?say(c.nick+' is waiting outside'):cmd({cmd:'follow',nick:c.nick,page:c.page}));
  chatter('Reeducate a chatter','Reeducate',c=>YEES.has(c.emote),c=>YEES.has(c.emote)?cmd({cmd:'reeducate',nick:c.nick,page:c.page}):say(c.nick+' wears no Yee emote'));
  chatter('Remove a chatter','Remove',()=>true,c=>cmd({cmd:'remove',nick:c.nick,page:c.page}),{guard:true,ask:'Remove this chatter?'});
  const guests=()=>house().audience?.guests||house().guests||[];
  add('people','Find a chatter','Find',{needs:'chatter',from:ROOM,choices:()=>guests().map(([n,page,where])=>[n,n+' ('+page+', '+where+')']),
    act(nick){const q=String(nick||'').trim().replace(/^@/,'').toLowerCase(),hit=q&&(guests().find(g=>same(g[0],q))||guests().find(g=>g[0].toLowerCase().includes(q)));
      say(!q?'Type a name first':hit?hit[0]+': '+hit[1]+', '+hit[2]:'No current match',4000);return !!hit;}});
  const seated=()=>(look(ROSTER)?.roster||[]).filter(e=>e.seat);
  add('people','Step out and hold the seat','Step out',{needs:'chatter',from:ROSTER,blocked:()=>{const r=look(ROSTER);return !r?'No answer from the room':!r.reentryPasses||r.show?.houseOut?'No re-entry passes now':'';},
    choices:()=>seated().map(e=>[e.nick,e.nick+(e.steppedOut?' (seat held: back in)':' (out)')]),
    async act(nick){const e=((await fetched(ROSTER))?.roster||[]).find(x=>x.seat&&same(x.nick,nick||''));if(!e)return say(nick?nick+' has no seat':'Pick a chatter first');
      const ok=await aud({cmd:'reentryPass',nick:e.nick,seat:e.seat,away:!e.steppedOut});again(ROSTER);if(ok)say(e.nick+(e.steppedOut?' comes back to the seat':' steps out, the seat is held'));return ok;}});
  add('people','Everyone leaves','Everyone out',{...latch('wall houseOut',()=>!!preshow().houseOut,on=>aud({cmd:'houseOut',on})),guard:true,ask:'Everyone stands up and walks out? (Press again, or Seating, to let them sit again)'});
  add('people','Yee to the front','Yee front',{blocked:idle,act:()=>aud({cmd:'yeefront'})});
  // seats held for a guest who is not there yet: with the arrivals queue only
  const queued=()=>{const r=room();return !r?'No answer from the room':r.queueOn?'':'Switch the arrivals queue on first';};
  const flow=()=>house().audience||{seats:[],labels:{},bookings:[],refillMinutes:null};
  let seat='';
  add('people','Seat to hold','Pick a seat',{needs:'text',from:ROOM,blocked:queued,text:()=>seat,choices:()=>flow().seats.map(id=>[id,flow().labels[id]]),
    act(id){if(!flow().seats.includes(id))return say('Choose a free regular seat');seat=id;say(flow().labels[id]);}});
  add('people','Hold the seat for a guest','Hold seat',{needs:'text',length:25,from:ROOM,blocked:()=>queued()||(flow().seats.includes(seat)?'':'Pick a seat first'),
    act(nick){nick=String(nick||'').trim().toLowerCase();return nick?line({target:'reserve',nick,seat}):say('Type a name first');}});
  add('people','Release a held seat','Release seat',{needs:'text',from:ROOM,blocked:()=>queued()||(flow().bookings.length?'':'No seat is held'),choices:()=>flow().bookings.map(([n,id])=>[n,n+' ('+flow().labels[id]+')']),
    act(nick){const b=flow().bookings.find(e=>same(e[0],nick||''));return b?line({target:'reserve',nick:b[0],seat:null}):say('No seat is held for '+(nick||'nobody'));}});

  // ---- habits ----
  value('habits','Give up in the ticket line','Give up',L,'quit',0,1,.01,percent);
  value('habits','Fall asleep after','Sleep',A,'doze',10,7200,10,seconds,{curve:2.4});
  value('habits','Sleepers go home after','Sleepers leave',A,'leave',0,240,1,v=>v?v+' min':'never',{blocked:()=>room()?.queueOn?'With the arrivals queue on, use Auto refill at the switchboard':''});
  value('habits','Phone comes out after','Phone',A,'chatty',2,20,1,v=>v+' messages');
  value('habits','People with a phone','Phones',A,'phones',0,1,.05,percent);
  value('habits','An usher visit ends in a kick','Usher kicks',A,'kick',0,1,.05,percent);
  value('habits','Seated emote size','Seat size',A,'sitscale',.5,2,.05,times);
  value('habits','Seated emote height','Seat height',A,'sitz',0,120,1,v=>v+' px');
  both((page,where,sign)=>value('habits','Jannies go home after: '+where,'Janny stays'+sign,page,'janidle',20,3600,10,seconds,{curve:2.4}));
  pick('habits','Who mops the lobby','Lobby mop',L,'janitor',[['none','Only mods (jannies)'],['always','Always the cpMOP penguin'],['3d','The 3D janitor']]);
  pick('habits','Where the jannies mop','Mop where',A,'janarea',[['auto','Auto'],['screen','Around the screen'],['front','Front floor'],['all','Whole cinema and hallway']]);
  add('habits','Litter','Litter',{...latch('wall litter',()=>preshow().litter??true,on=>aud({cmd:'litter',on})),
    note:()=>{const p=preshow();return p.litter===false?'The floor stays clean':p.litterIn==null?'Starts 10 min after the hall is 60% full':p.litterIn>0?'Starts in '+Math.ceil(p.litterIn/60)+' min':(p.litterPieces||0)+' pieces on the floor';}});

  // ---- queue: the switchboard ----
  add('queue','Arrivals queue','Queue',{...latch('wall queue',()=>!!option(L,'queue'),on=>setting(L,'queue',on).then(ok=>{again(ROOM);return ok;})),...covers([L],'queue'),guard:true,
    ask:'Switch the arrivals queue over? On: both rooms start empty and nobody comes in until you release the queue. Off: everyone waiting is dropped and chat walks in on its own.'});
  const plug=(name,label,e)=>add('queue',name,label,{from:ROOM,...e,blocked:()=>queued()||e.blocked?.()||''});
  plug('Queue signups','Signups',latch('wall intake',()=>!!queue()?.intakeOpen,on=>line({target:'intake',on})));
  plug('Release the queue','Release',{...latch('wall entrance',()=>!!queue()?.entranceOpen,on=>line({target:'entrance',on,fastFill:false})),note:()=>queue()?queue().waiting+' waiting':''});
  plug('Fast fill','Fast fill',latch('wall pace',()=>!!(queue()?.entranceOpen&&queue().fastFill),on=>queue().entranceOpen?line({target:'pace',on}):line({target:'entrance',on:true,fastFill:true})));
  plug('Join overlay','Join overlay',latch('wall overlay',()=>!!queue()?.joinOverlay,on=>line({target:'overlay',on})));
  plug('Clear the waiting queue','Clear queue',{guard:true,ask:'Drop everybody who waits for the lobby?',blocked:()=>queue()?.waiting?'':'Nobody is waiting',
    act:async()=>{const j=await ask({cmd:'lobbyQueue',page:L,target:'clear'});again(ROOM);if(j)say('Cleared '+j.cleared+' from the waiting queue');return !!j;}});
  let minutes=30;
  add('queue','Minutes asleep','Minutes asleep',{min:0,max:1440,step:1,curve:2.4,fmt:v=>v+' min',get:()=>minutes,set:v=>{minutes=v;},
    note:()=>{const ages=house().sleepAges;return ages?ages.filter(s=>s>=minutes*60).length+' sleepers':'';}});
  plug('Auto refill','Auto refill',{...latch('wall refill',()=>flow().refillMinutes!==null,on=>line({target:'refill',minutes:on?minutes:null})),blocked:()=>flow().refillMinutes===null&&minutes<1?'Choose 1 to 1440 minutes asleep first':'',
    note:()=>flow().refillMinutes===null?'':flow().refillMinutes+' min asleep'});
  const wake=refill=>async()=>{const j=await ask({cmd:'kickSleepers',page:A,seconds:minutes*60,openArrivals:refill});again(ROOM);
    if(j)say('Freed '+j.removed+(j.removed===1?' seat':' seats')+(j.expired?', removed '+j.expired+' inactive signups':'')+(j.arrivalsOpened?'. The queue admits guests as seats open':''),4000);return !!j;};
  plug('Kick sleepers and refill','Kick + refill',{guard:true,ask:'Send the sleepers home and let the queue in?',act:wake(true)});
  plug('Kick sleepers only','Kick sleepers',{guard:true,ask:'Send the sleepers home?',act:wake(false)});
  // who walks in: one button per way, so that nobody passes "everyone" on a dial
  let tag='';
  const way=()=>{const r=room();return !r?undefined:r.joinCommand?(r.tag?'tag-or-cinema':'cinema'):r.tag?'tag':'everyone';},tagged=()=>room()?.tag||tag;
  const walkIn=(mode,nick='')=>lob({cmd:'who',value:mode,nick}).then(ok=>{again(ROOM);return ok;});
  for(const [mode,name,label] of [['everyone','Everyone who chats','Everyone'],['tag','Only who tags the name','Tag only'],['tag-or-cinema','Tag or !cinema','Tag or !cinema'],['cinema','!cinema only','!cinema only']])
    add('queue','Walk in: '+name,label,{from:ROOM,on:()=>way()===mode,blocked:()=>(mode.includes('cinema')?queued():'')||(mode.startsWith('tag')&&!tagged()?'Set the name to tag first':''),act:()=>walkIn(mode,mode.startsWith('tag')?tagged():'')});
  add('queue','Walk in: the name to tag','Tag name',{needs:'text',length:25,from:ROOM,text:tagged,
    act(nick){nick=String(nick||'').trim().replace(/^@/,'');if(!/^[A-Za-z0-9_]{1,25}$/.test(nick))return say('Letters, digits and _ only');tag=nick;const w=way();return w==='tag'||w==='tag-or-cinema'?walkIn(w,nick):say('Name kept: '+nick+'. Press Tag only to use it',4000);}});

  // ---- tube: movie suggestions and the poll screen ----
  const works=()=>films()?'':'Movie suggestions don\'t answer';
  const title=i=>i.film?i.film.title+(i.film.year?' ('+i.film.year+')':''):i.query+(i.year?' '+i.year:'');
  const TAKEN=['pending','lookup','approved','adding','added','bench','dry'];
  add('tube','Movie suggestions','Suggestions',{...latch('wall films',()=>!!films()?.open,on=>film({cmd:on?'open':'close'})),from:FILMS,blocked:works,
    note:()=>{const f=films();return f?f.counts.inBuilder+' of '+f.settings.cap+' in the builder, '+f.counts.bench+' bench, '+f.counts.rejected+' rejected'+(f.settings.dryRun?', DRY RUN':''):'';}});
  add('tube','New round','New round',{from:FILMS,blocked:works,guard:true,ask:'Start a new round? The list empties and everyone gets their entries back.',act:()=>film({cmd:'newRound'})});
  const tray=(name,label,states,command,more)=>{const items=()=>(films()?.items||[]).filter(i=>states.includes(i.status));
    add('tube',name,label,{needs:'text',from:FILMS,blocked:()=>works()||(items().length?'':'No film there'),choices:()=>items().map(i=>[i.id,title(i)+', by '+i.nick]),
      act(id){const i=items().find(e=>String(e.id)===String(id))||id&&items().find(e=>same(title(e),id)||same(e.film?.title||e.query,id));return i?film({cmd:command,id:i.id}):say('Pick a film first');},...more});};
  tray('Take a film out','Remove film',TAKEN,'remove',{guard:true,ask:'Take this film out? It can\'t come back this round.'});
  tray('Bench film into the builder','Add now',['bench'],'promote');
  const rule=key=>films()?.settings?.[key],change=key=>v=>film({cmd:'setting',key,value:v});
  const ruleNum=(key,name,label,min,max,step,fmt,more={})=>add('tube','Rule: '+name,label,{rule:key,min,max,step,fmt,get:()=>rule(key),set:change(key),...more});
  const ruleOn=(key,name,label)=>add('tube','Rule: '+name,label,{rule:key,from:FILMS,blocked:works,...latch('wall rule '+key,()=>!!rule(key),change(key))});
  const ruleText=(key,name,label,length)=>add('tube','Rule: '+name,label,{rule:key,needs:'text',length,from:FILMS,blocked:works,text:()=>rule(key)||'',act:v=>film({cmd:'setting',key,value:String(v??'')})});
  const plain=v=>String(v),days=v=>v?v+' days':'off';
  ruleNum('entries','entries per person','Entries',1,5,1,plain);
  ruleNum('cap','builder cap','Builder cap',2,40,1,plain);
  ruleNum('minScore','lowest TMDB score','Min score',0,100,1,v=>v+' %');
  ruleNum('minVotes','fewest TMDB votes','Min votes',0,100000,100,plain,{curve:2.4});
  ruleNum('watchedDays','not watched within','Watched',0,3650,1,days,{curve:2.4});
  ruleOn('maxRuntimeOn','longest runtime on','Runtime limit');
  ruleNum('maxRuntime','longest runtime','Max runtime',30,600,5,v=>v+' min');
  ruleNum('maxShows','reject if shown more than','Shown before',0,100,1,v=>v?v+' times':'off',{curve:2});
  ruleOn('filmsOnly','films only, no TV','Films only');
  ruleOn('windowOn','release window on','Release window');
  ruleNum('minAgeDays','not newer than','Not newer',0,3650,1,v=>v+' days',{curve:2.4});
  ruleNum('minYear','not older than','Not older',1888,2100,1,plain);
  // one line per film on the server; here they are typed on one line, with ; between them
  add('tube','Rule: banned films, one per line','Banned films',{rule:'banTitles',ask_:'Banned films, with ; between them',needs:'text',length:4000,from:FILMS,blocked:works,note:()=>'(put ; between films)',
    text:()=>(rule('banTitles')||'').split('\n').filter(Boolean).join(' ; '),act:v=>film({cmd:'setting',key:'banTitles',value:String(v??'').split(/\s*;\s*/).filter(Boolean).join('\n')})});
  ruleText('banGenres','banned genres, with commas','Banned genres',4000);
  ruleOn('cmdOn','chat command on','Command');
  ruleText('cmd','chat command','Command word',60);
  ruleOn('tagOn','tag trigger on','Tag trigger');
  ruleText('tag','tag name','Tag name',60);
  ruleOn('dryRun','dry run','Dry run');
  ruleOn('testFeed','test feed','Test feed');
  ruleNum('testEvery','test feed, one message in','Test every',1,200,1,v=>'1 in '+v,{curve:2});
  add('tube','Reset the rules','Reset rules',{from:FILMS,blocked:works,guard:true,ask:'Every suggestion rule back to its default?',act:()=>film({cmd:'settingsReset'})});
  add('tube','Poll screen down','Poll screen',latch('wall poll',()=>!!look(POLL)?.screen?.open,on=>lob({cmd:'pollscreen',on}).then(ok=>{again(POLL);return ok;})));
  add('tube','Zoom to the poll','Poll zoom',{act:()=>lob({cmd:'pollzoom'})});
  flick('tube','Poll screen on the wall','On the wall',L,'pollscreen');

  // ---- print ----
  const clean=(v,max)=>Array.from(String(v??'').trim().replace(/\s+/gu,' ')).slice(0,max).join('');
  add('print','Announcement','Announcement',{needs:'text',length:120,on:()=>preshow().screen==='notice',text:()=>preshow().noticeText||'',
    act(v){const text=clean(v,120);return text?aud({cmd:'houseNotice',text}):say('Type a message first');}});
  add('print','Take the announcement down','Take down',{blocked:()=>preshow().screen==='notice'?'':'No announcement is up',act:()=>aud({cmd:'houseNotice',withdraw:true})});
  // the speaking tube: who, wearing what, says what. The line sends it
  let speaker='',wears='';
  add('print','Speaking tube: who','Who',{needs:'chatter',length:25,text:()=>speaker,choices:people(()=>true),act(nick){speaker=String(nick||'').trim().slice(0,25);say(speaker?'Speaking: '+speaker:'Nobody speaks');}});
  add('print','Speaking tube: looks like','Looks like',{needs:'text',length:40,text:()=>wears,choices:()=>[['','Their usual emote'],...[...(look(EMOTES,36e5)||[]).map(e=>e.prefix),'MOPPING'].filter(Boolean).sort((a,b)=>a.localeCompare(b)).map(n=>[n,n])],
    act(emote){wears=String(emote||'').trim().slice(0,40);say('Looks like: '+(wears||'their usual emote'));}});
  add('print','Speaking tube: say it','Say it',{needs:'text',length:200,blocked:()=>speaker?'':'Pick who speaks first',act:text=>aud({cmd:'say',nick:speaker,text:String(text??'').slice(0,200),emote:wears})});
  both((page,where,sign)=>{
    pick('print','Bubble style: '+where,'Bubbles'+sign,page,'bubstyle',[[0,'Old dialog box'],[1,'Marquee'],[2,'Ticket stub'],[3,'Neon'],[4,'Comic'],[5,'RPG window']]);
    pick('print','Where bubbles sit: '+where,'Bubble place'+sign,page,'bubmode',[['static','Right above the chatter'],['leash','Moved aside, with a line'],['stack','Old free layout']]);
    pick('print','Name tags: '+where,'Name tags'+sign,page,'names',[['always','Everyone'],['recent','After arriving or chatting'],['off','Off']]);
  });
  value('print','Most chat bubbles at once','Bubble limit',L,'bubbles',2,14,1,plain);
  for(const n of [1,2])add('print','Marquee line '+n,'Line '+n,{needs:'text',length:40,...covers([L],'marquee'+n),...back([L],'marquee'+n),text:()=>option(L,'marquee'+n)||'',
    act:v=>setting(L,'marquee'+n,String(v??'').trim()===''?null:String(v).slice(0,40))});   // empty = tonight's film, - = a blank line

  // ---- weather ----
  value('weather','Snow brightness','Brightness',L,'moreraingain',.1,4,.1,times);
  value('weather','Snow fall speed','Fall speed',L,'rainspeed',0,2,.02,v=>v?times(v):'set by the weather');
  pick('weather','Mist','Mist',L,'mist',[[0,'Off'],[1,'Sparkle'],[2,'Edge spray'],[3,'Lamp-lit mist'],[4,'Wind sheets']]);
  value('weather','Mist brightness','Mist light',L,'mistgain',.1,4,.1,times);
  value('weather','City view move time','City time',L,'citytime',2,20,.5,seconds,{card:true});

  // ---- lenses ----
  pick('lenses','Filter for the lobby','Lobby filter',L,'cinemaFilter',FILTERS,{card:true});   // (a filter picked by hand turns the automatic change off: the server does it)
  both((page,where,sign)=>{
    flick('lenses','Filters change by themselves: '+where,'Auto filter'+sign,page,'filterDirector',{card:true});
    value('lenses','Filter changes every: '+where,'Change every'+sign,page,'filterSeconds',5,600,1,seconds,{card:true,curve:2.4});
    value('lenses','Wide shot zoom: '+where,'Wide shot'+sign,page,'widezoom',1,1.6,.01,times);
  });
  value('lenses','Poll screen zoom','Poll zoom',L,'pollzoomx',.5,2.5,.05,times);
  value('lenses','Front fades when zoomed in','Front fade',L,'seethru',0,1,.05,percent);
  flick('lenses','Screen always green','Green screen',A,'screen');
  pick('lenses','How the slides change','Slides',A,'slidefade',[['cross','Cross-fade'],['seq','Fade out, then in']]);
  // the lobby's own camera (the console has the auditorium's)
  const eye=()=>lobby()?.director||{};
  add('lenses','Lobby camera: wide shot','Lobby wide',{act:()=>lob({cmd:'wide'})});
  add('lenses','Lobby camera: follow the next arrival','Lobby next',{on:()=>!!eye().wantNext,act:()=>lob({cmd:'next'})});
  add('lenses','Lobby camera: follow someone now','Lobby follow',{act:()=>lob({cmd:'random'})});
  add('lenses','Lobby camera: automatic director','Lobby auto',latch('wall director',()=>!!eye().on,on=>lob({cmd:'director',on})));
  add('lenses','Lobby camera: follow someone every','Lobby every',{min:30,max:1800,step:10,curve:2.4,fmt:seconds,get:()=>eye().every,set:v=>lob({cmd:'every',value:v})});
  add('lenses','Lobby camera: follow zoom','Lobby zoom',{min:1.2,max:3,step:.05,fmt:times,get:()=>eye().zoom,set:v=>lob({cmd:'zoom',value:v})});

  // ---- breakers ----
  value('breakers','Cataclysm sound','Quake sound',L,'quakesound',0,1,.05,v=>v?percent(v):'off',{card:true});
  both((page,where,sign)=>value('breakers','Cataclysm shake: '+where,'Quake shake'+sign,page,'quakeshake',0,1.5,.05,percent));
  add('breakers','Frame rate','Frame rate',{...dial([[30,'30 fps'],[60,'60 fps'],[0,'Uncapped']],()=>option(L,'fps'),async v=>await setting(L,'fps',v)&&setting(A,'fps',v)),...covers([L,A],'fps')});
  const empty=page=>cmd({cmd:'reset',page});
  both((page,where)=>add('breakers','Empty the '+where,'Empty '+where,{guard:true,ask:'Empty the '+where+' on every screen?',act:()=>empty(page)}));
  add('breakers','Empty both rooms','Empty both',{guard:true,ask:'Empty BOTH the lobby and the auditorium on every screen? Chat fills them again.',act:()=>Promise.all([empty(L),empty(A)])});
  add('breakers','Reset all','RESET ALL',{guard:true,ask:'Reset ALL on every screen? Cataclysm repaired, events stopped, both rooms empty, Seating; weather, filters, City view and marquee back to normal.',
    act:async()=>{const ok=await cmd({cmd:'resetAll'});for(const url of [ROOM,POLL])again(url);return ok;}});
  both((page,where)=>add('breakers','Undo the scene settings: '+where,'Undo '+where,{guard:true,ask:'Undo every scene setting changed for the '+where+'?',act:()=>cmd({cmd:'settingsReset',page})}));
  // for the displays (not a control): what is known right now
  Object.defineProperty(table,'info',{value:{room,house,films,queue,roster:()=>look(ROSTER,4000),speaker:()=>speaker,title,
    show(){const id=loaded();return id?{name:SHOWS[id].name,roles:SHOWS[id].roles,cast:cast[id],options:opts[id],state:preload().id===id?preload().state:'idle',playing:playing()===id,issue:issue(id)}:null;}}});
  return table;
}
