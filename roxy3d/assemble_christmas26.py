"""Assemble the Stage 2a stills and three-panel review sheets from the local renders."""
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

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


def gift_preview(raw, floor_gift):
    """The page places these two sprites at load. Only review sheets include them."""
    preview=raw.convert('RGBA')
    s=raw.width/1920
    w=round(23*s)
    g=floor_gift.resize((w,round(w*floor_gift.height/floor_gift.width)),LANCZOS)
    for u,v in [(12.62,6.98),(12.84,6.92)]:
        x=round((900+60*(u-v))*s)
        y=round((350+30*(u+v))*s)
        preview.alpha_composite(g,(x-g.width//2,y-g.height+2))
    return preview


def rooms():
    today=Image.open(INPUT/'qa10/draft37-gamer-lobby.png').convert('RGB')
    raw=Image.open(OUT/'draft-lobby03.png')
    sheet('lobby','Lobby',today,Image.open(OUT/'concept-lobby03.png'),raw,True)
    layout=json.loads((INPUT/'qa11/cinema_layout_15.json').read_bytes())['screen']['corners_1920x1080']
    mask=Image.new('L',(1920,1080))
    ImageDraw.Draw(mask).polygon([tuple(layout[k]) for k in ['TL','TR','BR','BL']],fill=255)
    for state in ['up','down']:
        today=Image.open(INPUT/f'aud-moody/cinema_moody_{state}04.png').convert('RGB')
        raw=OUT/f'styled-aud-{state}03.png'
        draft=OUT/f'draft-aud-{state}03.png'
        result=Image.open(raw if raw.exists() else draft).convert('RGB')
        result.paste(today,(0,0),mask)
        assert not ImageChops.multiply(ImageChops.difference(today,result).convert('L'),mask).getbbox()
        if raw.exists():
            result.save(draft)
        sheet('aud-'+state,'Auditorium   /   Lights '+state,today,Image.open(OUT/f'concept-{state}03.png'),result,True)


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
    canvas.save(OUT/f'compare-{key}03.jpg',quality=95,subsampling=0)


def pair(ims):
    board=Image.new('RGBA',(640,430))
    for i,im in enumerate(ims):
        center_fit(board,im,(30,i*215,580,207),True)
    return board


def item_sprites():
    # The retained individual exposures also allow rebuilding sheets after scratch cleanup.
    if not (TEMP/'items-camera.png').exists() and not (TEMP/'items-camera.json').exists():
        return {key:Image.open(OUT/f'item-{key}03.png').convert('RGBA')
                for key in [*KEYS,'gift_floor','soda-alt','nachos-alt']}
    data=json.loads((TEMP/'items-camera.json').read_bytes())
    atlas=Image.open(TEMP/'items-camera.png').convert('RGBA')
    x,y,r,b=data['rect']
    k=data['scale']
    assert atlas.size==((r-x)*k,(b-y)*k)
    renders={}
    for key in [*KEYS,'gift_floor','soda-alt','nachos-alt']:
        if key not in data['boxes']:
            path=OUT/f'item-{key}03.png'
            if not path.exists():
                path.write_bytes((OUT/f'item-{key}02.png').read_bytes())
            renders[key]=Image.open(path).convert('RGBA')
    for key,(a,b,c,d) in data['boxes'].items():
        sprite=atlas.crop(((a-x)*k,(b-y)*k,(c-x)*k,(d-y)*k))
        box=sprite.getchannel('A').point(lambda a:255 if a>12 else 0).getbbox()
        assert box,key
        sprite=sprite.crop(box)
        sprite.save(OUT/f'item-{key}03.png')
        renders[key]=sprite
    return renders


def items():
    renders=item_sprites()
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
    hat=hat.resize((34, round(34*hat.height/hat.width)),LANCZOS)
    janny.alpha_composite(hat,(72-round(hat.width*.41),24-hat.height))
    janny.save(OUT/'item-janny-fitted03.png')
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
            ground=gift_preview(Image.open(OUT/'draft-lobby03.png'),renders['gift_floor']).crop((806,573,866,642))
            center_fit(both,ground,(330,10,295,345))
            d=ImageDraw.Draw(both)
            for x,label in [(155,'Carried'),(478,'Under the tree')]:
                d.text((x,361),label,anchor='mt',font=font(31,True),fill='white')
            renders[key]=both
        sheet('item-'+key,title,current.get(key),concept,renders[key],caption=caption)


if __name__=='__main__':
    items()
    rooms()
