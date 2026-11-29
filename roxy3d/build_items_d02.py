"""Batch D review 02. Revise the saved D01 scene and verify before replacing its page sprites."""
import json
import math
from pathlib import Path
import random
import shutil
import sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_items_d01 as art

QA=art.QA/"draft02"
SOURCE=art.BLEND
SCENE=art.OUT/"items_d02.blend"
OUTPUT=art.OUT
STAGE=QA/"candidate"


def tile(name):
    bpy=art.bpy
    art.collection=bpy.data.collections[f"{art.NAMES.index(name):02}  {name}"]
    art.pivot=bpy.data.objects[name]
    return art.collection


def shader(mat):
    return mat.node_tree.nodes.get("Principled BSDF")


def replace_material(objects,old,new):
    for ob in objects:
        for slot in ob.material_slots:
            if slot.material and slot.material.name==old:slot.material=new


def glasses():
    objects=tile("glasses").objects
    board=art.material("Warm ivory spectacle board",(.97,.76,.32),.88)
    replace_material(objects,"Ivory stock",board)
    paper=shader(board)
    paper.inputs["Emission Color"].default_value=(1,.68,.25,1)
    for name,lit,dim in [("Warm ivory spectacle board",.88,.122),("Red filter",0,.050),("Cyan filter",0,.043)]:
        p=shader(art.MAT[name])
        f=p.inputs["Emission Strength"]
        for frame,value in [(1,lit),(2,dim)]:
            f.default_value=value
            f.keyframe_insert(data_path="default_value",frame=frame)


def vendor():
    maize=art.material("Salted golden maize",(.99,.46,.056),.77)
    amber=art.material("Butter-gold folds",(.77,.275,.030),.78)
    for name in ("corn-1","corn-2"):
        objects=tile(name).objects
        replace_material(objects,"Popped ivory",maize)
        replace_material(objects,"Butter",amber)
    lip=art.material("Polished front brass",(.99,.67,.24),.24,.48,.16)
    for ob in tile("vendor-lip").objects:
        if ob.name.startswith("Brass rolled rim"):
            ob.scale.z=1.6;ob.location.z+=.12
            ob.data.materials[0]=lip


def phone():
    bpy=art.bpy
    objects=tile("phone").objects
    skin=bpy.data.collections.new("Handset practical receivers")
    casing=art.material("Fine charcoal elastomer",(.052,.049,.045),.87,0,.12)
    trim=art.material("Soft graphite keymat",(.082,.076,.068),.74,0,.12)
    for mat in (casing,trim):shader(mat).inputs["Specular IOR Level"].default_value=.16
    replace_material(objects,"Rubber",casing)
    replace_material(objects,"Keytops",trim)
    for ob in objects:
        if ob.name.startswith(("Cupped hand","Thumb catching display","Finger pad")):
            skin.objects.link(ob)
        if ob.name.startswith("Thumb catching display"):
            ob.location.x*=.93;ob.location.y-=.85;ob.location.z+=.65;ob.scale.x*=1.12
    light=bpy.data.objects["Screen bounce on hands"]
    light.light_linking.receiver_collection=skin
    light.data.color=(.47,.72,1)


def litter():
    red=art.material("Vermilion carton ink",(.58,.005,.014),.67)
    kraft=art.material("Warm unprinted kraft",(.62,.34,.14),.95,0,.14)
    for i in range(4):
        objs=tile(f"box-{i}").objects
        replace_material(objs,"Carmine stripe",red)
        replace_material(objs,"Pulp shadow",kraft)
        # Give the ink more printed area so the narrow stripes survive the 22 px reduction.
        for ob in objs:
            if ob.name.startswith("Printed stripe") and ob.data.materials[0]==red:
                for left,right in [(0,1),(3,2)]:
                    vs=ob.data.vertices
                    step=.12*(vs[right].co.x-vs[left].co.x)
                    for v in (left,right):vs[v].co.y-=.013
                    vs[left].co.x-=step;vs[right].co.x+=step
        for ob in tile(f"wrapper-{i}").objects:
            if ob.name.startswith(("Crimped empty flow wrap","Folded fin seal")):
                for p in ob.data.polygons:p.use_smooth=True
                mod=ob.modifiers.new("Gentler folds between heat seals","SUBSURF")
                mod.levels=1;mod.render_levels=1
    p=shader(art.MAT["Film 0"])
    p.inputs["Base Color"].default_value=(.185,.036,.084,1)
    p.inputs["Roughness"].default_value=.39


def tube(name,points,radius,mat,closed=False):
    bpy=art.bpy
    data=bpy.data.curves.new(name,"CURVE");data.dimensions="3D"
    data.bevel_depth=radius;data.bevel_resolution=3
    s=data.splines.new("POLY");s.points.add(len(points)-1)
    for p,xyz in zip(s.points,points):p.co=(*xyz,1)
    s.use_cyclic_u=closed
    return art.link(bpy.data.objects.new(name,data),mat)


def enamel_body():
    # Loft the rolled shoulders and the drawn, radiused bottom of the enamel box.
    levels=[(-11.6,49.2,13.8,4.5),(-11.35,51.7,15.7,5.2),(-10.65,53.9,16.9,5.5),
            (-9.6,55.2,17.55,5.7),(-7.7,55.8,18,5.7),(1.5,56.1,18.4,5.8),
            (2.25,55.98,18.3,5.8),(2.65,55.4,17.8,5.6)]
    vs=[];faces=[]
    for z,w,d,r in levels:
        path=art.round_rect(0,0,w,d,r)
        vs.extend((x,y,z) for x,y in path)
    n=len(path);faces.append(tuple(reversed(range(n))))
    for k in range(len(levels)-1):
        for i in range(n):
            a=k*n+i;b=k*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    ob=art.mesh("Drawn oxblood cold box",vs,faces,"Oxblood enamel")
    for f in ob.data.polygons[1:]:f.use_smooth=True
    # The high enamel back protects the tubs, dipping down at the two strap studs.
    rear=[(27.925,0)]+art.round_rect(0,0,55.85,18.08,5.7)[:12]+[(-27.925,0)]
    rails=[(x,y,2.55+2.5*(max(y,0)/9.04)**1.45) for x,y in rear]
    wall=art.mesh("Raised enamel back",[(x,y,z1) for x,y,z in rails for z1 in (2.40,z)],
                  [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rails)-1)],"Oxblood enamel")
    for f in wall.data.polygons:f.use_smooth=True
    wall.modifiers.new("Enamel wall thickness","SOLIDIFY").thickness=.40
    tube("Back enamel roll",rails,.38,"Oxblood enamel")
    # A recessed liner and a separate perforated metal top expose the empty well after sale.
    deck=art.bpy.data.curves.new("Stamping with four sockets","CURVE")
    deck.dimensions="2D";deck.fill_mode="BOTH";deck.extrude=.10
    def contour(points):
        s=deck.splines.new("POLY");s.points.add(len(points)-1)
        for p,(x,y) in zip(s.points,points):p.co=(x,y,0,1)
        s.use_cyclic_u=True
    contour(art.round_rect(0,0,54.7,16.9,5.1))
    xs=(-17.4,-3.5,9.0,21.2)
    for x in xs:
        contour([(x+5.05*math.cos(-a*art.TAU/64),.8+5.05*math.sin(-a*art.TAU/64)) for a in range(64)])
        art.ring("Pressed socket wall",x,.8,-2.6,2.33,4.45,5.04,"Socket shadow",cap=False)
        art.ring("Deep well",x,.8,-2.8,-2.65,4.51,4.51,"Socket shadow")
    ob=art.link(art.bpy.data.objects.new("Recessed gunmetal insert",deck),"Dark tinned insert")
    ob.location.z=2.35
    for x in (-23.75,0,23.75):
        art.ball("Flush deck pin",(x,-5.3,2.6),(.42,.42,.20),"Brass")


def straps():
    # Curved leather strips roll across their width, bend inward and turn back
    # near the shoulder. The stitched selvedges and buckle follow the bend.
    V=art.Vector
    for side in (-1,1):
        def section(t):
            base=V((side*(27.0-9.3*t+1.25*math.sin(2*math.pi*t)),.15+5*t+2.7*t*t,
                    1.7+24.0*t-2.9*t**4))
            half=1.05+.58*math.sin(math.pi*t*.73)
            width=V((side*half,-.48*math.cos(t*3.6),.15+.37*t))
            return base,width
        verts=[];faces=[];edges=[[],[]]
        for j in range(27):
            p,w=section(j/26)
            verts.extend([p-w,p+V((0,-.19,0)),p+w])
            for i,k in enumerate((-.83,.83)):edges[i].append(tuple(p+k*w+V((0,-.11,0))))
            if j:
                a=(j-1)*3
                faces.extend([(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)])
        strap=art.mesh("Supple harness leather",verts,faces,"Saddle leather")
        for f in strap.data.polygons:f.use_smooth=True
        strap.modifiers.new("Leather thickness","SOLIDIFY").thickness=.23
        bevel=strap.modifiers.new("Worn edges","BEVEL");bevel.width=.10;bevel.segments=2
        for edge in edges:tube("Bound strap edge",edge,.073,"Strap edge")
        u,w=section(.55);v,w2=section(.65);off=V((0,-.45,0))
        tube("Slider loop",[u-1.16*w+off,u+1.16*w+off,v+1.16*w2+off,v-1.16*w2+off],.22,"Brass",True)
        art.ball("Harness button",(side*26.96,-.31,2.82),(.72,.38,.73),"Brass")


def recessed_tub(x,flavor,spoon,seed):
    # Across-tiles alpha must include only the paper that projects out of the socket.
    rng=random.Random(seed)
    art.ring("Inset paper cup",x,.8,2.39,6.17,4.89,5.61,"Ivory stock")
    art.ring("Tub lip",x,.8,6.03,6.40,5.65,5.65,"Paper white")
    from mathutils import noise
    # Cut a rising, gently fluted surface across the cup, with irregular
    # scrape marks from the scoop that soften at the rim.
    phase=rng.uniform(0,art.TAU)
    count=64;bands=16;pts=[(x,.8,8.6)];faces=[]
    for j in range(1,bands+1):
        r=j/bands
        for i in range(count):
            a=i*art.TAU/count;u=5.42*r*math.cos(a);v=5.42*r*math.sin(a)
            dome=2.23*math.sqrt(max(0,1-r*r))
            ripple=.30*noise.fractal(art.Vector((u*.64,v*.67,seed*.37)),1,2,3)
            scrape=.24*math.sin(v*2.04+u*.33+u*u*.085+phase)
            z=6.29+dome+(ripple+scrape)*math.sin(math.pi*r)**.52
            pts.append((x+u,.8+v,z))
            k=1+(j-1)*count+i;b=1+(j-1)*count+(i+1)%count
            faces.append((0,k,b) if j==1 else (k-count,k,b,b-count))
    mound=art.mesh("Hand-scooped "+flavor,pts,faces,flavor)
    for p in mound.data.polygons:p.use_smooth=True
    if spoon:
        stick=art.box("Birch ice spoon",(x+1.65,3,9.28),(1.08,.45,7.2),"Birch spoon",.19)
        stick.rotation_euler.y=.16
        art.ball("Paddle tip",(x+2.25,3,12.72),(.92,.29,1.46),"Birch spoon")


def ices():
    art.material("Dark tinned insert",(.115,.090,.065),.40,.39)
    art.material("Socket shadow",(.045,.032,.024),.65,.22)
    leather=art.material("Saddle leather",(.46,.24,.092),.76)
    t=leather.node_tree
    pores=t.nodes.new("ShaderNodeTexNoise");pores.inputs["Scale"].default_value=5.8
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"],pores.inputs["Vector"])
    grain=t.nodes.new("ShaderNodeBump");grain.inputs["Strength"].default_value=.18;grain.inputs["Distance"].default_value=.08
    t.links.new(pores.outputs["Fac"],grain.inputs["Height"]);t.links.new(grain.outputs[0],shader(leather).inputs["Normal"])
    art.material("Strap edge",(.60,.37,.18),.85)
    for name in art.ICES[:3]:
        objects=tile(name).objects
        for ob in list(objects):
            if ob==art.pivot:continue
            if name=="ices-lip" and ob.name.startswith(("Outlined ICES","Fine gold lining","Plaque ends")):
                ob.location.y-=.10;ob.location.z-=.45
                continue
            art.bpy.data.objects.remove(ob,do_unlink=True)
        if name=="ices-tray":
            enamel_body();straps()
            for x,flavor,spoon,seed in [(-17.4,"Vanilla",True,11),(9.0,"Cocoa",True,12),(21.2,"Strawberry",False,13)]:
                recessed_tub(x,flavor,spoon,seed)
        elif name=="ices-stock":
            recessed_tub(-3.5,"Strawberry",False,14)
        # Split the rim at the sides, so sold stock can appear behind its front edge.
        if name=="ices-lip":
            pts=art.round_rect(0,0,55.85,18.08,5.7)
            half=[(-27.925,0)]+pts[12:24]+[(27.925,0)]
            tube("Rolled ivory enamel bead",[(x,y,2.73) for x,y in half],.48,"Ivory stock")


def build():
    bpy=art.bpy
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    bpy.context.preferences.filepaths.save_version=0
    art.MAT.update({m.name:m for m in bpy.data.materials})
    glasses();vendor();ices();phone();litter()
    sc=bpy.context.scene;sc.frame_end=2
    for frame,name,house,screen,world in [(1,"House up",2.05,.46,.34),(2,"House down",.12,.245,.10)]:
        for light,energy in [("House | broad overhead pool",house),("Screen | diffuse front return",screen)]:
            data=bpy.data.lights[light];data.energy=energy;data.keyframe_insert(data_path="energy",frame=frame)
        f=sc.world.node_tree.nodes.get("Background").inputs[1]
        f.default_value=world;f.keyframe_insert(data_path="default_value",frame=frame)
        sc.timeline_markers.new(name,frame=frame)
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE),compress=True)


def retain_approved_layers(groups):
    from PIL import Image
    live=OUTPUT/"draft-layers"
    for scale,suffix in [(1,""),(2,"@2x")]:
        for key in ("litter-kernels","litter-cup","litter-napkin","serving"):
            file=key+suffix+".png"
            shutil.copyfile(live/file,art.LAYERS/file)
        # Only the popcorn and lip need new exposures. The carrier and all
        # three drinks retain their original pixels in both rows.
        file="vendor"+suffix+".png"
        with Image.open(live/file) as old, Image.open(art.LAYERS/file) as new:
            candidate=new.copy()
            w,h=groups["vendor"]["cell"]
            box=(0,0,4*w*scale,2*h*scale)
            candidate.paste(old.crop(box),(0,0))
        candidate.save(art.LAYERS/file)


def verify_glasses():
    from PIL import Image
    import numpy as np
    results={}
    for scale,suffix in [(1,""),(2,"@2x")]:
        with Image.open(art.LAYERS/("glasses"+suffix+".png")) as im:
            atlas=np.array(im)
        rows=[]
        for row in range(2):
            y=30*row
            def center(x1,x2):
                rgb=atlas[(y+12)*scale:(y+18)*scale,x1*scale:x2*scale,:3]
                return np.median(rgb,axis=(0,1))
            cyan,red,board=center(10,23),center(47,60),center(35,38)
            rows.append((cyan,red,board))
        cyan_share=rows[1][0][1]/rows[0][0][1]
        red_share=rows[1][1][0]/rows[0][1][0]
        dark_frame=float(rows[1][2]@np.array([.2126,.7152,.0722]))
        assert all(.44<share<.56 for share in (cyan_share,red_share)),(scale,cyan_share,red_share)
        assert dark_frame>=90 and np.max(np.abs(rows[0][2]-[215,200,170]))<=12,(scale,rows)
        results[str(scale)+"x"]={"lit_rgb":[c.tolist() for c in rows[0]],"dark_rgb":[c.tolist() for c in rows[1]],
                                 "order":["cyan","red","board"],"cyan_green_fraction":round(float(cyan_share),3),
                                 "red_fraction":round(float(red_share),3),"dark_board_luma":round(dark_frame,1)}
    return results


def assemble():
    # Validate all candidate PNGs before replacing the shared page sprite folder.
    STAGE.mkdir(exist_ok=True)
    art.OUT=STAGE
    art.LAYERS=STAGE/"draft-layers";art.LAYERS.mkdir(exist_ok=True)
    art.assemble(retain_approved_layers,show_dark_glasses=True)
    report=QA/"verify.json"
    checks=json.loads(report.read_text())
    checks["glasses"]=verify_glasses()
    report.write_text(json.dumps(checks,indent=2)+"\n")
    for src in art.LAYERS.iterdir():
        src.replace(OUTPUT/"draft-layers"/src.name)
    for src in STAGE.iterdir():
        if src.is_file():src.replace(OUTPUT/src.name)
    art.LAYERS.rmdir();STAGE.rmdir()


if __name__=="__main__":
    art.guard()
    QA.mkdir(exist_ok=True)
    art.QA=QA;art.BLEND=SCENE;art.REVISION="02"
    if "--assemble" in sys.argv:assemble()
    elif sys.argv[-1]=="build":build()
    elif sys.argv[-1] in ("lit","dark"):
        state=sys.argv[-1];art.render(state,1 if state=="lit" else 2)
    else:raise ValueError("Choose build, lit, dark, or --assemble")
