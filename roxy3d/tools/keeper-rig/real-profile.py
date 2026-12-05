"""Use only recording/video fields and the active NVENC encoder settings."""
import configparser
import json
import os
import hashlib
import shutil
from pathlib import Path

out = Path(__file__).resolve().parent
recordings = out / 'recordings'
recordings.mkdir(exist_ok=True)
def read_ini(file):
    p = configparser.ConfigParser(interpolation=None, strict=False)
    p.optionxform = str
    with file.open(encoding='utf-8-sig') as f:
        p.read_file(f)
    return p
reference=json.loads(Path('../standby-layers/roxy3d/qa-night/a23/encoder-proof.json').read_text())
encoder=json.loads((out/'encoder-verified.json').read_text())
encoder_id=reference['encoder']
assert hashlib.sha256(json.dumps(encoder,sort_keys=True).encode()).hexdigest()==reference['settingsSHA256']
source={'AdvOut':{'Track1Bitrate':'320','RecTracks':'1','RecFormat2':'hybrid_mp4','RecUseRescale':'false'},
        'Video':{'BaseCX':'2560','BaseCY':'1440','OutputCX':'1920','OutputCY':'1080','FPSType':'0','FPSCommon':'60'}}
record_fields=source['AdvOut']
video_fields=source['Video']
package=Path('../dist/pkg-trim/DinkDonk-Cinema/obs/DinkDonk Cinema 1440p.json')
source_game=next(s for s in json.loads(package.read_text(encoding='utf-8-sig'))['sources'] if s['id']=='game_capture')
assert source_game['settings']['capture_mode']=='window' and source_game['settings']['window'].endswith(':vlc.exe')
# The downloadable collection permits cross-adapter memory capture. Job 20
# verified same-adapter D3D11 shared textures in the owner's recording rig.
source_game['settings']['sli_compatibility']=False
for label in ('A24A','A24B'):
    root='obs-portable'
    cfg=Path('../standby/roxy3d/qa-night')/root/'config/obs-studio/basic'
    profile=cfg/'profiles'/label
    ini=profile/'basic.ini'
    saved=out/'pre-record'/label
    saved.mkdir(parents=True,exist_ok=True)
    if not (saved/'basic.ini').exists():
        shutil.copyfile(ini,saved/'basic.ini')
        shutil.copyfile(out/(label+'.json'),saved/'scene.json')
    p=read_ini(ini)
    p['Output']['Mode']='Advanced'
    for k in record_fields:
        if k in source['AdvOut']: p['AdvOut'][k]=source['AdvOut'][k]
    for k in video_fields:
        if k in source['Video']:p['Video'][k]=source['Video'][k]
    p['AdvOut']['RecEncoder']=encoder_id
    p['AdvOut']['RecFilePath']=recordings.as_posix()
    p['AdvOut']['RecRB']='false'
    with ini.open('w',encoding='utf-8',newline='\n') as f:p.write(f,space_around_delimiters=False)
    (profile/'recordEncoder.json').write_text(json.dumps(encoder),encoding='utf-8')
    assert json.loads((profile/'recordEncoder.json').read_text())==encoder
    scene=out/(label+'.json')
    s=json.loads(scene.read_text(encoding='utf-8-sig'))
    capture=next(i for i in s['sources'] if i['name']=='Game Capture')
    assert capture['id'] in ('ffmpeg_source','game_capture')
    capture.update(id='game_capture',versioned_id=source_game['versioned_id'],settings=source_game['settings'])
    scene.write_text(json.dumps(s),encoding='utf-8')
(out/'encoder-proof.json').write_text(json.dumps({'encoder':encoder_id,'settingsSHA256':hashlib.sha256(json.dumps(encoder,sort_keys=True).encode()).hexdigest(),
    'copiedFields':sorted(encoder),'base':[source['Video'].get('BaseCX'),source['Video'].get('BaseCY')],
    'output':[source['Video'].get('OutputCX'),source['Video'].get('OutputCY')]}))
print('Configured NVENC recording and VLC Game Capture in the two A24 profiles and collections.')
