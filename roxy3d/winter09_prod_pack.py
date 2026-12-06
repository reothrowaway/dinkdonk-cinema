"""Assemble the signed 09c native return in separate winter packs, then read them back."""
import argparse,hashlib,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
import winter_pack26 as io

ART=io.ART
WORK=ART/'xmas/prod09';RAW=WORK/'result';STAGE=WORK/'packs'
MAIN=STAGE/'out10x9';MQ=STAGE/'out10x9m';LEADER=STAGE/'out10x9l';ITEMS=STAGE/'out10x9items'
PS=STAGE/'out10x9ps';POLL=STAGE/'out10x9poll'
SOURCES={MAIN.name:'out10x',MQ.name:'out10xm',LEADER.name:'out10xl',ITEMS.name:'out10xitems',PS.name:'out10tps',POLL.name:'out10tpoll'}
DOCS={MAIN.name:'manifest.json',MQ.name:'marquee.json',LEADER.name:'leader.json',ITEMS.name:'manifest.json',PS.name:'props.json',POLL.name:'manifest.json'}
# The original assembler shares its stage paths at import. Select this job before loading its passes.
io.WORK,io.RAW,io.STAGE,io.MAIN,io.MARQUEE,io.LEADER,io.ITEMS,io.PACKS=WORK,RAW,STAGE,MAIN,MQ,LEADER,ITEMS,SOURCES
import winter_final_frames26 as series
import winter_final_layers26 as layers
import winter_final_verify26 as verify
import winter09_prod_assets as assets
from winter09_prod_cloud import usage
from winter09_prod_playback import Playback
from winter09c_gifts import scene_depth
from winter09_finish import flakes
def native_rgb(im,*args,**kwargs):return im.convert('RGB')
layers.corrected=native_rgb
verify.DOCS.update(DOCS)
def checkpoint():
    if usage()>=95:raise RuntimeError('PAUSED-USAGE')
    if shutil.disk_usage(WORK).free<11*1024**3+128*1024**2:raise RuntimeError('BLOCKED disk')
def start():
    checkpoint()
    for name,src in SOURCES.items():
        dest=STAGE/name
        if not dest.is_dir():
            shutil.copytree(ART/src,dest,ignore=shutil.ignore_patterns('copy-list.json','validation.json','checksums.json'))
    m=io.load(ART/'xmas/final26/runtime-template.json')
    # The reviewed soldiers have wider, taller registered cutouts. Rebuild them after the native wall stack.
    replaced={'corridor_standee_1','corridor_standee_2','christmas_tree'}
    for key in ('occluders','render_layers'):
        m[key]=[r for r in m[key] if r['name'] not in replaced and r.get('parent') not in replaced and not r['name'].startswith('corridor_standee_')]
    m['brief104']['layer_packs'].update(marquee=MQ.name,leader=LEADER.name,props=PS.name,poll=POLL.name)
    m.update(weather='snow',asset_pack_revision='christmas26-revision09c',pass_name='Owner-approved winter 09c with the half-power alley practical')
    m['brief104'].pop('carried_over_from_out10s',None)
    m['brief104']['wet_loops']={'source':'See the registered prop_loops and light_loop in this manifest.'}
    m['brief104']['what']='09c full-size tree and floor railway, amber lobby and cold street.'
    m['scene_light']['use']='Sample at each walker foot for native warm interior lighting. Exterior walkers sample the winter light map.'
    m['brief104']['page_must']=['Use registered layer packs and the winter mist maps.','Draw each moving actor and falling snow separately. The five wrapped parcels are in the tree.','Use xmas.tree.moves and claw.way_in_uv before allocating standing positions.']
    io.save(WORK/'manifest-input.json',m)
    return m

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=('prepare','assemble','publish','readback'))
    mode=parser.parse_args().stage
    if mode=='prepare':start();return
    if mode in ('publish','readback'):
        checkpoint()
        hashes=io.load(WORK/'pack-hashes.json')
        if mode=='publish':
            # Dependencies first. Resume only if an already staged directory matches the signed result.
            for name in sorted(SOURCES,key=lambda n:n==MAIN.name):
                dest=ART/name
                if dest.exists():
                    assert verify.verify_hashes(dest)==hashes[name]
                    continue
                assert verify.verify_hashes(STAGE/name)==hashes[name]
                (STAGE/name).rename(dest)
        for name,proof in hashes.items():assert verify.verify_hashes(ART/name)==proof
        return
    m=start();checkpoint()
    from winter_final_pack26 import returned
    native_count=returned()
    assert native_count==io.load(WORK/'native-return.json')['files']
    source_sha=(RAW/'production-source.sha256').read_text(encoding='ascii').split()[0]
    assert io.sha(WORK/'production.blend')==source_sha
    m['cloud_contract']['source_sha256']=source_sha
    m['cloud_contract']['lamp_watts']={'east_alley':37.5}
    print('Verified native captures and production scene:',native_count,flush=True)
    series.load_native_rgb()
    cycle=series.motion(series.tv_contract(m))
    print('Native loop and TV seam passed',flush=True)
    io.static_sheets(m,native_rgb)
    fest=next(r for r in m['render_layers'] if r['name']=='christmas_festoon')
    io.write_pair(MAIN,fest['file'],io.native_crop(RAW/'festoon.png',io.rect(fest),'RGBA'))
    m['cloud_contract']['prop_emitters_in_base']=False
    pol=assets.poll(WORK,POLL)
    print('Moving poll and projector verified',pol,flush=True)
    checkpoint()
    stack=layers.Layers(m).stack()
    stack.signals()
    print('Encoding registered additive light at 1x and 2x',flush=True)
    stack.video()
    ps,switch_reference=assets.props(WORK,PS)
    print('Independent CRT and tube switches',ps,flush=True)
    mq=io.load(MQ/'marquee.json');mq.update(asset_root='roxy3d/out10x9m/',date='6 Dec 2026')
    mq['brief104']['body']='Native 09c blank marquee faces and registered snow cap.'
    io.save(MQ/'marquee.json',mq)
    ld=io.load(LEADER/'leader.json')
    if 'asset_root' in ld:ld['asset_root']='roxy3d/out10x9l/'
    ld.update(date='6 Dec 2026')
    io.save(LEADER/'leader.json',ld)
    independent=assets.register_actors(m,RAW,WORK,MAIN)+[fest]
    # Ship the measured winter sign origin; moves also identify it to older consumers.
    sign=m['wet_floor_sign'];u,v=next(row['to'] for row in m['xmas']['tree']['moves'] if row['kind']=='wetFloorSign')
    sign.update(spot_uv=[u,v],x=round(900+60*(u-v)-sign['anchor'][0]),y=round(350+30*(u+v)-sign['anchor'][1]),z_index=1000+round(100*(u+v)))
    m['cloud_contract'].update(approved_draft='09c plus owner east alley refinement',native_frame_size=[3840,2160],native_exposures=49,independent_off=True,returned_file_count=native_count)
    m['xmas']['tree']['gifts_at_load']=0
    tree_depth=np.fromfile(WORK/'registration/tree-z.bin','<u2').reshape((1080,1920))
    coverage=io.load(WORK/'preflight.json')['register_cards']
    for row in coverage.values():
        u,v=row['uv'];x=round(900+60*(u-v));y=round(350+30*(u+v));card=tree_depth[y-50:y,x-14:x+14]
        row.update(tree_overlap=float((card>0).mean()),front_loss=float((card>1000+round(100*(u+v))).mean()))
    m['xmas']['register_coverage']=coverage
    m['xmas']['train']['windows_emission_strength']=12
    m['xmas']['train']['headlamp']='Rendered on engine sprite; uses the same warm emitter as the cabin windows.'
    m['xmas']['roof']['depth_note']='Draw above the roof surface with soft moving foot shadows, behind nearer sign and vent geometry.'
    m['xmas']['poll_standee']={'name':'corridor_standee_1','file':next(row['file'] for row in independent if row['name']=='corridor_standee_1'),
                              'depth_order':'During lowering, hold and raising, draw the first soldier once behind the current poll cloth and hardware, including its exposed ends. Restore normal walker depth when stowed. Soldier 2 keeps its normal depth.'}
    m['full_composition']='Phase zero with static cutouts. Add the page train, roof actors, snowman, icicles and outdoor snowfall.'
    m['lights_off']['composition']='Independent camera exposure without page actors, tree, soldiers or festoon.'
    io.save(MAIN/'manifest.json',m)
    (MAIN/'WINTER.md').write_text('Winter lobby revision 09c. The manifest contains the registered actor clocks, obstacles, absolute moves and switched layer packs. See NOTES-A26-rev09.md.\n',encoding='utf-8')
    checkpoint()
    video={m[k]:verify.checked_video(MAIN/m[k]) for k in ('light_loop','light_loop_2x')}
    sheets={f.name:verify.checked_sheets(f,rows) for f,rows in ((MAIN,m['prop_loops']),(MQ,mq['prop_loops']))}
    reference=verify.assembled(m,independent,switch_reference)
    verify_runtime(m)
    base=io.read(MAIN/m['full_2x']) if 'full_2x' in m else io.read(MAIN/m['full'].replace('.png','@2x.png'))
    # Assemble the review still from the shipped base stack and ordinary page actor states.
    pb=Playback(m['xmas'],MAIN,depth=scene_depth(MAIN,MQ,WORK/'registration/tree-z.bin'))
    still=pb.actors(base.resize((1280,720),io.LANCZOS),0)
    still=flakes(still,io.read(MAIN/'light.png').filter(ImageFilter.GaussianBlur(2)))
    still.save(WORK/'lobby-final.png')
    info=dict(native_motion=cycle,video=video,switched_layers=ps,poll_error=pol,assembled_reference=reference,
              snow=io.load(WORK/'preflight.json'),cloud_native_count=native_count,still_sha256=io.sha(WORK/'lobby-final.png'))
    io.save(WORK/'playback.json',info)
    for name,src in SOURCES.items():
        detail=dict(revision='09c',stage=[1920,1080])
        if name==MAIN.name:detail.update(info,states=io.load(WORK/'state-verification.json'),sheets=sheets[name])
        if name==MQ.name:detail.update(sheets=sheets[name],blank_letterboards=True)
        counts=verify.sign(name,detail);print(name,counts,flush=True)
        if name!=MAIN.name:
            changes=io.load(STAGE/name/'copy-list.json')['files']
            assert any(n.endswith('.png') and v=='CHG' for n,v in changes.items()),name
    io.save(WORK/'pack-hashes.json',{n:verify.verify_hashes(STAGE/n) for n in SOURCES})

def verify_runtime(m):
    c=io.load(ART/'xmas/rev09/sprite-contract09c.json')
    t=m['xmas']['tree'];assert t['moves']==c['xmas']['tree']['moves'] and len(t['moves'])==45
    assert t['obstacles']==c['xmas']['tree']['obstacles'] and len(t['obstacles'])==23
    assert m['claw']['way_in_uv']==c['claw']['way_in_uv'] and t['gifts_at_load']==0 and t['baked_parcels']==5
    assert len(m['xmas']['train']['cars']['engine'])==96 and m['xmas']['train']['consist']==['engine','coach','coach','caboose']
    for car,rows in m['xmas']['train']['cars'].items():
        assert len(rows)==96 and all(row['anchor']==[23,29] for row in rows)
        for key in ('file','file_2x'):
            digests=set()
            for row in rows:
                sprite=io.read(MAIN/row[key],'RGBA')
                assert sprite.size==((46,44) if key=='file' else (92,88))
                digests.add(hashlib.sha256(sprite.tobytes()).digest())
            assert len(digests)==96,(car,key)
    assert m['brief104']['layer_packs']==dict(props=PS.name,poll=POLL.name,leader=LEADER.name,marquee=MQ.name)
    assert m['xmas']['items_pack']==ITEMS.name and len(m['xmas']['icicles'])==4
    assert m['weather']=='snow' and not any(k in m for k in ('rain_fg','umbrella','tyre_spray','shelter_drip'))
    for name in ('catch','height','rim','light'):
        for suf in ('','@2x'):
            fn=name+suf+'.png';assert io.sha(MAIN/fn)==io.sha(RAW/'mist'/fn)
    tv=m['tv_yule']
    assert (tv['frames'],tv['columns'],tv['rows'],tv['fps'])==(48,8,6,24)
    assert tv['screen_quad']==io.load(PS/'props.json')['tv']['screen_quad']
    for n,r in io.load(ART/'xmas/final26/pack-hashes.json').items():
        assert verify.verify_hashes(ART/n)==r
if __name__=='__main__':main()
