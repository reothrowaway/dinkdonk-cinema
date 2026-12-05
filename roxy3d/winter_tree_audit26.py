"""Audit the measured tree silhouette, real triangles in plan, and a conservative route footprint."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from winter_clearance26 import STANDING,projected
ART=Path(__file__).resolve().parent
OUT=ART/'xmas'/'tree04'
MARKS={'bench':[11.9,6.66],'clawEntrance':[12.95,7],'clawTurn':[12.95,8.5],'clawPlayer':[12.32,8.5],
       'cat':[12.85,7.12],'janny':[12.2,5.4],'gnomeBench':[12.2,6.1],'gnomeDance':[12.6,4.35],
       'look':[11.85,5.65],'santa':[12.33,5.76],'gift1':[12.58,5.84],'gift2':[12.86,5.84],'gift3':[12.35,5.84]}
MOVES={'janny':[11.66,5.52],'gnomeBench':[11.54,6.64],'santa':[12.91,6.57],
       'gift1':[12.76,6.21],'gift2':[12.96,6.13],'gift3':[12.77,6.47]}
# The entrance-door open leaves and runway below are the rectangles from the native guestRoute.
SOLIDS={'bench':[11.2,6,12.6,6.4],'claw':[11.95,7.5,12.7,8.25],'standee':[12.15,4.92,12.67,5.14],
        'counter':[5.6,3.5,11.601,4.615],'jukebox':[11.68,3.4,12.18,3.88],
        'front swing left':[8.47,8.34,8.92,9.05],'front swing right':[10.08,8.34,10.53,9.05]}

def intersects(tris,box):
    lo=np.array(box[:2]);hi=np.array(box[2:])
    cand=tris[np.all(tris.max(1)>=lo,axis=1)&np.all(tris.min(1)<=hi,axis=1)]
    if not len(cand):return 0
    corners=np.array([[lo[0],lo[1]],[hi[0],lo[1]],[hi[0],hi[1]],[lo[0],hi[1]]])
    ok=np.ones(len(cand),bool)
    for i in range(3):
        edge=cand[:,(i+1)%3]-cand[:,i]
        normal=np.stack([-edge[:,1],edge[:,0]],axis=1)
        p=np.einsum('ntk,nk->nt',cand,normal);r=normal@corners.T
        ok&=(p.min(1)<=r.max(1))&(p.max(1)>=r.min(1))
    return int(ok.sum())

def bands(tris):
    # Clip every edge at both strip boundaries. Each box covers the continuous
    # triangles in its own strip; padding for the guest's foot belongs to guestRoute.
    rows=[];xmin=tris[:,:,0].min();xmax=tris[:,:,0].max()
    cuts=np.linspace(xmin-.0001,xmax+.0001,13)
    for lo,hi in zip(cuts,cuts[1:]):
        a=tris[(tris[:,:,0].min(1)<=hi)&(tris[:,:,0].max(1)>=lo)]
        if not len(a):continue
        vs=[a[:,:,1][(a[:,:,0]>=lo)&(a[:,:,0]<=hi)]]
        for x in (lo,hi):
            for i in range(3):
                p=a[:,i];q=a[:,(i+1)%3];dx=q[:,0]-p[:,0]
                hit=(np.abs(dx)>1e-10)&((p[:,0]-x)*(q[:,0]-x)<=0)
                vs.append(p[hit,1]+(x-p[hit,0])/dx[hit]*(q[hit,1]-p[hit,1]))
        valid=np.concatenate(vs)
        rows.append([np.floor(lo*10000)/10000,np.floor(valid.min()*10000)/10000,
                     np.ceil(hi*10000)/10000,np.ceil(valid.max()*10000)/10000])
    return rows

def plan_diameter(points):
    p=np.unique(points,axis=0).tolist()
    def half(seq):
        hull=[]
        for x,y in seq:
            while len(hull)>=2:
                a,b=hull[-2:]
                if (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])>0:break
                hull.pop()
            hull.append((x,y))
        return hull[:-1]
    h=np.array(half(p)+half(reversed(p)))
    return round(float(np.linalg.norm(h[:,None]-h[None,:],axis=2).max()),4)

def audit():
    ob=np.load(OUT/'mesh.npz');a=ob['xyz'].astype(float);foot=ob['foot']
    u,v,z=a[:,0],-a[:,1],a[:,2]
    xy=np.stack((900+60*(u-v),350+30*(u+v)-73.484692*z),axis=1)
    tris=ob['tri'];pts=np.rint(xy).astype(int).tolist()
    im=Image.new('1',(1920,1080));draw=ImageDraw.Draw(im)
    for f in tris:draw.polygon([tuple(pts[i]) for i in f],fill=1)
    im.save(OUT/'tree-mask.png');m=np.asarray(im)
    def card(uv,w=28,h=50):
        x,y=projected(*uv);a=x-w//2;b=y-h
        n=int(m[b:y,a:a+w].sum())
        return {'uv':list(uv),'front':bool(sum(uv)>=sum(foot)),'pixels':n,'fraction':round(n/(w*h),4)}
    data={'foot':foot.tolist(),'height_m':round(z.max()-.015,4),'width_px':round(float(np.ptp(xy[:,0])),2),
          'camera_width_m':round(float(np.ptp(u-v)/np.sqrt(2)),4),'bounds_uv':[u.min(),v.min(),u.max(),v.max()],
          'cards':[card(uv) for uv in STANDING],'marks':{k:card(p,24,18) if k.startswith('gift') else card(p) for k,p in MARKS.items()}}
    (OUT/'spot-moves.json').write_text(json.dumps(MOVES,indent=2))
    for name,p in MOVES.items():
        data['marks'][name+'_moved']=card(p,24,18) if name.startswith('gift') else card(p)
    plan=np.stack((u,v),axis=1)[tris]
    data['triangles_in_solids']={k:intersects(plan,r) for k,r in SOLIDS.items()}
    front=json.loads((ART/'out10t/manifest.json').read_bytes())['door_anims']
    for door in front:
        # A conservative full-opening-width swing in either direction of the rear wall.
        q=np.array(door['opening_world']);u0=q[:,0].min();u1=q[:,0].max();span=u1-u0
        data['triangles_in_solids'][door['id']+' swing']=intersects(plan,(u0-span,-span,u1+span,span))
    data['plan_diameter_m']=plan_diameter(np.stack((u,v),axis=1))
    data['route_wall_clearance_m']=round(12.99-u.max(),4)
    data['east_wall_clearance_m']=round(13.-u.max(),4)
    data['obstacles']=bands(plan)
    data['sheet_overlaps']={e['id']:int(m[e['y']:e['y']+e['h'],e['x']:e['x']+e['w']].sum())
                            for e in json.loads((ART/'out10t/manifest.json').read_bytes())['door_anims']}
    (OUT/'clearance.json').write_text(json.dumps(data,indent=2))
    print({k:data[k] for k in ('height_m','width_px','camera_width_m','bounds_uv','triangles_in_solids','sheet_overlaps')})
    print('cards',[(row['uv'],row['fraction'],row['front']) for row in data['cards'] if row['pixels']])
    print('marks',[(k,v['fraction'],v['front']) for k,v in data['marks'].items()])
if __name__=='__main__':audit()
