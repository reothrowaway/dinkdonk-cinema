import {tab,cmd,url,save,sleep,until} from './walker-audit-cdp.mjs';
import {observe} from './walker-audit-probe.mjs';
const mode=process.argv[2]||'webgl',port=mode==='dom'?18785:18784,p=await tab(true);
const label=mode==='webgl'?'rotation':'rotation-'+mode;
try{
  await p.nav(url(port,'doze=20&littermin=40'+(mode==='dom'?'&glab=1':mode==='html'?'&glroom=0':'')));
  await observe(p);
  if(mode==='dom'){
    await until(()=>p.ev('window.DD_GLAB?.stats().ready'),'GL lab');await p.ev("DD_GLAB.view('dom')");
  }
  if(mode!=='webgl'){
    await cmd(port,'phase',{value:'seating'});await cmd(port,'director',{on:false});
    await cmd(port,'litter',{on:true});await p.ev("a21.begin('sweep')");
    await cmd(port,'houseOut',{on:true});
    await until(()=>p.ev('!!a21room().lostProperty'),'dropped glasses');
    await p.ev('window.__hall.startCleanup()');
    await until(()=>p.ev('!!a21room().lostProperty?.collected'),'glasses picked up',220);
    await sleep(600);
    save('sweep-'+mode+'.json',{step:await p.ev('a21.end()'),errors:p.errors});
    await cmd(port,'houseOut',{on:false});
  }
  await cmd(port,'phase',{value:'seating'});await cmd(port,'zoom',{value:2.6});
  await cmd(port,'every',{value:30});await cmd(port,'director',{on:true});
  await cmd(port,'reset');await p.ev("a21.begin('director')");
  const rows=[],start=performance.now();
  while(performance.now()-start<605000){
    rows.push({s:(performance.now()-start)/1000,...await p.ev("({cam:DD_AUD.jan().cam,on:a21room().director.on,follow:a21room().director.follow?.w?.key??null,seated:document.querySelectorAll('#world .w.sit').length})")});
    if(rows.length%10===1)save(label+'.json',{rows,step:await p.ev('a21.end()'),errors:p.errors});
    await sleep(500);
  }
  save(label+'.json',{rows,step:await p.ev('a21.end()'),errors:p.errors});
}finally{await p.call('Page.close').catch(()=>{});p.close();}
