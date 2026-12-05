"""Assemble the registered fir layers and measure the final crown against the page cards."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageFont
from winter_receiver26 import corrected
from winter_clearance26 import STANDING,projected
from winter_tree_audit26 import bands,intersects,SOLIDS
from winter_static26 import pair
ART=Path(__file__).resolve().parent
OUT=ART/'xmas/tree06'
FIX=ART/'xmas/fixes05'
RECT=(1104,630,360,411)

def jsonout(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2))

def silhouette(vertices,triangles,rect):
    u,v,z=vertices[:,0],-vertices[:,1],vertices[:,2]
    xy=np.stack((900+60*(u-v),350+30*(u+v)-73.484692*z),axis=1)
    pts=np.rint((xy-np.array(rect[:2]))*2).astype(int).tolist()
    im=Image.new('L',(2*rect[2],2*rect[3]));pen=ImageDraw.Draw(im)
    for indices in triangles:pen.polygon([tuple(pts[i]) for i in indices],fill=255)
    return im

def imaging(raw,meshmask,foot):
    dx,dy,w,h=RECT
    held=Image.open(raw/'fir-holdout.png').convert('RGBA')
    isolated=Image.open(raw/'fir-isolated.png').convert('RGBA')
    # Suppress the scene compositor's film speckles using the full geometric silhouette.
    mask=meshmask.filter(ImageFilter.MaxFilter(5))
    held.putalpha(ImageChops.multiply(held.getchannel('A'),mask))
    isolated.putalpha(ImageChops.multiply(isolated.getchannel('A'),mask))
    alpha=np.asarray(held.getchannel('A'),dtype=float)/255
    single=np.asarray(isolated.getchannel('A'),dtype=float)/255
    arr=np.asarray(held,dtype=float)/255
    rgb=arr[:,:,:3];r,g,b=rgb.transpose(2,0,1)
    signal=np.clip((r-.61)/.35,0,1)*np.clip((g-.38)/.43,0,1)*alpha
    def blur(radius):
        return np.asarray(Image.fromarray(np.uint8(255*signal)).filter(ImageFilter.GaussianBlur(radius)),dtype=float)/255
    haze=.68*blur(2.8)+.53*blur(6.7)+.21*blur(11)
    blocked=(single>.6)&(alpha<.08)
    nearer=np.asarray(Image.fromarray(np.uint8(blocked)*255).filter(ImageFilter.MaxFilter(5)))/255
    haze*=1-nearer
    final_a=alpha+(1-alpha)*haze
    color=(rgb*alpha[:,:,None]+haze[:,:,None]*[1,.74,.36])/np.maximum(.00001,final_a[:,:,None])
    result=Image.fromarray(np.uint8(np.dstack((color.clip(0,1),final_a.clip(0,1)))*255))
    box=result.getchannel('A').point(lambda k:255 if k>2 else 0).getbbox()
    left,top,right,bottom=[2*(v//2 if i<2 else (v+1)//2) for i,v in enumerate(box)]
    cut=result.crop((left,top,right,bottom));cut.save(OUT/'tree-layer@2x.png')
    row={'name':'christmas_tree','file':'slices/christmas_tree.png','file_2x':'slices/christmas_tree@2x.png',
         'x':dx+left//2,'y':dy+top//2,'w':cut.width//2,'h':cut.height//2,'z_index':1000+round(100*sum(foot)),'blend':'source-over'}
    jsonout('layer.json',row)
    pair(OUT/'tree-layer@2x.png',OUT/'slices',row['name'],(row['x'],row['y'],row['w'],row['h']))
    lit,shadow,empty=[corrected(Image.open(raw/(name+'.png')),RECT,review05=True).convert('RGB') for name in ('lit-base','shadow-only','empty-base')]
    lit.save(OUT/'tree-corner-base@2x.png')
    corner=lit.convert('RGBA');corner.alpha_composite(result);corner.convert('RGB').save(OUT/'tree-corner@2x.png')
    previous=Image.open(FIX/'lobby-fixes05.png').convert('RGB')
    # Patch only this corner into Claude's otherwise approved 1280x720 still. Resample on the global camera grid.
    canvas=Image.new('RGB',(3840,2160));canvas.paste(corner.convert('RGB'),(2*dx,2*dy))
    feather=Image.new('L',canvas.size);draw=ImageDraw.Draw(feather)
    draw.rectangle((2*dx+12,2*dy+12,2*(dx+w)-13,2*(dy+h)-13),fill=255)
    matte=feather.filter(ImageFilter.GaussianBlur(2.5)).resize(previous.size,Image.Resampling.LANCZOS)
    still=Image.composite(canvas.resize(previous.size,Image.Resampling.LANCZOS),previous,matte)
    still.save(OUT/'lobby-tree06.png')
    concept=Image.open(ART/'xmas/concept-lobby03.png').convert('RGB').resize(still.size,Image.Resampling.LANCZOS)
    panel=Image.new('RGB',(3*250+4*8,252),(22,24,28));draw=ImageDraw.Draw(panel)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
    for i,(pic,label) in enumerate([(previous,'1. Previous Blender fir'),(concept,'2. ImageGen revision 03'),(still,'3. New Blender fir')]):
        x=8+i*258;panel.paste(pic.crop((735,431,985,641)),(x,33));draw.text((x,8),label,font=font,fill='white')
    panel.save(OUT/'tree-comparison06.jpg',quality=97,subsampling=0)
    # Isolate real shadow and light differences on geometric floor coordinates around the tree.
    yy,xx=np.indices(alpha.shape);sx=dx+(xx+.5)/2;sy=dy+(yy+.5)/2
    u=((sy-350)/30+(sx-900)/60)/2;v=((sy-350)/30-(sx-900)/60)/2
    dist=np.hypot(u-foot[0],v-foot[1]);floor=(dist<1.38)&(u<=12.98)&(v<8.72)&(dist>.15)
    # Exclude furniture footprints and their volume projected above the floor where possible.
    for (a,b,c,d) in [SOLIDS['bench'],SOLIDS['claw'],SOLIDS['standee']]:
        floor&=~((u>=a-.08)&(u<=c+.08)&(v>=b-.05)&(v<=d+.08))
    l,s,e=[np.asarray(im,dtype=float)@np.array([.2126,.7152,.0722]) for im in [lit,shadow,empty]]
    lighting={'floor_roi_pixels':int(floor.sum()),'floor_pixels_lift_over_3':int(((l-s>3)&floor).sum()),
              'floor_pixels_shadow_over_3':int(((e-s>3)&floor).sum()),'floor_lamp_lift_p95':round(float(np.percentile((l-s)[floor],95)),2),
              'floor_contact_shadow_p95':round(float(np.percentile((e-s)[floor],95)),2),
              'nearer_geometry_blocks_native_pixels':int(blocked.sum()),'opaque_tree_pixels_restored_over_blocker':int(((final_a>.5)&blocked).sum())}
    assert lighting['floor_pixels_lift_over_3'] and lighting['floor_pixels_shadow_over_3'] and not lighting['opaque_tree_pixels_restored_over_blocker'],lighting
    return np.asarray(held.getchannel('A').resize((w,h),Image.Resampling.BOX))>=96,lighting

def verify(raw):
    ob=np.load(raw/'mesh.npz');xyz=ob['xyz'];tri=ob['tri'];foot=ob['foot'].tolist()
    m=silhouette(xyz,tri,RECT)
    active,lights=imaging(raw,m,foot)
    stage=np.zeros((1080,1920),dtype=np.uint8);dx,dy,w,h=RECT;stage[dy:dy+h,dx:dx+w]=active
    (OUT/'card-mask.bin').write_bytes(np.uint8(active).tobytes())
    depth=np.zeros((h,w),dtype='<i4')
    pack=ART/'out10t'
    for row in json.loads((pack/'manifest.json').read_bytes())['render_layers']:
        x,y=row['x']-dx,row['y']-dy;l=max(0,x);t=max(0,y);r=min(w,x+row['w']);b=min(h,y+row['h'])
        if r<=l or b<=t:continue
        tile=Image.open(pack/row['file']).convert('RGBA').getchannel('A').crop((l-x,t-y,r-x,b-y))
        target=depth[t:b,l:r];np.maximum(target,np.where(np.asarray(tile)>127,row['z_index'],0),out=target)
    (OUT/'foreground-depth.bin').write_bytes(depth.tobytes())
    item=json.loads((ART/'xmas/canary/items.json').read_bytes())['gift_floor']
    gy,gx=np.where(np.asarray(Image.open(ART/'out10x'/item['file']).getchannel('A'))>96)
    jsonout('gift-coverage.json',np.stack((gx-item['anchor'][0],gy-item['anchor'][1]),axis=1).tolist())
    def card(uv):
        x,y=projected(*uv)
        n=int(stage[y-50:y,x-14:x+14].sum());behind=sum(uv)<sum(foot)
        return {'uv':list(uv),'behind':behind,'raw_pixels':n,'covered_fraction':round(n/1400,4) if behind else 0.}
    uv=np.stack((xyz[:,0],-xyz[:,1]),axis=1);plan=uv[tri]
    xspan=float(np.ptp(uv[:,0]-uv[:,1]));bx=m.getbbox()
    bbox=tuple(round((v/2+RECT[i%2])*2/3,2) for i,v in enumerate(bx))
    report={'foot':foot,'height_m':round(float(xyz[:,2].max())-.015,3),'camera_width_m':round(xspan/np.sqrt(2),3),
            'stream_bbox':bbox,'stream_size_wh':[round(bbox[2]-bbox[0],2),round(bbox[3]-bbox[1],2)],
            'mask_rect':RECT,'cards':[card(uv) for uv in STANDING],'seats':[card((11.9,6.66))],
            'obstacles':bands(plan),'east_wall_gap_m':round(13-float(uv[:,0].max()),4),
            'triangles_in_fixture_plan':{k:intersects(plan,v) for k,v in SOLIDS.items()},'lighting':lights}
    report['obstacles']=[[round(float(n),4) for n in box] for box in report['obstacles']]
    assert 3.18 <= report['height_m'] <= 3.22 and 1.77 <= report['camera_width_m'] <= 1.83
    assert 0 < len(report['obstacles']) <= 24 and report['east_wall_gap_m'] >= 0
    jsonout('clearance.json',report);print({k:v for k,v in report.items() if k not in ('cards','obstacles')})
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--revision',type=int,default=3);args=ap.parse_args()
    verify(OUT/('pass'+str(args.revision))/'result')
