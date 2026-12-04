import {tab,cmd,url,save,sleep,until} from './walker-audit-cdp.mjs';
import {observe} from './walker-audit-probe.mjs';
const port=18785,p=await tab(true);
try {
  await p.nav(url(port,'doze=20'));await observe(p);
  await until(()=>p.ev('[...a21room().walkers.values()].filter(w=>w.wm).length>20'),'walker memos');
  const total=await p.ev('window.a21cohort=[...a21room().walkers.values()].filter(w=>!w.crew&&!w.jan&&!w.usher&&w.wm).map(w=>[w.key,new WeakRef(w.wm)]);a21cohort.length');
  await cmd(port,'reset');const rows=[],start=performance.now();
  for(let i=0;i<30;i++){
    await sleep(4500);await p.call('HeapProfiler.collectGarbage');
    const r=await p.ev(`(() => {let retired=0,live=0;for(const [k,ref] of a21cohort){
      const m=ref.deref();if(!m)continue;
      if(a21room().walkers.get(k)?.wm===m)live++;else retired++;
    }return {retired,live};})()`);
    rows.push({s:(performance.now()-start)/1000,...r});
    save('memo-release.json',{total,rows,errors:p.errors});
    if(!r.retired&&!r.live)break;
  }
}finally{await p.call('Page.close').catch(()=>{});p.close();}
