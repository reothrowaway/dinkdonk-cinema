// Supplement moving-camera recordings with two held pictures from each OBS view.
// In a synchronous diagnostic redraw, omit one card, measure its contribution,
// then restore it before the browser paints. Only normal pictures reach OBS.
import {readFileSync} from 'node:fs';
import {sleep} from './walker-audit-cdp.mjs';
export async function visiblePairs(cl,fly){
  const file=fly?'transition':'aud-shots';
  const lines=readFileSync('shared/'+file+'.js','utf8').split(/\r?\n/);
  const lineNumber=lines.findIndex(l=>l.includes(fly?'quads.push({ zc, corners, uv, alpha, label':'quads.push({ zc: zc -'));
  await cl.ev('('+helpers.toString()+')('+fly+')');
  await cl.call('Debugger.enable');
  const condition=fly?
    "(window.qaPaint??=(g=>render(g)),info.frames.length>1&&qaCard(cd.part+'/'+cd.nick,cd.em,corners,info.frames.indexOf(fr)),false)":
    "(window.qaPaint??=((s,g)=>showVideoFrame(s,g)),p.emote&&info.frames.length>1&&qaCard(f.key,f.em,corners4,info.frames.indexOf(fr)),false)";
  await cl.call('Debugger.setBreakpointByUrl',{urlRegex:'/shared/'+file+'\\.js(?:\\?.*)?$',lineNumber,condition});
  const views=process.argv[2]==='screenproof'?[['T1',3],['T1',18],['T1',75],['T2',40],['T2',110],['T2',165],['T2',205],['T2',255],['T2',287],['T2',300]]:
    fly?[['flyA',60],['flyA',345],['flyA',680],['flyB',1325],['flyB',1505],['flyB',1565]]:
    [['T1',4],['T1',18],['T1',35],['T1',80],['T2',165],['T2',220],['T2',255],['T2',277],['T2',298],['T3',100],['T3',248],['T3',320]];
  const results=[];
  for(const [view,g] of views){
    if(fly)await cl.ev('DD_FLY_SEEK('+g+')');
    else await cl.ev('DD_SHOTS.seek('+JSON.stringify(view)+','+g+')');
    if(!await cl.ev("typeof qaPaint==='function'"))continue;
    await sleep(350);
    const args=fly?[g]:[view,g];
    await cl.ev('window.qaExposures=[]');
    const stamps=[];
    for(let i=0;i<2;i++){
      await cl.ev('qaExposure('+JSON.stringify(args)+')');await sleep(420);
      stamps.push(Date.now());await sleep(240);
    }
    const r=await cl.ev('qaCompare()');
    if(!r.candidates.length)continue;
    results.push({view,g,stamps,...r});
  }
  await cl.call('Debugger.disable');
  return results;
}
function helpers(fly){
  let cards={},skip=null;
  const canvas=()=>document.getElementById(fly?'flyqa':'audshots');
  window.qaCard=(id,name,quad,index)=>{
    const x=quad.map(p=>960*(1+p.clip[0]/p.clip[3])),y=quad.map(p=>540*(1-p.clip[1]/p.clip[3]));
    const box=[Math.max(0,Math.floor(Math.min(...x))),Math.max(0,Math.floor(Math.min(...y))),
      Math.min(1920,Math.ceil(Math.max(...x))),Math.min(1080,Math.ceil(Math.max(...y)))];
    if(box[2]-box[0]>=8&&box[3]-box[1]>=8)cards[id]={id,name,index,box};
    if(id===skip)for(const p of quad)p.clip[0]=4*p.clip[3];
  };
  window.qaDrawAt=(args,t)=>{
    const saved=Object.getOwnPropertyDescriptor(performance,'now');
    try{Object.defineProperty(performance,'now',{configurable:true,value:()=>t});cards={};window.qaPaint(...args);}
    finally{if(saved)Object.defineProperty(performance,'now',saved);else delete performance.now;}
  };
  function pixels(box){
    const c=canvas(),buf=document.createElement('canvas');
    buf.width=64;buf.height=64;
    const ctx=buf.getContext('2d',{willReadFrequently:true});
    const [x,y,r,b]=box;
    ctx.drawImage(c,x*c.width/1920,y*c.height/1080,(r-x)*c.width/1920,(b-y)*c.height/1080,0,0,64,64);
    return ctx.getImageData(0,0,64,64).data;
  }
  window.qaExposure=args=>{
    const t=performance.now(),sample={t,people:{}};
    qaDrawAt(args,t);
    const people=Object.values(cards);
    for(const person of people){
      const {id,box}=person;
      skip=null;qaDrawAt(args,t);
      const normal=pixels(box);
      skip=id;qaDrawAt(args,t);
      const absent=pixels(box);skip=null;qaDrawAt(args,t);
      const repeated=pixels(box);
      const difference=new Int16Array(normal.length);
      for(let i=0;i<normal.length;i++)difference[i]=Math.abs(normal[i]-repeated[i])<=2?normal[i]-absent[i]:0;
      sample.people[id]={person,difference};
    }
    window.qaExposures.push(sample);
  };
  window.qaCompare=()=>{
    const [a,b]=window.qaExposures,candidates=[];
    for(const [id,one] of Object.entries(a.people)){
      const two=b.people[id];if(!two)continue;
      const person=one.person,box=person.box,indices=[person.index,two.person.index],samples=[one.difference,two.difference];
      if(indices[0]===indices[1])continue;
      let changed=0,visible=0;
      for(let i=0;i<samples[0].length;i+=4){
        let energy=0,change=0;
        for(let j=0;j<4;j++){energy+=Math.abs(samples[0][i+j])+Math.abs(samples[1][i+j]);change+=Math.abs(samples[0][i+j]-samples[1][i+j]);}
        if(energy>48){visible++;if(change>36)changed++;}
      }
      if(visible<32 || changed<12)continue;
      const rect=canvas().getBoundingClientRect();
      const outputBox=box.map((v,i)=>Math.round(i%2?(rect.top+rect.height*v/1080)*1080/innerHeight:(rect.left+rect.width*v/1920)*1920/innerWidth));
      const otherBox=two.person.box.map((v,i)=>Math.round(i%2?(rect.top+rect.height*v/1080)*1080/innerHeight:(rect.left+rect.width*v/1920)*1920/innerWidth));
      candidates.push({...person,indices,visible,changed,outputBox,otherBox});
    }
    return {times:[a.t,b.t],candidates};
  };
}
