"""Assemble the weather still and review sheets, then check layout-A assets and motion."""
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
from winter09_finish import flakes
from winter09_sheets import card,OUT,ART
from winter09c_plan import draw_plan
from winter09c_gifts import scene_depth,gift_sampler

WORK=OUT/'layout09c'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def check_motion(train):
    depth=scene_depth()
    masks={}
    for name,rows in train['cars'].items():
        for i,row in enumerate(rows):
            cy,cx=np.where(np.asarray(Image.open(OUT/row['file']).getchannel('A'))>96)
            masks[name,i]=(cx-row['anchor'][0],cy-row['anchor'][1])
    path=train['path'];radius=path['radius'];count=train['directions']
    frames=[];signature=[]
    for degree in range(361):
        frame=[];state=[]
        for i,name in enumerate(train['consist']):
            a=train['start_angle_rad']+train['direction']*(math.radians(degree)-i*train['gap_tiles']/radius)
            u=path['center'][0]+radius*math.cos(a);v=path['center'][1]+radius*math.sin(a)
            angle=(a+train['direction']*math.pi/2)%math.tau
            cell=int(math.floor(angle/math.tau*count+.5))%count
            x=round(900+60*(u-v));y=round(350+30*(u+v)-path['height_px'])
            dx,dy=masks[name,cell]
            visible=depth[y+dy,x+dx]<=1000+round(100*(u+v))
            frame.append(float(np.mean(visible)));state.append((cell,x,y))
        signature.append(state);frames.append(max(frame))
    assert signature[0]==signature[-1]
    return dict(sampled_angles=360,any_car_half_visible=sum(v>=.5 for v in frames[:-1]),
                any_car_tenth_visible=sum(v>=.1 for v in frames[:-1]),closed_at_360=True,
                seconds_per_lap=round(math.tau*radius/train['speed_tiles_s'],4),
                method='Registered page sprites against fallback room layers and revised tree depth. Real geometry ray results are in sweep.json.')

def run():
    raw=Image.open(OUT/'beauty09c.png').convert('RGB')
    still=flakes(raw,light_image=Image.open(OUT/'snow-light09c.png').convert('RGB').filter(ImageFilter.GaussianBlur(2)))
    assert still.size==(1280,720)
    still.save(OUT/'lobby09c.png')
    card('lobby','Christmas lobby · West-floor railway',(0,0,1280,720),still,'09c',False)
    draw_plan()
    c=read(OUT/'sprite-contract.json')
    assert sha(OUT/'sprite-contract.json')==sha(OUT/'sprite-contract09c.json')
    paths=set()
    def visit(o):
        if isinstance(o,list):
            for row in o:visit(row)
        if isinstance(o,dict):
            for k,v in o.items():
                if k in ('file','file_2x'):paths.add(v)
                else:visit(v)
    visit(c)
    assert all((OUT/p).is_file() for p in paths)
    prev=read(OUT/'verification09b.json')['sha256']
    assert all(sha(OUT/p)==h for p,h in prev.items())
    packs={}
    for name,meta in read(ART/'xmas/final26/pack-hashes.json').items():
        pack=ART/name;inventory=pack/'checksums.json'
        assert sha(inventory)==meta['checksum_manifest_sha256']
        rows=read(inventory)
        entries=rows.items() if isinstance(rows,dict) else ((r['file'],r['sha256']) for r in rows)
        for filename,digest in entries:
            assert sha(pack/filename)==digest,filename
        assert len(rows)+1==meta['verified_files']
        packs[name]=len(rows)+1
    loss=gift_sampler()
    gift_losses=[loss(*p) for p in c['xmas']['tree']['gifts']]
    assert gift_losses==[0,0,0]
    routes=read(WORK/'routes.json')
    assert not routes['failed'] and routes['tree']['moves']==c['xmas']['tree']['moves']
    proof=dict(fallback_sha256_files=packs,previous_draft_sha256_files=len(prev),
               runtime_images=len(paths),sprite_sha256={p:sha(OUT/p) for p in sorted(paths)},
               gift_opaque_pixels_hidden=gift_losses,motion=check_motion(c['xmas']['train']),
               sha256={p:sha(OUT/p) for p in ('beauty09c.png','snow-light09c.png','lobby09c.png','lobby09c.blend',
                       'compare-lobby09c.jpg','floor-plan09c.png','sprite-contract09c.json','layout09c/sweep.json',
                       'layout09c/footprint.json','layout09c/routes.json')})
    (OUT/'verification09c.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
    print({k:v for k,v in proof.items() if k not in ('sha256','sprite_sha256')})

if __name__=='__main__':run()
