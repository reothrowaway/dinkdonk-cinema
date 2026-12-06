"""Register native 09c actor/holdout pairs and assemble the independent switched packs."""
import copy,shutil
from pathlib import Path
import numpy as np
from PIL import Image
import winter_pack26 as io

def register_actors(manifest,raw,work,main):
    from winter09c_contract import slices
    review=io.ART/'xmas/rev09'
    registration=work/'registration'
    registration.mkdir(exist_ok=True)
    for file in (raw/'registered').iterdir():
        if file.is_file():shutil.copyfile(file,registration/file.name)
    slices(registration,work,'registration')
    fresh=io.load(registration/'registered.json')
    c=io.load(review/'sprite-contract09c.json')
    for key in ('corridor_standee_1','corridor_standee_2'):
        fresh[key]['z_index']=c['occluders'][key]['z_index']
    c['xmas']['tree']['cutout']=fresh.pop('xmas_tree')
    c['occluders']=fresh
    packed={}
    def walk(v):
        if isinstance(v,list):
            for item in v:walk(item)
        elif isinstance(v,dict):
            if 'file' in v and 'file_2x' in v:
                old=v['file'];pair=(old,v['file_2x'])
                dest='xmas/'+Path(old).stem+'.png'
                hi=dest[:-4]+'@2x.png'
                if dest in packed:assert packed[dest]==pair
                else:
                    for key,target in [('file',dest),('file_2x',hi)]:
                        rel=v[key];src=(work if rel.startswith('registration/') else review)/rel
                        if Path(old).name.startswith('train-'):
                            src=work/'train/cells'/Path(rel).name
                        (main/target).parent.mkdir(exist_ok=True)
                        shutil.copyfile(src,main/target)
                    packed[dest]=pair
                v.update(file=dest,file_2x=hi)
            for child in v.values():walk(child)
    walk(c['xmas']);walk(c['occluders'])
    manifest['xmas'].update(c['xmas'],items_pack='out10x9items')
    manifest['claw'].update(c['claw'])
    independent=[]
    for key,q in c['occluders'].items():
        independent.append(dict(q,name=key,blend='source-over'))
    tree=c['xmas']['tree']['cutout']
    for i,band in enumerate(tree['front_cutouts']):
        independent.append(dict(band,name='christmas_tree_band_%02d'%i,parent='christmas_tree',blend='source-over'))
    for dest in ('render_layers','occluders'):manifest[dest].extend(copy.deepcopy(independent))
    return independent

def props(work,folder):
    data=io.load(io.ART/'out10tps/props.json')
    raw=work/'result';lights=work/'props-switched'
    if not lights.exists():lights=raw/'props'
    reference=[]
    refs={'tv':(900,500,260,190),'tubes':(1200,640,380,380)}
    ids=np.asarray(io.read(raw/'depth-ids.png'));names=io.load(raw/'depth-names.json')
    stats={}
    for group,rect in refs.items():
        prev=np.asarray(io.native_crop(lights/(group+'-off.png'),rect)).astype(np.int16)
        dark=prev.copy()
        for key in (('tv_glow',) if group=='tv' else ('tube_pink','tube_teal')):
            on=np.asarray(io.native_crop(lights/(key+'.png'),rect)).astype(np.int16)
            signal=np.maximum(0,on-prev).astype('uint8')
            signal[signal.max(2)<=2]=0
            prev=on
            groupids=io.crop_array(ids,rect)[:,:,0]
            near=np.isin(groupids,[names.index(n) for n in ('palm','standee_1','snack') if n in names])
            for q in data['render_layers']:
                if q['name'] not in (key,'jukebox_'+key,'jukebox_'+key+'_front'):continue
                rgb=signal.copy()
                if group=='tubes':rgb[~near if q['name'].endswith('_front') else near]=0
                # Preserve the approved hardware registration, with enough room for a relit floor pool.
                area=io.bounds(rgb.max(2)>2)
                if area:
                    x,y,w,h=area
                    rgb=io.crop_array(rgb,area)
                    q.update(x=x+rect[0],y=y+rect[1],w=w,h=h)
                else:
                    rgb=np.zeros((2*q['h'],2*q['w'],3),np.uint8)
                io.write_pair(folder,q['file'],rgb)
                q['peak']=int(rgb.max())
                stats[q['name']]=dict(peak=q['peak'],lit_native_pixels=int((rgb.max(2)>2).sum()))
        reference.append((rect,np.maximum(0,on-dark).astype('uint8')))
    assert stats['tv_glow']['peak']>0 and stats['jukebox_tube_pink']['peak']>0 and stats['jukebox_tube_teal']['peak']>0,stats
    data.update(base_state='off',date='6 Dec 2026',source_blend='xmas/prod09/production.blend',asset_root='roxy3d/out10x9ps/');data['brief104']='Native winter tube and CRT switch deltas, measured on the production surfaces.'
    io.save(folder/'props.json',data)
    stats['switch_capture_sha256']={p.name:io.sha(p) for p in sorted(lights.glob('*.png'))}
    return stats,reference

def poll(work,folder):
    import package_pollscreen_prod01 as original
    tmp=work/'result/poll';geo=io.load(tmp/'geometry.json')
    m=io.load(io.ART/'out10tpoll/manifest.json')
    motion,hold,clips=original.screen_layers(tmp,folder,geo['corners'])
    lights,error=original.light_layers(tmp,folder,geo['projected'])
    m.update(base_pack='out10x9',asset_root='roxy3d/out10x9poll/',render_layers=motion+hold+lights,
             source_blend='xmas/prod09/production.blend',source_sha256=io.sha(work/'production.blend'),
             files=[original.record(p) for p in sorted(folder.glob('*.png'))])
    m['picture']['depth_clips']=clips
    io.save(folder/'manifest.json',m)
    # The original verifier also checks the pack index; the winter signer adds its own metadata afterwards.
    io.save(folder/'checksums.json',[original.record(p) for p in sorted(folder.iterdir()) if p.is_file() and p.name!='checksums.json'])
    original.verify(folder,m,tmp)
    return error
