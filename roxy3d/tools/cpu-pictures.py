"""Verify full-resolution RGBA pairs and assemble their OBS source captures."""
import json
from pathlib import Path
from statistics import median
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

d=Path(__file__).resolve().parents[1] / "qa-night/a16"
rows=[]
sheet=Image.new("RGB",(1200,516),(25,25,29))
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",17)
for y,variant in enumerate(("matrix","hidden")):
    meta=json.loads((d/f"pic-{variant}.json").read_text())
    assert meta.get("completed")
    for x,p in enumerate(meta["pictures"]):
        pose=p["pose"]
        stem=f"pic-{variant}-{pose}"
        with Image.open(d/(stem+"-reference.png")) as a, Image.open(d/(stem+"-candidate.png")) as b:
            assert a.size==b.size and a.width>=1920 and a.height>=1080 and ImageStat.Stat(a.convert("RGB")).stddev[0]>8
            dif=ImageChops.difference(a.convert("RGBA"),b.convert("RGBA"))
            channels=dif.split()
            mask=channels[0]
            for ch in channels[1:]:
                mask=ImageChops.lighter(mask,ch)
            changed=a.width*a.height-mask.histogram()[0]
            rows.append(dict(variant=variant,pose=pose,width=a.width,height=a.height,changed=changed,peak=mask.getextrema()[1],
                             zoom=p["zoom"],fade=p["fade"],medianMs=[median(v) for v in p["pair"]] if p["pair"] else None))
        with Image.open(d/(stem+"-room.png")) as shot:
            assert ImageStat.Stat(shot.convert("RGB")).stddev[0]>8
            sheet.paste(shot.convert("RGB").resize((400,225),Image.Resampling.LANCZOS),(400*x,258*y))
        draw.text((400*x+8,258*y+229),f"{'Prop cache' if y==0 else 'First draw after cut'}  ·  {pose}  ·  {p['zoom']:.2f}×",font=font,fill="white")
sheet.save(d/"room-picture-check.jpg",quality=92)
(d/"picture-check.json").write_text(json.dumps(rows,indent=2))
print(json.dumps(rows,indent=2))
