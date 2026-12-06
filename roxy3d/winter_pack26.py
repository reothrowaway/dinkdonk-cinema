"""Common native-grid I/O and static manifest assembly for the final Christmas lobby."""
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parent
WORK = ART / 'xmas/final26'
RAW = WORK / 'result'
STAGE = WORK / 'packs'
MAIN = STAGE / 'out10x'
MARQUEE = STAGE / 'out10xm'
ITEMS = STAGE / 'out10xitems'
LEADER = STAGE / 'out10xl'
PACKS = {'out10x':'out10t','out10xm':'out10tm','out10xl':'out10tl','out10xitems':'out10titems'}
LANCZOS = Image.Resampling.LANCZOS
STAGE_SIZE = (1920,1080)


def load(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def read(path, mode='RGB'):
    with Image.open(path) as src:
        return src.convert(mode)


def image(value):
    return Image.fromarray(np.uint8(np.rint(value).clip(0,255)))


def native_crop(path, r, mode='RGB'):
    """Snap a Blender border to the integer camera grid (some floats lose one edge pixel)."""
    im=read(path,mode)
    size=(2*r[2],2*r[3])
    if im.size==size:return im
    if max(abs(a-b) for a,b in zip(im.size,size))>1:raise ValueError((path,im.size,size))
    a=np.asarray(im)
    pad=[(0,max(0,size[1]-im.height)),(0,max(0,size[0]-im.width))]+[(0,0)]*(a.ndim-2)
    return Image.fromarray(np.pad(a,pad,mode='edge')[:size[1],:size[0]])


def rect(row):
    return tuple(row[k] for k in ('x','y','w','h'))


def box(r):
    x,y,w,h=r
    return (2*x,2*y,2*(x+w),2*(y+h))


def crop_array(a,r):
    x,y,w,h=r
    return a[2*y:2*(y+h),2*x:2*(x+w)]


def bounds(mask):
    ys,xs=np.where(mask)
    if not len(xs):return None
    x=int(xs.min())//2;y=int(ys.min())//2
    return (x,y,(int(xs.max())//2)+1-x,(int(ys.max())//2)+1-y)


def write_pair(folder, file, native, small=None):
    if not isinstance(native,Image.Image):native=Image.fromarray(native)
    if native.width%2 or native.height%2:raise ValueError((file,native.size))
    reserve=native.width*native.height*len(native.getbands())*1.35+2*1024**2
    if shutil.disk_usage(WORK).free<11*1024**3+reserve:raise RuntimeError('Disk floor before '+file)
    dest=folder/file
    dest.parent.mkdir(parents=True,exist_ok=True)
    native.save(dest.with_stem(dest.stem+'@2x'),compress_level=4)
    if small is None:small=native.resize((native.width//2,native.height//2),LANCZOS)
    small.save(dest,compress_level=4)


def pair_row(folder, row, r, value):
    row.update(zip(('x','y','w','h'),map(int,r)))
    write_pair(folder,row['file'],value)
    return row


def remove_vehicle_weather(vehicles):
    for model in vehicles.values():
        for direction in model.values():
            for state in (direction,direction.get('door_open',{})):
                for key in ('roof_rain','spray','wake'):state.pop(key,None)


def staged_items():
    from winter_fix_pack26 import apply
    m=load(ART/'out10t/manifest.json')
    m.update(weather='snow',asset_pack_revision='christmas26-approved08',render_device='RunPod Cycles OptiX',
             notes='WINTER.md',full_composition='Native winter phase zero plus the registered independent layers.')
    m['brief104']['layer_packs'].update(marquee='out10xm',leader='out10xl')
    m['brief104']['page_must']=['Use brief104.layer_packs and xmas.items_pack. Use this pack for all four mist maps.',
        'Draw falling snow, all visitors and gifts in the page. Draw the registered tree and festoon as independent layers.']
    for key in ('umbrella','umbrella_contract','tyre_spray','tyre_spray_contract','shelter_drip','shelter_drip_contract',
                'puddle_splash','rain_fg','rain_production_contract'):
        m.pop(key,None)
    remove_vehicle_weather(m['vehicles'])
    m['cloud_contract'].pop('rain',None)
    m['cloud_contract'].update(approved_draft='christmas revision 08',samples_min=32,
        background_plate='Per-channel temporal minimum including the independent emission-off exposure.')
    m['items'].update(load(ART/'xmas/canary/items.json'))
    festoon=load(ART/'xmas/fixes05/new-layers.json')[0]
    tree=load(ART/'xmas/fixes07/layer.json')
    m['render_layers'].extend([tree.copy(),festoon])
    m=apply(m,fixes07=True)
    for key in ('file','file_2x'):
        shutil.copyfile(ART/'xmas/fixes08'/tree[key],MAIN/tree[key])
    write_pair(MAIN,festoon['file'],read(ART/'xmas/fixes05/christmas_festoon.png','RGBA'))
    for spec in load(ART/'xmas/canary/items.json').values():
        for key in ('file','file_2x'):shutil.copyfile(ART/'out10x'/spec[key],MAIN/spec[key])
    return m


def start():
    # Keep the 08 review inputs intact until all four staged packs pass read-back.
    for winter,old in PACKS.items():
        dest=STAGE/winter;src=ART/old
        if winter=='out10xm':
            dest.mkdir(parents=True,exist_ok=True)
        else:
            shutil.copytree(src,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns(
                'checksums.json','validation.json','.cloud-build.json','umbrella','tyre_spray','rain',
                'rain_fg.webm','splash.png','splash@2x.png'))
    m=staged_items()
    save(WORK/'runtime-template.json',m)
    (MAIN/'WINTER.md').write_text('Christmas lobby, approved revision 08. See manifest.json for the native layer, animation, weather, TV and walker contracts.\n',encoding='utf-8')
    return m


def static_sheets(m, corrected=None):
    if corrected is None:
        from winter_receiver26 import corrected
    doors=m['door_anims']+[m['restroom']['door_anim']]+[s['door_anim'] for s in m['restroom']['stalls']]
    order=[min(i,15-i,5) for i in range(16)]
    report={}
    for row in doors:
        r=rect(row);w,h=r[2:]
        poses=[corrected(native_crop(RAW/(row['id']+'-%02d.png'%i),r),r,review08=True) for i in range(6)]
        if any(im.size!=(2*w,2*h) for im in poses):raise ValueError(row['id'])
        if len({hashlib.sha256(im.tobytes()).digest() for im in poses})!=6:raise ValueError('Missing motion '+row['id'])
        reference=poses[0];frames=[]
        # Preserve visibility through the unchanged part of a moving door rectangle.
        # Changed pixels fully replace the closed view. This also cuts open-door reveals.
        old=read(ART/'out10t'/row['file_2x'],'RGBA').getchannel('A')
        for k,im in enumerate(poses):
            a=np.asarray(im);b=np.asarray(reference)
            change=np.abs(a.astype(np.int16)-b).max(2)
            alpha=np.where(change>1,255,0).astype(np.uint8)
            if k:
                cell=old.crop(((k%4)*2*w,(k//4)*2*h,((k%4)+1)*2*w,((k//4)+1)*2*h))
                alpha=np.maximum(alpha,np.asarray(cell))
            cell_pixels=np.dstack((a,alpha))
            cell_pixels[alpha==0,:3]=0
            frames.append(Image.fromarray(cell_pixels))
        sheets=[]
        for scale in (2,1):
            sheet=Image.new('RGBA',(4*w*scale,4*h*scale))
            for i,k in enumerate(order):
                tile=frames[k] if scale==2 else frames[k].resize((w,h),LANCZOS)
                sheet.paste(tile,((i%4)*w*scale,(i//4)*h*scale))
            sheets.append(sheet)
        write_pair(MAIN,row['file'],*sheets)
        verify=read(MAIN/row['file_2x'],'RGBA')
        cells=[verify.crop(((i%4)*2*w,(i//4)*2*h,((i%4)+1)*2*w,((i//4)+1)*2*h)) for i in range(16)]
        hashes=[hashlib.sha256(c.tobytes()).hexdigest() for c in cells]
        if hashes!=hashes[::-1] or len(set(hashes))!=6 or cells[0].getchannel('A').getbbox():
            raise ValueError('Door playback '+row['id'])
        report[row['id']]=dict(poses=6,frames=16,fps=row['fps'],closed_return=True,transparent_endpoints=True)
    for key,row in m['wc_indicator'].items():
        r=rect(row);native=corrected(native_crop(RAW/('wc-'+key+'.png'),r),r,review08=True)
        coverage=read(ART/'out10t'/row['file_2x'],'RGBA').getchannel('A')
        native.putalpha(coverage);write_pair(MAIN,row['file'],native)
    for row in m['street_states']['overlays']:
        r=rect(row);name=row['name']
        lit=np.asarray(corrected(native_crop(RAW/(name+'-base.png'),r),r,review08=True))
        alt=np.asarray(corrected(native_crop(RAW/(name+'.png'),r),r,review08=True))
        ch=np.abs(lit.astype(np.int16)-alt).max(2)
        if ch.max()<5:raise ValueError('Street alternate did not change '+name)
        # Native geometry is identical outside the switch. Transparent unchanged
        # pixels keep moving light and snow visible through the enclosing rectangle.
        alpha=np.uint8(np.where(ch>1,255,0))
        if row.get('blend')=='plus-lighter':
            additive=np.maximum(0,alt.astype(np.int16)-lit).astype(np.uint8)
            alt=additive
        overlay=np.dstack((alt,alpha));overlay[alpha==0,:3]=0
        write_pair(MAIN,row['file'],overlay)
        row['changed_px_1x']=int((ch>4).sum()//4);row['largest_change']=int(ch.max())
        report[name]=dict(maximum=int(ch.max()),changed_native_pixels=int((ch>4).sum()))
    for name in ('catch','height','rim','light'):
        for tag in ('','@2x'):
            f=name+tag+'.png';im=Image.open(RAW/'mist'/f)
            if im.size!=((3840,2160) if tag else STAGE_SIZE) or not im.getbbox():raise ValueError(f)
            im.close();shutil.copyfile(RAW/'mist'/f,MAIN/f)
    floor=read(RAW/'lights/floorlight.png','RGBA')
    write_pair(MAIN,'light_floor.png',floor)
    pixels=np.asarray(floor);visible=pixels[:,:,3]>127
    rgb=pixels[:,:,:3][visible]
    if not len(rgb):raise ValueError('Empty floor lighting pass')
    m['scene_light'].update(mean_rgb=np.round(rgb.mean(0),2).tolist(),p99_luma=float(np.percentile(rgb@np.array([.2126,.7152,.0722]),99)))
    for name in ('soda','soda-alternate','nachos','nachos-alternate'):
        r=tuple(load(ITEMS/'manifest.json')['layers'][name]['rect'])
        write_pair(ITEMS,name+'.png',native_crop(RAW/(name+'.png'),r,'RGBA'))
    for name in ('soda','nachos'):
        before=np.asarray(read(ITEMS/(name+'@2x.png'),'RGBA'))
        after=np.asarray(read(ITEMS/(name+'-alternate@2x.png'),'RGBA'))
        switched=((np.abs(before[:,:,:3].astype(np.int16)-after[:,:,:3]).max(2)>4)&(before[:,:,3]>120)).sum()
        if switched<1:raise ValueError(name+' board did not change')
        report[name+'_menu']=dict(visible_switched_native_pixels=int(switched))
    wc={key:read(MAIN/row['file_2x'],'RGBA') for key,row in m['wc_indicator'].items()}
    if hashlib.sha256(wc['vacant'].tobytes()).digest()==hashlib.sha256(wc['occupied'].tobytes()).digest():
        raise ValueError('WC states are identical')
    report['wc_indicator']=dict(states=['vacant','occupied'],distinct=True)
    leader=load(ART/'out10xl/leader.json')
    write_pair(LEADER,leader['render_layers'][0]['file'],native_crop(RAW/'leader.png',rect(leader['render_layers'][0]),'RGBA'))
    save(LEADER/'leader.json',leader)
    save(WORK/'state-verification.json',report)


if __name__=='__main__':start()
