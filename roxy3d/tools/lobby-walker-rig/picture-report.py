"""Export an overview of real program shots and the observed depth samples."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root, dest = map(Path, sys.argv[1:3])
dest.mkdir(exist_ok=True, parents=True)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20)
ink, background = '#f3f5fa', '#181a20'
report = {}
columns = (('wide', 'Wide'), ('close', '2.6×'), ('black-hole', 'Black Hole Matinee'), ('fly', 'Fly-through'))
overview = Image.new('RGB', (4*384, 2*249), background)
draw = ImageDraw.Draw(overview)
for row, arm in enumerate('AB'):
    folder = root / ('pictures-' + arm)
    record = json.loads((folder / 'observations.json').read_text(encoding='utf-8'))
    assert not record['errors'], (arm, record['errors'])
    meta = record['meta']
    native = Image.open(folder / 'wide.png').size
    assert native == (1920, 1080), native
    for frame in ('wide', 'close'):
        for n in range(13):
            name = f'{frame}-look-{n}'
            assert meta[name]['look'] == str(n), (arm, name)
            with Image.open(folder / (name+'.png')) as im:
                assert im.size == native
                im.verify()
    report[arm] = {'observations': meta, 'programImage': native}
    for col, (name, title) in enumerate(columns):
        x, y = col*384, row*249
        draw.text((x+8, y+5), f'{arm}   {title}', font=font, fill=ink)
        with Image.open(folder / (name+'.png')) as im:
            assert im.size == native
            overview.paste(im.convert('RGB').resize((384, 216), Image.Resampling.LANCZOS), (x, y+31))
overview.save(dest / 'program-pictures.jpg', quality=92, optimize=True)
looks = Image.new('RGB',(46+4*248,36+13*142),background)
draw = ImageDraw.Draw(looks)
for col,(arm,frame) in enumerate((('A','wide'),('B','wide'),('A','close'),('B','close'))):
    x=46+248*col
    draw.text((x+4,5),f'{arm}  {frame}',font=font,fill=ink)
    for n in range(13):
        y=36+142*n
        if col==0:
            draw.text((6,y+53),str(n),font=font,fill=ink)
        with Image.open(root/('pictures-'+arm)/(frame+'-look-'+str(n)+'.png')) as im:
            looks.paste(im.convert('RGB').resize((244,137),Image.Resampling.LANCZOS),(x,y))
looks.save(dest/'cinema-filters.jpg',quality=90,optimize=True)
depth = Image.new('RGB', (3*322, 4*214), background)
draw = ImageDraw.Draw(depth)
for row, (arm, frame) in enumerate((('A','wide'), ('B','wide'), ('A','close'), ('B','close'))):
    observed = report[arm]['observations'][frame+'-depth']
    for col, category in enumerate(('prop', 'glass', 'canopy')):
        x, y = col*322, row*214
        side = next((s for s in ('behind','front') if category+'-'+s in observed), None)
        if side is None:
            draw.text((x+5,y+5), f'{arm} {frame} · {category} · unobserved', font=font,fill=ink)
            continue
        hit = observed[category+'-'+side]
        draw.text((x+5,y+5),f'{arm} {frame} · {side} {category}',font=font,fill=ink)
        with Image.open(root/('pictures-'+arm)/(hit['shot']+'.png')) as im:
            # The browser source is 2560×1440. Program shots are 1920×1080.
            left = max(0, min(im.width-320, round(hit['x']*.75)-160))
            top = max(0, min(im.height-180, round(hit['y']*.75)-90))
            depth.paste(im.crop((left,top,left+320,top+180)), (x,y+32))
depth.save(dest/'depth-crops.jpg',quality=95,optimize=True)
(dest/'picture-observations.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
