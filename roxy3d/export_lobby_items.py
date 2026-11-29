"""Export both production densities, the checked pack and its weather still.

Run with the Pillow/NumPy Python and --assemble after the seven Blender passes.
"""
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw
from PIL.Image import Resampling

sys.dont_write_bytecode = True
import build_items_b01 as b
import build_items_c01 as c
from build_items_production import QA

staged = c.ROOT / "out10titems"
staged.mkdir(exist_ok=True)
c.QA = QA
specs = {}


def register(name, rect, z, blend="source-over", **extra):
    specs[name] = dict(rect=rect, depth=z, blend=blend, file=name+".png",
                       file_2x=name+"@2x.png", **extra)


def export_fixtures():
    raw = {}
    for mode in ("main", "alternate"):
        meta = json.loads((QA/(mode+"-render.json")).read_text())
        raw[mode] = Image.open(QA/(mode+"-exposure.png")).convert("RGBA"), meta["bounds"][:2]
    rects = dict(b.RECTS)
    for i,(u,v) in enumerate(b.SPOTS,1):
        rects[f"gnome-{i}"] = (round(900+60*(u-v))-17, math.floor(350+30*(u+v)+.5)-25,34,32)
    for name,(x,y,w,h) in rects.items():
        menu = name in ("soda","nachos")
        for mode in (("main","alternate") if menu else ("main",)):
            atlas,(left,top) = raw[mode]
            im = atlas.crop(((x-left)*3,(y-top)*3,(x+w-left)*3,(y+h-top)*3))
            polygon = None
            if menu:
                u,v = (1181.5,594) if name=="soda" else (1298.5,652.5)
                polygon = [(a,v+.5*(a-u)+d) for a,d in [(x,-4),(x+w,-4),(x+w,19),(x,19)]]
            elif name=="j6":
                polygon = [(767.8+a,291.3-.47*a+d) for a,d in [(0,0),(47.2,0),(47.2,64),(22.3,64),(0,42.4)]]
            if polygon:
                mask=Image.new("L",im.size)
                ImageDraw.Draw(mask).polygon([((a-x)*3,(d-y)*3) for a,d in polygon],fill=255)
                im.putalpha(ImageChops.multiply(im.getchannel("A"),mask))
            key = name+("-alternate" if mode=="alternate" else "")
            extra = {}
            depth = {"payphone":1792,"gumball":2343,"j6":3}.get(name,"partition_right slice + 1")
            if name.startswith("gnome-"):
                uv = b.SPOTS[int(name.split("-")[1])-1]
                depth = 1000+round(sum(uv)*100)
                extra = dict(spot=uv, foot=[17,25])
            register(key,[x,y,w,h],depth,**extra)
            for scale,suffix in [(1,""),(2,"@2x")]:
                im.resize((w*scale,h*scale),Resampling.LANCZOS).save(staged/(key+suffix+".png"))


def export_street():
    layout=json.loads((c.OUT/"draft-layers02/layers.json").read_text())
    for i,name in enumerate(("beam-a","beam-b")):
        register(name,c.BEAM_RECTS[i],3 if i==0 else 3200,"plus-lighter",grid=[5,5])
    register("tv-flicker",c.TV_RECT,3,grid=[7,2])
    register("haze",c.HAZE_RECT,0,"plus-lighter")
    register("pigeon-fly",(0,0,32,34),120,grid=[10,4])
    for i,(x,y) in enumerate(c.PIGEONS,1):
        register(f"pigeon-{i}",(x-16,y-25,32,34),120)
    for plate in ("base","lit_bg","lit_bg_dry","full"):
        register("bridge-"+plate,c.BRIDGE_RECT,0,"replace")
    for part in [c.BOARD]+c.BOARD["depth_slices"]:
        register(Path(part["file"]).stem,[part[k] for k in ("x","y","w","h")],part["z_index"],"replace")
    haze=c.light_tile(c.read_light("haze"),c.HAZE_GAIN)
    for scale,suffix in [(1,""),(2,"@2x")]:
        selected={}
        c.crop_frames(staged,scale,selected)
        c.patch_bridge(scale,staged,c.OUT/"draft-layers02")
        haze.resize((1920*scale,220*scale),Resampling.BOX).save(staged/("haze"+suffix+".png"))
    layout["haze"]={"rect":c.HAZE_RECT,"blend":"plus-lighter","placement":"over the background, below dynamic art and rain"}
    layout["j6"]={"stickers":"existing clipped DOM stack","states":6,"period_ms":180000}
    layout["menu"]={"period_ms":20000,"depth":"clip to supporting partition_right slices"}
    return layout


def check_still():
    original=Image.open(c.PACK/"full.png").convert("RGB")
    result=original.copy()
    allowed=Image.new("1",original.size)
    def put(im,rect,blend):
        x,y,w,h=rect
        box=(x,y,x+w,y+h)
        ImageDraw.Draw(allowed).rectangle((x,y,x+w-1,y+h-1),fill=1)
        if blend=="plus-lighter":
            result.paste(c.add_light(result.crop(box),im),box)
        else:
            result.paste(im,box,im.getchannel("A") if "A" in im.getbands() else None)
    for name in ["bridge-full","haze","beam-a","beam-b","tv-flicker",*[f"pigeon-{i}" for i in range(1,5)],
                 "j6","payphone","soda","nachos","gumball","gnome-5"]:
        s=specs[name]
        im=Image.open(staged/s["file"])
        if "grid" in s:
            cols=s["grid"][0]
            frame=3 if name=="tv-flicker" else 12
            w,h=s["rect"][2:]
            x,y=frame%cols*w,frame//cols*h
            im=im.crop((x,y,x+w,y+h))
        put(im,s["rect"],s["blend"])
    x,y,_,_=specs["gnome-5"]["rect"]
    put(Image.open(b.QA/"NiceMeMe.png").convert("RGBA").resize((22,24),Resampling.LANCZOS),(x+6,y-12,22,24),"source-over")
    diff=np.any(np.asarray(original)!=np.asarray(result),axis=2)
    assert not (diff & ~np.asarray(allowed)).any()
    result.resize((1280,720),Resampling.BOX).save(b.OUT/"items-prod01-check.jpg",quality=94,subsampling=0)
    return int(diff.sum())


def write_json(path,value):
    path.write_bytes((json.dumps(value,indent=2)+"\n").encode())


export_fixtures()
layout=export_street()
changed=check_still()
write_json(staged/"manifest.json",dict(version=1,stage=[1920,1080],layers=specs,animation=layout))
files={}
for layer in specs.values():
    for k,src in [(1,"file"),(2,"file_2x")]:
        path=staged/layer[src]
        w,h=layer["rect"][2:]
        cols,rows=layer.get("grid",[1,1])
        with Image.open(path) as img:
            assert img.size==(w*k*cols,h*k*rows),path
            img.verify()
        files[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
files["manifest.json"]=hashlib.sha256((staged/"manifest.json").read_bytes()).hexdigest()
write_json(staged/"checksums.json",files)
dest=Path(__file__).resolve().parent/"out10titems"
dest.mkdir(exist_ok=True)
for name in [*files,"checksums.json"]:
    target=dest/name
    shutil.copyfile(staged/name,target)
    assert hashlib.sha256(target.read_bytes()).hexdigest()==files.get(name,hashlib.sha256((staged/name).read_bytes()).hexdigest())
print(f"{len(specs)} pairs, {len(files)} indexed files, {changed} changed stage pixels, zero outside.")
