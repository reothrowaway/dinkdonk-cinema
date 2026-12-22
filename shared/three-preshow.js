import * as T from 'three';

// Part B has the same 16:9 screen and seats as the parked hall. The room
// summary supplies show state, the roster supplies the actual seat IDs.
export function houseScreen(hall,layout){
  const {screen,rows}=layout,scale=73.48469228349535;
  const [left,right]=screen.u,[bottom,top]=screen.zpx_world;
  const canvas=document.createElement('canvas');
  canvas.width=1920;canvas.height=1080;
  const ctx=canvas.getContext('2d');
  ctx.scale(2,2);
  const texture=new T.CanvasTexture(canvas);
  texture.colorSpace=T.SRGBColorSpace;
  const material=new T.MeshBasicMaterial({map:texture});
  const geometry=new T.PlaneGeometry(right-left,(top-bottom)/scale);
  const panel=new T.Mesh(geometry,material);
  panel.position.set((left+right)/2,(top+bottom)/(2*scale),screen.v+.012);
  hall.getObjectByName('Screen').parent.add(panel);
  let enabled=false;
  panel.visible=false;
  const seats=[],slides=['upnext','loading','audience'];
  let show={},last='',title='',download=null,content='';
  const get=path=>fetch(path,{cache:'no-store',signal:AbortSignal.timeout(4000)})
    .then(r=>r.ok?r.json():null).catch(()=>null);
  async function refresh(){
    const [state,list,progress]=await Promise.all([
      get('/ctl/room-state'),get('/ctl/room-roster?page=auditorium'),get('/qb/progress')
    ]);
    show=state?.auditorium?.show||list?.show||{};
    download=progress?.available?progress:null;
    title=window.DD_FLY?.title?.()||'Next movie coming up';
    enabled=show.screen!=='film'&&!(show.phase==='film'&&(!show.screen||show.screen==='auto'));
    if(!list)return;
    const occupied=new Set();
    seats.length=0;
    for(const person of list.roster||[]){
      if(!person.seat||occupied.has(person.seat))continue;
      const [id,block,u]=person.seat.split(':');
      const row=rows.find(r=>r.row===id);
      if(!row?.seat_u_by_block[block]?.includes(+u))continue;
      const emName=person.emote||window.Cinema?.defaultEmote?.(person.nick);
      if(!emName)continue;
      occupied.add(person.seat);
      const at=new T.Vector3(+u,((row.floor_zpx_world||0)+36)/scale,row.v);
      at.add(hall.getObjectByName('audRoot').position);
      seats.push({seatAt:at,nick:person.nick,emName,x:0,y:0,z:0});
    }
    // Repaint only for news: painting and loading this picture is the one slow step of the hall's half of a flight.
    const now=JSON.stringify([show.screen,show.phase,title,download?.completed,Math.floor((download?.progress||0)*100)]);   // (the audience slide, the only one with names, repaints by itself)
    if(now!==content){content=now;last='';}
  }
  function line(text,y,size,weight=400){
    ctx.fillStyle='#eadbb9';
    ctx.font=weight+' '+size+'px Oswald, Arial, sans-serif';
    ctx.fillText(text,480,y,838);
  }
  function paint(seconds){
    panel.visible=enabled;
    const fixed=slides.indexOf(show.screen);
    const phase=seconds+2,idx=fixed<0?(1+Math.floor(phase/8))%3:fixed;
    const fade=fixed<0?Math.min(1,(phase%8)/.55):1;
    const key=idx+'-'+Math.floor(fade*15)+'-'+(idx===2?Math.floor(seconds*15):0);
    if(last===key)return;
    last=key;
    const bg=ctx.createRadialGradient(480,270,80,480,270,557);
    bg.addColorStop(0,'#383234');bg.addColorStop(1,'#181619');
    ctx.fillStyle=bg;ctx.fillRect(0,0,960,540);
    ctx.save();ctx.globalAlpha=fade;ctx.textAlign='center';ctx.textBaseline='middle';
    if(idx===0){
      line('DINK DONK CINEMA',119,26);
      line(title,267,54,500);
      line('Moobies starting soon, take a seat...',415,34);
    }else if(idx===1){
      line(download?'Now loading':'The feature will begin shortly',231,34);
      if(download)line((download.completed?100:Math.floor((download.progress||0)*100))+'%',302,48);
      line('THANK YOU FOR YOUR PATIENCE',download?392:305,26);
    }else{
      line('IN THE AUDIENCE',121,26);
      ctx.beginPath();ctx.rect(0,155,960,280);ctx.clip();
      const start=fixed<0?Math.floor(phase/24)*8+phase%8:seconds;
      const offset=(start*38)%Math.max(1,seats.length*61);
      for(let i=0;i<seats.length;i++){
        const y=184+61*i-offset;
        if(y>126&&y<460)line(seats[i].nick,y,38);
      }
    }
    ctx.restore();texture.needsUpdate=true;
  }
  return {seats,refresh,paint,panel};
}
