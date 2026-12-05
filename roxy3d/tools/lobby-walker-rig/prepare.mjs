import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {randomBytes} from 'node:crypto';
const out=path.resolve('roxy3d/qa-night/a23');
const cfg=path.resolve('../standby/roxy3d/qa-night/obs-portable/config/obs-studio');
const backup=path.join(out,'original');
const pythonRoot=process.env.A23_PYTHON_ROOT;
assert(pythonRoot&&fs.existsSync(path.join(pythonRoot,'python3.dll')),'Set A23_PYTHON_ROOT to the OBS-compatible Python runtime');
assert(fs.existsSync(path.join(out,'local_control.py'))&&fs.existsSync(path.join(out,'obs-python-lib/websockets/sync/server.py')));
for(const name of ['A23A','A23B']){
  assert(!fs.existsSync(path.join(cfg,'basic/scenes',name+'.json'))&&!fs.existsSync(path.join(cfg,'basic/profiles',name)));
}
fs.mkdirSync(backup,{recursive:false});
const configFiles=['global.ini','user.ini','plugin_config/obs-websocket/config.json'];
for(const name of configFiles){
  const dst=path.join(backup,name);
  fs.mkdirSync(path.dirname(dst),{recursive:true});
  fs.copyFileSync(path.join(cfg,name),dst,fs.constants.COPYFILE_EXCL);
}
const original=fs.readFileSync(path.join(cfg,'basic/scenes/OwnerCopy2.json'),'utf8');
const ini=fs.readFileSync(path.join(cfg,'basic/profiles/QA/basic.ini'),'utf8');
for(const arm of ['A','B']){
  const label='A23'+arm, sc=JSON.parse(original);
  sc.name=label;
  sc.current_scene=sc.current_program_scene='DinkDonk Lobby';
  sc.modules['scripts-tool']=[{path:path.join(out,'local_control.py').replaceAll('\\','/'),settings:{}}];
  const sources=sc.sources.filter(x=>x.id==='browser_source');
  assert.equal(sources.length,2);
  for(const s of sources){
    const room={'Browser':'lobby','Browser 3':'auditorium'}[s.name];assert(room);
    const u=new URL('http://127.0.0.1:18780/'+room+'-qa.html');
    u.search=new URLSearchParams({everyone:1,...(room==='lobby'?{fit:'cover'}:{}),ctl:1,relay:'127.0.0.1:18781',bridge:'127.0.0.1:18782',flybridge:'127.0.0.1:18782',...(room==='lobby'&&arm==='B'?{wwc:0,w2d:1}:{})});
    Object.assign(s.settings,{url:u.href,width:2560,height:1440,fps_custom:true,fps:30,shutdown:false});
  }
  const profile=path.join(cfg,'basic/profiles',label);
  fs.mkdirSync(profile);fs.writeFileSync(path.join(profile,'basic.ini'),ini.replace(/^Name=.*$/m,'Name='+label),{flag:'wx'});
  const scene=JSON.stringify(sc);
  fs.writeFileSync(path.join(cfg,'basic/scenes',label+'.json'),scene,{flag:'wx'});
  fs.writeFileSync(path.join(out,label+'.json'),scene,{flag:'wx'});
}
const ws=path.join(cfg,configFiles[2]);
const userIni=path.join(cfg,'user.ini');
const text=fs.readFileSync(userIni,'utf8');
assert(!/^\[Python\]$/m.test(text),'The portable Python setting needs to be preserved explicitly');
fs.writeFileSync(userIni,text+'\n[Python]\nPath64bit='+path.resolve(pythonRoot).replaceAll('\\','/')+'\n');
fs.writeFileSync(path.join(out,'auth.tmp'),randomBytes(36).toString('base64url'),{flag:'wx'});
fs.writeFileSync(ws,JSON.stringify({server_enabled:false,server_port:18787,auth_required:true,first_load:false,alerts_enabled:false}));
