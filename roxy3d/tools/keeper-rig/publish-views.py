"""Pair like camera states from the two existing OBS source captures, with each native frame scaled equally."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent
out=root.parents[1]/'NOTES-A24-evidence'
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
for room,views in [('lobby',['wide','close']),('auditorium',['wide','close','mid-fade'])]:
    width,height=720,405
    labels={'wide':'Wide','close':'2.6× close','mid-fade':'During lights-down with the camera moving'}
    sheet=Image.new('RGB',(2*width,44+(height+33)*len(views)),(19,21,24))
    draw=ImageDraw.Draw(sheet)
    for column,(tag,caption) in enumerate([('real30-05-A','A · Hidden lobby'),('real30-02-B','B · Lobby keeper')]):
        x=column*width
        draw.text((x+10,7),caption,font=font,fill='white')
        for i,view in enumerate(views):
            y=44+i*(height+33)
            image=Image.open(root/f'{tag}-{room}-{view}.jpg')
            assert image.size==(1920,1080)
            sheet.paste(image.resize((width,height),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+10,y+height+2),labels[view],font=font,fill='white')
    sheet.save(out/f'{room}-recording-views.jpg',quality=92,optimize=True)
