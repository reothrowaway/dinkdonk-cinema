// Run from the checkout root with portable OBS closed. Keep the binary at its approved path.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {randomBytes} from 'node:crypto';
const [rate,qa]=process.argv.slice(2);
assert(['30','60','unlimited'].includes(rate));
const root=path.resolve('roxy3d/perf32'), base=path.resolve('../standby/roxy3d/qa-night/obs-portable');
const cfg='config/obs-studio/';
const original=file=>fs.readFileSync(path.join(base,cfg,file),'utf8').replace(/^\uFEFF/,'');
function put(file,data){
  const dst=path.join(root,cfg,file);
  fs.mkdirSync(path.dirname(dst),{recursive:true});
  fs.writeFileSync(dst,typeof data==='string'?data:JSON.stringify(data));
}
fs.mkdirSync(root+'/bin/64bit',{recursive:true});
fs.mkdirSync(root+'/recordings',{recursive:true});
for(const dir of ['data','obs-plugins']){
  if(!fs.existsSync(root+'/'+dir))fs.symlinkSync(base+'/'+dir,root+'/'+dir,'junction');
  assert.equal(fs.realpathSync(root+'/'+dir),fs.realpathSync(base+'/'+dir));
}
fs.writeFileSync(root+'/portable_mode.txt','');
for(const file of ['global.ini','user.ini']){
  put(file,original(file).replace(/^(Profile|ProfileDir|SceneCollection|SceneCollectionFile)=.*$/gm,
    (s,k)=>k+'=A32'+(s.endsWith('.json')?'.json':'')));
}
const rec=root.replaceAll('\\','/')+'/recordings';
let ini=original('basic/profiles/QA/basic.ini');
for(const [k,v] of Object.entries({Name:'A32',OutputCX:2560,OutputCY:1440,FilePath:rec,RecFilePath:rec,FFFilePath:rec,
  VBitrate:10000,StreamEncoder:'nvenc',RecQuality:'Stream',RecFormat2:'mkv'})){
  assert(ini.includes('\n'+k+'='));
  ini=ini.replace(new RegExp('^'+k+'=.*$','gm'),k+'='+v);
}
put('basic/profiles/A32/basic.ini',ini);
const sc=JSON.parse(original('basic/scenes/OwnerCopy2.json'));
sc.name='A32';
sc.current_scene=sc.current_program_scene='DinkDonk Lobby';
delete sc.modules['scripts-tool'];
for(const key of Object.keys(sc))if(/^(Desktop|Aux)AudioDevice/.test(key))delete sc[key];
for(const x of sc.sources){
  if(x.id==='browser_source'){
    const room={'Browser':'lobby','Browser 3':'auditorium'}[x.name];assert(room);
    const u=new URL('http://127.0.0.1:18782/'+room+(qa?'-qa':'')+'.html');
    u.search=new URLSearchParams({everyone:1,...(room==='lobby'?{fit:'cover'}:{}),relay:'127.0.0.1:18781',bridge:'127.0.0.1:18783',flybridge:'127.0.0.1:18783'});
    if(['refresh','cull'].includes(qa)&&room==='lobby')u.searchParams.set('tour32',qa);
    if(qa==='gate'&&room==='auditorium')u.searchParams.set('entrygate','1');
    Object.assign(x.settings,{url:u.href,width:2560,height:1440,shutdown:false,restart_when_active:false,fps_custom:rate!=='60',fps:rate==='unlimited'?1000:+rate});
  }
  if(x.id==='ffmpeg_source'){assert(fs.existsSync(x.settings.local_file));x.muted=true}
}
put('basic/scenes/A32.json',sc);
const ws='plugin_config/obs-websocket/config.json';
if(!fs.existsSync(root+'/'+cfg+ws))put(ws,{server_enabled:true,server_port:18787,auth_required:true,
  server_password:randomBytes(24).toString('base64url'),first_load:false,alerts_enabled:false});
