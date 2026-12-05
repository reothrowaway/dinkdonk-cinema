import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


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
    settled_look = next(i for i,img in enumerate(frames) if distance(img,after) < .6*separation and distance(img,before) > .6*separation)
    # A director look or a returning capture can change again after the room is already
    # visible. Locate the native scene edge against the outgoing auditorium.
    first = next(i for i in range(1,settled_look+1) if
                 distance(frames[i-1],before)<.45*separation and
                 min(distance(frames[j],before) for j in (i,i+1))>.45*separation and
                 distance(frames[i],frames[i-1])>.22*separation)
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
            'boundaryMethod':'abrupt departure from outgoing room','settledLookOffsetFrames':settled_look-first,
            'longestExactHoldMs':longest(.001),'longestNearStaticMs':longest(.25),
            'initialNearStaticMs':1000*(next((i for i,d in enumerate(diffs) if d>=.25),len(diffs))+1)/60,
            'betweenRooms':first-last_aud-1,'blackBetweenRooms':sum(float(f.mean())<4 for f in frames[last_aud+1:first]),
            'lobbyFirstFrameMeanDeltas':diffs[:24],'fps':60,'decodedFrames':len(frames)}
    # Codec noise changes nearly every slot. Also measure when at least 1% of the
    # filtered room image differs substantially from its first visible frame.
    def filtered(k):
        image = Image.fromarray(frames[k].astype(np.uint8)).resize((240, 135))
        return np.asarray(image.filter(ImageFilter.GaussianBlur(1)), dtype=np.int16)
    reference = filtered(first)
    percentages = []
    for k in range(first + 1, min(len(frames), first + 61)):
        delta = np.abs(filtered(k) - reference).mean(axis=2)
        percentages.append(round(float(100 * np.mean(delta > 10)), 3))
    result['firstSubstantialChangeSlot'] = next((i for i, v in enumerate(percentages, 1) if v >= 1), None)
    result['substantialChangeSlotsChecked'] = len(percentages)
    # Keep every program slot around the room boundary, including the interval that
    # matches neither reference. This makes partially rebuilt or held frames inspectable.
    low=max(0,last_aud-2)
    high=min(len(frames),first+13)
    strip=Image.new('RGB',(6*240,((high-low+5)//6)*152))
    draw_strip=ImageDraw.Draw(strip)
    for j,k in enumerate(range(low,high)):
        x,y=(j%6)*240,(j//6)*152
        strip.paste(Image.fromarray(frames[k].astype(np.uint8)).resize((240,135)),(x,y))
        draw_strip.text((x+3,y+136),f'{k-first:+d} slots',fill='white')
    strip.save(out/(label+'-cut-sequence.jpg'),quality=92)
    if same:
        x,y,w,h = same[0]['box']
        center = (int(1920*(x+w/2)),int(1080*(y+h/2)))
        offsets = [0,1,2,4,8,16,30,60]
        sheet = Image.new('RGB',(4*236,2*165))
        draw=ImageDraw.Draw(sheet)
        wanted = [first+k for k in offsets]
        selector = '+'.join(f'eq(n\\,{k})' for k in wanted)
        cmd=[str(ff),'-nostdin','-loglevel','error','-ss',str(start),'-i',str(file),'-an',
             '-vf','select='+selector,'-fps_mode','passthrough','-frames:v',str(len(wanted)),
             '-f','rawvideo','-pix_fmt','rgb24','-']
        data=subprocess.check_output(cmd)
        native_bytes=1920*1080*3
        assert len(data)==len(wanted)*native_bytes
        result['cropMethod']='selected native output frame indices in a single decode'
        for j,k in enumerate(offsets):
            img=Image.frombytes('RGB',(1920,1080),data[j*native_bytes:(j+1)*native_bytes])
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
