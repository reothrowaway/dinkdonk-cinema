"""Independently read back the winter layout, animations, packaged pixels and SHA-256 manifests."""
import hashlib
import json
import shutil
import subprocess
from collections import Counter
import re
import numpy as np
from PIL import Image,ImageChops
from winter_motion26 import FFMPEG
from winter_pack26 import ART,WORK,MAIN,MARQUEE,LEADER,ITEMS,PACKS,STAGE,read,sha,load,save,rect,LANCZOS,write_pair
from winter_final_frames26 import frames

DOCS={'out10x':'manifest.json','out10xm':'marquee.json','out10xl':'leader.json','out10xitems':'manifest.json'}


def decode(path,width,height,first=False):
    cmd=[str(FFMPEG),'-nostdin','-hide_banner','-loglevel','error','-threads','2','-i',str(path),
         '-map','0:v:0','-an','-sn','-vf',f'scale={width}:{height}:flags=area','-threads','2','-fps_mode','passthrough',
         '-f','rawvideo','-pix_fmt','rgb24']
    if first:cmd+=['-frames:v','1']
    process=subprocess.Popen(cmd+['pipe:1'],stdout=subprocess.PIPE)
    try:
        while True:
            data=process.stdout.read(width*height*3)
            if not data:break
            if len(data)!=width*height*3:raise IOError('Short decoded frame')
            yield np.frombuffer(data,dtype=np.uint8).reshape(height,width,3)
    finally:
        process.stdout.close()
        if process.wait():raise ValueError('VP9 decode failed')


def checked_video(path):
    # Decode the real stream and check every frame of the three cycles.
    probe=subprocess.run([str(FFMPEG),'-nostdin','-hide_banner','-i',str(path)],capture_output=True,text=True)
    stream=next(line for line in probe.stderr.splitlines() if 'Video: vp9' in line)
    wanted='3840x2160' if '2x' in path.stem else '1920x1080'
    if wanted not in stream or not re.search(r'\b24 fps\b',stream):raise ValueError(stream)
    data=list(decode(path,480,270))
    if len(data)!=144:raise ValueError((path,len(data)))
    unique=len({hashlib.sha256(v).digest() for v in data[:48]})
    repeats=all(np.array_equal(v,data[i%48]) for i,v in enumerate(data))
    steps=[np.abs(data[i].astype(np.int16)-data[(i-1)%144]) for i in range(144)]
    largest=max(float((v.max(2)>51).mean()) for v in steps)
    mean=max(abs(float(np.mean(data[i].astype(np.int16)-data[(i-1)%144]))) for i in range(144))
    if unique!=48 or not repeats or largest>=.25:raise ValueError((path,unique,repeats,largest))
    return dict(frames=144,fps=24,dimensions=wanted,decoded_unique=unique,three_cycles_byte_identical_at_480x270=repeats,
                peak_area_step_over_51=largest,peak_mean_brightness_step=mean,
                wrap_47_to_0_mean_rgb_step=float(steps[0].mean()))


def checked_sheets(folder,rows):
    data={}
    for q in rows:
        path=folder/q['file'];w,h=q['frame_width'],q['frame_height']
        with Image.open(path) as im:
            cols=q['columns'];n=q['frames']
            if im.size!=(cols*w,((n+cols-1)//cols)*h):raise ValueError(q['file'])
            cells=[np.asarray(im.crop((i%cols*w,i//cols*h,(i%cols+1)*w,(i//cols+1)*h)).convert('RGB')) for i in range(n)]
        hashes=len({hashlib.sha256(v).digest() for v in cells})
        peak=0;peak_mean=0
        for i,v in enumerate(cells):
            d=v.astype(np.int16)-cells[(i-1)%n]
            peak=max(peak,int(np.count_nonzero(np.abs(d).max(2)>51)))
            peak_mean=max(peak_mean,abs(float(d.mean())))
        # A local filament can exceed the threshold. Count its changed pixels against
        # the stream, and check the whole returned camera loop separately.
        data[q['name']]=dict(frames=n,distinct_cells=hashes,native_rgba_atlas_bytes=cols*((n+cols-1)//cols)*w*h*16,peak_stage_fraction_step_over_51=peak/(1920*1080),
                              peak_cell_mean_step=peak_mean)
        if peak/(1920*1080)>=.25:raise ValueError(q['name'])
    return data


def verify_contract(m):
    approved=load(ART/'xmas/tree06/wiring.json');expected=approved['xmas']['tree']
    expected['moves'] += [{'kind':'bench','from':[11.9,6.66]},{'kind':'hangout','from':[11.,5.35],'to':[10.25,5.65]}]
    if m['weather']!='snow' or m['xmas']['tree']!=expected or m['claw']['way_in_uv']!=approved['claw']['way_in_uv']:raise ValueError('Tree and approach contract')
    if len(expected['obstacles'])!=12 or m['xmas']['items_pack']!='out10xitems':raise ValueError('Walkable area')
    if m['brief104']['layer_packs']!={'props':'out10tps','marquee':'out10xm','leader':'out10xl'}:raise ValueError('Layer pack selection')
    if any(k in m for k in ('rain_fg','umbrella','tyre_spray','shelter_drip','puddle_splash')):raise ValueError('Rain entry')
    sprites=load(ART/'xmas/canary/items.json')
    if any(m['items'].get(k)!=s for k,s in sprites.items()):raise ValueError('Winter item registration')
    tree=next(q for q in m['occluders'] if q['name']=='christmas_tree')
    for key in ('file','file_2x'):
        if sha(MAIN/tree[key])!=sha(ART/'xmas/fixes08'/tree[key]):raise ValueError('Approved tree changed')
    if any(len([q for q in grp if q['name']==n])!=1 for grp in [m['occluders'],m['render_layers']] for n in ('christmas_tree','christmas_festoon')):raise ValueError('Independent layer registration')
    tv=m['tv_yule']
    quad=load(ART/'out10tps/props.json')['tv']['screen_quad']
    if (tv['screen_quad']!=quad or (tv['frames'],tv['fps'],tv['columns'],tv['rows'])!=(48,24,8,6)
            or tv['screen_quad_order']!=['TL','TR','BR','BL']):raise ValueError('TV mapping')
    transform=tuple(2*v for i in (0,3,2,1) for v in quad[i])
    source=frames()
    with Image.open(MAIN/tv['file_2x']) as large,Image.open(MAIN/tv['file']) as small:
        for i in range(tv['frames']):
            native=Image.fromarray(source[i]).transform((64,48),Image.Transform.QUAD,transform,Image.Resampling.BICUBIC)
            for sheet,w,h,ref in ((large,64,48,native),(small,32,24,native.resize((32,24),LANCZOS))):
                x=i%8*w;y=i//8*h
                if sheet.crop((x,y,x+w,y+h)).tobytes()!=ref.tobytes():raise ValueError('TV cell '+str(i))
    for name in ('catch','height','rim','light'):
        for tag in ('','@2x'):
            f=name+tag+'.png'
            if sha(MAIN/f)!=sha(WORK/'result/mist'/f):raise ValueError('Unregistered mist '+f)


def check_files(folder,doc):
    data=load(folder/doc);count=0;seen=set()
    def walk(v):
        nonlocal count
        if isinstance(v,list):
            for value in v:walk(value)
        if not isinstance(v,dict):return
        for key,val in v.items():
            if key in ('file','file_2x') and isinstance(val,str) and val.endswith(('.png','.webm','.webp')):
                if not (folder/val).is_file():raise ValueError('Missing '+str(folder/val))
                seen.add(val)
            walk(val)
    walk(data)
    for ordinary in folder.rglob('*.png'):
        if not ordinary.stem.endswith('@2x') and not ordinary.with_stem(ordinary.stem+'@2x').is_file():
            raise ValueError('Missing high-resolution partner '+str(ordinary))
    for path in folder.rglob('*@2x.png'):
        baseline=path.with_name(path.name.replace('@2x.png','.png'))
        with Image.open(path) as b,Image.open(baseline) as a:
            if b.size!=(2*a.width,2*a.height):raise ValueError('Unpaired image '+str(path))
            a.verify();b.verify()
            count+=1
    return dict(png_pairs=count,registered_asset_refs=len(seen))


def painters(m,mq,leader):
    rows=[]
    for q in m['occluders']:
        parts=q.get('depth_slices',[])
        base=dict(q,z_index=min(s['z_index'] for s in parts)) if parts else q
        rows.extend((MAIN,s) for s in [base,*parts])
    rows.append((MARQUEE,mq['parents']['body']))
    rows.extend((MARQUEE,q) for q in mq['render_layers'])
    rows.extend((LEADER,q) for q in leader['render_layers'])
    return rows


def assembled(m, independent=None, switch_reference=()):
    # Compose the files as shipped, including the first decoded additive video frame.
    # Work in 2x and downsample once for the stream still. Menu and lamp controls use
    # their ordinary, visible phase-zero states; the separate tree/festoon carry their own holdouts.
    mq=load(MARQUEE/'marquee.json');ld=load(LEADER/'leader.json')
    original=read(MAIN/m['base'].replace('.png','@2x.png'))
    encoded,=decode(MAIN/m['light_loop_2x'],3840,2160,True)
    result=ImageChops.add(original,Image.fromarray(encoded)).convert('RGBA')
    entries=painters(m,mq,ld)
    entries.extend((folder,q) for folder,rows in ((MAIN,m['prop_loops']),(MARQUEE,mq['prop_loops'])) for q in rows
                   if not (q['name'].startswith('poster_bulbs_') and q['name'].endswith('_chase')))
    entries.append((MAIN,m['claw']['chase_layers'][0]))
    props=ART/m['brief104']['layer_packs']['props']
    if not props.exists():props=STAGE/props.name
    entries.extend((props,q) for q in load(props/'props.json')['render_layers'])
    item_data=load(ITEMS/'manifest.json')['layers']
    for name in ('soda','nachos'):
        q=item_data[name];x,y,w,h=q['rect']
        entries.append((ITEMS,dict(q,x=x,y=y,w=w,h=h,z_index=max(p['z_index'] for p in m['render_layers'] if p.get('parent')=='partition_right')+1)))
    for folder,q in sorted(entries,key=lambda pair:pair[1]['z_index']):
        xy=(2*q['x'],2*q['y']);dest=(*xy,xy[0]+2*q['w'],xy[1]+2*q['h'])
        with Image.open(folder/q['file_2x']) as im:
            tile=im.crop((0,0,2*q['w'],2*q['h']))
        if q.get('blend')=='plus-lighter':
            result.paste(ImageChops.add(result.crop(dest).convert('RGB'),tile.convert('RGB')),xy)
        else:result.alpha_composite(tile.convert('RGBA'),xy)
    result=result.convert('RGB')
    write_pair(MAIN,m['full'],result)
    # The flattened fallback includes the foreground C9 cable. Preserve it when
    # the items pack clears the bridge board from that fallback.
    from winter_final_layers26 import BRIDGE,opacity,fitted
    x,y,w,h=BRIDGE
    cut=(2*x,2*y,2*(x+w),2*(y+h))
    final_crop=result.crop(cut)
    clean=Image.fromarray(fitted(WORK/'result/bridge-clear.png',BRIDGE)).convert('RGBA')
    cable=next(q for q in m['occluders'] if q['name']=='christmas_festoon')
    clean.alpha_composite(read(MAIN/cable['file_2x'],'RGBA'),(2*(cable['x']-x),2*(cable['y']-y)))
    board=next(q for q in m['occluders'] if q['name']=='bridge_board')
    alpha=Image.new('L',(2*w,2*h));alpha.paste(read(MAIN/board['file_2x'],'RGBA').getchannel('A'),
                                               (2*(board['x']-x),2*(board['y']-y)))
    final_crop.paste(clean.convert('RGB'),mask=Image.fromarray(np.uint8(opacity(np.asarray(alpha)>0))*255))
    write_pair(ITEMS,'bridge-full.png',final_crop)
    still=result.resize((1280,720),LANCZOS);still.save(WORK/'lobby-final.png')
    if not np.array_equal(np.asarray(still),np.asarray(read(WORK/'lobby-final.png'))):raise ValueError('Still readback')
    target=Image.fromarray(frames()[0]).convert('RGBA')
    for (x,y,w,h),delta in switch_reference:
        area=(2*x,2*y,2*(x+w),2*(y+h))
        lit=ImageChops.add(target.crop(area).convert('RGB'),Image.fromarray(delta))
        target.paste(lit,(2*x,2*y))
    if independent is None:independent=[q for q in m['occluders'] if q['name'] in ('christmas_tree','christmas_festoon')]
    for q in sorted(independent,key=lambda q:q['z_index']):
        target.alpha_composite(read(MAIN/q['file_2x'],'RGBA'),(2*q['x'],2*q['y']))
    diff=np.abs(np.asarray(target.convert('RGB').resize(still.size,LANCZOS)).astype(np.int16)-np.asarray(still))
    if diff.mean()>=3 or (diff.max(2)>32).mean()>=.02:raise ValueError('Assembled image differs from approved camera '+str(float(diff.mean())))
    return dict(mean_absolute_rgb=float(diff.mean()),p99_channel=float(np.percentile(diff,99)),
                fraction_pixels_largest_difference_above_32=float((diff.max(2)>32).mean()),sha256=sha(WORK/'lobby-final.png'))


def sign(name,validation):
    folder=STAGE/name;old=ART/PACKS[name]
    source_check=verify_hashes(old)
    ignored={'checksums.json','copy-list.json','validation.json'}
    new={p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*') if p.is_file() and p.name not in ignored}
    previous={p.relative_to(old).as_posix():sha(p) for p in old.rglob('*') if p.is_file() and p.name not in ignored}
    changes={k:'NEW' if k not in previous else 'COPY' if v==previous[k] else 'CHG' for k,v in sorted(new.items())}
    counts=dict(Counter(changes.values()))
    save(folder/'copy-list.json',dict(comparison=PACKS[name],source_checksum_manifest=source_check['checksum_manifest_sha256'],counts=counts,files=changes,omitted=sorted(set(previous)-set(new))))
    save(folder/'validation.json',dict(passed=True,complete=True,failures=[],brief=26,**validation,**check_files(folder,DOCS[name])))
    hashes=[dict(file=p.relative_to(folder).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(folder.rglob('*')) if p.is_file() and p.name!='checksums.json']
    save(folder/'checksums.json',{r['file']:r['sha256'] for r in hashes} if isinstance(load(old/'checksums.json'),dict) else hashes)
    return counts


def verify_hashes(folder):
    inventory=load(folder/'checksums.json')
    data=inventory if isinstance(inventory,dict) else {r['file']:r['sha256'] for r in inventory}
    actual={p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*') if p.is_file() and p.name!='checksums.json'}
    if actual!=data:raise ValueError('SHA-256 inventory mismatch '+folder.name)
    if isinstance(inventory,list) and any((folder/r['file']).stat().st_size!=r['bytes'] for r in inventory):raise ValueError('Byte count')
    return dict(verified_files=len(actual)+1,checksum_manifest_sha256=sha(folder/'checksums.json'))


def publish():
    result={}
    for name in PACKS:result[name]=verify_hashes(STAGE/name)
    save(WORK/'pack-hashes.json',result)
    order=['out10xm','out10xl','out10xitems','out10x']
    for name in order:
        if (WORK/('pre-final-'+name)).exists():raise ValueError('Existing pre-final snapshot '+name)
    swaps=[]
    try:
        # Publish dependencies before the main manifest that points to them.
        for name in order:
            dest=ART/name;backup=WORK/('pre-final-'+name)
            if dest.exists():dest.rename(backup)
            swaps.append((name,backup))
            (STAGE/name).rename(dest)
        for name in PACKS:
            if verify_hashes(ART/name)!=result[name]:raise ValueError('Post-install check '+name)
    except BaseException:
        for name,backup in reversed(swaps):
            if (ART/name).exists() and not (STAGE/name).exists():(ART/name).rename(STAGE/name)
            if backup.exists():backup.rename(ART/name)
        raise
    return result
