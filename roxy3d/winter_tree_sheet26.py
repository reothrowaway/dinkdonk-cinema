"""Publish the full fir's registered alpha and the two requested review images."""
import hashlib,json
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageFont
import numpy as np
from winter_static26 import pair
ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'
OUT=ART/'xmas'/'tree04'
RECT=(1230,680,200,260)

def lamp_glow(full):
    # Optical bloom from the visible native glass and the modeled five-point star.
    # Restrict the source to bright opaque pixels inside the actual fir silhouette.
    a=np.asarray(full,dtype=float);alpha=a[:,:,3]/255
    r,g,b=a[:,:,:3].transpose(2,0,1)
    hot=np.clip((r-163)/76,0,1)*np.clip((g-108)/80,0,1)*alpha
    yy,xx=np.indices(hot.shape)
    topper=(yy<109)&(yy>62)&(xx>173)&(xx<230)
    hot=np.maximum(hot,np.where(topper,alpha*np.clip((r-127)/64,0,1),0))
    light=Image.fromarray(np.uint8(255*hot))
    core=np.asarray(light.filter(ImageFilter.GaussianBlur(1.65)),dtype=float)/255
    halo=np.asarray(light.filter(ImageFilter.GaussianBlur(4.2)),dtype=float)/255
    # Premultiplied RGB and transparent fringe for source-over in the page.
    strength=np.clip(.39*core+.25*halo,0,.60)
    out_a=alpha+(1-alpha)*strength
    base=a[:,:,:3]*alpha[:,:,None]
    add=strength[:,:,None]*np.array([255,175,63])
    rgb=(base+add)/np.maximum(out_a[:,:,None],1e-6)
    return Image.fromarray(np.uint8(np.dstack((rgb.clip(0,255),255*out_a)).round()))

def run():
    x,y,w,h=RECT
    full=Image.open(OUT/'native-fir.png').convert('RGBA')
    mask=Image.open(OUT/'tree-mask.png').convert('L').crop((x,y,x+w,y+h)).resize(full.size,Image.Resampling.NEAREST)
    full.putalpha(ImageChops.multiply(full.getchannel('A'),mask.filter(ImageFilter.MaxFilter(19))))
    full=lamp_glow(full)
    left,top,right,bottom=full.getchannel('A').point(lambda k:255 if k>3 else 0).getbbox()
    left,top,right,bottom=left//2,top//2,(right+1)//2,(bottom+1)//2
    crop=full.crop((left*2,top*2,right*2,bottom*2));crop.save(OUT/'cut.png')
    rect=(x+left,y+top,right-left,bottom-top)
    foot=json.loads((OUT/'clearance.json').read_bytes())['foot']
    name='christmas_tree'
    row={'name':name,'file':'slices/'+name+'.png','file_2x':'slices/'+name+'@2x.png',
         'x':rect[0],'y':rect[1],'w':rect[2],'h':rect[3],'z_index':1000+round(sum(foot)*100),'blend':'source-over'}
    old=json.loads((WORK/'new-layers.json').read_bytes())
    # Keep the accepted first-canary compact view for panel one after replacing its layer.
    previous=OUT/'previous-view.jpg'
    if not previous.exists():previous.write_bytes((WORK/'lobby-proposed-tree.jpg').read_bytes())
    layer_folder=ART/'out10x'/'slices';hashes=pair(OUT/'cut.png',layer_folder,name,rect)
    pending=WORK/'new-layers.partial';layers=[row if l['name']==name else l for l in old]
    pending.write_text(json.dumps(layers,indent=2));pending.replace(WORK/'new-layers.json')
    (OUT/'layer.json').write_text(json.dumps(row,indent=2))
    inventory=WORK/'staged-static-hashes.json';items=json.loads(inventory.read_bytes())
    for item in hashes:items['out10x/slices/'+item['file']]=item['sha256']
    inventory.write_text(json.dumps(items,indent=2))
    source=Image.open(WORK/'benchmark/registered-4k.png').convert('RGBA')
    for l in layers:
        plate=Image.open(ART/'out10x'/l['file_2x']).convert('RGBA')
        source.alpha_composite(plate,(l['x']*2,l['y']*2))
    final=source.resize((1280,720),Image.Resampling.LANCZOS).convert('RGB')
    final.save(OUT/'lobby-tree04.png')
    target=Image.open(ART/'xmas/concept-lobby03.png').convert('RGB').resize((1280,720),Image.Resampling.LANCZOS)
    # Equal-sized crops sampled directly from their 1280-wide frames.
    rects=[(770,443,1018,635),(735,438,983,630),(770,443,1018,635)]
    labels=['1. Today · compact canary','2. ImageGen · revision 03','3. Blender · full fir']
    panel=Image.new('RGB',(3*248+4*8,232),(22,24,28));draw=ImageDraw.Draw(panel)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
    for i,(pic,box,label) in enumerate(zip([Image.open(previous),target,final],rects,labels)):
        left=8+i*256;panel.paste(pic.crop(box),(left,32));draw.text((left,6),label,font=font,fill=(245,244,238))
    panel.save(OUT/'tree-comparison04.jpg',quality=97,subsampling=0)
    print(row)
if __name__=='__main__':run()
