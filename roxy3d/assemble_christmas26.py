"""Assemble the Stage 2a stills and three-panel review sheets from the local renders."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ART=Path(__file__).resolve().parent
OUT=ART/'xmas'
INPUT=ART.parents[1]/'standby/roxy3d'
TEMP=OUT/'a26'
LANCZOS=Image.Resampling.LANCZOS
BG=(25,23,29)
KEYS={'cashier':'Counter staff Santa hat','usher':'Usher Santa hat','janny':'Janny Santa hat',
      'cocoa':'Paper cocoa cup','gift':'Wrapped gift','yule':'Back-bar CRT','leader':'Dear Leader',
      'soda':'SODA readerboard','nachos':'NACHOS readerboard'}


def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),size)


def center_fit(dst,im,box,trim=False):
    im=im.convert('RGBA')
    if trim:
        solid=im.getchannel('A').point(lambda a:255 if a>112 else 0).getbbox()
        if solid:
            im=im.crop(solid)
    x,y,w,h=box
    ratio=min(w/im.width,h/im.height)
    im=im.resize((max(1,round(im.width*ratio)),max(1,round(im.height*ratio))),LANCZOS)
    dst.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2),im)


def weather(raw):
    # One deterministic steady-snow frame using the QA shader's hash, cell sizes, rates and radii.
    # The protected hull also covers the front glass in this static review frame.
    w,h=1920,1080
    yy,xx=np.mgrid[:h,:w].astype(np.float32)+.5
    def fract(x):
        return x-np.floor(x)
    def hsh(x,y):
        x,y=fract(x*123.34),fract(y*456.21)
        plus=x*(x+45.32)+y*(y+45.32)
        return fract((x+plus)*(y+plus))
    def flakes(cs,speed,drift,size,prob,seed,offset=0):
        px=xx+offset+.26*speed*drift
        py=yy+offset-.26*speed
        ix,iy=np.floor(px/cs)+seed,np.floor(py/cs)+seed
        def r(n):
            return hsh(ix+n,iy+n)
        phase=r(3.9)*math.tau
        cx=(.32+.36*r(1.3)+np.sin(.7+.8*r(5.1)+phase)*.14)*cs
        cy=(.32+.36*r(2.7)+np.cos(.5+.6*r(6.3)+phase)*.05)*cs
        dist=np.hypot(px%cs-cx,py%cs-cy)
        rad=size*(.65+.70*r(4.2))
        f=np.clip((rad-dist)/(.75*rad),0,1)
        return (r(0)<=prob)*f*f*(3-2*f)*(.55+.45*r(9))
    amp=.5*flakes(9,175,.22,.95,.42,1)+.75*flakes(15,235,.28,1.35,.45,2,3)+.3325*flakes(36,330,.34,2.5,.42,3)
    mask=Image.new('L',(w,h),255)
    draw=ImageDraw.Draw(mask)
    def proj(u,v,z):
        return (900+60*(u-v),350+30*(u+v)-z)
    for u0,v0,u1,v1,z in [(0,0,13,9.05,170),(7.2,9,11.8,10.2,224.5),(-.17,9.08,2.90,10.21,102)]:
        draw.polygon([proj(u0,v0,z),proj(u1,v0,z),proj(u1,v1,z),proj(u1,v1,0),
                      proj(u0,v1,0),proj(u0,v1,z)],fill=0)
    strip=Image.new('L',(w,h))
    ImageDraw.Draw(strip).polygon([proj(13,-.6,170),proj(15.6,-.6,170),proj(15.6,-.6,0),
                                   proj(15.6,9.05,0),proj(13,9.05,0),proj(13,9.05,170)],fill=255)
    height=np.asarray(Image.open(ART/'out10t/height.png').convert('L'))
    amp*=np.asarray(mask)/255*((np.asarray(strip)==0)|(height>=60))
    light=Image.open(ART/'out10t/light.png').convert('RGB')
    blurred=np.asarray(light.filter(ImageFilter.GaussianBlur(12)))/255
    catches=np.asarray(Image.open(ART/'out10t/catch.png').convert('L').filter(ImageFilter.GaussianBlur(12)))/255
    air=blurred/np.maximum(.04,catches[:,:,None])
    tint=np.array([.78,.82,.9])*.34+1.6*air
    overlay=Image.fromarray(np.uint8(np.clip(amp[:,:,None]*tint*255,0,255))).resize(raw.size,LANCZOS)
    return ImageChops.add(raw.convert('RGB'),overlay)


def rooms():
    today=Image.open(INPUT/'qa10/draft37-gamer-lobby.png').convert('RGB')
    raw=Image.open(OUT/'styled-lobby01.png')
    final=weather(raw)
    final.save(OUT/'draft-lobby01.png')
    sheet('lobby','Lobby',today,Image.open(OUT/'concept-lobby01.png'),final,True)
    layout=json.loads((INPUT/'qa11/cinema_layout_15.json').read_bytes())['screen']['corners_1920x1080']
    mask=Image.new('L',(1920,1080))
    ImageDraw.Draw(mask).polygon([tuple(layout[k]) for k in ['TL','TR','BR','BL']],fill=255)
    for state in ['up','down']:
        today=Image.open(INPUT/f'aud-moody/cinema_moody_{state}04.png').convert('RGB')
        result=Image.open(OUT/f'styled-aud-{state}01.png').convert('RGB')
        result.paste(today,(0,0),mask)
        assert not ImageChops.multiply(ImageChops.difference(today,result).convert('L'),mask).getbbox()
        result.save(OUT/f'draft-aud-{state}01.png')
        sheet('aud-'+state,'Auditorium   /   Lights '+state,today,Image.open(OUT/f'concept-{state}01.png'),result,True)


def sheet(key,title,today,concept,render,room=False,caption=None):
    width=1280 if room else 640
    height=720 if room else 416
    head=150 if room else 91
    gap=8 if room else 5
    canvas=Image.new('RGB',(3*width+2*gap,head+height+(100 if caption else 0)),BG)
    draw=ImageDraw.Draw(canvas)
    for i,(label,im) in enumerate(zip(['1. Today','2. ImageGen draft','3. Blender render'],[today,concept,render])):
        x=i*(width+gap)
        draw.text((x+15,3),title,font=font(43 if room else 25),fill='#d4bec0')
        draw.text((x+12,49 if room else 28),label,font=font(76 if room else 44,True),fill='white')
        if im is None:
            draw.text((x+width//2,head+height//2),'New',font=font(53,True),fill='white',anchor='mm')
        else:
            margin=0 if room else 18
            center_fit(canvas,im,(x+margin,head+margin,width-2*margin,height-2*margin),not room)
    if caption:
        draw.text((16,head+height+14),caption,font=font(41,True),fill='#fff4dc')
    canvas.save(OUT/f'compare-{key}01.jpg',quality=95,subsampling=0)


def pair(ims):
    board=Image.new('RGBA',(640,430))
    for i,im in enumerate(ims):
        center_fit(board,im,(30,i*215,580,207),True)
    return board


def items():
    data=json.loads((TEMP/'items-camera.json').read_bytes())
    atlas=Image.open(TEMP/'items-camera.png').convert('RGBA')
    x,y,r,b=data['rect']
    k=data['scale']
    assert atlas.size==((r-x)*k,(b-y)*k)
    renders={}
    for key,(a,b,c,d) in data['boxes'].items():
        sprite=atlas.crop(((a-x)*k,(b-y)*k,(c-x)*k,(d-y)*k))
        box=sprite.getchannel('A').point(lambda a:255 if a>12 else 0).getbbox()
        assert box,key
        sprite=sprite.crop(box)
        sprite.save(OUT/f'item-{key}01.png')
        renders[key]=sprite
    current={key:Image.open(ART/f'out10t/items/{file}@2x.png') for key,file in
             [('cashier','cap_cashier'),('usher','cap_usher'),('cocoa','soda')]}
    current['leader']=Image.open(ART/'out10tl/leader_body@2x.png')
    current['janny']=Image.open(ART.parent/'assets/cpMOP.webp').convert('RGBA')
    current['yule']=Image.frombytes('RGBA',(400,288),(INPUT/'props/tv_sample91.bgra').read_bytes(),'raw','BGRA')
    # Use the registered CRT opening for today's sample and for the concept comparison.
    def screen_picture(im):
        tile=im.convert('RGBA').resize((300,265),LANCZOS)
        return tile.transform((300,415),Image.Transform.AFFINE,(1,0,0,-.5,1,0),Image.Resampling.BICUBIC)
    current['yule']=screen_picture(current['yule'])
    janny=current['janny'].copy()
    hat=renders['janny'].copy()
    hat=hat.resize((29, min(20,round(29*hat.height/hat.width))),LANCZOS)
    janny.alpha_composite(hat,(72-round(hat.width*.43),23-hat.height))
    janny.save(OUT/'item-janny-fitted01.png')
    renders['janny']=janny
    for key,title in KEYS.items():
        concept=Image.open(OUT/f'concept-{key}01.png')
        caption=None
        if key in ['soda','nachos']:
            current[key]=pair([Image.open(ART/f'out10titems/{key}{suffix}@2x.png') for suffix in ['','-alternate']])
            renders[key]=pair([renders[key],renders[key+'-alt']])
            caption=('EGGNOG SLOP  $2.75     /     CODE DESTINY: 0% OFF' if key=='soda'
                     else 'HOT COCOA  $3.25     /     NOTHINGBURGER STOCKING')
        if key=='yule':
            concept=screen_picture(concept)
        if key=='gift':
            both=Image.new('RGBA',(640,416))
            center_fit(both,renders['gift'],(5,35,300,300),True)
            ground=Image.open(OUT/'draft-lobby01.png').crop((806,573,866,642))
            center_fit(both,ground,(330,10,295,345))
            d=ImageDraw.Draw(both)
            for x,label in [(155,'Carried'),(478,'Under the tree')]:
                d.text((x,361),label,anchor='mt',font=font(31,True),fill='white')
            renders[key]=both
        sheet('item-'+key,title,current.get(key),concept,renders[key],caption=caption)


if __name__=='__main__':
    rooms()
    items()
