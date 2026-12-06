"""Exercise independent winter clocks with registered pack sprites and preview weather."""
from functools import lru_cache
import hashlib,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
from winter_motion26 import clip,flash
from winter09_finish import flakes
from winter09c_gifts import scene_depth

ART=Path(__file__).resolve().parent
REVIEW=ART/'xmas/rev09'
WORK=ART/'xmas/prod09'
def read(p):return json.loads(p.read_bytes())
def at(u,v):return (900+60*(u-v),350+30*(u+v))
@lru_cache(maxsize=384)
def rgba(path):return Image.open(path).convert('RGBA')
def train_cells():
    folder=WORK/'train';rows=read(folder/'atlases.json');out=folder/'cells';out.mkdir(exist_ok=True)
    for row in rows:
        a=rgba(folder/(row['name']+'-atlas.png'));w,h=row['w'],row['h']
        for i in range(row['frames']):
            x=i%row['cols']*2*w;y=i//row['cols']*2*h
            c=a.crop((x,y,x+2*w,y+2*h));b=c.getchannel('A').getbbox()
            assert b and min(*b[:2],2*w-b[2],2*h-b[3])>0
            name=row['name']+'-%02d'%i
            c.save(out/(name+'@2x.png'));c.resize((w,h),Image.Resampling.LANCZOS).save(out/(name+'.png'))
    return out

class Playback:
    def __init__(self,xmas,root,depth=None,train_path=None):
        self.x=xmas;self.root=root;self.depth=scene_depth() if depth is None else depth
        self.train_path=train_path
    def actors(self,image,t,events=False):
        im=image.convert('RGBA');scale=im.width/1920
        def put(row,foot,f=0,z=None,custom=None):
            tile=rgba(custom or self.root/row['file'])
            w,h=row['w'],row['h'];col=f%row.get('columns',1);r=f//row.get('columns',1)
            cell=tile.crop((col*w,r*h,(col+1)*w,(r+1)*h))
            x,y=[round(c-n) for c,n in zip(foot,row['anchor'])]
            if z is not None:
                mask=np.array(cell.getchannel('A'));mask[self.depth[y:y+h,x:x+w]>z]=0;cell.putalpha(Image.fromarray(mask))
            im.alpha_composite(cell.resize((max(1,round(w*scale)),max(1,round(h*scale))),Image.Resampling.LANCZOS),(round(x*scale),round(y*scale)))
        def contact(foot,sx,sy,gain):
            cx,cy=foot
            left,top=round((cx-3*sx)*scale),round((cy-3*sy)*scale)
            w,h=max(2,round(6*sx*scale)),max(2,round(6*sy*scale))
            yy,xx=np.indices((h,w))
            opacity=gain*255*np.exp(-.5*((xx+.5+left-cx*scale)/(sx*scale))**2-.5*((yy+.5+top-cy*scale)/(sy*scale))**2)
            shadow=Image.new('RGBA',(w,h),(0,0,0,0))
            shadow.putalpha(Image.fromarray(np.rint(opacity).astype(np.uint8)))
            im.alpha_composite(shadow,(left,top))
        tr=self.x['train'];p=tr['path'];cars=[]
        for i,k in enumerate(tr['consist']):
            a=tr['start_angle_rad']+(t*tr['speed_tiles_s']-i*tr['gap_tiles'])/p['radius']
            u=p['center'][0]+p['radius']*math.cos(a);v=p['center'][1]+p['radius']*math.sin(a)
            cell=round(((a+math.pi/2)%math.tau)/math.tau*tr['directions'])%tr['directions'];row=tr['cars'][k][cell]
            x,y=at(u,v);z=1000+round(100*(u+v));custom=self.train_path/Path(row['file']).name if self.train_path else None
            cars.append((z,row,(x,y-p['height_px']),custom))
        for z,row,pt,custom in sorted(cars,key=lambda c:c[0]):put(row,pt,z=z,custom=custom)
        deer=self.x['roof']['reindeer']
        for pt in deer['feet']:contact(pt,16.5,4.5,.36)
        for i,pt in enumerate(deer['feet']):put(deer['sheet'],pt,(int(t*deer['fps'])+4*i)%deer['sheet']['frames'])
        s=self.x['roof']['santa'];path=np.asarray(s['path']);ds=np.linalg.norm(np.diff(path,axis=0),axis=1)
        travel=ds.sum()/s['speed_px_s'];clock=t%(2*travel+5)
        if not events or clock<2:kind='rummage';pt=path[0]
        elif clock<2+travel:kind='walk_out';pt=None;dist=(clock-2)*s['speed_px_s']
        elif clock<5+travel:kind='idle';pt=path[-1]
        else:kind='walk_back';pt=None;dist=(2*travel+5-clock)*s['speed_px_s']
        if pt is None:
            j=0 if dist<=ds[0] else 1
            pt=path[j]+(path[j+1]-path[j])*(dist-(ds[0] if j else 0))/ds[j]
        contact(pt,10.5,4.5,.30)
        put(s[kind],pt,int(clock*s['fps'])%s[kind]['frames'])
        sn=self.x['snowman'];moment=t%12
        mode='intact' if not events or moment<5 else 'hit' if moment<5+sn['hit']['frames']/sn['fps'] else 'flat'
        contact(at(*sn['uv']),19.5,6,.34 if mode!='flat' else .15)
        put(sn[mode],at(*sn['uv']),int(max(0,moment-5)*sn['fps'])%sn[mode]['frames'])
        for i,ice in enumerate(self.x['icicles']):
            hang=np.asarray(ice['hang_px']);land=np.asarray(ice['land_px']);tick=(t-i*1.35)%12
            if not events or tick<5:put(ice['sprite'],hang)
            elif tick<5.55:put(ice['sprite'],hang+(land-hang)*((tick-5)/.55)**2)
            elif tick<5.55+ice['shatter']['frames']/ice['fps']:put(ice['shatter'],land,min(ice['shatter']['frames']-1,int((tick-5.55)*ice['fps'])))
        return im.convert('RGB')

def preflight(draft=None):
    contract=read(REVIEW/'sprite-contract09c.json');cells=train_cells()
    pb=Playback(contract['xmas'],REVIEW,train_path=cells)
    d=draft or WORK/'draft';frames=[Image.open(d/('phase-%02d.png'%i)).convert('RGB') for i in range(49)]
    fallback=read(ART/'out10x/manifest.json')
    fest=next(r for r in fallback['render_layers'] if r['name']=='christmas_festoon')
    static=[(REVIEW,q) for q in [contract['xmas']['tree']['cutout'],*contract['occluders'].values()]]+[(ART/'out10x',fest)]
    for i,base in enumerate(frames):
        im=base.convert('RGBA');scale=im.width/1920
        for root,row in static:
            im.alpha_composite(rgba(root/row['file']).resize((round(row['w']*scale),round(row['h']*scale)),Image.Resampling.LANCZOS),(round(row['x']*scale),round(row['y']*scale)))
        frames[i]=im.convert('RGB')
    data=np.array(frames);unique=len({hashlib.sha256(a).digest() for a in data[:-1]})
    seam=np.abs(data[0].astype(int)-data[-1]);f=flash(data)
    assert unique==48 and np.sqrt(np.mean(seam**2))<.5 and f['peak_fraction_with_channel_step_over_51']<.25
    light=Image.open(REVIEW/'snow-light09c.png').convert('RGB').filter(ImageFilter.GaussianBlur(2))
    peak=0;changed=0;dry=0
    def movie():
        nonlocal peak,changed,dry
        previous=None
        for i in range(24*24):
            im=pb.actors(frames[i%48],i/24,True)
            arr=np.array(flakes(im,light,t=i/24))
            diff=np.max(np.abs(arr.astype(int)-np.asarray(im)),axis=2)
            changed+=np.count_nonzero(diff);dry=max(dry,int(diff[90:110,225:260].max()))
            if previous is not None:peak=max(peak,float((np.abs(arr.astype(int)-previous).max(2)>51).mean()))
            previous=arr;yield arr
    clip(WORK/'cheap-full-length.mp4',movie(),24)
    assert peak<.25 and changed>0 and dry==0,(peak,changed,dry)
    tree=np.fromfile(REVIEW/'layout09c/tree-z.bin','<u2').reshape(1080,1920)
    coverage={}
    for role,coords in [('clerk',fallback['staff_positions']['snack_clerks']),('customer',fallback['customer_positions']['snack'])]:
        if role=='customer':coords=read(REVIEW/'layout09c/routes.json')['snack'];coords=[r[0] for r in coords]
        for j,(u,v) in enumerate(coords):
            x,y=map(round,at(u,v));crop=tree[y-50:y,x-14:x+14];coverage[role+' ABC'[j+1]]=dict(uv=[u,v],tree_overlap=float((crop>0).mean()),front_loss=float((crop>1000+round(100*(u+v))).mean()))
    report=dict(phases=unique,frames=576,seconds=24,seam_max=int(seam.max()),seam_rms=float(np.sqrt(np.mean(seam**2))),flash=f,assembled_flash_peak=peak,snow_changed_samples=int(changed),dry_interior_max=dry,register_cards=coverage)
    (WORK/'preflight.json').write_text(json.dumps(report,indent=2));print(report)
if __name__=='__main__':
    import sys
    preflight(Path(sys.argv[1]) if len(sys.argv)>1 else None)
