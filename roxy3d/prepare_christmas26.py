"""Remove decorations from the registered textile paint beneath the separate auditorium meshes."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT=Path(__file__).resolve().parent/'xmas'


def lobby_finishes():
    # Paint only real receivers in these registered portions of the architecture.
    mask=Image.new('L',(960,540))
    d=ImageDraw.Draw(mask)
    for poly in [
        [(0,111),(179,172),(177,283),(0,208)],              # left storefront glazing and masonry
        [(444,98),(843,294),(843,378),(444,170)],           # complete working-door and poster wall
        [(0,229),(602,525),(574,540),(0,272)],              # cinema-side walk
        [(0,371),(334,540),(269,540),(0,409)]]:            # opposite plowed edge
        d.polygon(poly,fill=255)
    mask.filter(ImageFilter.GaussianBlur(1.5)).save(OUT/'a26'/'lobby-finish03.png')


def fabric():
    mask=Image.new('L',(960,540))
    d=ImageDraw.Draw(mask)
    d.line([(126,246),(154,201),(179,225),(192,227),(207,218),(222,195),(233,166),
            (245,186),(265,195),(285,188),(305,169),(326,125),(342,149),(362,157),(380,147),
            (400,107),(418,113),(433,100),(450,77),(458,111),(464,161)],fill=255,width=20,joint='curve')
    for x,y in [(192,179),(273,145),(363,103)]:
        d.ellipse((x-19,y-22,x+19,y+23),fill=255)
        d.ellipse((x-12,y+7,x+12,y+39),fill=255)
    for x,y in [(154,198),(233,166),(326,125),(450,78)]:
        d.rectangle((x-12,y-11,x+12,y+23),fill=255)
    d.line([(469,184),(488,205),(510,220),(530,229),(543,225),(568,245),(582,250),(592,247),
            (612,266),(631,273),(643,270),(663,290),(681,298),(689,293),(712,317),(737,320),
            (751,344),(769,355)],fill=255,width=22,joint='curve')
    d.polygon([(773,376),(769,354),(786,290),(794,281),(803,302),(819,361),(818,376)],fill=255)
    d.ellipse((455,161,496,217),fill=255)
    d.ellipse((739,329,780,372),fill=255)
    d.ellipse((780,244,815,288),fill=255)
    for state in ['up','down']:
        target=Image.open(OUT/f'concept-{state}03.png').convert('RGB')
        holes=mask.resize(target.size,Image.Resampling.BILINEAR)
        known=255-np.asarray(holes)
        weighted=(np.asarray(target)*np.expand_dims(known/255,2)).astype('uint8')
        blend=np.asarray(holes,dtype=float)[:,:,None]/255
        weight=np.asarray(Image.fromarray(known).filter(ImageFilter.GaussianBlur(24)),dtype=float)
        color=np.asarray(Image.fromarray(weighted).filter(ImageFilter.GaussianBlur(24)),dtype=float)
        fill=np.minimum(255,color*255/np.maximum(weight[:,:,None],1))
        Image.fromarray((fill*blend+np.asarray(target)*(1-blend)).astype('uint8')).save(
            OUT/'a26'/f'fabric-{state}03.png')

    # Pinpoint the actual bulbs at stream size, then let Blender find their receiving boughs.
    night=np.array(Image.open(OUT/'concept-down03.png').convert('RGB').resize((960,540)),dtype=float)
    red,green,blue=night.transpose(2,0,1)
    bright=(red>155)&(green>65)&(red>1.10*blue)&(green>1.14*blue)
    tree=np.zeros_like(bright)
    tree[282:373,772:819]=True
    bright|=tree&(red>101)&(green>45)&(red>1.3*blue)&(green>1.25*blue)
    y,x=np.nonzero(bright)
    order=np.argsort(-(red[y,x]+green[y,x]*1.3))
    taken=np.zeros(bright.shape,bool)
    lamps=[]
    for i in order:
        px,py=int(x[i]),int(y[i])
        if taken[py,px]:
            continue
        area=(slice(max(0,py-2),py+3),slice(max(0,px-2),px+3))
        radius=min(2.2,max(.65,np.sqrt(bright[area].sum()/np.pi)))
        lamps.append([px+.5,py+.5,radius])
        taken[area]=True
    (OUT/'a26'/'bulbs03.json').write_text(json.dumps(lamps))


if __name__=='__main__':
    fabric()
    lobby_finishes()
