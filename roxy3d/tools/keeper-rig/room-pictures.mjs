import fs from 'node:fs';
import path from 'node:path';
import {dir,sleep,until,cmd} from './session.mjs';
export async function roomPictures(label,req,rooms) {
  const scene={lobby:'DinkDonk Lobby',auditorium:'DinkDonk Cinema'};
  const snapshots=[];
  const capture=async (room,view)=>{
    const time=Date.now();
    const meta=await rooms[room].ev(`({walkers:document.querySelectorAll('.w').length,cam:document.querySelector('#cam').style.transform,
      filter:document.querySelector('#stage').dataset.cinemaFilter,quiet:!!window.DD_QUIET,
      imageHeads:document.querySelectorAll('.w .sb-emote>.emote').length,textHeads:document.querySelectorAll('.w .sb-emote-text').length})`);
    const {imageData}=await req('GetSourceScreenshot',{sourceName:scene[room],imageFormat:'jpg',imageWidth:1920,imageCompressionQuality:94});
    const file=label+'-'+room+'-'+view+'.jpg';
    fs.writeFileSync(path.join(dir,file),Buffer.from(imageData.split(',')[1],'base64'));
    snapshots.push({file,time,room,view,...meta});
  };
  await req('SetCurrentSceneTransition',{transitionName:'Cut'});
  for(const room of ['auditorium','lobby']){
    await req('SetCurrentProgramScene',{sceneName:scene[room]});
    await cmd(room,'setting',{key:'filterDirector',value:false});
    await cmd(room,'setting',{key:'cinemaFilter',value:'off'});
    if(room==='auditorium')await cmd(room,'phase',{value:'seating'});
    await cmd(room,'wide');await sleep(6600);
    await capture(room,'wide');
    await cmd(room,'zoom',{value:2.6});await cmd(room,'random');
    await until(()=>rooms[room].ev("Number(document.querySelector('#cam').style.transform.match(/scale\\(([^)]+)/)?.[1])>=2.595"),'picture close-up',18);
    await capture(room,'close');
    if(room==='auditorium'){
      await cmd(room,'phase',{value:'dim'});await cmd(room,'wide');await sleep(2800);
      await capture(room,'mid-fade');
    }
    await cmd(room,'setting',{key:'filterDirector',value:null});await cmd(room,'setting',{key:'cinemaFilter',value:null});
  }
  if(label.endsWith('-B')){
    await req('SetCurrentSceneTransition',{transitionName:'Fade'});
    await req('SetCurrentProgramScene',{sceneName:scene.auditorium});
    const l=rooms.lobby, q=()=>l.ev('!!window.DD_QUIET');
    await until(q,'quiet before recorded Fade',15);
    const look=()=>l.ev("document.querySelector('#stage').dataset.cinemaFilter");
    const held=await look();
    const settings=(await (await fetch('http://127.0.0.1:18780/ctl/settings')).json()).values.lobby;
    const d=JSON.stringify(settings);
    const expected=()=>l.ev("String(CinemaLookDirector.choosePreset('lobby',"+d+",'',Date.now()))");
    await until(async()=>await expected()!==held&&await l.ev("CinemaLookDirector.untilNextPreset('lobby',"+d+",'',Date.now())>5000"),
      'automatic director advances while quiet',65);
    const recMs=(await req('GetRecordStatus')).outputDuration;
    await l.ev("window.a24WakeWall=null;const a24Watch=new MutationObserver(()=>{if(!window.DD_QUIET){a24WakeWall=Date.now();a24Watch.disconnect()}});a24Watch.observe(document.documentElement,{attributes:true,attributeFilter:['class']})");
    const start=Date.now();
    await req('SetCurrentProgramScene',{sceneName:scene.lobby});
    await until(async()=>!(await q()),'wake during Fade');
    const wakeMs=(await l.ev('a24WakeWall'))-start;
    const current=await look(),wanted=await expected();
    if(current!==wanted)throw Error('Automatic director did not catch up on wake');
    await sleep(3200);
    fs.writeFileSync(path.join(dir,label+'.fade.json'),JSON.stringify({recMs,wakeMs,held,current,wanted,
      transition:(await req('GetCurrentSceneTransition')).transitionDuration,quietAtEnd:await q()}));
  }
  fs.writeFileSync(path.join(dir,label+'.views.json'),JSON.stringify(snapshots));
}
