import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

p=argparse.ArgumentParser()
p.add_argument('wide',type=Path);p.add_argument('close',type=Path);p.add_argument('output',type=Path)
p.add_argument('--program',action='store_true',help='Use the native 1080p OBS scene captures')
args=p.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',21)
width,height=340,210
margin=16
canvas=Image.new('RGB',(3*width+4*margin,2*(height+83)+16),'#181a20')
draw=ImageDraw.Draw(canvas)
report={}
for row,(name,root) in enumerate([('Wide',args.wide),('2.6x',args.close)]):
    prefix='program-' if args.program else ''
    imgs=[np.asarray(Image.open(root/(prefix+n+'.png')).convert('RGB')).astype('int16') for n in ('a','b','b-repeat','a-repeat')]
    a,b,bb,aa=imgs
    stable=(abs(a-aa).max(2)<=2)&(abs(b-bb).max(2)<=2)
    delta=np.minimum(abs(a-b),abs(aa-bb)).max(2)
    clear=(delta>8)&stable
    pose=json.loads((root/'pose.json').read_text())
    boxes=[]
    walker=np.zeros(stable.shape,dtype=bool)
    H,W=walker.shape
    scale=W/pose['original']['frame'][0]
    assert abs(scale-H/pose['original']['frame'][1])<.001
    for tag,x,y,w,h in pose['boxes']:
        x,y,w,h=(v*scale for v in (x,y,w,h))
        x1,y1,x2,y2=max(0,int(x)),max(0,int(y)),min(W,int(np.ceil(x+w))),min(H,int(np.ceil(y+h)))
        if x1>=x2 or y1>=y2:continue
        walker[y1:y2,x1:x2]=True
        if 'em' in tag and x2-x1>=15 and y2-y1>=15:
            boxes.append((int(clear[y1:y2,x1:x2].sum()),x1,y1,x2,y2))
    assert boxes
    _,left,top,right,bottom=max(boxes)
    x=max(0,min(W-width,(left+right-width)//2));y=max(0,min(H-height,(top+bottom-height)//2))
    roi=np.s_[y:y+height,x:x+width]
    d=np.minimum(255,abs(a[roi]-b[roi])*4).astype('uint8');d[~stable[roi]]=0
    top=row*(height+83)+margin
    surface='OBS output' if args.program else 'CEF source'
    draw.text((margin,top),f'{name}   ·   Native {surface} pixels at ({x}, {y})',font=title,fill='white')
    for col,(label,data) in enumerate([('A   Layered walkers',a[roi]),('B   Painted walkers',b[roi]),('Absolute difference ×4',d)]):
        xoff=margin+(width+margin)*col
        draw.text((xoff,top+32),label,font=font,fill='#d5d9de')
        canvas.paste(Image.fromarray(data.astype('uint8')),(xoff,top+59))
    report[name]={'size':[W,H],'pose':pose['original'],'imageFreeze':pose['imageFreeze'],'repeatStable':int(stable.sum()),
                  'changedOver8':int(clear.sum()),'walkerBoxesStable':int((stable&walker).sum()),
                  'walkerBoxesChangedOver8':int((clear&walker).sum()),'crop':[x,y,width,height],
                  'cropStable':int(stable[roi].sum()),'cropChangedOver8':int(clear[roi].sum()),
                  'cropMeanAbsChannelDeltaStable':float(abs(a[roi]-b[roi])[stable[roi]].mean()),
                  'maxStableChannelDelta':int(delta[stable].max())}
canvas.save(args.output/(prefix+'frozen-crops.png'))
(args.output/(prefix+'frozen-counts.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
if args.program:
    crop=report['Wide']['crop']
    bounds=(crop[0],crop[1],crop[0]+crop[2],crop[1]+crop[3])
    strip=Image.new('RGB',(4*(width+margin)+margin,height+57),'#181a20')
    labels=ImageDraw.Draw(strip)
    for i,(filename,caption) in enumerate((('a','A'),('b','B'),('b-repeat','B repeat'),('a-repeat','A repeat'))):
        x=margin+i*(width+margin)
        labels.text((x,8),caption,font=title,fill='white')
        with Image.open(args.wide/('program-'+filename+'.png')) as im:
            strip.paste(im.crop(bounds),(x,41))
    strip.save(args.output/'program-wide-repeats.png')
