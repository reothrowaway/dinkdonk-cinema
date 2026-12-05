"""Export the requested subjects at room and native output size."""
import json
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

root,dest=map(Path,sys.argv[1:3])
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
bg='#181a20'
cols=(('janitor-close','Janitor'),('staff-close','Staff'),('umbrella-close','Umbrella'),('event-wide','Black Hole wide'),('event-close','Black Hole 2.6×'))
canvas=Image.new('RGB',(5*284,2*205),bg)
draw=ImageDraw.Draw(canvas)
proof={}
centers_file=root/'event-crop-centers.json'
centers=json.loads(centers_file.read_text()) if centers_file.exists() else {}
for row,arm in enumerate('AB'):
    folder=root/('details-'+arm)
    m=json.loads((folder/'observations.json').read_text())
    proof[arm]=m
    for col,(name,caption) in enumerate(cols):
        x,y=284*col,205*row
        draw.text((x+5,y+5),f'{arm}  {caption}',font=font,fill='white')
        with Image.open(folder/(name+'.png')) as im:
            assert im.size==(1920,1080)
            assert m[name]['sceneScale']==(1 if name=='event-wide' else 2.6)
            if name.startswith('event'):assert m[name]['event']=='black-hole' and 'scale(0.' in m[name]['walker']
            if name=='event-wide':
                sample=im.resize((280,158),Image.Resampling.LANCZOS)
            else:
                left,top,w,h=m[name]['targetBox']
                cx,cy=centers.get(arm,(left+w/2,top+h/2)) if name=='event-close' else (left+w/2,top+h/2)
                x0=max(0,min(im.width-280,round(cx-140)))
                y0=max(0,min(im.height-170,round(cy-85)))
                m[name]['crop']=[x0,y0,280,170]
                sample=im.crop((x0,y0,x0+280,y0+170))
            canvas.paste(sample,(x+2,y+32))
canvas.save(dest/'walker-details.jpg',quality=94,optimize=True)
(dest/'detail-observations.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
canvas=Image.new('RGB',(4*320,2*207),bg)
draw=ImageDraw.Draw(canvas)
for row,arm in enumerate('AB'):
    for col,frame in enumerate(('wide','fade-down','close','fade-up')):
        x,y=col*320,row*207
        draw.text((x+5,y+3),f'{arm}  {frame}',font=font,fill='white')
        with Image.open(root/('pictures-'+arm)/('auditorium-'+frame+'.png')) as im:
            canvas.paste(im.resize((320,180),Image.Resampling.LANCZOS),(x,y+27))
canvas.save(dest/'auditorium-control.jpg',quality=90,optimize=True)
