"""Check the page-drawn gift against the real alpha/depth of all nearer artwork."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ART=Path(__file__).resolve().parent
WORK=ART/'xmas/rev09/layout09c'
def scene_depth(pack=ART/'out10x',marquee=ART/'out10xm',tree_depth=WORK/'tree-z.bin'):
    m=json.loads((pack/'manifest.json').read_text())
    d=np.fromfile(tree_depth,'<u2').reshape((1080,1920)).astype(np.int32)
    canopy=json.loads((marquee/'marquee.json').read_text())
    for folder,rows in ((pack,m['render_layers']),(marquee,canopy['render_layers'])):
        for row in rows:
            if row['name']=='christmas_tree' or row.get('parent')=='christmas_tree':continue
            mask=np.asarray(Image.open(folder/row['file']).convert('RGBA').getchannel('A'))>96
            y,x=row['y'],row['x']
            l,t=max(0,x),max(0,y);r,b=min(1920,x+row['w']),min(1080,y+row['h'])
            if r<=l or b<=t:continue
            sub=d[t:b,l:r];mask=mask[t-y:b-y,l-x:r-x]
            sub[mask]=np.maximum(sub[mask],row['z_index'])
    return d

def gift_sampler():
    pack=ART/'out10x'
    m=json.loads((pack/'manifest.json').read_text())
    d=scene_depth()
    g=m['items']['gift_floor']
    cy,cx=np.where(np.asarray(Image.open(pack/g['file']).getchannel('A'))>96)
    cy-=g['anchor'][1];cx-=g['anchor'][0]
    def loss(u,v):
        x=round(900+60*(u-v));y=round(350+30*(u+v))
        return int((d[y+cy,x+cx]>1000+round(100*(u+v))).sum())
    return loss
