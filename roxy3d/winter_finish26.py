"""Prepare neutral receiver paint and register the two approved auditorium mattes."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from measure_christmas26 import LOBBY
from winter_festoon26 import GLASS
import json

ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'

def paint():
    image=Image.open(ART/'xmas/concept-lobby03.png').convert('RGB')
    w,h=image.size
    rgb=np.array(image,dtype=np.float32)
    # Remove tiny hot lens cores from textile/wood/snow paint. The physical lenses own their color.
    red,green,blue=rgb.transpose(2,0,1)
    lum=rgb@np.array([.2126,.7152,.0722])
    mask=Image.new('L',(w,h))
    draw=ImageDraw.Draw(mask)
    warm=(red>166)&(green>102)&(red>1.17*blue)&(green>1.05*blue)
    maxima=np.asarray(Image.fromarray(lum.astype('uint8')).filter(ImageFilter.MaxFilter(5)))
    ys,xs=np.where(warm&(lum>=maxima))
    lamps=[]
    for i in np.argsort(-lum[ys,xs]):
        x,y=int(xs[i]),int(ys[i])
        if mask.getpixel((x,y)) or x<5 or y<5 or x>=w-5 or y>=h-5:continue
        patch=lum[y-4:y+5,x-4:x+5]
        if lum[y,x]-np.median(patch)<33:continue
        rad=min(3,max(1.05,np.sqrt(np.count_nonzero(patch>lum[y,x]-.5*(lum[y,x]-np.median(patch)))/np.pi)))
        draw.ellipse((x-rad-1,y-rad-1,x+rad+1,y+rad+1),fill=255)
        lamps.append([x*960/w,y*540/h,rad*960/w])
    (WORK/'lenses.json').write_text(json.dumps(lamps))
    # Protect the lettering printed on existing ads. The marquee faces are modeled independently.
    def poly_mask(polys):
        m=Image.new('L',(w,h))
        for poly in polys:
            ImageDraw.Draw(m).polygon([(x*w/960,y*h/540) for x,y in poly],fill=255)
        return np.asarray(m.filter(ImageFilter.GaussianBlur(1.3)),dtype=float)/255
    a=np.asarray(mask.filter(ImageFilter.GaussianBlur(.65)),dtype=float)[:,:,None]/255
    weights=255-np.asarray(mask)
    weighted=Image.fromarray((rgb*(weights[:,:,None]/255)).astype('uint8')).filter(ImageFilter.GaussianBlur(4))
    weight=np.asarray(Image.fromarray(weights).filter(ImageFilter.GaussianBlur(4)),dtype=float)
    rgb=rgb*(1-a)+(np.asarray(weighted,dtype=float)*255/np.maximum(weight[:,:,None],1))*a
    doors=poly_mask(LOBBY['doors'])
    rgb*=1+.04*doors[:,:,None]
    # Interpolate bare pavement across the whole old wire and lens, from the two
    # genuinely unlit edges. Sampling either side of an individual lens duplicated it.
    xs,ys=zip(*GLASS)
    last=min(w,int(xs[-1]*w/960))
    for x in range(last):
        y=np.interp(x*960/w,xs,ys)
        top=round((y-10)*h/540);bottom=round((y+6)*h/540)
        if top>=h-1:continue
        top=max(0,top);bottom=min(h-1,bottom)
        if bottom<=top:continue
        a=np.linspace(0,1,bottom-top+1)[:,None]
        rgb[top:bottom+1,x]=rgb[top,x]*(1-a)+rgb[bottom,x]*a
    Image.fromarray(rgb.clip(0,255).astype('uint8')).save(WORK/'neutral-paint.png')

def receiver_mask():
    # All page-controlled historic emitters and spills, registered in the same fixed camera.
    pack=ART/'out10t'
    base=json.loads((pack/'manifest.json').read_bytes())
    mask=Image.new('L',(1920,1080))
    def merge(im,x,y):
        bounds=(x,y,x+im.width,y+im.height)
        mask.paste(ImageChops.lighter(mask.crop(bounds),im),(x,y))
    for e in base['street_states']['overlays']:
        if e['kind'] in ('window','neon','door'):
            merge(Image.open(pack/e['file']).convert('RGBA').getchannel('A'),e['x'],e['y'])
    mq=ART/'out10tm'
    for entries,src in [(base['prop_loops'],pack),(json.loads((mq/'marquee.json').read_bytes())['prop_loops'],mq)]:
        for e in entries:
            im=Image.open(src/e['file']).convert('RGB');w,h=e['frame_width'],e['frame_height']
            pixels=np.asarray(im).max(2)
            union=pixels.reshape(e['rows'],h,e['columns'],w).max((0,2))
            merge(Image.fromarray((union>3).astype('uint8')*255),e['x'],e['y'])
    mask.filter(ImageFilter.MaxFilter(5)).save(WORK/'live-receiver-mask.png')

def auditorium(state,source,dest):
    suffix='' if state=='up' else '_dim'
    im=Image.open(source).convert('RGB')
    scale=im.width//1920
    assert im.size==(1920*scale,1080*scale) and scale in (1,2)
    tag='@2x' if scale==2 else ''
    stage=ART/'qa11'
    old=Image.open(stage/f'cinema_draft_15{suffix}{tag}.png').convert('RGB')
    # Exterior from the geometric depth buffer, intersected with the source slate.
    # This preserves boundary AA and excludes unowned pixels inside the theater.
    depth=np.asarray(Image.open(stage/f'cinema_draft_15_depth{tag}.png'))[:,:,:3]
    base=np.asarray(old)
    exterior=(depth.max(axis=2)==0)&(np.abs(base.astype('int16')-np.array(old.getpixel((0,0)))).max(2)<=8)
    room=Image.new('1',im.size)
    corners=json.loads((stage/'cinema_layout_15.json').read_bytes())['screen']['corners_1920x1080']
    ImageDraw.Draw(room).polygon([(scale*x,scale*y) for x,y in [corners[k] for k in ('TL','TR','BR','BL')]],fill=1)
    screen=np.asarray(room)
    arr=np.array(im)
    arr[exterior|screen]=base[exterior|screen]
    Image.fromarray(arr).save(dest)
    restored=np.asarray(Image.open(dest))
    assert np.array_equal(restored[screen|exterior],base[screen|exterior])
    return dict(slate_pixels=int(exterior.sum()),film_pixels=int(screen.sum()),max_difference=0)

if __name__=='__main__':
    WORK.mkdir(exist_ok=True)
    paint()
    receiver_mask()
    result={s:auditorium(s,ART/f'xmas/draft-aud-{s}03.png',WORK/f'aud-{s}.png') for s in ('up','down')}
    (WORK/'slate.json').write_text(json.dumps(result,indent=2))
    print(result)
