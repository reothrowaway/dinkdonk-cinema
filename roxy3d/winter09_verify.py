"""Validate the draft deliverables, layer recomposition, gift depth and frozen packs."""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from winter09_contract import ART,OUT,read,write
from winter09_finish import polygon,SIZE

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def color(im):
    im=im.convert('RGB').resize(SIZE,Image.Resampling.LANCZOS)
    a=np.asarray(im,dtype=float);h,s,v=np.asarray(im.convert('HSV'),dtype=float).transpose(2,0,1)
    h*=360/255;s/=255
    y,x=np.indices(h.shape);roadv=(1.5*y+100-.75*x)/60
    masks={'interior':polygon([(408,395),(600,208),(1112,457),(941,557),(762,579),(571,456)])>.5,
           'concessions':polygon([(628,329),(665,306),(1005,479),(971,526),(623,422)])>.5,
           'road':(x<480)&(roadv>11.3)&(roadv<13.2),'roof':(x>995)&(x<1105)&(y>9)&(y<71)}
    return {k:{'amber_percent':round(100*np.mean((h[m]>12)&(h[m]<52)&(s[m]>.25)&(v[m]>40)),2),
               'median_rgb':np.median(a[m],axis=0).astype(int).tolist(),
               'p90_chroma':float(np.percentile(np.ptp(a[m],axis=1),90))} for k,m in masks.items()}
def main():
    contract='sprite-contract09.json' if (OUT/'sprite-contract09.json').exists() else 'sprite-contract.json'
    c=read(OUT/contract)
    tree=c['xmas']['tree'];base=tree['cutout'];bands=base['front_cutouts']
    for scale,k in [(1,'file'),(2,'file_2x')]:
        recon=Image.new('RGBA',(base['w']*scale,base['h']*scale))
        for band in bands:
            recon.alpha_composite(Image.open(OUT/band[k]),((band['x']-base['x'])*scale,(band['y']-base['y'])*scale))
        full=np.array(Image.open(OUT/base[k]));arr=np.array(recon)
        assert np.array_equal(arr[:,:,3],full[:,:,3]) and np.array_equal(arr[full[:,:,3]>0],full[full[:,:,3]>0]),scale
    runtime=read(ART/'out10x/manifest.json');gift=runtime['items']['gift_floor']
    alpha=np.asarray(Image.open(ART/'out10x'/gift['file']).getchannel('A'))>96
    def gift_loss(uv):
        u,v=uv;x=round(900+60*(u-v))-gift['anchor'][0];y=round(350+30*(u+v))-gift['anchor'][1]
        z=1000+round(100*(u+v));blocked=np.zeros_like(alpha)
        for layer in runtime['render_layers']+bands:
            if layer.get('name')=='christmas_tree' or layer['z_index']<=z:continue
            l=x-layer['x'];t=y-layer['y']
            if l>=layer['w'] or t>=layer['h'] or l+gift['w']<=0 or t+gift['h']<=0:continue
            folder=OUT if layer in bands else ART/'out10x'
            blocked|=np.asarray(Image.open(folder/layer['file']).getchannel('A').crop((l,t,l+gift['w'],t+gift['h'])))>96
        return int((blocked&alpha).sum())
    losses=[gift_loss(uv) for uv in tree['gifts']]
    assert not any(losses),losses
    frozen={}
    inventories=read(ART/'xmas/final26/pack-hashes.json')
    for pack in ('out10x','out10xm','out10xl','out10xitems'):
        inventory=ART/pack/'checksums.json'
        assert sha(inventory)==inventories[pack]['checksum_manifest_sha256'],pack
        rows=read(inventory)
        if isinstance(rows,dict):
            rows=[{'file':key,'sha256':value} for key,value in rows.items()]
        for row in rows:
            p=ART/pack/row['file']
            assert ('bytes' not in row or p.stat().st_size==row['bytes']) and sha(p)==row['sha256'],p
        frozen[pack]=len(rows)+1
    assert len(list(OUT.glob('compare-*09.jpg')))==9
    for p in (OUT/'sprites').glob('*.png'):
        with Image.open(p) as im:im.verify()
    files=[*sorted((OUT/'sprites').glob('*.png')),*sorted(OUT.glob('compare-*09.jpg')),*sorted(OUT.glob('concept-*.png')),
           *(OUT/p for p in ('lobby09.png','lobby09.blend',contract,'sprite-checks.json','routes.json','footprint.json'))]
    write(OUT/'review-sha256.json',{p.relative_to(OUT).as_posix():sha(p) for p in files})
    readings={label:color(Image.open(p)) for label,p in [('08',ART/'xmas/fixes08/lobby-fixes08.png'),('09',OUT/'lobby09.png'),('concept',OUT/'concept-lobby09.png'),('viewer',ART/'xmas/feedback/user-concept-6dec.png')]}
    result=dict(frozen=frozen,checksum_files=len(files),sprite_images=len(list((OUT/'sprites').glob('*.png'))),
                tree_bands=len(bands),tree_recomposes_exactly=[1,2],gift_covered_pixels=losses,color=readings)
    write(OUT/'verification.json',result)
    print(json.dumps(result))
if __name__=='__main__':main()
