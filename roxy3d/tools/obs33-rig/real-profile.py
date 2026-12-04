"""Use only recording/video fields and the active NVENC encoder settings."""
import configparser
import json
import os
from pathlib import Path

out = Path(__file__).resolve().parent
recordings = out / 'recordings'
recordings.mkdir(exist_ok=True)
owner = Path(os.environ['APPDATA']) / 'obs-studio/basic/profiles/Angelthump_h264_1440p'
def read_ini(file):
    p = configparser.ConfigParser(interpolation=None, strict=False)
    p.optionxform = str
    with file.open(encoding='utf-8-sig') as f:
        p.read_file(f)
    return p
source = read_ini(owner/'basic.ini')
assert source['Output']['Mode'] == 'Advanced'
enc = source['AdvOut']['RecEncoder']
shared = enc == 'none'
encoder_id = source['AdvOut']['Encoder'] if shared else enc
assert 'nvenc' in encoder_id.lower()
encoder = json.loads((owner/('streamEncoder.json' if shared else 'recordEncoder.json')).read_text(encoding='utf-8-sig'))
allowed = {'rate_control','bitrate','keyint_sec','preset','multipass','lookahead','adaptive_quantization','bf','profile','tune','cqp','max_bitrate','gpu','psycho_aq','b_ref_mode','preset2'}
assert set(encoder).issubset(allowed)
package=Path('../dist/pkg-trim/DinkDonk-Cinema/obs/DinkDonk Cinema 1440p.json')
source_game=next(s for s in json.loads(package.read_text(encoding='utf-8-sig'))['sources'] if s['id']=='game_capture')
assert source_game['settings']['capture_mode']=='window' and source_game['settings']['window'].endswith(':vlc.exe')
# The downloadable collection permits cross-adapter memory capture. Job 20
# verified same-adapter D3D11 shared textures in the owner's recording rig.
source_game['settings']['sli_compatibility']=False
for root in ('obs-portable','obs33-portable'):
    cfg=Path('../standby/roxy3d/qa-night')/root/'config/obs-studio/basic'
    profile=cfg/'profiles/A22'
    ini=profile/'basic.ini'
    p=read_ini(ini)
    p['Output']['Mode']='Advanced'
    for k in ('RecType','RecFormat2','RecTracks','RecUseRescale','RecAudioEncoder','RecSplitFile','Track1Bitrate','Track2Bitrate','Track3Bitrate','Track4Bitrate','Track5Bitrate','Track6Bitrate'):
        if k in source['AdvOut']: p['AdvOut'][k]=source['AdvOut'][k]
    for k in ('BaseCX','BaseCY','OutputCX','OutputCY','FPSType','FPSCommon','FPSInt','FPSNum','FPSDen','ScaleType','ColorFormat','ColorSpace','ColorRange'):
        if k in source['Video']:p['Video'][k]=source['Video'][k]
    p['AdvOut']['RecEncoder']=encoder_id
    p['AdvOut']['RecFilePath']=recordings.as_posix()
    p['AdvOut']['RecRB']='false'
    with ini.open('w',encoding='utf-8',newline='\n') as f:p.write(f,space_around_delimiters=False)
    (profile/'recordEncoder.json').write_text(json.dumps(encoder),encoding='utf-8')
    scene=cfg/'scenes/A22.json'
    s=json.loads(scene.read_text(encoding='utf-8-sig'))
    capture=next(i for i in s['sources'] if i['name']=='Game Capture')
    assert capture['id'] in ('ffmpeg_source','game_capture')
    capture.update(id='game_capture',versioned_id=source_game['versioned_id'],settings=source_game['settings'])
    scene.write_text(json.dumps(s),encoding='utf-8')
print('Configured NVENC recording and VLC Game Capture in the two A22 profiles and collections.')
