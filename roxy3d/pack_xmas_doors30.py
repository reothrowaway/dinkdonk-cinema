"""Assemble the job 30 review pack from untouched live art and native Cycles crops.
Run beside render_xmas_doors30.py with Python + Pillow + NumPy. No live writes.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parent
SRC = ART.parents[1] / "standby" / "roxy3d" / "out10x9"
DST = ART / "out10x9d"
WORK = ART / "xmasdoors30" / "work"
RAW = WORK / "native03"
SCENE = ART / "xmasdoors30" / "xmas_doors30b.blend"
ORDER = [min(i, 15-i, 5) for i in range(16)]
LANCZOS = Image.Resampling.LANCZOS
PLATES = ("base", "bg", "lit_bg", "lit_bg_dry", "full", "lights_off")


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False)+"\n").encode())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(folder):
    rows = read(folder / "checksums.json")
    files = {f.relative_to(folder).as_posix() for f in folder.rglob("*") if f.is_file()}
    assert len(rows) == len(files)-1 and {r["file"] for r in rows} == files-{"checksums.json"}
    for r in rows:
        path = folder / r["file"]
        assert path.stat().st_size == r["bytes"] and digest(path) == r["sha256"], path
    print("Verified", folder.name, len(rows), flush=True)


def native(d, label, scene):
    name = d["id"] + "-" + str(label)
    row = read(RAW / (name+".json"))
    path = RAW / (name+".png")
    assert row["scene"] == scene and row["sha256"] == digest(path)
    im = Image.open(path).convert("RGB")
    x, y, w, h = row["rect"]
    assert im.size == (2*w, 2*h)
    return im, (x, y, w, h)


def project(d, rect, scale):
    x, y, w, h = rect
    iy, ix = np.indices((h*scale, w*scale), dtype=float)
    dx = x+(ix+.5)/scale-(900+60*d["at"])
    height = 350+30*d["at"]+.5*dx-(y+(iy+.5)/scale)
    return dx, height


def ramp(v):
    t = np.clip(v, 0, 1)
    return t*t*(3-2*t)


def cord(dx, h):
    # The low strand stands proud of the wall. Its displaced ends reach
    # farther left in projection. Include the whole return and both knots.
    return (ramp((dx+84)/7)*ramp((65-dx)/7)
            * ramp((h-17)/6)*ramp((59-h)/5))


def plate_mask(dx, h):
    door = ramp((36-abs(dx))/4)*ramp((h+18)/14)*ramp((125-h)/4)
    arch = ramp((43-abs(dx))/4)*ramp((h-98)/5)*ramp((125-h)/4)
    return np.maximum.reduce((door, arch, cord(dx, h)))


def opening(dx, h):
    # Fixed camera projection of the two jambs, the header and the carpet
    # immediately outside the sill. No neighboring poster or title pixels.
    # The leaves turn inward, so this envelope is valid throughout the swing.
    return (ramp((dx+32.5)/1.5)*ramp((31.5-dx)/1.5)
            * ramp((112-h)/2)*ramp((h+15)/12))


def to_mask(values):
    return Image.fromarray(np.uint8(np.rint(values*255)))


def pair(path, scale):
    return path if scale == 1 else path.replace(".png", "@2x.png")


def sheets(d, frames, rect):
    x, y, w, h = (d[k] for k in ("x", "y", "w", "h"))
    dx, z = project(d, (x,y,w,h), 2)
    alpha = to_mask(opening(dx, z))
    assert alpha.getbbox() and not np.asarray(alpha)[[0,-1]].any()
    assert not np.asarray(alpha)[:,[0,-1]].any()
    left, top = 2*(x-rect[0]), 2*(y-rect[1])
    cells = [Image.new("RGBA", (2*w, 2*h))]
    for source in frames[1:]:
        rgb = source.crop((left,top,left+2*w,top+2*h))
        rgb.putalpha(alpha)
        a = np.array(rgb)
        a[a[:,:,3] == 0] = 0
        cells.append(Image.fromarray(a))
    for scale in (2,1):
        cw, ch = scale*w, scale*h
        sheet = Image.new("RGBA", (4*cw,4*ch))
        u, v = project(d,(x,y,w,h),scale)
        mask = to_mask(opening(u,v))
        for i,k in enumerate(ORDER):
            # Pillow resizes RGBA in premultiplied space, separately per cell.
            tile = cells[k] if scale == 2 else cells[k].resize((cw,ch), LANCZOS)
            if scale == 1 and k:
                # Evaluate the analytic edge at this density too. Lanczos
                # ringing in alpha would leak the closed plate into the core.
                tile.putalpha(mask)
            sheet.paste(tile, ((i%4)*cw,(i//4)*ch))
        path = DST / pair(d["file"], scale)
        sheet.save(path)
        with Image.open(path) as im:
            assert im.mode == "RGBA" and im.size == sheet.size
            hashes = []
            for i in range(16):
                l, t = i%4*cw, i//4*ch
                tile = im.crop((l,t,l+cw,t+ch))
                hashes.append(hashlib.sha256(tile.tobytes()).hexdigest())
                assert bool(tile.getbbox()) == (i not in (0,15))
                if i not in (0,15):
                    core = (abs(u)<29) & (v>1) & (v<108)
                    assert np.asarray(tile)[:,:,3][core].min() == 255
            assert len(set(hashes)) == 6 and hashes == hashes[::-1]
            assert len(set(hashes[5:11])) == 1
        print(path.name, "16 cells verified", flush=True)


def loop_check(manifest, doors, scale):
    # Check every decoded frame in its original density, over the new
    # phase-zero plate. Avoid another lossy encode of the rest of the room.
    ff = WORK / "ffmpeg-check.exe"
    src = SRC / manifest["light_loop_2x" if scale == 2 else "light_loop"]
    window = (1098, 330, 558, 396)
    x,y,w,h = (v*scale for v in window)
    cmd = [str(ff), "-v", "error", "-threads", "4", "-i", str(src), "-vf",
           f"crop={w}:{h}:{x}:{y}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    peak = np.zeros((h,w,3), np.uint8)
    count = 0
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        while buf := proc.stdout.read(peak.size):
            frame = np.frombuffer(buf,np.uint8).reshape(peak.shape)
            if count == 0:
                first = frame.copy()
            np.maximum(peak, frame, out=peak)
            count += 1
        assert proc.wait() == 0 and count == manifest["loop_frames"] == 144
    report = {}
    for d in doors:
        dx,z = project(d,window,scale)
        mask = (abs(dx)<30) & (z>2) & (z<109)
        vals = peak[mask].max(1)
        report[d["id"]] = dict(frames=count, maximum=int(vals.max()), mean=float(vals.mean()),
                                p99=float(np.percentile(vals,99)))
    Image.fromarray(peak).save(WORK / f"loop-peak-{scale}.png")
    return first, report

def plates(doors, sources, first, scale):
    for stem in PLATES:
        name = pair(stem+".png", scale)
        plate = Image.open(SRC/name).convert("RGB")
        for d in doors:
            frames, variants, rect = sources[d["id"]]
            x,y,w,h = rect
            raw = variants.get(stem, frames[0])
            rgb = raw if scale == 2 else raw.resize((w,h), LANCZOS)
            dx,z = project(d,rect,scale)
            if stem == "base":
                # Preserve the measured phase-zero relationship of the
                # additive loop to the lit closed exposure, at each density.
                l,t = (x-1098)*scale, (y-330)*scale
                signal = first[t:t+h*scale,l:l+w*scale]
                rgb = Image.fromarray(np.uint8(np.maximum(0, np.asarray(rgb, np.int16)-signal)))
            plate.paste(rgb, (x*scale,y*scale), to_mask(plate_mask(dx,z)))
        plate.save(DST/name, compress_level=4)
        print(name, flush=True)


def trim_layers(m, doors, sources):
    """Replace the old cord ends in the registered depth slices, too.
    Keep the existing z bands, bounds, poster planes and untouched alpha.
    Assign each new foreground sample only once, even at a band boundary.
    """
    roi = (1098,330,558,396)
    coverage = np.asarray(Image.open(RAW/"trim.png").convert("L"))
    assert coverage.shape == (792,1116) and coverage.max() == 255 and coverage.min() == 0
    layers = [q for q in m["render_layers"] if q["name"].startswith("winter_trim_")
              and q["x"] < 1656 and q["x"]+q["w"] > 1098 and q["y"] < 726 and q["y"]+q["h"] > 330]
    result = {}
    for d in doors:
        frames, _, rect = sources[d["id"]]
        x,y,w,h = rect
        dx,z = project(d,rect,2)
        # Only the wall portions at the door edges are sorted in front
        # of page posters. The aperture and all animated leaves stay below.
        feather = cord(dx,z)*(abs(dx)>=33)
        l,t = 2*(x-roi[0]),2*(y-roi[1])
        new_alpha = coverage[t:t+2*h,l:l+2*w]
        rgb = np.asarray(frames[0])
        candidates = []
        cost = np.full(dx.shape, np.inf)
        owner = np.full(dx.shape, -1, int)
        for q in layers:
            left,top = 2*(q["x"]-x),2*(q["y"]-y)
            xx, yy = max(0,left),max(0,top)
            right,bottom = min(2*w,left+2*q["w"]),min(2*h,top+2*q["h"])
            if xx>=right or yy>=bottom:
                continue
            src = np.s_[yy:bottom,xx:right]
            dst = np.s_[yy-top:bottom-top,xx-left:right-left]
            f = q["file_2x"]
            if f not in result:
                result[f] = np.array(Image.open(SRC/f).convert("RGBA"))
            old = result[f][dst]
            if not np.any((old[:,:,3]>0) & (feather[src]>0)):
                continue
            # Reuse the original band where present, otherwise favor
            # the band nearest the attachment in the original depth stack.
            depth = 1000+100*d["at"]+dx[src]*100/60+30
            score = np.where(old[:,:,3]>0, -old[:,:,3].astype(float), abs(depth-q["z_index"]))
            take = score < cost[src]
            cost[src][take] = score[take]
            owner[src][take] = len(candidates)
            candidates.append((old,src))
        for index,(old,src) in enumerate(candidates):
            amount = feather[src]
            a = np.where(owner[src]==index,new_alpha[src],0)
            alpha = np.rint(old[:,:,3]*(1-amount)+a*amount).astype(np.uint8)
            mask = (amount>0) & ((alpha>0)|(old[:,:,3]>0))
            old[:,:,3] = alpha
            old[:,:,:3][mask] = rgb[src][mask]
            old[mask & (alpha==0)] = 0
    updated = []
    for f, a in result.items():
        original = np.array(Image.open(SRC/f).convert("RGBA"))
        if np.array_equal(a, original):
            continue
        fname = f.replace("@2x.png",".png")
        two = Image.fromarray(a)
        two.save(DST/f)
        one = Image.open(SRC/fname).convert("RGBA")
        # Confine the 1x update to the resampling support of the same region.
        delta = np.any(original!=a,axis=2)
        yy,xx = np.nonzero(delta)
        bounds = (max(0,xx.min()//2-3),max(0,yy.min()//2-3),
                  min(one.width,xx.max()//2+4),min(one.height,yy.max()//2+4))
        one.paste(two.resize(one.size,LANCZOS).crop(bounds),bounds)
        one.save(DST/fname)
        updated.extend([f,fname])
    return updated


def main():
    assert SRC.resolve() != DST.resolve() and not DST.is_symlink()
    verify(SRC)
    if "--verify" in sys.argv:
        verify(DST)
        original = {r["file"]:r["sha256"] for r in read(SRC/"checksums.json")}
        staged = {r["file"]:r["sha256"] for r in read(DST/"checksums.json")}
        assert original.keys() == staged.keys()
        changed = {f for f in original if original[f] != staged[f]}
        assert changed == set(read(WORK/"report03.json")["changed"])
        print("Verified changed files", len(changed))
        return
    if not DST.exists():
        shutil.copytree(SRC,DST,copy_function=shutil.copyfile)
    m = read(SRC/"manifest.json")
    doors = m["door_anims"]
    scene = digest(SCENE)
    report = {"scene":scene, "loops":{}}
    sources = {}
    for d in doors:
        assert (d["frames"],d["columns"],d["rows"],d["fps"]) == (16,4,4,18)
        exposures = [native(d,k,scene) for k in (*range(6),"off","full")]
        rect = exposures[0][1]
        assert all(r == rect for _,r in exposures)
        frames = [im for im,_ in exposures[:6]]
        variants = {"lights_off": exposures[6][0], "full": exposures[7][0]}
        sources[d["id"]] = frames, variants, rect
        sheets(d,frames,rect)
    report["trim"] = trim_layers(m,doors,sources)
    for scale in (2,1):
        first, stats = loop_check(m,doors,scale)
        report["loops"][scale] = stats
        plates(doors,sources,first,scale)
    assert digest(DST/"manifest.json") == digest(SRC/"manifest.json")
    records = read(SRC/"checksums.json")
    allowed = set(report["trim"]) | {pair(f,scale) for scale in (1,2)
              for f in [*(s+".png" for s in PLATES), *(d["file"] for d in doors)]}
    changed = []
    for row in records:
        path = DST/row["file"]
        sha = digest(path)
        if sha != row["sha256"]:
            assert row["file"] in allowed, row["file"]
            changed.append(row["file"])
            row.update(bytes=path.stat().st_size,sha256=sha)
    assert set(changed) == allowed, allowed-set(changed)
    report["changed"] = changed
    write(DST/"checksums.json",records)
    verify(DST)
    write(WORK/"report03.json",report)
    print("Changed",len(changed),"files plus checksums.json",flush=True)


if __name__ == "__main__":
    main()
