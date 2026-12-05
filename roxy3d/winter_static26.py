"""Publish the finished independent plates. Keep incomplete packs without runtime manifests."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFilter
import numpy as np
from measure_christmas26 import LOBBY

ART=Path(__file__).resolve().parent
WORK=ART/'xmas'/'canary'

def pair(source,target,name,rect):
    image=Image.open(source).convert('RGBA')
    if image.size!=(rect[2]*2,rect[3]*2):
        raise ValueError(f'{name} has unexpected crop {image.size} versus {rect}')
    if not image.getchannel('A').getbbox():raise ValueError(f'Empty {name}')
    target.mkdir(parents=True,exist_ok=True)
    records=[]
    for scale,tag in [(1,''),(2,'@2x')]:
        im=image if scale==2 else image.convert('RGBa').resize(rect[2:],Image.Resampling.BOX).convert('RGBA')
        arr=np.array(im);arr[arr[:,:,3]==0]=0
        path=target/f'{name}{tag}.png';Image.fromarray(arr).save(path)
        assert np.array_equal(np.asarray(Image.open(path)),arr)
        records.append(dict(file=path.name,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    return records

def verify_crops():
    crop_dir=WORK/'crops'
    names=['marquee','doors','tree','shopfronts']
    frames=[Image.open(crop_dir/(name+'.png')).convert('RGB') for name in names]
    widths=[max(frames[i].width,frames[i+2].width) for i in (0,1)]
    heights=[max(frames[i].height,frames[i+1].height)+28 for i in (0,2)]
    sheet=Image.new('RGB',(sum(widths),sum(heights)),(20,22,25));draw=ImageDraw.Draw(sheet)
    for i,(name,frame) in enumerate(zip(names,frames)):
        x=widths[0]*(i%2);y=heights[0]*(i//2)
        sheet.paste(frame,(x,y+25));draw.text((x+7,y+6),name+' / 2x native',fill='white')
    sheet.save(crop_dir/'native-crops.jpg',quality=95,subsampling=0)
    # All three exposures in the same fixed-camera coordinate system.
    region=(2240,680,3288,1488)
    mask=Image.new('1',frames[1].size)
    for points in LOBBY['doors']:
        ImageDraw.Draw(mask).polygon([(4*x-region[0],4*y-region[1]) for x,y in points],fill=1)
    def luma(im):
        rgb=np.asarray(im.convert('RGB'))[np.asarray(mask)]
        return round(float((rgb@np.array([.2126,.7152,.0722])).mean()),2)
    result={'native':luma(frames[1])}
    for key,path in [('concept','concept-lobby03.png'),('approved','draft-lobby03.png')]:
        registered=Image.open(ART/'xmas'/path).resize((3840,2160),Image.Resampling.LANCZOS)
        result[key]=luma(registered.crop(region))
    (crop_dir/'door-luminance.json').write_text(json.dumps(result,indent=2))
    print('Door luminance',result)

def verify_traffic(layer):
    base=ART/'out10t'
    vehicles=json.loads((base/'manifest.json').read_bytes())['vehicles']
    cord=Image.new('L',(1920,1080))
    cord.paste(Image.open(ART/'out10x'/layer['file']).getchannel('A'),(layer['x'],layer['y']))
    out={}
    for model,directions in vehicles.items():
        for direction,spec in directions.items():
            lane=11 if direction=='+u' else 12.75
            car=np.asarray(Image.open(base/spec['file']).convert('RGBA'))[:,:,3]>63
            peak=0;deepest=0
            for u in np.arange(-3,17,.1):
                x=round(900+60*(u-lane)-spec['anchor'][0])
                y=round(350+30*(u+lane)-spec['anchor'][1])
                foreground=np.asarray(cord.crop((x,y,x+car.shape[1],y+car.shape[0])))>63
                overlap=int((car&foreground).sum());peak=max(peak,overlap)
                if overlap:
                    deepest=max(deepest,max(1000+round(100*(u+lane+p['du'])) for p in spec['slices']))
            assert deepest<layer['z_index']
            out[model+' '+direction]={'max_shared_pixels':peak,'max_vehicle_z_at_overlap':deepest}
    (WORK/'festoon-traffic.json').write_text(json.dumps(out,indent=2))

def finish():
    # Keep the canonical flat paths used by the page's snow and walker lighting shader.
    for kind in ('catch','height','rim','light'):
        for scale,tag in [(1,''),(2,'@2x')]:
            name=f'{kind}{tag}.png';source=WORK/'mist'/name
            target=ART/'out10x'/name
            with Image.open(source) as im:
                assert im.size==(1920*scale,1080*scale) and im.getbbox()
            shutil.copyfile(source,target)
            assert hashlib.sha256(source.read_bytes()).digest()==hashlib.sha256(target.read_bytes()).digest()
    menu=json.loads((ART/'out10titems/manifest.json').read_bytes())['layers']
    kept={}
    for path in sorted((ART/'out10titems').glob('*.png')):
        if path.name.startswith(('soda','nachos','bridge-')):continue
        if path.name.startswith('occ_bridge'):
            with Image.open(path) as empty:assert empty.getchannel('A').getbbox() is None
        dest=ART/'out10xitems'/path.name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,dest)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        assert hashlib.sha256(dest.read_bytes()).hexdigest()==digest
        kept[path.name]=digest
    (WORK/'unchanged-batch-b.json').write_text(json.dumps(kept,indent=2))
    for name in ('soda','soda-alternate','nachos','nachos-alternate'):
        pair(WORK/'items'/(name+'.png'),ART/'out10xitems',name,menu[name]['rect'])
    leader=json.loads((ART/'out10tl/leader.json').read_bytes())
    row,=leader['render_layers'];folder=ART/'out10xl'
    hashes=pair(WORK/'items/leader.png',folder,'leader_body',tuple(row[k] for k in ('x','y','w','h')))
    leader.update(asset_root='roxy3d/out10xl/',brief=26,date='5 Dec 2026')
    record=folder/'leader.json'
    record.write_text(json.dumps(leader,indent=2)+'\n')
    hashes.append(dict(file=record.name,bytes=record.stat().st_size,sha256=hashlib.sha256(record.read_bytes()).hexdigest()))
    (folder/'checksums.json').write_text(json.dumps(hashes,indent=2))
    for item in json.loads((folder/'checksums.json').read_bytes()):
        assert hashlib.sha256((folder/item['file']).read_bytes()).hexdigest()==item['sha256']
    layer_info=[]
    fixes05=ART/'xmas'/'fixes05'/'new-layers.json'
    staged={r['name']:r for r in json.loads(fixes05.read_bytes())} if fixes05.exists() else {}
    for key,rect,z in [('festoon',(0,735,925,345),69000),('tree',(1180,743,208,215),2937)]:
        if 'christmas_'+key in staged:
            row=staged['christmas_'+key]
            pair(fixes05.with_name(row['name']+'.png'),ART/'out10x'/'slices',row['name'],tuple(row[k] for k in ('x','y','w','h')))
            layer_info.append(row)
            continue
        final_tree=ART/'xmas'/'tree04'/'layer.json'
        if key=='tree' and final_tree.exists():
            row=json.loads(final_tree.read_bytes())
            pair(final_tree.with_name('cut.png'),ART/'out10x'/'slices',row['name'],tuple(row[k] for k in ('x','y','w','h')))
            layer_info.append(row)
            continue
        raw=WORK/key/(key+'.png');im=Image.open(raw).convert('RGBA')
        if key=='tree':
            # Holdout edges elsewhere in the room can leave isolated samples in transparent film.
            x,y,w,h=rect
            geom=Image.open(WORK/'tree-mask.png').convert('L').crop((x,y,x+w,y+h))
            silhouette=geom.resize(im.size,Image.Resampling.NEAREST).filter(ImageFilter.MaxFilter(11))
            im.putalpha(ImageChops.multiply(im.getchannel('A'),silhouette))
        bbox=im.getchannel('A').point(lambda v:255 if v>3 else 0).getbbox()
        if not bbox:raise ValueError(key)
        # Tighten on the exact native even-pixel grid, so placement remains identical at either scale.
        x0,y0=bbox[0]//2,bbox[1]//2;x1,y1=(bbox[2]+1)//2,(bbox[3]+1)//2
        crop=WORK/key/'trimmed.png';im.crop((x0*2,y0*2,x1*2,y1*2)).save(crop)
        xywh=(rect[0]+x0,rect[1]+y0,x1-x0,y1-y0);name='christmas_'+key
        pair(crop,ART/'out10x'/'slices',name,xywh)
        layer_info.append(dict(name=name,file='slices/'+name+'.png',file_2x='slices/'+name+'@2x.png',
                               x=xywh[0],y=xywh[1],w=xywh[2],h=xywh[3],z_index=z,blend='source-over'))
        if key=='tree':layer_info[-1]['review_offset']=[74,-34]
    (WORK/'new-layers.json').write_text(json.dumps(layer_info,indent=2));print(layer_info)
    verify_traffic(layer_info[0])
    hashes={}
    for folder in ('out10x','out10xitems','out10xl'):
        for path in sorted((ART/folder).rglob('*')):
            if path.is_file():hashes[path.relative_to(ART).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    (WORK/'staged-static-hashes.json').write_text(json.dumps(hashes,indent=2))
    verify_crops()

if __name__=='__main__':finish()
