import argparse
import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser(description='Review A20 stills and measure the animated subject in the stream-size clip.')
parser.add_argument('directory', type=Path)
parser.add_argument('ffmpeg', type=Path)
args = parser.parse_args()
out = args.directory
data = json.loads((out/'pictures.json').read_text())
sheet = Image.new('RGB',(1280,4*389),'#14171c')
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
wide = []
for j,m in enumerate(['wide','close','fade','overlays']):
    for i,arm in enumerate(['ref','fast']):
        im = Image.open(out/f'{arm}-{m}.png').convert('RGB')
        assert im.size == (2560,1440)
        if m=='wide':
            wide.append(np.asarray(im,dtype=np.int16))
        sheet.paste(im.resize((640,360),Image.Resampling.LANCZOS),(i*640,j*389+27))
        draw.text((i*640+8,j*389),f'{["A reference","B candidate"][i]}   {m}',fill='white',font=font)
sheet.save(out/'room-comparison.jpg',quality=92)
motion = data['motion']
b = motion['bounds']
cx,cy = int(b['x']+.5*b['width']), int(b['y']+.42*b['height'])
rx,ry = max(2,int(.26*b['width'])),max(2,int(.22*b['height']))
assert 0<cx-rx<cx+rx<1920 and 0<cy-ry<cy+ry<1080
def decode(seconds):
    p=subprocess.run([str(args.ffmpeg),'-v','error','-ss',str(seconds),'-i',str(out/'seated-emote.mp4'),
                      '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True)
    return Image.frombytes('RGB',(1920,1080),p.stdout)
times = np.linspace(.10,min(2.6,motion['seconds']-.25),12)
area=(cx-rx,cy-ry,cx+rx,cy+ry)
frames=[decode(t) for t in times]
crops=[np.asarray(frame.crop(area),dtype=np.int16) for frame in frames]
deltas=[]
for i in range(len(crops)-1):
    for j in range(i+1,len(crops)):
        delta=np.abs(crops[i]-crops[j])
        deltas.append((float(delta.mean()),i,j,float((delta.max(axis=2)>12).mean())))
mean,i,j,fraction=max(deltas)
proof=Image.new('RGB',(960,300),'#14171c')
pen=ImageDraw.Draw(proof)
for k,index in enumerate([i,j]):
    pen.text((10+k*480,3),f"{motion['emote']} at {times[index]:.2f} s",fill='white',font=font)
    proof.paste(frames[index].crop((cx-72,cy-40,cx+72,cy+40)).resize((480,267),Image.Resampling.NEAREST),(k*480,30))
proof.save(out/'emote-motion-detail.png')
diff=np.abs(wide[0]-wide[1]).max(axis=2)
result=dict(clipCrop=area,chosenSeconds=[times[i],times[j]],meanRgbDifference=mean,fractionOver12=fraction,
            wideFractionWithin8=float((diff<=8).mean()))
(out/'picture-review.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
