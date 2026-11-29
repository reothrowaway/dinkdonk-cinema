"""Batch B second review. Blender: -- build or -- main. Pillow Python: --assemble.

The approved menu PNGs and the first scene are inputs. The sticker proof uses
the live page's CSS and stack code in a disposable, offline headless process.
"""
import base64
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_items_b01 as first

ROOT, OUT, SOURCE_QA = first.ROOT, first.OUT, first.QA
QA = SOURCE_QA / "draft02"
SCENE = OUT / "items_b02.blend"
SPOT = (1116, 794)


def objects(key):
    return [o for o in first.bpy.context.scene.objects if o.get("batch_b_part") == key]


def component(key, label):
    return first.bpy.data.objects["A04 " + key + " | " + label]


def finish(obj, material):
    obj.data.materials[0] = material


def revise_metalwork():
    satin = first.material("02 satin telephone face", (.62, .57, .51), .61, .35, glow=.125, grain=.14)
    blue_grey = first.material("02 folded blue-grey steel", (.16, .218, .27), .53, .35, glow=.16, grain=.1)
    for o in objects("payphone"):
        if "hood" in o.name:
            finish(o, blue_grey)
        elif "brushed coin housing" in o.name or "return flap" in o.name:
            finish(o, satin)
    wine = first.material("02 oxblood enamel", (.051, .0058, .033), .33, .47, grain=.06)
    wine.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value = .25
    collar = first.material("02 chrome plinth collar", (.46, .51, .58), .90, .26, glow=.04)
    ring = component("gumball", "globe gasket")
    ring.scale = (1.10, 1.10, 1.34)
    finish(ring, collar)
    screw = component("gumball","escutcheon screw")
    for theta in [-2.34,-1.12,.12]:
        stud = screw.copy()
        stud.name = "A04 gumball | collar stud"
        for collection in screw.users_collection:
            collection.objects.link(stud)
        stud.location = (.124*math.cos(theta),.124*math.sin(theta),.232)
        stud.scale = (.006,.006,.005)
    for o in objects("gumball"):
        if any(s in o.name for s in ["enameled foot", "die-cast tapered body", "spun metal cap"]):
            finish(o, wine)
        elif "loose gumball" in o.name:
            # The high rear part of a horizontal pile projects above its real
            # height. Reserve the top half in this camera, including ball radii.
            x, y, z = o.location
            lower_half_px = 30*(x-y) - first.ZPX*(z-.367)
            if z > .318 or lower_half_px < 2.7:
                first.bpy.data.objects.remove(o, do_unlink=True)


def revise_print():
    bpy = first.bpy
    rim = component("j6", "metal insert rim")
    finish(rim, first.material("02 narrow dark nickel lip", (.095,.088,.104), .56, .33, glow=.12))
    rim.scale.y = .11
    paper = component("j6", "letterpress stock")
    paper.scale.y = .12
    paper.scale.x = 1.005
    paper.location.y = -.0015
    bpy.data.objects.remove(component("j6","C O M I N G   S O O N"), do_unlink=True)
    # Flat ink on paper. The physical projector holds out the upper part.
    for o in objects("j6"):
        if "cassette" in o.name or "hub" in o.name:
            o.location.y = -.0026 + (o.location.y + .018)*.07
            o.scale.y *= .08
    top = rim.copy()
    top.data = rim.data.copy()
    top.name = "A04 j6 | top lip catches the pink picture light"
    for c in rim.users_collection:
        c.objects.link(top)
    top.scale.z = .009
    top.location.z = 64/first.ZPX - .003
    top.location.y = -.004
    finish(top, first.material("02 pink reflected lip", (.49,.14,.29), .58,.3,glow=.29))
    # A hairline on the exposed right stile remains visible past the projector.
    side = top.copy()
    side.name = "A04 j6 | right edge catch"
    for c in top.users_collection:
        c.objects.link(side)
    side.scale.z = .99
    side.scale.x = .008
    side.location.x = .389
    side.location.z = 32/first.ZPX
    for word, dz in [("THE J6",.053),("VIDEO",.052)]:
        o = component("j6", word)
        o.location.z += dz
        o.location.y = -.005
    band = component("j6","date-sticker band")
    band.scale.z = 2.58
    band.location.z = .14
    band.location.y = -.004
    component("j6","A DESTINY PRODUCTION").location.y = -.011


def revise_gnome():
    bpy = first.bpy
    old = bpy.data.collections["A04 gnome"]
    root = component("gnome", "placement")
    receiver = component("gnome","rounded boot")
    # Keep the page's feet, neck and existing belt anchors. Rebuild garment
    # surfaces from this master, then instance them into the six other spots.
    for o in list(old.objects):
        if o.parent == root and not any(n in o.name for n in
                ["contact shadow","boot welt","rounded boot","waist belt","buckle","neck at emote"]):
            bpy.data.objects.remove(o, do_unlink=True)
    for i in [1,2,3,4,6,7]:
        for o in objects("gnome-"+str(i)):
            bpy.data.objects.remove(o, do_unlink=True)
    # Attach the draft-01 geometry primitives to this existing receiver set.
    p = first.Prop.__new__(first.Prop)
    p.key, p.root, p.collection = "gnome", root, old
    p.links = [c for c in receiver.users_collection if c != old]
    chestnut = first.material("02 matte chestnut boots", (.054,.026,.015), rough=.79, glow=.12)
    chestnut.node_tree.nodes.get("Principled BSDF").inputs["Specular IOR Level"].default_value = .095
    for o in objects("gnome"):
        if "boot" in o.name:
            finish(o, chestnut)
            o.location.z -= .009
            o.location.y -= .012
    blue = bpy.data.materials["A04 cobalt glaze"]
    fold = first.material("02 folded indigo wool glaze", (.038,.089,.29), rough=.47, glow=.20)
    shirt = first.material("02 warm cream shirt", (.83,.70,.53), rough=.72, glow=.21)
    skin = first.material("02 hands in shade", (.49,.284,.153), rough=.63, glow=.12)
    hem = p.lathe("flared coat with turned hem",(0,0,0),[(.040,.090),(.045,.115),(.051,.117),
            (.079,.106),(.108,.089),(.125,.084),(.151,.084),(.176,.080),
            (.190,.065),(.199,.045)],blue,(1,.75,1))
    # Notch the front opening. The skirt spreads out over the tops of the boots.
    for vertex in hem.data.vertices:
        x,y,z = vertex.co
        if y < -.035 and z < .085:
            vertex.co.z += .019 * max(0,1-abs(x-.015)/.043)
    # Four shirt cross-sections follow the front of the torso. A broad top
    # continues underneath the neck; the folded coat covers both lower sides.
    rows=[(.198,.045,-.048),(.187,.041,-.059),(.173,.023,-.067),(.157,.004,-.072)]
    shirt_front=[(side*w,y-(.005 if side==0 else 0),z) for z,w,y in rows for side in [-1,0,1]]
    p.mesh("shirt tucked under lapels",shirt_front,
           [(j*3+i,j*3+i+3,j*3+i+4,j*3+i+1) for j in range(3) for i in range(2)],
           (0,0,0),shirt)
    for side in [-1,1]:
        sx = lambda x: side*x
        lapel = p.mesh("folded notched lapel",[(sx(.044),-.051,.198),(sx(.067),-.055,.185),
               (sx(.051),-.067,.177),(sx(.060),-.068,.170),(sx(.005),-.083,.148),
               (sx(.027),-.078,.174)],[(0,1,2,5),(2,3,4,5)],(0,0,0),fold)
        edge = lapel.modifiers.new("Fold thickness","SOLIDIFY")
        edge.thickness = .003
        p.pipe("lapel turn",[(sx(.043),-.053,.196),(sx(.028),-.072,.177),
               (sx(.005),-.083,.149)],.0022,fold)
        sleeve = p.oval("sleeve directed to pocket",(sx(.081),-.014,.154),(.032,.036,.044),blue)
        sleeve.rotation_euler.x = -.40
        sleeve.rotation_euler.y = side*.13
        p.oval("wrist inside pocket",(sx(.075),-.063,.125),(.019,.015,.019),skin)
        pocket=p.oval("overlapping pocket",(sx(.073),-.066,.103),(.027,.017,.021),blue)
        pocket.rotation_euler.y = side*.22
        p.pipe("folded pocket mouth",[(sx(.049),-.070,.118),(sx(.074),-.081,.113),
               (sx(.091),-.066,.117)],.0035,fold)
    for i in [1,2,3,4,6,7]:
        key = "gnome-"+str(i)
        coll = bpy.data.collections["A04 "+key]
        other = component(key,"placement")
        for child in list(old.objects):
            if child.parent != root:
                continue
            inst = child.copy()
            inst.name = child.name.replace("A04 gnome |","A04 "+key+" |",1)
            inst.parent = other
            for c in child.users_collection:
                (coll if c == old else c).objects.link(inst)
            inst["batch_b_part"] = key
            inst.hide_render = inst.hide_viewport = True


def build():
    bpy = first.bpy
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"items_b01.blend"))
    bpy.context.preferences.filepaths.save_version = 0
    revise_metalwork()
    revise_print()
    revise_gnome()
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    # Use the whole editable type's projected bounds for the sticker clearance
    # check. That includes spaces between the letters as well as the ink.
    bounds = {}
    for label in ["VIDEO","date-sticker band"]:
        obj = component("j6", label)
        bounds[label] = []
        for corner in obj.bound_box:
            point = first.world_to_camera_view(sc, sc.camera, obj.matrix_world @ first.Vector(corner))
            bounds[label].append((point.x*1920, (1-point.y)*1080))
    (QA/"poster-bounds.json").write_text(json.dumps(bounds))
    sc["Batch B"] = "Draft 02. Frame 1: spot 5, menu pair A. Frame 481: menu pair B. Live date stickers are separate."
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE), compress=True)


def snapshot_stickers():
    """Rasterize all six cumulative phases using the actual lobby sticker code."""
    page = (ROOT.parent/"lobby.html").read_text(encoding="utf-8")
    css = "\n".join(re.search(re.escape(s)+r"\s*\{[^}]*\}",page)[0]
                    for s in [".pst", ".pst > *", ".pst .stk"])
    script = page[page.index("const STICKERS ="):page.index("setInterval(stick,")]
    clip = re.search(r"j6.style.clipPath = ('[^']+')",page)[1]
    origin = re.search(r"const j6 = mk\(([\d.]+), ([\d.]+)", page)
    slope = re.search(r"matrix\(1, ([-.\d]+), 0, 1, \$\{x\}", page)[1]
    x,y,w,h = first.RECTS["j6"]
    font = base64.b64encode((SOURCE_QA/"oswald-latin-600.woff2").read_bytes()).decode("ascii")
    markup = f"""<!doctype html><meta charset="utf-8"><style>
    @font-face {{font-family:Oswald;font-weight:600;src:url(data:font/woff2;base64,{font})}}
    * {{box-sizing:border-box}} html,body {{margin:0;background:transparent}}
    {css}
    .cell {{position:absolute; transform:scale(4);transform-origin:top left; width:{w}px;height:{h}px;overflow:hidden;visibility:hidden}}
    </style><body><script>
    const h=(tag,cls,text)=>Object.assign(document.createElement(tag),{{className:cls,textContent:text}});
    for(let phase=0;phase<6;phase++){{
      const cell=h('div','cell',''); cell.style.left=(phase%3)*{4*w}+'px';
      cell.style.top=Math.floor(phase/3)*{4*h}+'px'; document.body.append(cell);
      const j6=h('div','pst',''); cell.append(j6); j6.style.clipPath={clip};
      j6.style.transform='matrix(1,{slope},0,1,{float(origin[1])-x},{float(origin[2])-y})';
      const Date={{now:()=>180000*phase}}; {script}
    }}
    document.fonts.load("600 12px Oswald").then(fonts=>{{
      if(fonts.length) document.querySelectorAll(".cell").forEach(c=>c.style.visibility="visible");
    }});
    </script>"""
    edge = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    png = QA/"sticker-states.png"
    with tempfile.TemporaryDirectory(dir=QA,prefix="proof-") as tmp:
        html = Path(tmp)/"proof.html"
        html.write_text(markup,encoding="utf-8")
        subprocess.run([str(edge),"--headless=new","--disable-gpu","--no-first-run",
                        "--no-default-browser-check","--disable-background-networking",
                        "--disable-extensions","--hide-scrollbars","--force-device-scale-factor=1",
                        "--default-background-color=00000000","--virtual-time-budget=2500",
                        "--window-size=900,900","--screenshot="+str(png),"--user-data-dir="+str(Path(tmp)/"profile"),
                        html.as_uri()], check=True,timeout=55,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return read_sticker_states()


def read_sticker_states():
    from PIL import Image
    _,_,w,h = first.RECTS["j6"]
    atlas=Image.open(QA/"sticker-states.png").convert("RGBA")
    states=[atlas.crop((i%3*4*w,i//3*4*h,(i%3+1)*4*w,(i//3+1)*4*h)) for i in range(6)]
    assert len({s.tobytes() for s in states}) == 6
    return states


def sticker_proof(stage):
    from PIL import Image, ImageDraw, ImageFont
    from PIL.Image import Resampling
    import numpy as np

    x,y,w,h = first.RECTS["j6"]
    states = read_sticker_states()
    bounds = json.loads((QA/"poster-bounds.json").read_text())
    # The bottom of VIDEO is parallel to the wall. Compare the lower of all
    # eight projected corners with the uppermost visible sticker / shadow.
    limit = max(b + .5*a for a,b in bounds["VIDEO"])
    band_levels = [b + .5*a for a,b in bounds["date-sticker band"]]
    clearance = []
    background = stage.crop((x*2,y*2,(x+w)*2,(y+h)*2)).resize((w*4,h*4),Resampling.LANCZOS)
    poster = Image.new("RGB",(3*260+16,2*(h*4+57)+24),(22,23,31))
    draw = ImageDraw.Draw(poster)
    font = ImageFont.truetype("C:/Windows/Fonts/DejaVuSansCondensed-Bold.ttf",23)
    for i,(state,label) in enumerate(zip(states,["2024","SPRING","SOON","2026","SOON™","AFTER HL3"])):
        v,u = np.nonzero(np.asarray(state.getchannel("A")) >= 20)
        assert len(u)>0
        distance = min((y+v/4)+.5*(x+u/4))-limit
        assert distance>0,(label,distance)
        v,u = np.nonzero(np.asarray(state.getchannel("A")) >= 230)
        levels = (y+v/4)+.5*(x+u/4)
        assert min(levels)>=min(band_levels)-.5 and max(levels)<=max(band_levels)+.5, label
        clearance.append(round(float(distance),2))
        dx,dy = 16+(i%3)*260,10+(i//3)*(h*4+57)
        draw.text((dx,dy),str(i+1)+"   "+label,font=font,fill=(247,231,209))
        poster.paste(Image.alpha_composite(background,state).convert("RGB"),(dx,dy+41))
    poster.save(OUT/"j6-stickers-proof02.jpg",quality=95,subsampling=0)
    return clearance


def assemble():
    from PIL import Image, ImageChops, ImageDraw
    from PIL.Image import Resampling
    import numpy as np

    art = ROOT/"out10t"
    native = Image.open(art/"full.png").convert("RGBA")
    stage = Image.open(art/"full@2x.png").convert("RGBA")
    assert native.size==(1920,1080) and stage.size==(3840,2160)
    baseline = native.convert("RGB").resize((1280,720),Resampling.BOX)
    allowed = Image.new("L",native.size)
    permit = ImageDraw.Draw(allowed)
    saved = OUT/"draft-layers02"
    saved.mkdir(exist_ok=True)
    atlas = Image.open(QA/"main-exposure.png").convert("RGBA")
    meta = json.loads((QA/"main-render.json").read_text())
    left,top,right,bottom=meta["bounds"]
    assert atlas.size==((right-left)*3,(bottom-top)*3)
    def place(tile,rect):
        x,y,w,h=rect
        native.alpha_composite(tile.resize((w,h),Resampling.LANCZOS),(x,y))
        stage.alpha_composite(tile.resize((w*2,h*2),Resampling.LANCZOS),(x*2,y*2))
        permit.rectangle((x,y,x+w-1,y+h-1),fill=255)
    def cut(name,rect,visible):
        x,y,w,h=rect
        tile=atlas.crop(((x-left)*3,(y-top)*3,(x+w-left)*3,(y+h-top)*3))
        if name=="j6":
            mask=Image.new("L",tile.size)
            polygon=[(0,0),(47.2,0),(47.2,64),(22.3,64),(0,42.4)]
            ImageDraw.Draw(mask).polygon([((767.8+u-x)*3,(291.3-.47*u+v-y)*3)
                                          for u,v in polygon],fill=255)
            tile.putalpha(ImageChops.multiply(tile.getchannel("A"),mask))
        for k,suffix in [(1,""),(2,"@2x")]:
            proof=tile.resize((w*k,h*k),Resampling.LANCZOS)
            assert proof.getchannel("A").getbbox()
            proof.save(saved/(name+suffix+".png"))
        if visible:
            place(tile,rect)
    for name in ["payphone","gumball","j6"]:
        cut(name,first.RECTS[name],True)
    for name in ["soda","nachos"]:
        rect=first.RECTS[name]
        for variant in [name,name+"-alternate"]:
            for suffix in ["","@2x"]:
                filename=variant+suffix+".png"
                shutil.copyfile(OUT/"draft-layers"/filename,saved/filename)
        # Both measured stages use the exact accepted pixels at their native scale.
        x,y,w,h=rect
        native.alpha_composite(Image.open(saved/(name+".png")),(x,y))
        stage.alpha_composite(Image.open(saved/(name+"@2x.png")),(x*2,y*2))
        permit.rectangle((x,y,x+w-1,y+h-1),fill=255)
    for i,(u,v) in enumerate(first.SPOTS):
        x,y=round(900+60*(u-v)),math.floor(350+30*(u+v)+.5)
        cut("gnome-"+str(i+1),(x-17,y-25,34,32),i==4)
    head=Image.open(SOURCE_QA/"NiceMeMe.png").convert("RGBA")
    place(head,(SPOT[0]-11,SPOT[1]-37,22,24))
    clearance=sticker_proof(stage)
    # Both files go through the reviewer's specified one-step BOX reduction.
    merged=native.convert("RGB").resize((1280,720),Resampling.BOX)
    merged.save(OUT/"items-b-draft02.png")
    diff=np.any(np.asarray(merged)!=np.asarray(baseline),axis=2)
    mask=np.asarray(allowed.resize(merged.size,Resampling.BOX))!=0
    outside=int(np.count_nonzero(diff & ~mask))
    assert outside==0 and np.any(diff)
    first.comparison_sheets(stage,2,"02")
    checks={"reference":"out10t/full.png","reference_sha256":hashlib.sha256((art/"full.png").read_bytes()).hexdigest(),
            "resize":"1920x1080 to 1280x720, BOX","panel_3_source":"out10t/full@2x.png (3840x2160)",
            "panel_3_sha256":hashlib.sha256((art/"full@2x.png").read_bytes()).hexdigest(),
            "outside_pixels_compared":int(np.count_nonzero(~mask)),"outside_changed":outside,
            "inside_changed":int(diff.sum()),"VIDEO_min_clearance_stage_px_by_phase":clearance}
    (QA/"verify02.json").write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks))


if __name__=="__main__":
    if shutil.disk_usage(OUT).free < 2*1024**3:
        raise RuntimeError("BLOCKED disk")
    QA.mkdir(exist_ok=True)
    if "--assemble" in sys.argv and "--stickers" in sys.argv:
        snapshot_stickers()
    elif "--assemble" in sys.argv:
        assemble()
    elif sys.argv[-1]=="build":
        build()
    elif sys.argv[-1]=="main":
        first.SCENE,first.QA=SCENE,QA
        first.render("main")
    else:
        raise ValueError("Use build, main or --assemble")
