"""Reduce the approved five-times-camera sprite exposures and measure cpMOP's head track."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageSequence

ART=Path(__file__).resolve().parent

def heads():
    frames=[np.asarray(frame.convert('RGBA')).copy() for frame in ImageSequence.Iterator(Image.open(ART.parent/'assets/cpMOP.webp'))]
    # The white eye panel with two black eyes is rigid. Exclude the mop handle and the orange beak.
    template=frames[0][22:31,63:81,:3].astype(float)
    shifts=[]
    for f in frames:
        scores=[]
        for dy in range(-4,5):
            for dx in range(-6,7):
                region=f[22+dy:31+dy,63+dx:81+dx,:3].astype(float)
                errors=np.abs(region-template).mean(2).ravel()
                scores.append((np.mean(np.sort(errors)[:115])+.002*(dx*dx+dy*dy),dx,dy))
        _,dx,dy=min(scores)
        shifts.append([72+dx,24+dy])
    return shifts

def sprites():
    dst=ART/'out10x'/'items'
    dst.mkdir(parents=True,exist_ok=True)
    records={}; track=heads()
    for name,key in [('cashier','cap_santa'),('usher','cap_santa_usher'),('janny','janny_hat'),
                     ('cocoa','cocoa'),('gift','gift'),('gift_floor','gift_floor')]:
        im=Image.open(ART/f'xmas/item-{name}03.png').convert('RGBA')
        w=34 if name=='janny' else round(im.width/5)
        h=round(w*im.height/im.width)
        anchor=[round(w*(.41 if name=='janny' else .50)),h if name=='janny' else h-1]
        entry=dict(file=f'items/{key}.png',file_2x=f'items/{key}@2x.png',w=w,h=h,anchor=anchor)
        for scale in [1,2]:
            target=ART/'out10x'/entry['file' if scale==1 else 'file_2x']
            reduced=im.convert('RGBa').resize((w*scale,h*scale),Image.Resampling.LANCZOS).convert('RGBA')
            arr=np.array(reduced);arr[arr[:,:,3]==0]=0
            Image.fromarray(arr).save(target)
            assert np.array_equal(np.asarray(Image.open(target)),arr)
        if name=='janny':
            entry['head']=track[0]
            if any(np.linalg.norm(np.array(p)-track[0])>2 for p in track):entry['head_frames']=track
        records[key]=entry
    work=ART/'xmas'/'canary'
    (work/'items.json').write_text(json.dumps(records,indent=2))
    (work/'head-track.json').write_text(json.dumps(track))
    print('15-frame head track:',track)

if __name__=='__main__':sprites()
