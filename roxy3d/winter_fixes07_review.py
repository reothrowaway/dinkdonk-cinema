"""Develop the fixed-camera review layers and verify the approved page footprint."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter
from winter_receiver26 import corrected,lip_response
from winter_fix_review26 import RECT as OLD,pixelbox,feather,band
from winter_tree06_review import RECT,silhouette
from winter_static26 import pair
ART=Path(__file__).resolve().parent
OUT=ART/'xmas/fixes07';PREV=ART/'xmas/tree06';FIX=ART/'xmas/fixes05'
Y=np.array([.2126,.7152,.0722])

def rgb(a):return Image.fromarray(np.uint8(np.rint(a).clip(0,255)))
def arr(im):return np.array(im.convert('RGB'),dtype=float)
def blur(a,r):return np.asarray(rgb(a).filter(ImageFilter.GaussianBlur(r)),dtype=float)
def read(p):return json.loads(p.read_bytes())

def paving(im):
    # Rebuild the registered neutral receiver under the C9 wire. Paver joints and surface grit
    # are native 2x, from this exact sidewalk before snowfall. Keep sign, pole and curb silhouettes.
    a=arr(im);h,w=a.shape[:2];y,x=np.indices((h,w))
    substrate=arr(Image.open(ART/'out10t/base@2x.png').crop(pixelbox(OLD['street'])))
    u=(x+y*2)/240;v=(y*2-x)/240
    noise=np.random.default_rng(2607).normal(size=(h,w))
    fine=(substrate-blur(substrate,4)).clip(-14,14)
    # A translated, unstretched patch of wet granite gives this salted walk its mineral grain.
    donor=arr(Image.open(ART/'out10t/base@2x.png').crop((210,1350,810,1480)))
    grain=donor-blur(donor,6)
    grit=grain[(y+x//9)%grain.shape[0],(x+y//7)%grain.shape[1]].clip(-17,17)
    depth=y-.5*x
    warm=8*np.sin(x/186)+4*np.cos(depth/32)
    border=feather((depth-473)/28)
    surface=np.stack((66+warm+border*7,53+warm*.5+border*2,63+warm*.65+border*4),axis=2)
    joints=(np.exp(-(np.sin(np.pi*(u+.62)/.91)/.045)**2)+np.exp(-(np.sin(np.pi*(v+.24)/.78)/.065)**2))
    tile=surface+fine*.55+grit*.83+(noise*1.6-joints*9)[:,:,None]
    # The upper and lower edges follow the photographed snow lips, including bumps.
    xs=[0,170,260,350,400,450,500,550,600,650,700,750,800,850,900,950,1000,1050,1120,1384]
    upper=[510,598,652,677,694,712,728,746,766,787,800,819,839,856,879,896,917,937,969,1086]
    lower=[630,707,748,780,795,810,834,852,874,903,926,942,955,975,1000,1020,1045,1058,1081,1190]
    top=np.interp(x,xs,upper)+np.clip((x-650)/300,0,1)*18;bottom=np.interp(x,xs,lower)
    mask=feather((y-top)/10)*feather((bottom-y)/8)*band(x,270,1190,65)
    # Preserve the board and both feet, the thin nearer lamp pole and the now illuminated opal globe.
    keep=Image.new('L',(w,h));pen=ImageDraw.Draw(keep)
    pen.polygon([(605,623),(796,705),(797,821),(785,818),(785,827),(606,741)],fill=255)
    pen.polygon([(634,723),(646,730),(646,810),(650,815),(638,821),(630,818)],fill=255)
    pen.polygon([(745,785),(756,789),(756,877),(737,886),(727,881),(745,870)],fill=255)
    pen.polygon([(626,741),(637,746),(637,905),(625,902)],fill=255)
    pen.ellipse((424,762,453,790),fill=255);pen.rectangle((434,785,442,801),fill=255)
    mask*=1-np.asarray(keep.filter(ImageFilter.GaussianBlur(.9)))/255
    a+=(tile-a)*mask[:,:,None]
    # The steady globe is a separate native street fixture below the C9 wire.
    # Develop its halo strictly from the lit glass within its registered silhouette.
    lamp=(x-437)**2/145+(y-778)**2/130<1
    signal=feather(((a@Y)-130)/84)*lamp
    haze=(blur(255*signal,4)*.26+blur(255*signal,10)*.34)
    return rgb(a+haze[:,:,None]*[1,.51,.19])

def registered_claw():
    row=next(r for r in read(ART/'out10t/manifest.json')['render_layers'] if r['name']=='claw_00')
    mask=Image.new('L',(RECT[2]*2,RECT[3]*2))
    mask.paste(Image.open(ART/'out10t'/row['file_2x']).getchannel('A'),((row['x']-RECT[0])*2,(row['y']-RECT[1])*2))
    return np.asarray(mask,dtype=float)/255

def tree_layer(raw,info):
    mesh=np.load(raw/'mesh.npz');xyz,tri=mesh['xyz'],mesh['tri']
    geo=silhouette(xyz,tri,RECT).filter(ImageFilter.MaxFilter(5))
    held=Image.open(raw/'fir-holdout.png').convert('RGBA')
    isolated=Image.open(raw/'fir-isolated.png').convert('RGBA')
    alpha=np.asarray(ImageChops.multiply(held.getchannel('A'),geo),dtype=float)/255
    single=np.asarray(ImageChops.multiply(isolated.getchannel('A'),geo),dtype=float)/255
    claw=registered_claw()
    alpha*=1-claw
    # Close two subpixel gaps between adjacent opaque sprigs from their own neighboring
    # coverage. None of the pixels in these two interior patches belongs to nearer glass.
    for l,t,r,b in [(227,463,237,475),(246,408,255,423)]:
        padded=rgb(255*alpha[t-3:b+3,l-3:r+3]).filter(ImageFilter.MaxFilter(5))
        fill=np.asarray(padded,dtype=float)[3:-3,3:-3]/255
        alpha[t:b,l:r]=np.maximum(alpha[t:b,l:r],fill*(1-claw[t:b,l:r]))
    blocked=(single>.6)&(alpha<.08)
    shade=arr(held);r,g,b=shade.transpose(2,0,1)
    # Develop only warm cores. Keep the approved star above the top foliage unchanged.
    yy,xx=np.indices(r.shape)
    core=feather((r-156)/83)*feather((g-91)/93)*feather((g-b+12)/45)*alpha*(yy>183)
    shoulder=feather((r-105)/120)*feather((g-55)/105)*feather((g-b+12)/50)*alpha*(yy>183)
    shade[:,:,1]*=1-.12*shoulder;shade[:,:,2]*=1-.38*shoulder
    haze=(.65*blur(core*255,2.4)+.59*blur(core*255,5.5)+.31*blur(core*255,12))/255
    haze*=.85+.22*feather((xx-312)/95)
    prevent=np.maximum(claw,np.asarray(rgb(blocked*255).filter(ImageFilter.MaxFilter(3)))/255)
    haze*=1-prevent
    oa=np.clip(alpha+(1-alpha)*haze,0,1)
    color=(shade*alpha[:,:,None]+haze[:,:,None]*[255,133,33])/np.maximum(.00001,oa[:,:,None])
    result=rgb(np.dstack((color,oa*255)))
    # Use the approved folded star's registered optical response on the identical geometry.
    # This preserves the luminous tip through the stronger amber development of the needles.
    previous=Image.new('RGBA',result.size);oldrow=read(PREV/'layer.json')
    previous.paste(Image.open(PREV/'tree-layer@2x.png'),(2*(oldrow['x']-RECT[0]),2*(oldrow['y']-RECT[1])))
    star=Image.new('L',result.size);pen=ImageDraw.Draw(star);points=[]
    for i in range(10):
        radius=.221 if i%2==0 else .094;angle=i*np.pi/5
        x=900+60*(12.8-6.52+np.sqrt(2)*radius*np.sin(angle))
        y=350+30*(12.8+6.52)-73.484692*(3.215-.221+radius*np.cos(angle))
        points.append((2*(x-RECT[0]),2*(y-RECT[1])))
    pen.polygon(points,fill=255)
    result=Image.composite(previous,result,star.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(2.2)))
    cards=np.asarray(result.getchannel('A').resize((RECT[2],RECT[3]),Image.Resampling.BOX))>=96
    def card_loss(uv):
        u,v=uv
        if u+v>=sum(mesh['foot']):return 0.
        x=round(900+60*(u-v))-RECT[0];y=round(350+30*(u+v))-RECT[1]
        return round(float(cards[max(0,y-50):max(0,y),max(0,x-14):max(0,x+14)].sum()/1400),4)
    audit=read(PREV/'page-audit.json')
    slots={s['index']:card_loss(s.get('to',s['uv'])) for s in audit['standing']}
    marks={k:card_loss(rec['uv']) for k,rec in audit['marks'].items()}
    info['retained_cards_max_fraction']=max(v for i,v in slots.items() if i!=5)
    info['dropped_bench_fraction']=slots[5];info['mark_tree_coverage']=marks
    assert info['retained_cards_max_fraction']<.15 and max(marks.values())<.15
    result.save(OUT/'tree-full-alpha@2x.png')
    box=result.getchannel('A').point(lambda k:255 if k>2 else 0).getbbox()
    l,t,r,b=[2*(v//2 if i<2 else (v+1)//2) for i,v in enumerate(box)]
    cut=result.crop((l,t,r,b));cut.save(OUT/'christmas_tree@2x.png')
    row={**read(PREV/'layer.json'),'x':RECT[0]+l//2,'y':RECT[1]+t//2,'w':cut.width//2,'h':cut.height//2}
    (OUT/'layer.json').write_text(json.dumps(row,indent=2))
    pair(OUT/'christmas_tree@2x.png',OUT/'slices','christmas_tree',(row['x'],row['y'],row['w'],row['h']))
    uv=np.stack((xyz[:,0],-xyz[:,1]),axis=1);pts=uv[tri]
    boxes=read(PREV/'wiring.json')['xmas']['tree']['obstacles']
    for x,y,xx,yy in boxes:
        part=pts[(pts[:,:,0].min(1)<=xx)&(pts[:,:,0].max(1)>=x)]
        if not len(part):continue
        vs=[part[:,:,1][(part[:,:,0]>=x)&(part[:,:,0]<=xx)]]
        for edge in (x,xx):
            for i in range(3):
                a=part[:,i];b=part[:,(i+1)%3];dx=b[:,0]-a[:,0]
                ok=(abs(dx)>1e-8)&((a[:,0]-edge)*(b[:,0]-edge)<=0)
                vs.append(a[ok,1]+(edge-a[ok,0])*(b[ok,1]-a[ok,1])/dx[ok])
        v=np.concatenate(vs);assert v.min()>=y-.00005 and v.max()<=yy+.00005
    assert uv[:,0].min()>=boxes[0][0] and uv[:,0].max()<=boxes[-1][2]
    holes=[alpha[463:475,227:237],alpha[408:423,246:255]]
    info.update(height_m=round(float(xyz[:,2].max())-.015,3),width_m=round(float(np.ptp(xyz[:,0]+xyz[:,1])/2**.5),3),
                hole_mean_alpha=[round(float(m.mean()),3) for m in holes],
                claw_glass_max_alpha=round(float(oa[515:562,188:214][claw[515:562,188:214]>.98].max()),5))
    return result

def assemble(revision):
    raw=OUT/('pass'+str(revision))/'result'
    info=read(raw/'tree.json')
    layer=tree_layer(raw,info)
    base=corrected(Image.open(raw/'lit-base.png'),RECT,review05=True)
    dark_floor=corrected(Image.open(raw/'shadow-only.png'),RECT,review05=True)
    # Develop the isolated warm contribution on the real floor, inside its native object matte.
    # Reference shadows, glass, people layers and pavement outside the building are independent.
    yy,xx=np.indices((822,720));sx=RECT[0]+(xx+.5)/2;sy=RECT[1]+(yy+.5)/2
    u=((sy-350)/30+(sx-900)/60)/2;v=((sy-350)/30-(sx-900)/60)/2
    around=np.hypot((u-12.42)/1.60,(v-6.63)/1.38)
    carpet=np.asarray(Image.open(raw/'floor-matte.png').getchannel('A'))/255
    weight=carpet*feather((1.38-around)/.62)
    direct=np.maximum(0,arr(base)-arr(dark_floor))
    floor_delta=np.rint(direct*[2.10,1.52,.46]*weight[:,:,None]).astype(np.int16)
    # The review rectangle straddles the floor and exterior. On the actual sidewalk the revision 03
    # average agrees with the raw render. Remove the low-frequency lift, retaining repaired paver texture.
    pavement=band(u,12.97,14.14,.085)*band(v,4.76,8.85,.30)
    lift=arr(base)-arr(Image.open(raw/'lit-base.png'))
    low=blur(128+lift,5)-128
    walk_delta=np.rint(-low*pavement[:,:,None]).astype(np.int16)
    tree_delta=floor_delta+walk_delta
    base=rgb(arr(base)+tree_delta)
    base.save(OUT/'tree-base@2x.png')
    corner=base.convert('RGBA');corner.alpha_composite(layer);corner=corner.convert('RGB')
    corner.save(OUT/'tree-corner-2x.png')
    xaxis=np.indices((822,720))[1]
    def amber_pixels(pic,cover):
        red,green,blue=arr(pic).transpose(2,0,1)
        ys=np.arange(red.shape[0])[:,None]
        return int(((cover>.6)&(xaxis>=346)&(ys>182)&(red>175)&(green>100)&(red-green>25)&(green-blue>28)).sum())
    oldrow=read(PREV/'layer.json');oldalpha=Image.new('L',base.size)
    oldalpha.paste(Image.open(PREV/'tree-layer@2x.png').getchannel('A'),(2*(oldrow['x']-RECT[0]),2*(oldrow['y']-RECT[1])))
    info['right_half_amber_pixels']={'tree06':amber_pixels(Image.open(PREV/'tree-corner@2x.png'),np.asarray(oldalpha)/255),
                                      'new':amber_pixels(corner,np.asarray(layer.getchannel('A'))/255)}
    frames={}
    for key in ('marquee','west','street'):
        frames[key]=corrected(Image.open(raw/(key+'-base.png')),OLD[key],review05=True)
    # Match the powder to the shelter using only its primary-ray coverage. The resolved lip
    # follows the actual snow undulations, and only its lowest eight pixels receive extra lamp bounce.
    roof=arr(frames['marquee']);h,w=roof.shape[:2];yy,xx=np.indices((h,w))
    snow=np.asarray(Image.open(raw/'cap-matte.png').getchannel('A'))/255
    contour=(snow>.90)&(yy>35)&(xx>35)&(xx<790)&(yy>.47*xx-78)&(yy<.54*xx+145)
    bottom=np.max(np.where(contour,yy,-10),axis=0);depth=bottom[None,:]-yy
    capmask=snow*(xx>35)*(xx<790)*(yy>.47*xx-78)*(yy<.54*xx+145)
    across=(690+xx/2-900)/60;along=(572+yy/2-350+73.484692*3.21885)/30
    wx=(across+along)/2;wy=(across-along)/2
    top=(capmask>.95)&(wx>=7.43)&(wx<=11.50)&(wy>=-9.98)&(wy<=-9.28)
    shift=np.array([173,151,178])-roof[top].mean(0)
    relief=np.exp(-((depth-13)/8.5)**2)
    # Register native shelter grains at roughly one source pixel per output pixel. The shallow
    # front lip and the broad top must not stretch one photograph through the same UV interval.
    shelter=arr(Image.open(ART/'xmas/canary/benchmark/registered-4k.png').crop((740,1010,940,1310)))
    phase=(xx+17*np.sin(xx/131)+.055*depth)/128
    srcx=np.rint(32+125*(1-np.abs(phase%2-1))).astype(int)
    sx=np.arange(shelter.shape[1])
    lum=shelter@Y
    rim=198+.465*(sx+740-800)+2*np.sin(sx/26)
    weights=np.exp(-np.arange(-6,7)**2/8);weights/=weights.sum()
    depth_smooth=np.convolve(np.pad(bottom,6,mode='edge'),weights,mode='valid')[None,:]-yy
    srcy=np.clip(np.rint(rim[srcx]-8-np.clip(depth_smooth,0,158)*.72).astype(int),0,lum.shape[0]-1)
    ref=lum[srcy,srcx];detail=(ref-ref[top].mean())*.87
    native_luma=roof@Y
    adjustment=np.clip(detail*.76-.56*(native_luma-native_luma[top].mean()),-39,39)
    adjustment-=adjustment[top].mean()
    roof_delta=np.rint(capmask[:,:,None]*(shift+adjustment[:,:,None]+relief[:,:,None]*[-13,-12,-6])).astype(np.int16)
    gain=np.rint(255*capmask*feather((8.5-depth)/2.5)*(depth>=0))/255
    off_image=np.asarray(Image.open(raw/'marquee-off.png').convert('RGB'))
    np.savez_compressed(OUT/'lip-response.npz',off=off_image,gain=np.uint8(np.rint(255*gain)))
    actual=arr(Image.open(raw/'marquee-base.png'))
    addition=lip_response(actual,off_image,gain)
    frames['marquee']=rgb(roof+roof_delta+addition)
    info['lower_lip']={'lit_pixels_over_3':int(((addition[:,:,0]>3)&(gain>.1)).sum()),
                       'max_extra_red':round(float(addition[:,:,0].max()),2),'active_depth_native_px':8.5}
    # Snow-receiver color belongs behind the bronze shaft. Exclude its actual projected tube.
    west=arr(frames['west']);yy,xx=np.indices(west.shape[:2])
    center=111+(117.6-111)*np.clip((yy-496)/111,0,1)
    shaft=feather((5.5-np.abs(xx-center))/1.5)*band(yy,496,610,2.4)
    physical=arr(Image.open(raw/'west-base.png'))
    wfix=np.rint((physical-west)*shaft[:,:,None]).astype(np.int16)
    frames['west']=rgb(west+wfix)
    skip=2*(OLD['street'][1]-OLD['west'][1])
    street=np.asarray(frames['street'],dtype=np.int16).copy()
    street[:len(wfix)-skip,:wfix.shape[1]]+=wfix[skip:]
    frames['street']=rgb(street)
    native=frames['street'];clean=paving(native)
    d=np.array(clean,dtype=np.int16)-np.array(native,dtype=np.int16)
    np.savez_compressed(OUT/'paving-delta.npz',street=d,west=wfix,tree=tree_delta,marquee=roof_delta)
    row=next(r for r in read(FIX/'new-layers.json') if r['name']=='christmas_festoon')
    street=clean.convert('RGBA');street.alpha_composite(Image.open(FIX/'christmas_festoon.png'),(row['x']*2,(row['y']-OLD['street'][1])*2));frames['street']=street.convert('RGB')
    for key,im in frames.items():im.save(OUT/(key+'-2x.png'))
    # Register each 2x crop separately on the global camera grid. Only feather the outer border.
    still=Image.open(PREV/'lobby-tree06.png').convert('RGB')
    for key,im in [*frames.items(),('tree',corner)]:
        x,y,w,h=RECT if key=='tree' else OLD[key]
        canvas=Image.new('RGB',(3840,2160));canvas.paste(im,(2*x,2*y))
        m=Image.new('L',canvas.size);pen=ImageDraw.Draw(m);pen.rectangle((2*x+(9 if x else 0),2*y+9,2*(x+w)-9,2*(y+h)-(9 if y+h<1080 else 0)),fill=255)
        matte=m.filter(ImageFilter.GaussianBlur(2)).resize(still.size,Image.Resampling.LANCZOS)
        still=Image.composite(canvas.resize(still.size,Image.Resampling.LANCZOS),still,matte)
    still.save(OUT/'lobby-fixes07.png')
    off=corrected(Image.open(raw/'shadow-only.png'),RECT,review05=True)
    yy,xx=np.indices((822,720));sx=RECT[0]+(xx+.5)/2;sy=RECT[1]+(yy+.5)/2
    u=((sy-350)/30+(sx-900)/60)/2;v=((sy-350)/30-(sx-900)/60)/2
    floor=(u<12.98)&(u>11.65)&(v>6.48)&(v<7.48)&(np.hypot(u-12.8,v-6.52)<1.20)
    floor&=(np.asarray(layer.getchannel('A'))<12)&(registered_claw()<.02)&(carpet>.90)
    diff=(arr(base)-arr(off))@Y
    info['exposed_floor']={'pixels':int(floor.sum()),'mean_luma_lift':round(float(diff[floor].mean()),2),'p90_lift':round(float(np.percentile(diff[floor],90)),2)}
    before=PREV/'pass3/result'
    old_lift=(arr(Image.open(before/'lit-base.png'))-arr(Image.open(before/'shadow-only.png')))@Y
    info['exposed_floor']['tree06_mean_same_pixels']=round(float(old_lift[floor].mean()),2)
    roof=arr(frames['marquee']);dark=arr(Image.open(raw/'marquee-off.png'))
    dx,dy,_,_=OLD['marquee'];deck=3.05485
    def roof_samples(x,y,z):
        x,y=np.broadcast_arrays(x,y)
        i=np.rint(2*(900+60*(x+y)-dx)).astype(int)
        j=np.rint(2*(350+30*(x-y)-73.484692*z-dy)).astype(int)
        return j,i
    px,py=np.meshgrid(np.linspace(7.43,11.50,115),np.linspace(-9.98,-9.28,23))
    idx=roof_samples(px,py,deck+.164)
    info['snow_cap']={'top_mean_rgb':roof[idx].mean((0,1)).round(1).tolist(),
                      'top_luma_std':round(float((roof[idx]@Y).std()),2)}
    native=arr(Image.open(raw/'marquee-base.png'));response=np.max(np.abs(native-dark),axis=2)
    p=[(x,-10.238-.051) for x in np.linspace(7.162+.073,11.838-.068,27)]
    p.extend((11.838+.055,y) for y in np.linspace(-10.238+.075,-8.962-.076,8))
    peaks=[]
    for x,y in p:
        j,i=roof_samples(x,y,deck-.069);peaks.append(float(response[j-4:j+5,i-4:i+5].max()))
    info['marquee_lenses']={'count':len(peaks),'min_on_off_peak':round(min(peaks),1)}
    assert len(peaks)==35 and min(peaks)>12
    # Measure changes in horizontal edge strength that persist vertically for 12 native pixels.
    # Sustained vertical bars produce a high score even away from the simulated paver joints.
    previous=arr(corrected(Image.open(FIX/'pass2/result/street-base.png'),OLD['street'],review05=True))@Y
    after=arr(clean)@Y
    yy,xx=np.indices(after.shape)
    roi=(xx>=435)&(xx<995)&(yy>xx*.47+529)&(yy<xx*.47+557)
    roi&=~(((xx>594)&(xx<652))|((xx>723)&(xx<803)))
    def streaks(im):
        soft=blur(im,2.5)
        edge=np.roll(soft,3,axis=1)-np.roll(soft,-3,axis=1)
        return round(float(np.sqrt(max(0,(edge*np.roll(edge,12,axis=0))[roi].mean()))),3)
    info['paving_sustained_edge']={'before':streaks(previous),'after':streaks(after),'pixels':int(roi.sum())}
    info['sidewalk_roi_mean_luma']={};info['bare_sidewalk_mean_luma']={}
    ty,tx=np.indices(u.shape)
    bare=(u>13.05)&(u<13.75)&(v>5.5)&(v<8.5)&(tx>=305)&(tx<565)&(ty>=515)&(ty<700)
    for k,im in [('rev03',Image.open(ART/'xmas/draft-lobby03.png').resize((3840,2160)).crop(pixelbox(RECT))),('tree06',Image.open(PREV/'tree-corner-base@2x.png')),('tree06_raw',Image.open(PREV/'pass3/result/lit-base.png')),('new',base)]:
        info['sidewalk_roi_mean_luma'][k]=round(float((arr(im.crop((305,515,565,700)))@Y).mean()),2)
        info['bare_sidewalk_mean_luma'][k]=round(float((arr(im)@Y)[bare].mean()),2)
    (OUT/'verification.json').write_text(json.dumps(info,indent=2))
    print(info)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--revision',type=int,required=True);assemble(ap.parse_args().revision)
