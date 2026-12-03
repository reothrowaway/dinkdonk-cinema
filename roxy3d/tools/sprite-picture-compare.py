from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
parser = argparse.ArgumentParser(description="Compare same-frame RGBA pairs from sprscenario --pictures.")
parser.add_argument("directory", type=Path)
out = parser.parse_args().directory
result={}
pairs={}
for name in ['wide','close','fade','popcorn','after-popcorn']:
    ref=Image.open(out/(name+'-ref.png')).convert('RGBA')
    fast=Image.open(out/(name+'-fast.png')).convert('RGBA')
    assert ref.size==fast.size
    a,b=np.asarray(ref),np.asarray(fast)
    assert a[:,:,3].mean()>100 and a[:,:,:3].std()>8
    delta=np.abs(a.astype(np.int16)-b).max(axis=2)
    mask=delta>8
    ys,xs=np.where(mask)
    box=None if not len(xs) else [int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
    result[name]={'size':list(ref.size),'any':int((delta>0).sum()),'over8':int(mask.sum()),'bbox':box,'maxDelta':int(delta.max())}
    pairs[name]=ref,fast
(out/'pixel-comparison.json').write_text(json.dumps(result,indent=2))
print(result)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
sheet=Image.new('RGB',(960,3*300+36),(23,25,29))
d=ImageDraw.Draw(sheet)
d.text((8,5),'A   Reference',font=font,fill='white')
d.text((488,5),'B   Cached sprite list',font=font,fill='white')
for i,name in enumerate(['wide','close','fade']):
    for j,img in enumerate(pairs[name]):
        sheet.paste(img.convert('RGB').resize((480,270),Image.Resampling.LANCZOS),(j*480,i*300+36))
    d.text((8,307+300*i),name.capitalize(),font=font,fill='white')
sheet.save(out/'room-comparison.jpg',quality=92)
diff=next((k for k in ['after-popcorn','popcorn','wide','close','fade'] if result[k]['bbox']),None)
if diff:
    b=result[diff]['bbox'];ref,fast=pairs[diff]
    b=(max(0,b[0]-25),max(0,b[1]-25),min(ref.width,b[2]+25),min(ref.height,b[3]+25))
    crop=ref.crop(b)
    factor=min(5,600/crop.width,400/crop.height)
    size=tuple(max(1,round(n*factor)) for n in crop.size)
    w=max(240,size[0]);pic=Image.new('RGB',(2*w,42+size[1]),(23,25,29));draw=ImageDraw.Draw(pic)
    for i,(name,im) in enumerate(zip(['A   Reference','B   Cached sprite list'],[ref,fast])):
        pic.paste(im.crop(b).convert('RGB').resize(size,Image.Resampling.NEAREST),(i*w,42))
        draw.text((i*w+6,5),name,font=font,fill='white')
    pic.save(out/'sprite-difference.png')
