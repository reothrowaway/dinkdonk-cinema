"""Assemble, validate and install the four approved winter packs after a complete cloud return."""
import argparse
import json
import subprocess
import re
from pathlib import Path
from winter_pack26 import ART,WORK,RAW,MAIN,MARQUEE,LEADER,ITEMS,PACKS,STAGE,load,save,static_sheets,sha,start
from winter_final_frames26 import register,motion,tv_contract
from winter_final_layers26 import Layers
from winter_final_verify26 import assembled,checked_sheets,checked_video,sign,publish,verify_contract,verify_hashes


def usage_checkpoint(stage):
    reading=subprocess.check_output(['C:/Program Files/Git/bin/bash.exe',str(ART/'tools/codex-usage.sh')],text=True)
    found=re.search(r'weekly used:\s*([\d.]+)',reading)
    if found is None:raise RuntimeError('Weekly usage reading unavailable')
    used=float(found.group(1))
    print(stage,'weekly used',used,flush=True)
    if used>=95:
        save(WORK/'paused-usage.json',dict(stage=stage,weekly_used=used))
        raise RuntimeError('Pause at the weekly usage checkpoint')


def returned():
    rows=(RAW/'SHA256SUMS').read_text(encoding='ascii').splitlines()
    if not rows:raise ValueError('Empty cloud SHA-256 manifest')
    expected=set()
    for line in rows:
        digest,raw=line.split('  ',1);path=(RAW/raw).resolve()
        expected.add(path)
        if not path.is_relative_to(RAW) or sha(path)!=digest:raise ValueError('Cloud SHA-256 mismatch '+raw)
    actual={p.resolve() for p in RAW.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
    if expected!=actual or len(expected)!=len(rows):raise ValueError('Cloud return file list differs')
    return len(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['prepare','assemble','verify','install','readback'])
    args=parser.parse_args()
    usage_checkpoint(args.stage)
    if args.stage=='prepare':start();return
    if args.stage=='install':
        print(publish());return
    if args.stage=='readback':
        expected=load(WORK/'pack-hashes.json')
        for n in PACKS:
            if verify_hashes(ART/n)!=expected[n]:raise ValueError('Read-back '+n)
        print(expected);return
    if args.stage=='assemble':
        n=returned()
        m=load(WORK/'runtime-template.json')
        if not register():raise ValueError('Incomplete native phases')
        print('Computing native loop checks',flush=True)
        stats=motion(tv_contract(m))
        print('Assembling native door and street-state sheets',flush=True)
        static_sheets(m)
        print('Building depth stack',flush=True)
        usage_checkpoint('depth stack')
        layers=Layers(m).stack()
        print('Separating native light signals',flush=True)
        layers.signals()
        print('Encoding two six-second VP9 streams',flush=True)
        usage_checkpoint('encode')
        layers.video()
        m.update(loop_note='Per-channel temporal minimum including emission-off. Add the background video and sorted foreground sheets at the same master time.',
                 pass_name='Job 26 winter production from approved revision 08',full_composition='Phase zero of the winter runtime stack including the tree, festoon, marquee and Dear Leader.',
                 prop_loop_contract={**m['prop_loop_contract'],'winter':'The phase-aligned winter sheets restore light on their parent depth pieces. Steady entries have one cell.'})
        m['cloud_contract'].update(native_frame_size=[3840,2160],native_exposures=49,independent_off=True,
                                   returned_file_count=n)
        m['brief104']['what']='Christmas revision 08, based on the Brief 104 lobby and camera.'
        save(MAIN/'manifest.json',m)
    usage_checkpoint('verify outputs')
    m=load(MAIN/'manifest.json');verify_contract(m)
    video={m[k]:checked_video(MAIN/m[k]) for k in ('light_loop','light_loop_2x')}
    sheets={folder.name:checked_sheets(folder,rows) for folder,rows in ((MAIN,m['prop_loops']),(MARQUEE,load(MARQUEE/'marquee.json')['prop_loops']))}
    reference=assembled(m)
    print('Runtime assembled against native camera:',reference,flush=True)
    stats=load(WORK/'motion.json')
    save(WORK/'playback.json',dict(videos=video,sheets=sheets,assembled=reference))
    for name in PACKS:
        info=dict(revision='approved08',stage=[1920,1080])
        if name=='out10x':info.update(native_motion=stats,decoded_video=video,assembled_reference=reference,states=load(WORK/'state-verification.json'),sheets=sheets[name])
        if name=='out10xm':info.update(sheets=sheets[name],blank_letterboards=True)
        print(name,sign(name,info),verify_hashes(STAGE/name),flush=True)


if __name__=='__main__':main()
