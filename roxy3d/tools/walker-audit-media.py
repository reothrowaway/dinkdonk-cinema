"""Decode the OBS recordings. Crop the on-screen quads logged by the shot renderer."""
from pathlib import Path
import io
import itertools
import json
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw

out = Path("roxy3d/qa-night/a21")
ff = next(Path("../standby/roxy3d/qa-night/page-filters-28nov/video-tools/imageio_ffmpeg/binaries").glob("ffmpeg*.exe"))
def run(*args):
    return subprocess.check_output([str(ff),"-nostdin","-hide_banner","-loglevel","error",*map(str,args)])
def frame(video,t):
    data=run("-ss",max(0,t),"-i",video,"-frames:v",1,"-c:v","mjpeg","-q:v",2,"-f","image2pipe","-")
    return Image.open(io.BytesIO(data)).convert("RGB")
def sheet(video):
    meta=json.loads(video.with_suffix(".json").read_text())
    shots={}
    for r in meta["rows"]:
        if r[1] and r[5]>=0:shots.setdefault(r[1],{}).setdefault((r[4],r[3]),[]).append(r)
    evidence=[]
    for view,people in shots.items():
        picks=[]
        fixed=video.stem.startswith("fixed")
        for (person,emote),rows in people.items():
            first={}
            for r in rows:first.setdefault(r[2],r[0])
            opts=[]
            for a,b in itertools.combinations(rows,2):
                dt=b[0]-a[0]
                if not 120<=dt<=650 or a[5]==b[5]:continue
                if fixed and (a[2]!=b[2] or a[0]-first[a[2]]<800):continue
                width=a[8]-a[6];height=a[9]-a[7]
                if min(width,height)<8:continue
                motion=sum(abs(x-y) for x,y in zip(a[6:],b[6:]))/(width+height)
                opts.append((min(width,height)/(1+motion*6),a,b))
            if opts:
                options=sorted(opts,key=lambda x:-x[0])
                best=options[0]
                if fixed:
                    # Locked camera. Reject unchanging scenery or a fully occluded
                    # card using the pixels decoded from the two recorded frames.
                    _,a,b=best
                    crop=[np.asarray(frame(video,(r[0]-meta["startMs"])/1000).crop(tuple(r[6:])).resize((64,64)),dtype=float) for r in (a,b)]
                    delta=np.abs(crop[0]-crop[1])
                    score=float(np.quantile(delta,.95))
                    if score<4:continue
                    best=(score,a,b)
                picks.append((*best,person,emote))
        chosen=[];names=set()
        for p in sorted(picks,key=lambda p:-p[0]):
            if p[4] not in names and len(chosen)<3:chosen.append(p);names.add(p[4])
        for p in sorted(picks,key=lambda p:-p[0]):
            if len(chosen)<3 and p not in chosen:chosen.append(p)
        if not chosen:continue
        canvas=Image.new("RGB",(560,len(chosen)*134+35),(24,24,27))
        draw=ImageDraw.Draw(canvas);draw.text((10,10),video.stem+"  "+view,fill="white")
        for i,(_,a,b,person,emote) in enumerate(chosen):
            crops=[]
            for j,r in enumerate((a,b)):
                ts=(r[0]-meta["startMs"])/1000
                im=frame(video,ts)
                assert im.size==(1920,1080)
                clip=im.crop(tuple(r[6:]))
                crops.append(np.asarray(clip.resize((64,64)),dtype=float))
                clip.thumbnail((196,103))
                scale=min(196/clip.width,103/clip.height)
                clip=clip.resize((int(clip.width*scale),int(clip.height*scale)),Image.Resampling.NEAREST)
                x=12+j*268;y=32+i*134
                canvas.paste(clip,(x,y))
                draw.text((x,y+105),f"{emote}  {ts:.2f}s  atlas {r[5]}",fill="white")
            evidence.append(dict(view=view,person=person,emote=emote,rows=[a,b],
                mean_crop_change=round(float(abs(crops[0]-crops[1]).mean()),2)))
        canvas.save(out/(video.stem+"-"+view+".jpg"),quality=94)
    (out/(video.stem+"-crops.json")).write_text(json.dumps(evidence,indent=2))
def review(arm):
    clips=[out/(kind+"-"+arm+".mp4") for kind in ("arrival","zoom")]
    combined=out/("review-"+arm+".mp4")
    run("-y","-i",clips[0],"-i",clips[1],"-filter_complex","[0:v][1:v]concat=n=2:v=1:a=0[v]","-map","[v]",
        "-c:v","libx264","-threads","3","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",combined)
    im=Image.new("RGB",(960,588),(24,24,27));draw=ImageDraw.Draw(im)
    for i,(p,t) in enumerate([(clips[0],.4),(clips[0],4.7),(clips[1],.3),(clips[1],4.5)]):
        tile=frame(p,t)
        assert tile.size==(1920,1080)
        x=(i%2)*480;y=(i//2)*294;im.paste(tile.resize((480,270)),(x,y))
        draw.text((x+8,y+274),f"{arm}  {p.stem.split('-')[0]}  {t:.1f} s",fill="white")
    im.save(out/("review-"+arm+".jpg"),quality=94)
def visible(arm):
    groups={}
    for meta in out.glob("native-*-"+arm+".json"):
        doc=json.loads(meta.read_text())
        for shot in doc["shots"]:
            group=groups.setdefault("fly" if shot["view"].startswith("fly") else shot["view"],[])
            for c in shot["candidates"]:
                if not c.get("id"):continue
                box=c["outputBox"]
                if box[0]<0 or box[1]<0 or box[2]>1920 or box[3]>1080:continue
                group.append((c["changed"],meta,doc["startMs"],shot,c))
    result={}
    for view,opts in groups.items():
        picks=[];ids=set();emotes=set()
        for distinct in (True,False):
            for opt in sorted(opts,key=lambda x:-x[0]):
                c=opt[-1]
                if c["id"] in ids or distinct and c["name"] in emotes:continue
                picks.append(opt);ids.add(c["id"]);emotes.add(c["name"])
                if len(picks)==3:break
            if len(picks)==3:break
        if not picks:continue
        canvas=Image.new("RGB",(620,len(picks)*146+30),(24,24,27));draw=ImageDraw.Draw(canvas)
        draw.text((10,7),f"{arm}  {view}  |  Portable OBS, fixed camera",fill="white")
        result[view]=[]
        for i,(_,meta,start,shot,c) in enumerate(picks):
            ts=[(t-start)/1000 for t in shot["stamps"]]
            row={**c,"source":meta.stem,"times":ts,"cameraFrame":shot["g"]}
            crop_pair=[]
            for j,t in enumerate(ts):
                clip=frame(meta.with_suffix(".mp4"),t).crop(tuple(c["otherBox"] if j else c["outputBox"]))
                crop_pair.append(np.asarray(clip.resize((64,64)),dtype=float))
                scale=min(285/clip.width,107/clip.height)
                tile=clip.resize((max(1,int(clip.width*scale)),max(1,int(clip.height*scale))),Image.Resampling.NEAREST)
                x=12+j*305;y=32+146*i;canvas.paste(tile,(x,y))
                draw.text((x,y+110),f"{c['name']}  {t:.2f} s  atlas {c['indices'][j]}",fill="white")
            row["decodedMeanChange"]=round(float(abs(crop_pair[0]-crop_pair[1]).mean()),3)
            result[view].append(row)
        canvas.save(out/f"verified-{arm}-{view}.jpg",quality=95)
    (out/f"verified-{arm}.json").write_text(json.dumps(result,indent=2))
if __name__=="__main__":
    for arg in sys.argv[1:]:
        if arg.startswith("review-"):review(arg.split("-")[1])
        elif arg.startswith("verified-"):visible(arg.split("-")[1])
        else:sheet(out/(arg+".mp4"))
