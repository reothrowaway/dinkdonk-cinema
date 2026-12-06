"""Assemble the registered layout-A sprite contract and verify both asset resolutions."""
import json
import math
import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import winter09_contract as base

ART=Path(__file__).resolve().parent
OUT=ART/'xmas/rev09'
WORK=OUT/'layout09c'
FOOT=(10.,6.08)
read=base.read
write=base.write


def local(row):
    for k in ('file','file_2x'):
        row[k]='layout09c/'+row[k]
    return row


def slices(work=WORK,root=OUT,prefix='layout09c'):
    def registered(row):
        return {key:(prefix+'/'+val if key in ('file','file_2x') else val) for key,val in row.items()}
    base.OUT=work
    base.FOLD=work/'sprites'
    base.FOLD.mkdir(exist_ok=True)
    rects=read(work/'cutouts.json')
    result={}
    depth=np.zeros((1080,1920),dtype='<u2')
    for key,(x,y,w,h) in rects.items():
        hi=Image.open(work/(key+'.png')).convert('RGBA').crop((0,0,w*2,h*2))
        alpha=hi.getchannel('A')
        bounds=alpha.point(lambda a:255 if a>80 else 0).getbbox()
        assert bounds and all((bounds[0]>0,bounds[1]>0,bounds[2]<2*w,bounds[3]<2*h)),(key,bounds)
        row=dict(**registered(base.pair(key,hi)),x=x,y=y,w=w,h=h)
        if key=='xmas_tree':
            bands=base.split_tree(hi,(x,y,w,h),(14.,19.5),FOOT)
            row.update(z_index=1000+round(100*sum(FOOT)),front_cutouts=[registered(b) for b in bands])
            for scale,field in [(1,'file'),(2,'file_2x')]:
                acc=Image.new('RGBA',(w*scale,h*scale))
                for b in row['front_cutouts']:
                    im=Image.open(root/b[field]).convert('RGBA')
                    acc.alpha_composite(im,((b['x']-x)*scale,(b['y']-y)*scale))
                    if scale==1:
                        yy,xx=b['y'],b['x'];sub=depth[yy:yy+b['h'],xx:xx+b['w']]
                        sub[np.asarray(im.getchannel('A'))>96]=b['z_index']
                expected=np.asarray(Image.open(root/row[field]).convert('RGBA'));actual=np.asarray(acc)
                assert np.array_equal(expected[:,:,3],actual[:,:,3]) and np.array_equal(expected[expected[:,:,3]>0],actual[actual[:,:,3]>0])
        result[key]=row
    (work/'tree-z.bin').write_bytes(depth.tobytes())
    write(work/'registered.json',result)


def build():
    original=OUT/'sprite-contract09.json'
    if not original.exists():
        assert read(OUT/'sprite-contract.json')['xmas']['train']['path']['radius']==.435
        shutil.copyfile(OUT/'sprite-contract.json',original)
    c=read(original)
    base.OUT=WORK;base.FOLD=WORK/'sprites'
    cars={}
    for row in read(WORK/'train-atlases.json'):
        key=row['name'];w,h,cols=row['w'],row['h'],row['cols'];n=row['frames']
        a=Image.open(WORK/(key+'-atlas.png')).convert('RGBA')
        assert a.size==(2*cols*w,2*math.ceil(n/cols)*h)
        poses=[]
        for i in range(n):
            x=i%cols*2*w;y=i//cols*2*h
            cell=a.crop((x,y,x+2*w,y+2*h))
            box=cell.getchannel('A').getbbox()
            assert box and min(box[0],box[1],2*w-box[2],2*h-box[3])>0,(key,i,box)
            label=f'{key}-{i:02d}'
            pos=dict(**local(base.pair(label,cell)),w=w,h=h,anchor=row['anchor'],angle_deg=360*i/n)
            poses.append(pos);c['files'][label]=pos
        cars[key.split('-')[1]]=poses
    c['xmas']['train'].update(cars=cars,path={'center':[9.99,5.96],'radius':1.05,'height_px':2.87},
                              directions=96,start_angle_rad=-.53,direction=1,gap_tiles=.421,consist=['engine','coach','coach','caboose'])
    deer=dict(c['files']['reindeer'],file='deer09b/reindeer.png',file_2x='deer09b/reindeer-atlas.png')
    c['files']['reindeer']=deer;c['xmas']['roof']['reindeer']['sheet']=deer
    registered=read(WORK/'registered.json')
    routes=read(WORK/'routes.json')
    c['xmas']['tree'].update(routes['tree'],cutout=registered.pop('xmas_tree'))
    c['claw']=routes['claw']
    for label,row in registered.items():
        row['z_index']=c['occluders'][label]['z_index']
    c['occluders']=registered
    for row in list(c['files'].values())+list(registered.values())+[c['xmas']['tree']['cutout']]+c['xmas']['tree']['cutout']['front_cutouts']:
        for k in ('file','file_2x'):
            assert (OUT/row[k]).is_file(),row[k]
    write(OUT/'sprite-contract09c.json',c)
    shutil.copyfile(OUT/'sprite-contract09c.json',OUT/'sprite-contract.json')


if __name__=='__main__':
    if '--slices' in sys.argv:slices()
    else:build()
