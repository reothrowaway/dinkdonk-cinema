// Run from the checkout root with portable OBS closed. Keep the binary at its approved path.
import fs from 'node:fs';
import {randomUUID} from 'node:crypto';
import path from 'node:path';
import assert from 'node:assert/strict';
const [rate]=process.argv.slice(2);
assert(['30','60','unlimited'].includes(rate));
const name=process.env.A37==='1'?'A37':process.env.A36==='1'?'A36':process.env.A35==='1'?'A35':'A34';
const root=path.resolve('cache/'+name.toLowerCase()+'/obs'), base=path.resolve('../standby/roxy3d/qa-night/obs-portable');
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
    (s,k)=>k+'='+name+(s.endsWith('.json')?'.json':'')));
}
if(name==='A37')fs.writeFileSync('cache/a37/wait.html','<!doctype html><title>QA source ready</title>');
const record=name==='A37'&&process.env.A37_RECORD==='1';
const flight=record&&process.env.A37_FLIGHT==='1';
if(record)assert.equal(rate,'30');
const rec=root.replaceAll('\\','/')+'/recordings';
let ini=original('basic/profiles/QA/basic.ini');
for(const [k,v] of Object.entries({Name:name,OutputCX:record?1920:2560,OutputCY:record?1080:1440,...record?{FPSType:2,FPSNum:30,FPSDen:1,FPSCommon:30}:{},FilePath:rec,RecFilePath:rec,FFFilePath:rec,
  VBitrate:10000,StreamEncoder:'nvenc',RecQuality:'Stream',RecFormat2:'mkv'})){
  assert(ini.includes('\n'+k+'='));
  ini=ini.replace(new RegExp('^'+k+'=.*$','gm'),k+'='+v);
}
put('basic/profiles/'+name+'/basic.ini',ini);
const sc=JSON.parse(original('basic/scenes/OwnerCopy2.json'));
sc.name=name;
sc.current_scene=sc.current_program_scene='DinkDonk Lobby';
delete sc.modules['scripts-tool'];
if(record||name==='A36'&&process.env.A36_RECORD==='1'){
  // A local signal in this disposable collection only. No OBS socket or stream.
  const flag=rec+'/record.flag',lua=rec+'/flight.lua';
  fs.writeFileSync(flag,'off');
  fs.writeFileSync(lua,`local obs=obslua
local running=false
local last=nil
local function check()
  local f=io.open("${flag}","r")
  if not f then return end
  local on=f:read("*a")=="on"
  f:close()
  if on and not running then obs.obs_frontend_recording_start() end
  if running and not on then obs.obs_frontend_recording_stop() end
  running=on
  ${flight?`local target=io.open("${rec}/cut.flag","r")
  if target then
    local name=target:read("*a")
    target:close()
    if name~=last and (name=="DinkDonk Lobby" or name=="A37 Auditorium") then
      local scene=obs.obs_get_source_by_name(name)
      if scene then
        obs.obs_frontend_set_current_scene(scene)
        obs.obs_source_release(scene)
        last=name
      end
    end
  end`:''}
end
function script_load(settings) obs.timer_add(check,250) end
function script_unload() obs.timer_remove(check) end
`);
  sc.modules['scripts-tool']=[{path:lua,settings:{}}];
}
for(const key of Object.keys(sc))if(/^(Desktop|Aux)AudioDevice/.test(key))delete sc[key];
// Keep only the lobby and its browser. No game, film, mic, bridge or second room.
const wanted=new Set(['DinkDonk Lobby','Lobby (src)','Browser']);
sc.sources=sc.sources.filter(s=>wanted.has(s.name));
sc.scene_order=sc.scene_order.filter(s=>wanted.has(s.name));
assert.equal(sc.sources.length,3);
for(const s of sc.sources){
  if(s.id==='scene')s.settings.items=s.settings.items.filter(x=>wanted.has(x.name));
  else {
    assert.equal(s.id,'browser_source');
    Object.assign(s.settings,{
      url:process.env.A37_EMPTY==='1'?'http://127.0.0.1:18782/cache/a37/wait.html?everyone=1':'http://127.0.0.1:18782/lobby-qa.html?everyone=1&xmas=0&relay=127.0.0.1:18781&bridge=0&flybridge=127.0.0.1:18783&ctl=0&director=0&fit=cover',
      width:2560,height:1440,shutdown:false,restart_when_active:false,fps_custom:rate!=='60',fps:rate==='unlimited'?1000:+rate
    });
  }
}
if(flight){
  fs.writeFileSync(rec+'/cut.flag','DinkDonk Lobby');
  const hall=structuredClone(sc.sources.find(s=>s.name==='Lobby (src)'));
  const browser=structuredClone(sc.sources.find(s=>s.name==='Browser'));
  hall.name='A37 Auditorium';hall.uuid=randomUUID();
  browser.name='A37 Hall browser';browser.uuid=randomUUID();
  browser.settings.url='http://127.0.0.1:18782/auditorium.html?everyone=1&bridge=0&relay=127.0.0.1:18781&ctl=1&director=0&fit=cover';
  const [item]=hall.settings.items;
  item.name=browser.name;item.source_uuid=browser.uuid;
  sc.sources.push(browser,hall);
  sc.scene_order.push({name:hall.name});
  sc.current_transition='Cut';
  // Keep the new source ready offscreen in the disposable scene.
  const lobby=sc.sources.find(s=>s.name==='DinkDonk Lobby');
  const warm=structuredClone(item);
  warm.pos.x=-4000;
  if(warm.pos_rel)warm.pos_rel.x=-8;
  warm.id=999;
  lobby.settings.items.push(warm);
}
put('basic/scenes/'+name+'.json',sc);
put('plugin_config/obs-websocket/config.json',{server_enabled:false,first_load:false,alerts_enabled:false});
