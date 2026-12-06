"""Export review-only 1x/2x sprites, car directions, measured cutouts and playback contract."""
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
from winter09_finish import grade

ART=Path(__file__).resolve().parent
OUT=ART/'xmas/rev09'
FOLD=OUT/'sprites'
def read(p):return json.loads(Path(p).read_bytes())
def write(p,data):p.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
def pair(name,hi):
    lo=hi.resize((hi.width//2,hi.height//2),Image.Resampling.LANCZOS)
    for im,suffix in [(lo,''),(hi,'@2x')]:im.save(FOLD/(name+suffix+'.png'))
    return {'file':'sprites/'+name+'.png','file_2x':'sprites/'+name+'@2x.png'}
def coords(x,y,z):
    d=(1.5*x-900)/60;s=(1.5*y-350+73.484692*z)/30
    return ((s+d)/2,(s-d)/2)
def split_tree(hi,rect,depth_range=(17.,21.),foot=(12.8,6.52)):
    x,y,w,h=rect
    depth=Image.open(OUT/'tree-plan-depth.png').convert('RGBA')
    depth=depth.resize(hi.size,Image.Resampling.NEAREST)
    # Extend depth into antialiased edge pixels before quantizing. Keep real
    # interior samples, which include lower gaps between branches and parcels.
    plane=depth.getchannel('R')
    for _ in range(3):
        value=np.asarray(plane)
        plane=Image.fromarray(np.where(value>0,value,np.asarray(plane.filter(ImageFilter.MaxFilter(3)))).astype('uint8'))
    images={}
    for scale in [1,2]:
        size=(w*scale,h*scale);rgba=np.array(hi.resize(size,Image.Resampling.LANCZOS))
        raw=np.array(plane.resize(size,Image.Resampling.NEAREST),dtype=float)
        low,high=depth_range
        band=np.floor((low+(high-low)*raw/255)*8).astype(int)
        # Diffuse/bloom fringe beyond the first surface takes trunk depth.
        band[raw==0]=round(sum(foot)*8)
        for k in np.unique(band[rgba[:,:,3]>0]):
            data=rgba.copy();data[:,:,3]=np.where(band==k,rgba[:,:,3],0)
            images[int(k),scale]=Image.fromarray(data)
    layers=[]
    for k in sorted({k for k,_ in images}):
        pts=[]
        for scale in (1,2):
            im=images.get((k,scale))
            if im is not None:
                l,t,r,b=im.getchannel('A').getbbox()
                pts.append((l//scale,t//scale,math.ceil(r/scale),math.ceil(b/scale)))
        l=min(p[0] for p in pts);t=min(p[1] for p in pts);r=max(p[2] for p in pts);b=max(p[3] for p in pts)
        name='tree-front-%03d'%k
        for scale,tag in [(1,''),(2,'@2x')]:
            im=images.get((k,scale),Image.new('RGBA',(w*scale,h*scale)))
            im.crop((l*scale,t*scale,r*scale,b*scale)).save(FOLD/(name+tag+'.png'))
        layers.append(dict(file='sprites/'+name+'.png',file_2x='sprites/'+name+'@2x.png',x=x+l,y=y+t,w=r-l,h=b-t,z_index=1000+round(100*(k+.5)/8)))
    return layers
def run():
    FOLD.mkdir(exist_ok=True)
    layout=read(OUT/'atlas-layout.json'); files={};audit={}
    for row in layout['atlases']:
        n=row['name'];cw=row['w'];ch=row['h'];cols=row['cols'];count=row['frames']
        im=Image.open(OUT/(n+'-atlas.png')).convert('RGBA')
        assert im.size==(2*cols*cw,2*math.ceil(count/cols)*ch),n
        poses=[]
        for i in range(count):
            x=i%cols*2*cw;y=i//cols*2*ch;cell=im.crop((x,y,x+2*cw,y+2*ch))
            alpha=np.asarray(cell.getchannel('A'))
            assert alpha.max()>128 and not any(q.any() for q in (alpha[0],alpha[-1],alpha[:,0],alpha[:,-1])),(n,i)
            poses.append(hashlib.sha256(cell.tobytes()).hexdigest())
            if n.startswith('train-'):
                name=n+'-%02d'%i
                files[name]=dict(**pair(name,cell),w=cw,h=ch,anchor=row['anchor'],angle_deg=22.5*i)
        if not n.startswith('train-'):
            files[n]=dict(**pair(n,im),w=cw,h=ch,anchor=row['anchor'],columns=cols,rows=math.ceil(count/cols),frames=count)
        audit[n]={'frames':count,'unique':len(set(poses)),'clear_border':True}
        if count>1:assert len(set(poses))>=count//2,(n,'insufficient motion')
    m=read(ART/'out10x/manifest.json')
    routes=read(OUT/'routes.json')
    cutouts={}
    for label,rect in layout['cutouts'].items():
        x,y,w,h=rect
        hi=Image.open(OUT/(label+'.png')).convert('RGBA')
        # Blender crop rounding can include one extra bottom scanline.
        hi=hi.crop((0,0,w*2,h*2))
        rgb=grade(hi,rect,subject=True).convert('RGBA');rgb.putalpha(hi.getchannel('A'))
        row=dict(**pair(label,rgb),x=x,y=y,w=w,h=h)
        if label=='xmas_tree':
            row['z_index']=2932;row['front_cutouts']=split_tree(rgb,rect)
        else:
            row['z_index']=next(q['z_index'] for q in m['render_layers'] if q.get('parent',q.get('name'))==label)
        cutouts[label]=row
    tree=routes['tree'];tree.update(cutout=cutouts['xmas_tree'],gifts_at_load=0,baked_parcels=5)
    train={'path':{'center':[12.45,6.95],'radius':.435,'height_px':2.87},'speed_tiles_s':.35,'gap_tiles':.393,
           'cars':{car:[files['train-'+car+'-%02d'%i] for i in range(16)] for car in ('engine','coach','caboose')}}
    roof={'space':'stage_px','reindeer':{'feet':[[1554,109.5],[1609.5,121.5]],'sheet':files['reindeer'],'fps':8},
          'santa':{'path':[[1755,180],[1740,135],[1688,107]],'speed_px_s':19,'fps':8,
                   'idle':files['santa-idle'],'walk_out':files['santa-out'],'walk_back':files['santa-back'],'rummage':files['santa-rummage']},
          'sleigh_foot':[1714.5,168],'sack_foot':[1776,189]}
    snowman={'uv':[5.4,11.0],'lane':'near','intact':files['snowman-intact'],'hit':files['snowman-hit'],'fps':16,'flat':files['snowman-flat']}
    icicles=[]
    for i,(x,y) in enumerate([(68,207),(106,236),(161,266),(192,286)]):
        # The lintels face v=8.82. Project the sidewalk directly below the root.
        z=(8.82-coords(x,y,0)[1])/(coords(x,y,1)[1]-coords(x,y,0)[1])
        icicles.append({'hang_px':[1.5*x,1.5*y],'land_px':[1.5*x,round(1.5*y+73.484692*(z-.025),2)],
                        'sprite':files['icicle-'+str(i+1)],'shatter':files['shatter'],'fps':16})
    result=dict(space=[1920,1080],files=files,xmas=dict(tree=tree,train=train,roof=roof,snowman=snowman,icicles=icicles),
                claw=routes['claw'],occluders={k:v for k,v in cutouts.items() if k!='xmas_tree'})
    write(OUT/'sprite-contract09.json',result)
    if not (OUT/'sprite-contract09c.json').exists():
        write(OUT/'sprite-contract.json',result)
    # Verify both native door overlays and every direction, including the transparent hold endpoints.
    for name in ('corridor_standee_1','corridor_standee_2'):
        row=cutouts[name];mask=Image.new('L',(1920,1080))
        mask.paste(Image.open(OUT/row['file']).getchannel('A'),(row['x'],row['y']))
        counts={}
        for d in m['door_anims']:
            sheet=Image.open(ART/'out10x'/d['file']).convert('RGBA').getchannel('A')
            a=np.asarray(mask.crop((d['x'],d['y'],d['x']+d['w'],d['y']+d['h'])))>32
            overlapping=0
            for i in range(d['frames']):
                x=(i%d['columns'])*d['w'];y=(i//d['columns'])*d['h']
                overlapping=max(overlapping,int((a&(np.asarray(sheet.crop((x,y,x+d['w'],y+d['h'])))>32)).sum()))
            counts[d['id']]=overlapping
        assert not any(counts.values()),(name,counts)
        audit[name]=counts
    write(OUT/'sprite-checks.json',audit)
    print(len(files),'sprite entries;',len(cutouts['xmas_tree']['front_cutouts']),'tree depth bands')
if __name__=='__main__':run()
