"""Assemble the registered native review crops on the GPU pod, then compare at stream size."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
LANCZOS=getattr(Image,'Resampling',Image).LANCZOS
Y=np.array([.2126,.7152,.0722])
ROOF=(690,572,406,307);STREET=(0,488,692,592);SKIRT=(1231,905,94,42)

def prepare_inputs(art,folder):
    from winter_receiver26 import load_bias,review05_bias
    files={n:art/n for n in ('winter_tree06.py','winter_fixes07.py','winter_probe07.py','winter_fixes08.py','winter_review08.py')}
    latest=art/'xmas/fixes07';fix=art/'xmas/fixes05'
    files.update({'shelter-uv.npz':art/'xmas/fixes08/shelter-uv.npz','fir07.blend':latest/'pass4/result/fir06.blend','previous.png':latest/'lobby-fixes07.png',
        'tree-layer.png':latest/'christmas_tree@2x.png','tree-layer.json':latest/'layer.json',
        'tree-base.png':latest/'tree-base@2x.png','festoon.png':fix/'christmas_festoon.png'})
    layers=json.loads((fix/'new-layers.json').read_bytes())
    layer=next(r for r in layers if r['name']=='christmas_festoon')
    d=np.load(latest/'paving-delta.npz');x,y,w,h=STREET
    west=np.zeros((2*h,2*w,3),dtype='int16');skip=2*(488-205)
    west[:len(d['west'])-skip,:d['west'].shape[1]]=d['west'][skip:]
    payload={'west':west,'paving':d['street'],'festoon_xy':(layer['x']*2,2*(layer['y']-488))}
    for key,rect in [('street',STREET),('roof',ROOF)]:
        x,y,w,h=rect
        payload[key+'_bias']=load_bias((w*2,h*2),rect)
        payload[key+'_05']=review05_bias()[2*y:2*(y+h),2*x:2*(x+w)]
    p=folder/'receiver-input.npz';np.savez_compressed(p,**payload);files[p.name]=p
    return files

def rgb(a):return Image.fromarray(np.uint8(np.rint(a).clip(0,255)))
def arr(im):return np.array(im.convert('RGB'),dtype=np.int16)
def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def patch(still,im,rect):
    x,y,w,h=rect
    grid=Image.new('RGB',(3840,2160));grid.paste(im,(2*x,2*y))
    mask=Image.new('L',grid.size);pen=ImageDraw.Draw(mask)
    pen.rectangle((2*x+(6 if x else 0),2*y+6,2*(x+w)-6,2*(y+h)-(6 if y+h<1080 else 0)),fill=255)
    return Image.composite(grid.resize(still.size,LANCZOS),still,mask.filter(ImageFilter.GaussianBlur(1.7)).resize(still.size,LANCZOS))

def assemble(folder):
    out=folder/'result';p=np.load(folder/'receiver-input.npz')
    rawroof=arr(Image.open(out/'marquee.png'));alpha=np.asarray(Image.open(out/'roof-matte.png').getchannel('A'))/255
    roof_other=np.clip(rawroof+p['roof_bias'],0,255)+p['roof_05']
    roof=rgb(rawroof*alpha[:,:,None]+np.clip(roof_other,0,255)*(1-alpha[:,:,None]))
    roof.save(out/'marquee-2x.png')
    raw=arr(Image.open(out/'street.png'));ground=np.clip(np.clip(raw+p['street_bias'],0,255)+p['street_05'],0,255)
    solids=np.asarray(Image.open(out/'street-solids.png').getchannel('A').filter(ImageFilter.GaussianBlur(2.2)))/255
    ys,xs=np.indices(solids.shape)
    region=smooth((xs-675)/64)*smooth((1280-xs)/72)*smooth((ys-.45*xs-400)/28)
    keep=region*solids
    # Keep the entire registered bollard, including the snow-bright cap and the post foot.
    bx=1153.5
    post=smooth((13-abs(xs-bx))/2)*smooth((ys-1019)/4)*smooth((1146-ys)/5)
    keep=np.maximum(keep,post)
    paving=np.rint(p['paving']*(1-keep[:,:,None])).astype(np.int16)
    np.savez_compressed(out/'receiver08.npz',paving=paving,roof_alpha=np.uint8(np.rint(alpha*255)))
    finished=rgb(ground+p['west']+paving).convert('RGBA')
    finished.alpha_composite(Image.open(folder/'festoon.png'),tuple(map(int,p['festoon_xy'])))
    street=finished.convert('RGB');street.save(out/'street-2x.png')
    # Only the smoothed velvet is replaced in the approved isolated tree layer. All other alpha/color is preserved.
    row=json.loads((folder/'tree-layer.json').read_bytes());cut=Image.open(folder/'tree-layer.png').convert('RGBA')
    origin=(2*(SKIRT[0]-row['x']),2*(SKIRT[1]-row['y']))
    held=Image.open(out/'skirt-after.png').convert('RGBA');before=Image.open(out/'skirt-before.png').convert('RGBA')
    cloth=np.asarray(Image.open(out/'skirt-matte.png').getchannel('A').filter(ImageFilter.MaxFilter(5)))/255
    current=np.array(cut.crop((*origin,origin[0]+held.width,origin[1]+held.height)),float)
    delta=np.asarray(held,dtype=float)-np.asarray(before,dtype=float)
    new=rgb(current+cloth[:,:,None]*delta);cut.paste(new,origin);cut.save(out/'christmas_tree@2x.png')
    cut.resize((row['w'],row['h']),LANCZOS).save(out/'christmas_tree.png')
    base=Image.open(folder/'tree-base.png').convert('RGBA')
    base.alpha_composite(cut,((row['x']-1104)*2,(row['y']-630)*2))
    sub=base.crop(((SKIRT[0]-1104)*2,(SKIRT[1]-630)*2,(SKIRT[0]+SKIRT[2]-1104)*2,(SKIRT[1]+SKIRT[3]-630)*2))
    still=Image.open(folder/'previous.png').convert('RGB')
    for im,rect in [(roof,ROOF),(street,STREET),(sub,SKIRT)]:still=patch(still,im,rect)
    still.save(out/'lobby-fixes08.png')
    # All panels use unscaled crops from the 1280x720 plate. The shelter and rooftop keep their own scale.
    crops=[((458,379,737,524),'Marquee'),((183,317,384,445),'Bus shelter'),((795,573,1074,701),'Rooftop')]
    sheet=Image.new('RGB',(805,174),(22,24,29));draw=ImageDraw.Draw(sheet);left=8
    for box,label in crops:
        panel=still.crop(box);sheet.paste(panel,(left,22));draw.text((left,5),label,fill='white');left+=panel.width+10
    sheet.save(out/'stream-snow08.png')
    x,y=np.meshgrid(np.linspace(7.43,11.50,115),np.linspace(-9.98,-9.28,23))
    i=np.rint(2*(900+60*(x+y)-ROOF[0])).astype(int)
    j=np.rint(2*(350+30*(x-y)-73.484692*3.23-ROOF[1])).astype(int)
    values=arr(roof)[j,i];light=values@Y;light=light[alpha[j,i]>.96]
    paper=arr(Image.open(out/'shelter.png'));sh_y,sh_x=np.indices(paper.shape[:2]);sx=sh_x+622;sy=sh_y+992
    bare=(sx>749)&(sx<1030)&(sy>1067+.46*(sx-755))&(sy<1152+.45*(sx-755))
    shadow=arr(Image.open(out/'marquee-off.png'));response=np.max(np.abs(rawroof-shadow),axis=2)
    positions=[(u,-10.289) for u in np.linspace(7.235,11.770,27)]+[(11.893,v) for v in np.linspace(-10.163,-9.038,8)]
    peaks=[]
    for u,v in positions:
        x=int(round(2*(900+60*(u+v)-690)));y=int(round(2*(350+30*(u-v)-73.484692*(3.05485-.069)-572)))
        peaks.append(int(response[y-4:y+5,x-4:x+5].max()))
    report={'cap_p50_p90_p95':np.percentile(light,[50,90,95]).round(2).tolist(),
        'lit_third_mean_luma':round(float(light[light>=np.percentile(light,66.67)].mean()),2),
        'shelter_p50_p90_p95':np.percentile((paper@Y)[bare],[50,90,95]).round(2).tolist(),
        'bulbs_responding':sum(v>12 for v in peaks),'minimum_bulb_peak':min(peaks),
        'solid_pixels_excluded_from_cleanup':int(((keep>.98)&(abs(p['paving']).max(2)>3)).sum()),
        'skirt_changed_pixels':int(((abs(delta[:,:,:3]).max(2)>3)&(cloth>.5)).sum())}
    (out/'measurements.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':assemble(Path(__file__).resolve().parent)
