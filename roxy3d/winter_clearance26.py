"""Evaluate the projected triangle silhouette, original Job 25 targets and current winter marks."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'
FOOT=(12.72,6.65)
STANDING=[(3.45,7.4),(3.45,6),(4.85,7.4),(4.85,6),(11.9,6.66),(11.76,8.5),
          (11.97,4.14),(12.36,4.26),(12.76,4.5),(12.93,4.18)]
STANDING += [(5.47+i*.62,7.4) for i in range(7)]+[(9-i*.62,8.25) for i in range(7)]
for u,v in [(10.8,7.2),(11,5.35),(5.9,8.35)]:
    STANDING += [(u+.42*a,v+.42*b) for a,b in [(-1,1),(1,-1),(-.95,-.95),(1,1)]]
MARKS={'bench seat':(11.9,6.66),'claw entrance':(12.95,7),'claw turn':(12.95,8.5),
       'claw player':(12.32,8.5),'cat':(12.85,7.12),'janny':(12.2,5.4),
       'gift 1':(12.62,6.98),'gift 2':(12.84,6.92),'gift 3':(12.48,7.06),
       'Santa':(12.45,7.35),'look':(11.68,7.18)}

def projected(u,v):
    return round(900+60*(u-v)), round(350+30*(u+v))

def evaluate(mask,foot,doors):
    x,y=projected(*foot)
    x0,y0=projected(*FOOT)
    def overlap(box):
        a,b,c,d=box
        return int(mask[b-y+y0:d-y+y0,a-x+x0:c-x+x0].sum())
    def card(uv,w=28,h=50):
        a,b=projected(*uv)
        return overlap((a-w//2,b-h,a+(w+1)//2,b))
    return {'foot':foot,'standing_overlaps':[{'uv':uv,'pixels':card(uv)} for uv in STANDING if card(uv)],
            'doors':[overlap((d['x'],d['y'],d['x']+d['w'],d['y']+d['h'])) for d in doors],
            'bench_rectangle':overlap((1230,860,1291,896)),
            'marks':{k:{'overlap_px':card(p,24,18) if k.startswith('gift') else card(p),
                        'front_of_tree':sum(p)>=sum(foot)} for k,p in MARKS.items()}}

if __name__=='__main__':
    ob=np.load(WORK/'tree.npz')
    mask=Image.new('1',(1920,1080)); draw=ImageDraw.Draw(mask)
    points=ob['xy'].round().astype(int).tolist()
    for tri in ob['faces']:
        draw.polygon([tuple(points[i]) for i in tri],fill=1)
    mask.save(WORK/'tree-mask.png')
    a=np.asarray(mask)
    doors=json.loads((ART/'out10t/manifest.json').read_bytes())['door_anims']
    current=evaluate(a,FOOT,doors)
    candidates=[]
    # Within the east end bay, keep the entire bough radius clear of the bench and wall.
    radius=float(ob['radius'])
    solids=[(11.2,6,12.6,6.4),(11.95,7.5,12.70,8.25),(12.15,4.92,12.67,5.14)]
    for u in np.arange(11.5,13-radius,.025):
        for v in np.arange(5.1,7.45,.025):
            at=(round(float(u),3),round(float(v),3))
            if any(l-radius<=u<=rr+radius and t-radius<=v<=b+radius for l,t,rr,b in solids):continue
            if any(abs(u-x)<radius+.14 and abs(v-y)<radius+.14 for x,y in MARKS.values()):continue
            r=evaluate(a,at,doors)
            if r['bench_rectangle'] or r['standing_overlaps'] or any(r['doors']):continue
            if any(row['overlap_px'] and not row['front_of_tree'] for row in r['marks'].values()):continue
            candidates.append((np.hypot(u-FOOT[0],v-FOOT[1]),at))
    current.update(radius=radius,height=float(ob['height']),alternatives=sorted(candidates)[:4])
    if candidates:
        current['proposed_clearance']=evaluate(a,min(candidates)[1],doors)
    (WORK/'clearance.json').write_text(json.dumps(current,indent=2))
    print(json.dumps(current))
