"""Assemble the four native RunPod crops, independent alpha layers and 1280-wide review."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageChops,ImageFilter
from winter_receiver26 import corrected
from winter_static26 import pair
from winter_festoon26 import GLASS
from winter_tree_sheet26 import lamp_glow
from winter_fix_pack26 import christmas_fields

ART=Path(__file__).resolve().parent
OUT=ART/'xmas'/'fixes05';WORK=ART/'xmas'/'canary';TREE=ART/'xmas/tree04'
RECT={'marquee':(690,572,406,307),'west':(0,205,363,378),
      'street':(0,488,692,592),'tree':(1180,665,260,329)}

def pixelbox(rect,origin=(0,0)):
    x,y,w,h=rect
    return (2*(x-origin[0]),2*(y-origin[1]),2*(x+w-origin[0]),2*(y+h-origin[1]))

def grid(rect):
    x,y,w,h=rect
    yy,xx=np.indices((h*2,w*2),dtype=np.float32)
    return x+(xx+.5)/2,y+(yy+.5)/2

def feather(value):
    t=np.clip(value,0,1)
    return t*t*(3-2*t)

def band(value,low,high,edge):return feather((value-low)/edge)*feather((high-value)/edge)

def ground_delta(key,native):
    # The color correction is measured on the lights-off render. Applying the same
    # signed delta to all exposures preserves the photographed animation and its temporal minimum.
    rect=RECT[key];x,y=grid(rect)
    old=np.asarray(corrected(native,rect),dtype=np.float32)
    iy,ix=np.indices(x.shape)
    if key=='street':
        # Continue the four tracks and broken curb in their true direction (1, .5).
        donor=old[np.minimum(iy+138,old.shape[0]-1),np.minimum(ix+276,old.shape[1]-1)]
        mask=feather((89-x)/19)*band(y-.5*x,492,766,10)
        repaired=old+(donor-old)*mask[:,:,None]
        # Replace the streak left by vertical interpolation beneath the original wire.
        # The actual unpainted 2x paving supplies joints and grit. Two bare adjacent
        # margins anchor the illumination; the new C9 glass is a separate alpha layer.
        xs,ys=zip(*GLASS);wire=np.interp(x[0]/2,xs,ys)*2
        w=wire[None,:]
        top=np.clip(np.rint((wire-24-rect[1])*2).astype(int),0,old.shape[0]-1)
        bottom=np.clip(np.rint((wire+17-rect[1])*2).astype(int),0,old.shape[0]-1)
        col=np.arange(old.shape[1])
        a=np.clip((y-w+24)/41,0,1)[:,:,None]
        stripe=repaired[top,col][None]*(1-a)+repaired[bottom,col][None]*a
        base=Image.open(ART/'out10t/base@2x.png').convert('RGB').crop(pixelbox(rect))
        lumin=np.asarray(base.convert('L'),dtype=float)
        coarse=np.asarray(base.convert('L').filter(ImageFilter.GaussianBlur(12)),dtype=float)
        grain=np.clip(lumin-coarse,-31,31)[:,:,None]
        # A soft low-pass in x removes vertical columns from the historic receiver.
        stripe=np.asarray(Image.fromarray(np.uint8(stripe.clip(0,255))).filter(ImageFilter.GaussianBlur(6)),dtype=float)+grain*.76
        under=band(y-w,-24,17,5)*feather((y-.5*x-738)/12)
        # Keep the native signpost and its steel mounting hardware.
        for center,width in [(302,13),(415,10)]:
            under*=1-band(x,center-width,center+width,3)*band(y,817,1085,5)
        repaired+=under[:,:,None]*(stripe-repaired)
    else:
        # Parallel to the raised floor edge. The donor is the same exposed walk
        # under the overhang, away from the original projected ImageGen tree.
        source=Image.open(WORK/'benchmark/registered-4k.png').convert('RGB')
        # Rigidly translate an unoccupied tile of the same sidewalk parallel to
        # the lobby foundation. Keep its original texel density in both directions.
        near=np.asarray(source.crop(pixelbox((rect[0]-105,rect[1]+52.5,rect[2],rect[3]))),dtype=float)
        far=np.asarray(source.crop(pixelbox((rect[0]-133,rect[1]+66.5,rect[2],rect[3]))),dtype=float)
        blend=feather((x-1324)/30)[:,:,None]
        donor=near*(1-blend)+far*blend
        mask=band(x,1254,1390,11)*band(y+.5*x,1577,1611,5)
        repaired=old+(donor-old)*mask[:,:,None]
    return np.rint(repaired-old).astype(np.int16)

def develop_c9(native,origin):
    """Develop six colors from the actual registered glass coverage, then bloom the lit glass only."""
    data=np.asarray(native,dtype=np.float32)/255
    rgb=data[:,:,:3].copy();alpha=data[:,:,3].copy()
    light=np.zeros_like(rgb);y0=origin[1]
    palette=np.array([(1,.052,.09),(1,.60,.045),(.025,.55,1),(1,.82,.055),
                      (1,.02,.32),(.03,.93,.14)],dtype=float)
    for i,(gx,gy) in enumerate(GLASS):
        cx=int(round(4*gx-2*origin[0]));cy=int(round(4*gy-2*y0))
        l=max(0,cx-12);t=max(0,cy-17);r=min(rgb.shape[1],cx+13);b=min(rgb.shape[0],cy+18)
        if r<=l or b<=t:continue
        patch=rgb[t:b,l:r];coverage=alpha[t:b,l:r]
        level=patch.max(2)
        lens=feather((level-.24)/.28)*feather(coverage/.65)
        if not np.any(lens):continue
        y,x=np.indices(level.shape);total=lens.sum()
        center_x=(x*lens).sum()/total;center_y=(y*lens).sum()/total
        core=np.exp(-((x-center_x+.6)/2.65)**2-((y-center_y+1)/4.3)**2)
        shoulder=.74+.25*core
        color=palette[(i-1)%len(palette)][None,None,:]*shoulder[:,:,None]
        color+=.35*core[:,:,None]*(1-color)
        rgb[t:b,l:r]=patch+(.95*lens[:,:,None])*(color-patch)
        light[t:b,l:r]=color*lens[:,:,None]*coverage[:,:,None]
    def blurred(r):
        return np.asarray(Image.fromarray(np.uint8(255*light.clip(0,1))).filter(ImageFilter.GaussianBlur(r)),dtype=np.float32)/255
    glow=.69*blurred(3)+.41*blurred(7.5)
    halo=glow.max(2)
    oa=alpha+(1-alpha)*halo
    result=(rgb*alpha[:,:,None]+glow)/np.maximum(oa[:,:,None],.00001)
    return Image.fromarray(np.uint8(255*np.dstack((result.clip(0,1),oa.clip(0,1)))))

def assemble(revision):
    raw=OUT/('pass'+str(revision))/'result'
    still=Image.open(WORK/'benchmark/registered-4k.png').convert('RGBA')
    deltas={}
    for key in ('street','tree'):
        deltas[key]=ground_delta(key,Image.open(raw/(key+'-off.png')))
    np.savez_compressed(OUT/'receiver-deltas.npz',**deltas)
    for name in ('west','street','marquee','tree'):
        rect=RECT[name];im=corrected(Image.open(raw/(name+'-base.png')),rect)
        arr=np.array(im,dtype='int16')
        if name in deltas:arr+=deltas[name]
        im=Image.fromarray(np.uint8(arr.clip(0,255)))
        x,y=grid(rect);l,t,w,h=rect
        rim=np.ones(x.shape,dtype=float)
        for side in [x-l if l else None,l+w-x if l+w<1920 else None,y-t if t else None,t+h-y if t+h<1080 else None]:
            if side is not None:rim*=feather(side/5)
        still.paste(im,(2*l,2*t),Image.fromarray(np.uint8(255*rim)))
    rows=json.loads((WORK/'new-layers.json').read_bytes())
    proofs={}
    for row in rows:
        layer=row['name'];tree=layer=='christmas_tree';key='tree' if tree else 'street'
        rect=RECT[key];origin=rect[:2]
        full=Image.open(raw/('fir.png' if tree else 'festoon.png')).convert('RGBA')
        if tree:
            mask=Image.open(TREE/'tree-mask.png').convert('L').crop((rect[0],rect[1],rect[0]+rect[2],rect[1]+rect[3])).resize(full.size,Image.Resampling.NEAREST)
            full.putalpha(ImageChops.multiply(full.getchannel('A'),mask.filter(ImageFilter.MaxFilter(9))))
            # Previous optical bloom is calibrated to its fixed (1230,680) crop.
            area=(1230,680,200,260);box=pixelbox(area,origin)
            bloomed=lamp_glow(full.crop(box));full.paste(bloomed,box[:2])
            matte=Image.open(raw/'bench-matte.png').convert('RGBA').getchannel('A')
            bench=np.asarray(matte);old=Image.new('L',full.size)
            old.paste(Image.open(TREE/'cut.png').getchannel('A'),pixelbox((1277,711,116,195),origin)[:2])
            full.putalpha(ImageChops.multiply(full.getchannel('A'),ImageChops.invert(matte)))
            proofs['solid_bench_pixels']=int((bench>=254).sum())
            proofs['old_tree_over_solid_bench']=int(((bench>=254)&(np.asarray(old)>2)).sum())
            proofs['new_tree_over_solid_bench']=int(((bench>=254)&(np.asarray(full.getchannel('A'))>2)).sum())
            if not proofs['solid_bench_pixels'] or proofs['new_tree_over_solid_bench']:raise ValueError(proofs)
            box=pixelbox((1277,711,116,195),origin)
        else:
            full=develop_c9(full,origin)
            bb=full.getchannel('A').point(lambda k:255 if k>2 else 0).getbbox()
            if not bb:raise ValueError('Empty native festoon')
            box=tuple(2*(n//2 if i<2 else (n+1)//2) for i,n in enumerate(bb))
        cut=full.crop(box)
        row.update(x=origin[0]+box[0]//2,y=origin[1]+box[1]//2,w=cut.width//2,h=cut.height//2)
        cut.save(OUT/(layer+'.png'))
        still.alpha_composite(cut,(row['x']*2,row['y']*2))
    for name,rect in RECT.items():still.crop(pixelbox(rect)).convert('RGB').save(OUT/(name+'-2x.png'))
    still.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS).save(OUT/'lobby-fixes05.png')
    (OUT/'new-layers.json').write_text(json.dumps(rows,indent=2))
    (OUT/'manifest-fields.json').write_text(json.dumps(christmas_fields(),indent=2))
    p=np.asarray(Image.open(raw/'marquee-base.png').convert('RGB'),dtype=int)
    off=np.asarray(Image.open(raw/'marquee-off.png').convert('RGB'),dtype=int)
    diff=np.max(np.abs(p-off),axis=2)
    measurements=[]
    meta=json.loads((raw/'exterior.json').read_bytes())['roof'];lo=meta['lo'];hi=meta['hi']
    x0,y0=np.array(lo[:2])-.038;x1,y1=np.array(hi[:2])+.038;z=hi[2]-.069
    bulbs=[(x,y0-.051) for x in np.linspace(x0+.073,x1-.068,27)]
    bulbs.extend((x1+.055,y) for y in np.linspace(y0+.075,y1-.076,8))
    for x,y in bulbs:
        px=round((900+60*(x+y)-RECT['marquee'][0])*2)
        py=round((350+30*(x-y)-73.484692*z-RECT['marquee'][1])*2)
        measurements.append(int(diff[py-4:py+5,px-4:px+5].max()))
    proofs['upper_lamp_on_off_peak_8bit']=measurements
    if len(measurements)!=35 or min(measurements)<12:raise ValueError('Check upper marquee bulbs: '+str(measurements))
    def seam(image):
        a=np.array(image.convert('RGB'),dtype='float32')
        # Compare adjacent 2x columns down the plowed roadway at the reported join.
        vals=[float(np.mean(np.abs(a[96:496,x]-a[96:496,x-1]))) for x in range(108,124)]
        return round(max(vals),3)
    proofs['street_join_peak_column_mean_8bit']={'before':seam(Image.open(WORK/'benchmark/registered-4k.png').crop(pixelbox(RECT['street']))),
                                                'after':seam(Image.open(OUT/'street-2x.png'))}
    proofs.update(marquee_changed_native_pixels=int((diff>8).sum()),native_crop_sizes={k:list(Image.open(OUT/(k+'-2x.png')).size) for k in RECT})
    (OUT/'verification.json').write_text(json.dumps(proofs,indent=2))
    print(proofs)

def export_layers():
    rows=json.loads((OUT/'new-layers.json').read_bytes());inventory=WORK/'staged-static-hashes.json';hashes=json.loads(inventory.read_bytes())
    for row in rows:
        bounds=[row[k] for k in ('x','y','w','h')]
        for item in pair(OUT/(row['name']+'.png'),ART/'out10x/slices',row['name'],bounds):
            hashes['out10x/slices/'+item['file']]=item['sha256']
    inventory.write_text(json.dumps(hashes,indent=2))
    (WORK/'new-layers.json').write_text(json.dumps(rows,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--revision',type=int,default=2);parser.add_argument('--stage-layers',action='store_true')
    args=parser.parse_args();assemble(args.revision)
    if args.stage_layers:export_layers()
