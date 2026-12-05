"""Assemble draft 16 using draft 15's theater geometry, native door poses and new fir depth."""
import hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageChops
from winter_finish26 import auditorium

ART=Path(__file__).resolve().parent
QA=ART/'qa11'
WORK=ART/'xmas'/'canary'/'aud'
HASHES={}

def new(path):return path.replace('draft15','draft16').replace('draft_15','draft_16')
def write(rel,img):
    p=QA/rel
    if not ('draft16' in rel or 'draft_16' in rel):raise ValueError(rel)
    p.parent.mkdir(parents=True,exist_ok=True)
    img.save(p,compress_level=4)
    HASHES[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
    with Image.open(p) as read:
        if read.size!=img.size:raise ValueError(rel)
        if img.mode=='RGBA' and ImageChops.difference(read.getchannel('A'),img.getchannel('A')).getbbox():raise ValueError(rel)
def scaled(box,s):return tuple(v*s for v in box)
def box(x,y,w,h):return x,y,x+w,y+h

def pack():
    layout=json.loads((QA/'cinema_layout_15.json').read_bytes());p=layout['page_layers']
    mat=np.load(WORK/'depth.npz');alph=Image.fromarray(mat['coverage'])
    levels=mat['band']
    slate={}
    for state,role in [('up',p),('down',p['dim'])]:
        suffix='' if state=='up' else '_dim'
        plates={}
        for scale,key in [(2,'image_2x'),(1,'image')]:
            rel=new(role[key]); dst=QA/rel
            src=WORK/f'aud-{state}.png'
            if scale==1:
                src=WORK/f'small-{state}.png'
                plates[2].resize((1920,1080),Image.Resampling.BOX).save(src)
            slate[state+str(scale)]=auditorium(state,src,dst)
            HASHES[rel]=hashlib.sha256(dst.read_bytes()).hexdigest();role[key]=rel
            with Image.open(dst) as im:plates[scale]=im.copy()
        for scale,field in [(1,'file'),(2,'file_2x')]:
            plate=plates[scale];cover=alph.resize(plate.size,Image.Resampling.BOX)
            for layer in role['slices']:
                for part in (layer,*layer['pieces']):
                    old=part[field]
                    frame=scaled(box(*(part[k] for k in ('x','y','w','h'))),scale)
                    with Image.open(QA/old) as im:mask=im.getchannel('A')
                    crop=plate.crop(frame).convert('RGBA')
                    assert mask.size==crop.size
                    mask=ImageChops.multiply(mask,ImageChops.invert(cover.crop(frame)))
                    crop.putalpha(mask);part[field]=new(old);write(part[field],crop)
            door=p['entrance_door']
            bounds=scaled(box(*(door[k] for k in ('x','y','frame_width','frame_height'))),scale)
            closed=plate.crop(bounds)
            poses=[closed]+[Image.open(WORK/f'aud-{state}-pose{i}.png').convert('RGB').resize(closed.size,Image.Resampling.BOX) for i in range(1,6)]
            owner,move=(door,field) if state=='up' else (role,'door_'+field)
            old=owner[move]
            with Image.open(QA/old) as prior:mask=prior.getchannel('A')
            sheet=Image.new('RGBA',mask.size)
            for i in range(16):sheet.paste(poses[min(i,15-i,5)],((i%4)*closed.width,(i//4)*closed.height))
            sheet.putalpha(mask);owner[move]=new(old);write(owner[move],sheet)
            owner,cut=(door['static_slice_cutout'],field) if state=='up' else (role,'door_static_cutout_'+field)
            old=owner[cut];owner[cut]=new(old)
            data=(QA/old).read_bytes();(QA/owner[cut]).write_bytes(data);HASHES[owner[cut]]=hashlib.sha256(data).hexdigest()
        # Film and seat masks stay registered; independent new meshes use the same physical depth formula.
        for band in np.unique(levels[mat['coverage']>0]):
            b=int(band);a2=Image.fromarray(np.where(levels==b,mat['coverage'],0).astype('uint8'))
            bounds=a2.getbbox()
            x,y=bounds[0]//2,bounds[1]//2
            r,t=(bounds[2]+1)//2,(bounds[3]+1)//2
            row={'name':f'christmas_{b:03d}','x':x,'y':y,'w':r-x,'h':t-y,'z_index':1000+25*b,'key_min':b/4,'key_max':(b+1)/4}
            for scale,field,tag in [(1,'file',''),(2,'file_2x','@2x')]:
                area=scaled((x,y,r,t),scale)
                crop=plates[scale].crop(area)
                alpha=a2.crop(scaled((x,y,r,t),2)).resize(crop.size,Image.Resampling.BOX)
                crop.putalpha(alpha)
                row[field]=f'draft16{suffix}/slices/christmas_{b:03d}{tag}.png';write(row[field],crop)
            role['slices'].append(row)
        role['slices'].sort(key=lambda s:s['z_index'])
        for key in ('slices_dir','slices_dir_2x'):
            if key in role:role[key]=new(role[key])
    for key in layout:
        if key!='page_layers':assert layout[key]==json.loads((QA/'cinema_layout_15.json').read_bytes())[key]
    assert [(s['name'],s['z_index']) for s in p['slices']]==[(s['name'],s['z_index']) for s in p['dim']['slices']]
    rel='cinema_layout_16.json';dest=QA/rel;temp=dest.with_suffix('.partial')
    temp.write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    HASHES[rel]=hashlib.sha256(temp.read_bytes()).hexdigest()
    for path,sha in HASHES.items():
        check=temp if path==rel else QA/path
        if hashlib.sha256(check.read_bytes()).hexdigest()!=sha:raise ValueError(path)
    (QA/'draft16-checksums.json').write_text(json.dumps(HASHES,sort_keys=True,indent=2))
    temp.replace(dest)
    (WORK/'verified.json').write_text(json.dumps({'files':len(HASHES),'mattes':slate,'layers_each':len(p['slices']),'seats':layout['total_seats']},indent=2))
    print(len(HASHES),'verified',slate)

if __name__=='__main__':pack()
