"""Pack production captures. Usage: python package_pollscreen_prod01.py SCRATCH LIVE_ROXY3D [--stage]."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCREEN = (870, 200, 252, 288)
LIGHT = (734, 245, 180, 122)
FACE_V = .455
# Near-equal tile widths with integer stage cuts on the picture plane.
CUT_X = [938, 995, 1052]
DEPTH_EDGES = [.132+FACE_V, *[(x-900)/60 + 2*FACE_V for x in CUT_X], 3.948+FACE_V]
SHAFT_EDGES = [.539, 1.35, 2.05, 2.81]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(path):
    return {"file":path.name, "bytes":path.stat().st_size, "sha256":digest(path)}


def save_json(path, content):
    path.write_text(json.dumps(content, indent=2, allow_nan=False)+"\n", encoding="utf-8", newline="\n")


def read(path, mode=None):
    with Image.open(path) as im:
        return np.array(im.convert(mode) if mode else im)


def entry(name, state, box, z, blend):
    x, y, w, h = box
    return dict(name=name, state=state, x=x, y=y, w=w, h=h, z_index=z, blend=blend,
                frames=1, columns=1, rows=1, fps=0, file=name+".png", file_2x=name+"@2x.png")


def filename(layer, scale):
    return layer["file_2x" if scale==2 else "file"]


def screen_layers(tmp, pack, corners):
    motion, hold, clips = [], [], []
    for i, (lo, hi) in enumerate(zip(DEPTH_EDGES, DEPTH_EDGES[1:])):
        z = 1000 + round(100*(lo+hi)/2)
        anim = entry(f"unroll_{i:02}", "motion", SCREEN, z, "source-over")
        face = entry(f"hold_{i:02}", "hold-on", SCREEN, z, "source-over")
        for layer in (anim, face):
            layer.update(alpha="straight", depth_range=[lo, hi], band=i)
        anim.update(frames=16, columns=4, rows=4, fps=18, seconds=16/18, loop=False,
                    frame_order="row-major", frame_width=252, frame_height=288)
        motion.append(anim)
        hold.append(face)
        x0 = corners[0][0] if i==0 else CUT_X[i-1]
        x1 = corners[1][0] if i==3 else CUT_X[i]
        quad = []
        for x, left, right in [(x0,0,1),(x1,0,1),(x1,3,2),(x0,3,2)]:
            u = (x-corners[left][0])/(corners[right][0]-corners[left][0])
            quad.append([x, round(corners[left][1]+u*(corners[right][1]-corners[left][1]), 4)])
        clips.append(dict(band=i, z_index=z, polygon_px=quad, after=face["name"]))
    for scale in (1,2):
        w,h = SCREEN[2]*scale, SCREEN[3]*scale
        sheets = [Image.new("RGBA", (4*w,4*h)) for _ in motion]
        previous = None
        for f in range(1,18):
            name = f"pose{f:02}" if f<=16 else "hold"
            src = read(tmp/f"{name}-{scale}.png")
            assert src.shape==(h,w,4)
            alpha = src[:,:,3]
            assert alpha.any() and not any(np.any(a) for a in (alpha[0],alpha[-1],alpha[:,0],alpha[:,-1]))
            src[alpha==0]=0
            assert previous is None or not np.array_equal(previous,src)
            previous = src
            depth = np.load(tmp/f"{name}-z{scale}.npy")
            band = np.searchsorted(DEPTH_EDGES[1:-1], depth, side="right")
            rebuilt = np.zeros_like(src)
            for i in range(len(motion)):
                part = np.where((band==i)[:,:,None], src, 0)
                assert part[:,:,3].max()>0
                rebuilt += part
                sprite = Image.fromarray(part)
                if f<=16:
                    sheets[i].paste(sprite, (((f-1)%4)*w, ((f-1)//4)*h))
                else:
                    sprite.save(pack/filename(hold[i],scale))
            assert np.array_equal(rebuilt,src)
        for sprite, layer in zip(sheets,motion):
            sprite.save(pack/filename(layer,scale))
    return motion,hold,clips


def convex_hull(points):
    points = sorted(set((p[0],p[1]) for p in points))
    def side(seq):
        out = []
        for p in seq:
            while len(out)>=2:
                a,b = out[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):
                    break
                out.pop()
            out.append(p)
        return out[:-1]
    return side(points)+side(reversed(points))


def footprint_mask(points, scale):
    x,y,w,h = LIGHT
    yy,xx = np.mgrid[:h*scale,:w*scale]
    xx,yy = x+(xx+.5)/scale, y+(yy+.5)/scale
    hull = convex_hull(points)
    distance = np.full(xx.shape, np.inf)
    for a,b in zip(hull,hull[1:]+hull[:1]):
        dx,dy = b[0]-a[0],b[1]-a[1]
        distance = np.minimum(distance, (dx*(yy-a[1])-dy*(xx-a[0]))/math.hypot(dx,dy))
    # Preserve glare around each emitter. Fade the matched-pair noise floor
    # outside that support so distant walls cannot contribute stray pixels.
    return np.clip((distance+10)/7,0,1)


def volume_sections(points):
    # Projected x/y and world u+v are affine, so intersect the frustum edges
    # with the same world-depth planes used by the Blender emission shader.
    p = np.array(points[:128])
    edges = [(i,i+64) for i in range(64)]
    edges += [(j+i,j+(i+1)%64) for j in (0,64) for i in range(64)]
    sections = []
    for lo,hi in zip(SHAFT_EDGES,SHAFT_EDGES[1:]):
        region = [v for v in p if lo<=v[2]<=hi]
        for a,b in edges:
            for cut in (lo,hi):
                if (p[a,2]-cut)*(p[b,2]-cut)<0:
                    region.append(p[a]+(p[b]-p[a])*(cut-p[a,2])/(p[b,2]-p[a,2]))
        sections.append(region)
    return sections


def light_layers(tmp, pack, projected):
    names = ["pilot","vents","lens","beam0","beam1","beam2"]
    hardware = [projected[k] for k in names[:3]]
    points = hardware + volume_sections(projected["beam"])
    depths = [[min(p[2] for p in vertices),max(p[2] for p in vertices)] for vertices in points]
    layers = []
    pieces = {s:[] for s in (1,2)}
    residuals = {}
    for scale in pieces:
        state = [read(tmp/f"{n}-{scale}.png","RGB").astype(float) for n in ["off",*names]]
        total = np.maximum(state[-1]-state[0],0)
        weights = np.stack([np.maximum(b-a,0)*footprint_mask(p,scale)[:,:,None]
                            for a,b,p in zip(state,state[1:],points)])
        summed = weights.sum(0)
        target = np.minimum(total,summed)
        running = np.zeros_like(summed)
        previous = np.zeros_like(summed,dtype=np.uint8)
        for ws in weights:
            running += ws
            value = np.rint(np.divide(running*target,summed,out=np.zeros_like(summed),
                                      where=summed>0)).astype(np.uint8)
            pieces[scale].append(value-previous)
            previous = value
        inside = np.maximum.reduce([footprint_mask(p,scale) for p in points])>.99
        err = np.abs(total-previous)[inside]
        residuals[scale] = dict(mean=float(err.mean()), p99=float(np.percentile(err,99)))
    for i,name in enumerate(names):
        bounds = []
        for scale, images in pieces.items():
            ys,xs = np.nonzero(images[i].max(2))
            assert len(xs), name
            bounds.append((min(xs)//scale,min(ys)//scale,max(xs)//scale+1,max(ys)//scale+1))
        x0,y0 = (min(b[j] for b in bounds) for j in (0,1))
        x1,y1 = (max(b[j] for b in bounds) for j in (2,3))
        box = [int(x0)+LIGHT[0],int(y0)+LIGHT[1],int(x1-x0),int(y1-y0)]
        lo,hi = depths[i]
        z = 1000+round(100*(lo+hi)/2)
        layer = entry("projector_"+name,"projector-on",box,z,"plus-lighter")
        layer.update(depth_range=[float(lo),float(hi)], encoding="positive RGB on black")
        for scale,images in pieces.items():
            img = images[i][y0*scale:y1*scale,x0*scale:x1*scale]
            Image.fromarray(img).save(pack/filename(layer,scale))
        layers.append(layer)
    return layers,residuals


def verify(pack, manifest, tmp):
    records = json.loads((pack/"checksums.json").read_bytes())
    assert records==[record(pack/r["file"]) for r in records]
    assert {r["file"] for r in records}=={p.name for p in pack.iterdir()}-{"checksums.json"}
    assert manifest["files"]==[record(pack/r["file"]) for r in manifest["files"]]
    paths = set()
    for scale in (1,2):
        surfaces = [np.zeros((288*scale,252*scale,4),np.uint8) for _ in range(17)]
        for e in manifest["render_layers"]:
            path = pack/filename(e,scale)
            paths.add(path.name)
            with Image.open(path) as im:
                im.load()
                assert im.size==(e["w"]*e["columns"]*scale,e["h"]*e["rows"]*scale)
                assert im.mode==("RGBA" if e["blend"]=="source-over" else "RGB")
                if im.mode=="RGB":
                    assert any(im.getbbox()) and any(ch[0]==0 for ch in im.getextrema())
                    continue
                w,h = e["w"]*scale,e["h"]*scale
                for idx in range(e["frames"]):
                    x,y=(idx%4)*w,(idx//4)*h
                    part = np.array(im.crop((x,y,x+w,y+h)))
                    dst = surfaces[idx if e["frames"]==16 else 16]
                    assert not np.any((dst[:,:,3]>0)&(part[:,:,3]>0))
                    dst += part
        for idx, got in enumerate(surfaces):
            key = f"pose{idx+1:02}" if idx<16 else "hold"
            src = read(tmp/f"{key}-{scale}.png")
            src[src[:,:,3]==0]=0
            assert np.array_equal(got,src), (key,scale)
    assert paths=={r["file"] for r in manifest["files"]}


def check_still(base, pack, manifest, path):
    base_manifest = json.loads((base/"manifest.json").read_bytes())
    # Each quadrant is a 640x360 crop of a full room composited and resized
    # to 1280x720. This preserves the prop's native room size in the JPEG.
    sheet = Image.new("RGB",(1280,720))
    font_path = Path("C:/Windows/Fonts/segoeui.ttf")
    font = ImageFont.truetype(str(font_path),15) if font_path.exists() else ImageFont.load_default()
    for panel,(pose,on) in enumerate(((1,False),(8,False),(16,False),(16,True))):
        room = Image.open(base/base_manifest["lit_bg"]).convert("RGBA")
        layers = [(e["z_index"],base,e) for e in base_manifest["render_layers"]]
        for e in manifest["render_layers"]:
            if (on and e["state"]!="motion") or (not on and e["state"]=="motion"):
                layers.append((e["z_index"],pack,e))
        for _,folder,e in sorted(layers,key=lambda row:row[0]):
            with Image.open(folder/e["file"]) as source:
                if e.get("frames",1)>1:
                    w,h=e["w"],e["h"]
                    x,y=(pose-1)%4*w,(pose-1)//4*h
                    part=source.crop((x,y,x+w,y+h))
                else:
                    part=source.copy()
            x,y=e["x"],e["y"]
            if e.get("blend")=="plus-lighter":
                roi=room.crop((x,y,x+part.width,y+part.height)).convert("RGB")
                rgb=np.minimum(255,np.asarray(roi).astype(np.uint16)+np.asarray(part)).astype(np.uint8)
                room.paste(Image.fromarray(rgb),(x,y))
            else:
                room.alpha_composite(part.convert("RGBA"),(x,y))
        room=room.convert("RGB").resize((1280,720),Image.Resampling.LANCZOS)
        tile=room.crop((290,76,930,436))
        pen=ImageDraw.Draw(tile)
        label=f"Pose {pose}  /  "+("projector on" if on else "projector off")
        pen.rectangle((0,0,round(pen.textlength(label,font=font))+18,26),fill=(15,13,18))
        pen.text((9,3),label,font=font,fill=(238,234,226))
        sheet.paste(tile,(640*(panel%2),360*(panel//2)))
    sheet.save(path,quality=95,subsampling=0)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("scratch",type=Path)
    parser.add_argument("art",type=Path)
    parser.add_argument("--stage",action="store_true")
    args=parser.parse_args()
    tmp,art=args.scratch.resolve(),args.art.resolve()
    base=art/"out10t"
    target=art/"out10tpoll"
    check=art/"lobby-items/pollscreen-prod01-check.jpg"
    if args.stage and (target.exists() or check.exists()):
        raise FileExistsError("Production destination already exists")
    pack=tmp/"out10tpoll"
    pack.mkdir(exist_ok=True)
    geometry=json.loads((tmp/"geometry.json").read_bytes())
    corners=geometry["corners"]
    motion,hold,clips=screen_layers(tmp,pack,corners)
    lights,residuals=light_layers(tmp,pack,geometry["projected"])
    layers=motion+hold+lights
    manifest=dict(layout=3, schema="dinkdonk.pollscreen.layers.v1", asset_root="roxy3d/out10tpoll/",
                  base_pack="out10t", size=[1920,1080], scale2x=True,
                  projection=json.loads((base/"manifest.json").read_bytes())["projection"],
                  source_blend="lobby-items/lobby_items03.blend", source_sha256=digest(art/"lobby-items/lobby_items03.blend"),
                  state_contract=dict(closed="motion frame 1",lower="play motion frames 1 to 16",
                                      hold_off="motion frame 16",hold_on="replace motion with hold-on; add projector-on and live picture",
                                      raise_screen="extinguish light and live picture; play motion frames 16 to 1"),
                  picture=dict(quad_order=["TL","TR","BR","BL"],quad_px=corners,depth_clips=clips,
                               blend="plus-lighter",placement="One shared image mapped to the full quad, clipped per band after its hold layer"),
                  walker_sort="1000 + round(100 * (u + v)); draw low to high in the room depth stack",
                  render_layers=layers, files=[record(p) for p in sorted(pack.glob("*.png"))])
    save_json(pack/"manifest.json",manifest)
    save_json(pack/"checksums.json",[record(p) for p in sorted(pack.iterdir()) if p.name!="checksums.json"])
    verify(pack,manifest,tmp)
    proof=tmp/check.name
    check_still(base,pack,manifest,proof)
    with Image.open(proof) as im:
        assert im.size==(1280,720)
        im.verify()
    print(json.dumps(dict(files=len(manifest["files"]),bytes=sum(p.stat().st_size for p in pack.iterdir()),
                          checksum_index_sha256=digest(pack/"checksums.json"), light_error=residuals)))
    if args.stage:
        # Both paths are on C:. Rename the complete verified directory at once.
        shutil.copyfile(proof,check)
        try:
            pack.rename(target)
        except OSError:
            check.unlink()
            raise
        verify(target,manifest,tmp)
        assert digest(check)==digest(proof)


if __name__=="__main__":
    main()
