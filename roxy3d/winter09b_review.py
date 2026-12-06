"""Assemble the ungraded weather proof, changed sheets and measured layout choices."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from winter09_finish import flakes
from winter09_sheets import card,BOXES,font
from winter09_verify import color
from winter09b_layout import AUDIT,OUT


def layout_sketch():
    fit=json.loads((AUDIT/'fit.json').read_text())
    sheet=Image.new('RGB',(1080,490),'#202525')
    d=ImageDraw.Draw(sheet)
    d.text((20,13),'Tree and railway  /  floor plan',font=font(23,True),fill='#fff1db')
    d.text((20,46),'U increases right, V increases down. All panels use the same scale.',font=font(14),fill='#d1d8d6')
    captions=[('Current bench end','Existing rail misses the skirt.',
               'Only 0.174 m to the east wall.'),
              ('A   Move the full tree','Move the foot 2.80 m west.',
               '1.05 m rail radius; re-site walker marks.'),
              ('B   Compact the display','Center a smaller fir in the bay.',
               'Tuck four gifts within a 0.60 m skirt display.')]
    for i,(title,first,second) in enumerate(captions):
        start=i*354+12
        scale=70
        def pt(p):
            x,y=p
            return (start+12+(x-8.5)*scale,106+(y-4.50)*scale)
        def poly(points,fill):
            d.polygon([pt(p) for p in points],fill=fill)
        def box(rect,fill):
            d.rectangle([pt(rect[:2]),pt(rect[2:])],fill=fill)
        def dot(p,r,fill):
            x,y=pt(p)
            d.ellipse((x-r,y-r,x+r,y+r),fill=fill)
        def circle(p,r,col):
            x,y=p
            d.ellipse([pt((x-r,y-r)),pt((x+r,y+r))],outline=col,width=3)
        d.text((start+6,76),title,font=font(18,True),fill='#fff1dd')
        box((8.5,4.52,13,8.75),'#333737')
        d.line([pt((13,4.52)),pt((13,8.75))],fill='#fa8977',width=3)
        for label,rec in [('BENCH',fit['bench']),('CLAW',fit['claw'])]:
            box(rec,'#767f80')
            d.text(pt((rec[0]+.03,rec[1]+.01)),label,font=font(11,True),fill='white')
        way=[(11.47,7.30),(11.68,8.52),(12.32,8.50)]
        d.line([pt(p) for p in way],fill='#80d5ee',width=3)
        for p in way:dot(p,3,'#80d5ee')
        if i==2:
            display=(12.45,6.95)
            d.ellipse([pt((display[0]-.30,display[1]-.30)),pt((display[0]+.30,display[1]+.30))],fill='#388667')
            dot(display,3,'#eddbad')
            circle(display,.435,'#f9be5a')
        else:
            dx=-2.8 if i else 0
            def translated(shape):return [(u+dx,v) for u,v in shape]
            poly(translated(fit['skirt_hull']),'#388667')
            for g in fit['gift_hulls']:poly(translated(g),'#e99070')
            dot((12.8+dx,6.52),3,'#eddbad')
            circle((9.99,6.40) if i else (12.45,6.95),1.05 if i else .435,'#f9be5a')
        d.text((start+7,411),first,font=font(14,True),fill='#fff1db')
        d.text((start+7,431),second,font=font(13),fill='#d1d8d6')
    d.text((18,463),'Gold = rail centerline     Green = skirt / compact display     Coral = gifts     Blue = claw approach     Red = east wall',font=font(14),fill='#e8ddc8')
    sheet.save(OUT/'train-layout09b.png')


def roof_frames():
    folder=OUT/'deer09b'
    row=json.loads((folder/'cells.json').read_text())
    atlas=Image.open(folder/'reindeer-atlas.png').convert('RGBA')
    w,h=row['w'],row['h']
    assert atlas.size==(2*row['cols']*w,2*math.ceil(row['frames']/row['cols'])*h)
    digests=set()
    for i in range(row['frames']):
        x,y=i%row['cols']*2*w,i//row['cols']*2*h
        cell=atlas.crop((x,y,x+2*w,y+2*h))
        a=np.asarray(cell.getchannel('A'))
        assert a.max()>128 and not any(e.any() for e in (a[0],a[-1],a[:,0],a[:,-1]))
        digests.add(hashlib.sha256(cell.tobytes()).hexdigest())
    assert len(digests)==row['frames']
    atlas.resize((atlas.width//2,atlas.height//2),Image.Resampling.LANCZOS).save(folder/'reindeer.png')
    return len(digests)


def main():
    raw=Image.open(OUT/'beauty09b.png').convert('RGB')
    assert raw.size==(1280,720)
    incident=Image.open(OUT/'snow-light09b.png').convert('RGB').filter(ImageFilter.GaussianBlur(2))
    still=flakes(raw,light_image=incident)
    still.save(OUT/'lobby09b.png')
    assert np.array_equal(np.asarray(raw)[265:470,640:920],np.asarray(still)[265:470,640:920])
    card('lobby','Christmas lobby',(0,0,1280,720),still,'09b',False)
    for k in ('train','roof','baubles','stars','icicle'):
        title,box=BOXES[k]
        if k=='train':title='Tree, parcels and test rail'
        card(k,title,box,still,'09b',False)
    layout_sketch()
    poses=roof_frames()
    files=[*OUT.glob('compare-*09b.jpg'),OUT/'lobby09b.png',OUT/'beauty09b.png',OUT/'lobby09b.blend',
           OUT/'train-layout09b.png',OUT/'snow-light09b.png',OUT/'deer09b/reindeer.png',OUT/'deer09b/reindeer-atlas.png',
           AUDIT/'fit.json',AUDIT/'footprint.json',*(AUDIT.glob('**/routes.json'))]
    report={'color_raw':color(raw),'reindeer_poses':poses,'dry_room_identical':True,'sha256':{}}
    tree=Image.new('L',raw.size)
    ImageDraw.Draw(tree).polygon([(854,466),(868,486),(900,578),(899,590),(823,623),(806,606),(815,550)],fill=255)
    mask=np.asarray(tree)>0
    report['bright_warm_tree_pixels']={}
    for key,p in [('08',OUT.parent/'fixes08/lobby-fixes08.png'),('raw09',OUT/'beauty.png'),('raw09b',OUT/'beauty09b.png')]:
        rgb=np.asarray(Image.open(p).convert('RGB')).astype(float)[mask]
        hot=(rgb[:,0]>195)&(rgb[:,1]>115)&(rgb[:,0]>1.15*rgb[:,2])
        report['bright_warm_tree_pixels'][key]=int(hot.sum())
    for path in files:
        with path.open('rb') as f:report['sha256'][path.relative_to(OUT).as_posix()]=hashlib.file_digest(f,'sha256').hexdigest()
    (OUT/'verification09b.json').write_text(json.dumps(report,indent=2))
    print(report['color_raw'])


if __name__=='__main__':main()
