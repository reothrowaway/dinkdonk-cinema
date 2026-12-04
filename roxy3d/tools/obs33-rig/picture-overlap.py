"""Compare the common area of the two live close-ups at their native sampling scale."""
from pathlib import Path
import json
import re
import numpy as np
from PIL import Image,ImageDraw

out=Path(__file__).resolve().parent
sheet=Image.new("RGB",(1024,624),(20,20,20))
draw=ImageDraw.Draw(sheet)
for row,room in enumerate(("lobby","auditorium")):
    views=[]
    cams=[]
    for arm in ("32","33"):
        folder=out/("pictures-"+arm)
        views.append(Image.open(folder/(room+"-close-a.jpg")).convert("RGB"))
        cam=json.loads((folder/"observations.json").read_text())["meta"][room+"-close-a"]["cam"]
        cams.append([float(n) for n in re.findall(r"-?\d+(?:\.\d+)?",cam)])
    a,b=cams
    assert abs(a[2]-b[2])<0.005
    # Find the shift using static high-contrast architecture in the two program images.
    planes=[]
    for view in views:
        gray=np.asarray(view.convert("L").resize((480,270)),dtype=float)
        planes.append(np.maximum(abs(np.gradient(gray,axis=0)),abs(np.gradient(gray,axis=1))))
    scores=[]
    centered=[plane-plane.mean() for plane in planes]
    shape=(540,960)
    spectra=[np.fft.rfft2(p,s=shape,axes=(0,1)) for p in centered]
    corrmap=np.fft.irfft2(spectra[1]*spectra[0].conj(),s=shape,axes=(0,1))
    for pair in np.argpartition(corrmap.ravel(),-120)[-120:]:
        dy,dx=map(int,np.unravel_index(pair,shape))
        if dx>480:dx-=960
        if dy>270:dy-=540
        x,y=max(0,-dx),max(0,-dy)
        w,h=480-abs(dx),270-abs(dy)
        if min(w,h)<50:continue
        p=planes[0][y:y+h,x:x+w].flatten()
        q=planes[1][y+dy:y+h+dy,x+dx:x+w+dx].flatten()
        p-=p.mean();q-=q.mean()
        scores.append(((p*q).sum()/np.sqrt((p*p).sum()*(q*q).sum()),dx,dy))
    corr,dx,dy=max(scores);dx*=4;dy*=4
    assert corr>0.4,(room,corr,dx,dy)
    w,h=512,282
    x=max(0,-dx)+(1920-abs(dx)-w)//2
    y=max(0,-dy)+(1080-abs(dy)-h)//2
    for col,(im,ox,oy) in enumerate(((views[0],x,y),(views[1],x+dx,y+dy))):
        sheet.paste(im.crop((ox,oy,ox+w,oy+h)),(col*w,row*312))
        draw.text((col*w+4,row*312+h+3),"OBS "+("32","33")[col]+"   "+room+"   2.6x common area",fill="white")
    print(room,dx,dy,round(corr,3))
sheet.save(out/"compare-close-overlap.jpg",quality=95)
