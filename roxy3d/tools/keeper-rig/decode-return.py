import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def review(out, file, label, ff):
    states = json.loads((out / (label + '.picture.json')).read_text())
    start = max(0, states['recMs']/1000 - 0.6)
    command = [str(ff), '-nostdin', '-loglevel', 'error', '-ss', str(start), '-i', str(file),
               '-t', '3', '-an', '-vf', 'scale=320:180', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    raw = subprocess.check_output(command)
    frames = np.frombuffer(raw, np.uint8).reshape(-1,180,320,3).astype(np.int16)
    assert len(frames) >= 145
    before, after = frames[0], frames[-1]
    distance = lambda image, ref: float(np.abs(image-ref).mean())
    separation = distance(before,after)
    assert separation > 6, 'The return recording does not contain two distinct rooms'
    first = next(i for i,img in enumerate(frames) if distance(img,after) < .6*separation and distance(img,before) > .6*separation)
    assert 0 < first < len(frames)-20
    last_aud=max((i for i in range(first) if distance(frames[i],before)<.4*separation),default=0)
    diffs = [distance(f,frames[i-1]) for i,f in enumerate(frames) if i>first]
    def longest(threshold):
        run = best = 0
        for delta in diffs:
            run = run+1 if delta<threshold else 0
            best = max(best,run)
        return (best+1)*1000/60
    positions = {x['i']: x for x in states['before']['walkers']}
    same = [w for w in states['after']['walkers'] if w['i'] in positions and w['visible']]
    same.sort(key=lambda w: (not w['animated'],sum(abs(a-b) for a,b in zip(w['box'],positions[w['i']]['box']))))
    result={'firstLobbyFrame':first,'firstLobbySeconds':start+first/60,'roomMeanRgbDistance':separation,
            'longestExactHoldMs':longest(.001),'longestNearStaticMs':longest(.25),
            'initialNearStaticMs':1000*(next((i for i,d in enumerate(diffs) if d>=.25),len(diffs))+1)/60,
            'betweenRooms':first-last_aud-1,'blackBetweenRooms':sum(float(f.mean())<4 for f in frames[last_aud+1:first]),
            'lobbyFirstFrameMeanDeltas':diffs[:24],'fps':60,'decodedFrames':len(frames)}
    if same:
        x,y,w,h = same[0]['box']
        center = (int(1920*(x+w/2)),int(1080*(y+h/2)))
        offsets = [0,1,2,4,8,16,30,60]
        sheet = Image.new('RGB',(4*236,2*165))
        draw=ImageDraw.Draw(sheet)
        for j,k in enumerate(offsets):
            stamp=start+(first+k+.15)/60
            cmd=[str(ff),'-nostdin','-loglevel','error','-ss',str(stamp),'-i',str(file),'-frames:v','1',
                 '-an','-f','rawvideo','-pix_fmt','rgb24','-']
            data=subprocess.check_output(cmd)
            img=Image.frombytes('RGB',(1920,1080),data)
            left=max(0,min(1920-232,center[0]-116))
            top=max(0,min(1080-138,center[1]-69))
            px,py=(j%4)*236,(j//4)*165
            sheet.paste(img.crop((left,top,left+232,top+138)),(px,py))
            draw.text((px+3,py+140),'return + %.0f ms'%(k*1000/60),fill='white')
            if k==0: img.save(out/(label+'-first-lobby.jpg'),quality=92)
        sheet.save(out/(label+'-return-crops.jpg'),quality=95)
        result['cropCenter']=center
    (out/(label+'.decoded.json')).write_text(json.dumps(result,indent=2))
    fade_file=out/(label+'.fade.json')
    if fade_file.exists():
        fade=json.loads(fade_file.read_text())
        offset=.35
        begin=fade['recMs']/1000-offset
        cmd=[str(ff),'-nostdin','-loglevel','error','-ss',str(begin),'-i',str(file),'-t','3.7','-an',
             '-vf','scale=320:180','-pix_fmt','rgb24','-f','rawvideo','-']
        data=subprocess.check_output(cmd)
        imgs=np.frombuffer(data,np.uint8).reshape(-1,180,320,3)
        ref=imgs[:8].mean(axis=0).astype(np.float32)
        direction=imgs[-6:].mean(axis=0).astype(np.float32)-ref
        norm=float((direction*direction).sum())
        assert norm>0
        alpha=[float(((im-ref)*direction).sum())/norm for im in imgs]
        for threshold in (.05,.5,.95):
            i=next((i for i in range(len(alpha)-1) if min(alpha[i:i+2])>=threshold),None)
            fade[f'program{int(100*threshold)}PctMs']=None if i is None else round((i/60-offset)*1000)
        sheet=Image.new('RGB',(960,400));draw=ImageDraw.Draw(sheet)
        for j,t in enumerate((0,.2,.6,1.4,2.4,3.05)):
            k=min(len(imgs)-1,round((t+offset)*60))
            left,top=(j%3)*320,(j//3)*200
            sheet.paste(Image.fromarray(imgs[k]),(left,top))
            draw.text((left+5,top+182),f'Fade +{t:.2f} s',fill='white')
        sheet.save(out/(label+'-recorded-fade.jpg'),quality=92)
        (out/(label+'.fade-decoded.json')).write_text(json.dumps(fade,indent=2))
