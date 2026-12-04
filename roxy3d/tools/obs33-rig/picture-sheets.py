from pathlib import Path
from PIL import Image,ImageDraw
import json

out=Path(__file__).resolve().parent
def sheet(name,labels,width=380):
    h=width*9//16
    result=Image.new('RGB',(2*width,(h+24)*len(labels)),(24,24,24))
    draw=ImageDraw.Draw(result)
    for row,label in enumerate(labels):
        for col,arm in enumerate(('32','33')):
            p=out/('pictures-'+arm)/(label+'.jpg')
            img=Image.open(p).convert('RGB')
            assert img.size==(1920,1080)
            img.thumbnail((width,h))
            x,y=col*width,row*(h+24)
            result.paste(img,(x,y))
            draw.text((x+4,y+h+4),'OBS '+arm+'   '+label,fill='white')
    result.save(out/(name+'.jpg'),quality=92)
for room in ('lobby','auditorium'):
    sheet('compare-'+room,[room+'-'+k for k in (['wide','close-a','close-b','fly'] if room=='lobby' else ['wide','close-a','close-b','mid-fade','film-a','film-b'])])
    for start in (0,7):
        sheet('looks-'+room+'-'+str(start),[room+'-look-'+str(i).zfill(2) for i in range(start,min(13,start+7))],280)
sheet('compare-shots',['auditorium-t1','auditorium-t2','auditorium-t3'])
