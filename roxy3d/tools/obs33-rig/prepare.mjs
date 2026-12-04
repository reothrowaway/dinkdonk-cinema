import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {randomBytes} from 'node:crypto';
const arm=process.argv[2];
assert(['32','33'].includes(arm));
const out=path.resolve('roxy3d/qa-night/a22');
const base=path.resolve('../standby/roxy3d/qa-night/obs-portable');
const root=arm==='32'?base:path.resolve('../standby/roxy3d/qa-night/obs33-portable');
const orig=path.join(base,'config/obs-studio');
const cfg=path.join(root,'config/obs-studio');
const write=(f,str)=>{fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,str,{flag:'wx'})};
const sc=JSON.parse(fs.readFileSync(path.join(orig,'basic/scenes/OwnerCopy2.json'),'utf8'));
sc.name='A22';
sc.current_scene=sc.current_program_scene='DinkDonk Cinema';
for (const s of sc.sources.filter(s=>s.id==='browser_source')){
  const room={'Browser':'lobby','Browser 3':'auditorium'}[s.name];assert(room);
  const u=new URL('http://127.0.0.1:18780/'+room+'.html');
  u.search=new URLSearchParams({everyone:1,ctl:1,relay:'127.0.0.1:18781',bridge:'127.0.0.1:18782',flybridge:'127.0.0.1:18782',...(room==='lobby'?{fit:'cover'}:{})});
  Object.assign(s.settings,{url:u.href,width:2560,height:1440,fps_custom:true,fps:30,shutdown:false});
}
assert.equal(sc.sources.filter(s=>s.id==='browser_source').length,2);
const scene=path.join(cfg,'basic/scenes/A22.json');
const profile=path.join(cfg,'basic/profiles/A22/basic.ini');
assert(!fs.existsSync(scene)&&!fs.existsSync(profile));
const profileIni=fs.readFileSync(path.join(orig,'basic/profiles/QA/basic.ini'),'utf8').replace(/^Name=.*$/m,'Name=A22');
const files=['user.ini','global.ini','plugin_config/obs-websocket/config.json'];
if(arm==='32'){
  for(const name of files){write(path.join(out,'original32',name),fs.readFileSync(path.join(cfg,name)))}
}else{
  assert(!fs.existsSync(cfg));
  write(path.join(root,'portable_mode.txt'),'');
  for(const name of ['user.ini','global.ini']){
    const text=fs.readFileSync(path.join(orig,name),'utf8').replace(/^SceneCollection(File)?=.*$/gm,(_,file)=>file?'SceneCollectionFile=A22.json':'SceneCollection=A22').replace(/^(Profile|ProfileDir)=.*$/gm,'$1=A22');
    write(path.join(cfg,name),text);
  }
}
write(scene,JSON.stringify(sc));
write(profile,profileIni);
const wspath=path.join(cfg,files[2]);
fs.mkdirSync(path.dirname(wspath),{recursive:true});
const password=arm==='32'?randomBytes(24).toString('base64url'):JSON.parse(fs.readFileSync(path.join(orig,files[2]))).server_password;
assert(password&&password.length>=24);
fs.writeFileSync(wspath,JSON.stringify({server_enabled:true,server_port:18787,auth_required:true,server_password:password,first_load:false,alerts_enabled:false}));
console.log('Prepared portable OBS',arm);
