"""Editable auditorium sprite library. Blender -- build / lit / dark, then Python --assemble."""
import json
import math
from pathlib import Path
import random
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[2] / "standby" / "roxy3d"
OUT = ROOT / "items-d"
QA = ROOT / "qa-night" / "items-d-29nov"
REFERENCES = QA
REVISION = "01"
LAYERS = OUT / "draft-layers"
BLEND = OUT / "items_d01.blend"
ROOM = ROOT / "qa11"
LAYOUT = json.loads((ROOM / "cinema_layout_14.json").read_text())
KINDS = ("kernels", "box", "cup", "wrapper", "napkin")
VENDOR = ["vendor-tray", "cola-1", "cola-2", "cola-3", "corn-1", "corn-2", "vendor-lip"]
ICES = ["ices-tray", "ices-stock", "ices-lip", "ices-serving", "ices-spoon", "ices-scoop"]
NAMES = ["phone"] + [f"{k}-{v}" for k in KINDS for v in range(4)] + VENDOR + ICES + ["glasses","fit-head"]
COLS, ROWS, W, H, SS = 6, 6, 80, 64, 6
TAU = 2 * math.pi
MAT = {}

if "--assemble" not in sys.argv:
    import bpy
    from mathutils import Vector


def guard():
    if shutil.disk_usage(ROOT).free < 2 * 1024**3:
        raise RuntimeError("BLOCKED disk")


def material(name, color, rough=.56, metal=0, glow=0, opacity=1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Emission Color"].default_value = (*color, 1)
    p.inputs["Emission Strength"].default_value = glow
    p.inputs["Alpha"].default_value = opacity
    MAT[name] = m
    return m


def palette():
    for name, color in {
        "Ivory stock": (.77,.68,.52), "Paper white": (.83,.82,.72),
        "Carmine stripe": (.52,.021,.036), "Cola blue": (.026,.16,.49),
        "Honey straw": (.92,.62,.09), "Butter": (.87,.62,.25),
        "Popped ivory": (.99,.88,.61), "Toasted hull": (.42,.20,.042),
        "Walnut": (.113,.046,.022), "Raw edge": (.32,.15,.06),
        "Webbing": (.12,.059,.028), "Buff strap": (.48,.30,.145),
        "Cocoa": (.32,.14,.066), "Vanilla": (.95,.74,.47),
        "Strawberry": (.78,.28,.32), "Birch spoon": (.66,.44,.22),
        "Pulp shadow": (.34,.27,.17), "Rubber": (.014,.018,.022),
        "Keytops": (.047,.057,.064), "Palm": (.23,.115,.092),
        "Thumb": (.41,.23,.18), "Silver paper": (.53,.52,.48)
    }.items():
        material(name,color)
    material("Oxblood enamel",(.28,.027,.036),.32,.24)
    material("Brass",(.58,.36,.14),.31,.68)
    material("Screen phosphor",(.14,.60,.94),.28,.02,1.36)
    material("Cyan filter",(.006,.43,.56),.28,.06,0,.70)
    material("Red filter",(.59,.006,.014),.29,.06,0,.73)
    for i,c in enumerate([(.29,.067,.36),(.055,.32,.145),(.62,.18,.055),(.58,.40,.044)]):
        material("Film "+str(i),c,.30,.48)
    for name,scale,strength in [("Paper white",5,.17),("Ivory stock",7,.12),("Walnut",2.8,.22),
                                ("Oxblood enamel",8,.055),("Strawberry",6,.23),("Vanilla",6,.22),
                                ("Cocoa",6,.23)]+[("Film "+str(i),4,.18) for i in range(4)]:
        t=MAT[name].node_tree
        noise=t.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=scale
        noise.inputs["Detail"].default_value=3.4
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"],noise.inputs["Vector"])
        bump=t.nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=strength;bump.inputs["Distance"].default_value=.12
        t.links.new(noise.outputs["Fac"],bump.inputs["Height"]);t.links.new(bump.outputs[0],t.nodes.get("Principled BSDF").inputs["Normal"])


def link(o, mat=None, parent=None):
    if o.name not in collection.objects:
        collection.objects.link(o)
    for c in list(o.users_collection):
        if c != collection:
            c.objects.unlink(o)
    o.parent = parent or pivot
    if mat:
        o.data.materials.append(MAT[mat])
    return o


def mesh(name, verts, faces, mat, parent=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    return link(bpy.data.objects.new(name,data),mat,parent)


def box(name, center, dims, mat, bevel=0, parent=None):
    x,y,z=(v/2 for v in dims)
    vs=[(a*x,b*y,c*z) for c in (-1,1) for b in (-1,1) for a in (-1,1)]
    ob=mesh(name,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(3,2,6,7),(2,0,4,6),(1,3,7,5)],mat,parent)
    ob.location=center
    if bevel:
        mod=ob.modifiers.new("Soft manufactured edge","BEVEL");mod.width=bevel;mod.segments=4
        ob.modifiers.new("Face normals","WEIGHTED_NORMAL")
    return ob


def ring(name, cx,cy,z0,z1,r0,r1,mat, parent=None, stripes=False, cap=True, sides=48):
    verts=[(cx+r*math.cos(i*TAU/sides),cy+r*math.sin(i*TAU/sides),z)
           for z,r in [(z0,r0),(z1,r1)] for i in range(sides)]
    faces=[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    if cap: faces.extend([tuple(reversed(range(sides))),tuple(range(sides,2*sides))])
    ob=mesh(name,verts,faces,mat,parent)
    if stripes: ob.data.materials.append(MAT["Carmine stripe"])
    for i,p in enumerate(ob.data.polygons[:sides]):
        p.use_smooth=True
        if stripes: p.material_index=(i//3)%2
    return ob


def ball(name, center, radii, mat, rng=None, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1)
    ob=link(bpy.context.object,mat,parent);ob.name=name;ob.location=center;ob.scale=radii
    for v in ob.data.vertices:
        if rng: v.co*=rng.uniform(.85,1.12)
    for p in ob.data.polygons:p.use_smooth=True
    return ob


def rod(name,a,b,width,mat,parent=None):
    a,b=Vector(a),Vector(b)
    o=ring(name,0,0,0,(b-a).length,width,width,mat,parent,sides=16)
    o.location=a;o.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
    return o


def group(name,loc=(0,0,0),parent=None):
    o=link(bpy.data.objects.new(name,None),parent=parent);o.location=loc
    return o


def kernel(x,y,z,r,rng,parent=None):
    ball("Exposed hull",(x,y,z),(.56*r,.55*r,.54*r),"Toasted hull",rng,parent)
    turn=rng.random()*TAU
    for i in range(4):
        a=turn+TAU*i/4
        size=r*rng.uniform(.55,.84)
        ball("Butterfly flake",(x+.50*r*math.cos(a),y+.49*r*math.sin(a),z+rng.uniform(.06,.35)*r),
             (size,size*.76,size*.88),"Popped ivory" if i%3 else "Butter",rng,parent)


def fading_plane(name,cx,cy,cz,rx,ry,mat_color,alpha,face=False):
    mat=material(name,mat_color,1,0,1 if face else 0)
    vs=[(-rx,-ry,0),(rx,-ry,0),(rx,ry,0),(-rx,ry,0)]
    ob=mesh(name,vs,[(0,1,2,3)],name)
    ob.location=(cx,cy,cz)
    if face: ob.rotation_euler.x=math.radians(60)
    uv=ob.data.uv_layers.new()
    for i,p in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=p
    t=mat.node_tree
    d=t.nodes.new("ShaderNodeVectorMath");d.operation="DISTANCE";d.inputs[1].default_value=(.5,.5,0)
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["UV"],d.inputs[0])
    n=t.nodes.new("ShaderNodeValToRGB");r=n.color_ramp;r.interpolation="EASE"
    r.elements[0].color=(alpha,alpha,alpha,1);r.elements[1].position=.5;r.elements[1].color=(0,0,0,1)
    t.links.new(d.outputs["Value"],n.inputs[0]);t.links.new(n.outputs[0],t.nodes.get("Principled BSDF").inputs["Alpha"])
    ob.visible_shadow=False
    return ob


def cola(x,y,z,r,h,band="Cola blue",vendor=True,parent=None):
    base="Cola blue" if vendor else "Paper white"
    for lo,hi,coat in [(0,.32,base),(.32,.53,"Paper white" if vendor else band),(.53,1,base)]:
        ring("Tapered waxed cup",x,y,z+h*lo,z+h*hi,r*(.74+.26*lo),r*(.74+.26*hi),coat,parent)
    ring("Rolled rim",x,y,z+h-.05,z+h+.30,r*1.075,r*1.075,"Paper white",parent)
    ring("Stepped press lid",x,y,z+h+.3,z+h+.70,r,r*.89,"Ivory stock",parent)
    a=(x+.27*r,y,z+h+.65);b=(x+.37*r,y+.08*r,z+h+2.8)
    c=(x+.65*r,y+.1*r,z+h+4.2) if vendor else (x+1.08*r,y+1.8,z+h+6.2)
    rod("Straw",a,b,.26,"Honey straw" if vendor else band,parent)
    rod("Bent straw",b,c,.26,"Honey straw" if vendor else band,parent)


def bucket(x,y,z,r,h,rng):
    ring("Striped popcorn tub",x,y,z,z+h,r*.73,r,"Ivory stock",stripes=True)
    ring("Curled lip",x,y,z+h-.18,z+h+.16,r*1.025,r*1.025,"Paper white")
    ball("Popcorn crown",(x,y,z+h),(r*.95,r*.94,r*.30),"Butter",rng)
    for i in range(20):
        a=i*2.39996;d=r*.87*math.sqrt(i/20)
        kernel(x+d*math.cos(a),y+d*math.sin(a),z+h+.8+(1-d/r)*1.0,r*.22,rng)


def crate(name,x,y,z,w,d,h,mat):
    profile=round_rect(x,y,w,d,2.25 if mat=="Oxblood enamel" else .95);n=len(profile)
    verts=[(px,py,zz) for zz in (z,z+h) for px,py in profile]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    shell=mesh(name,verts,faces,mat)
    bevel=shell.modifiers.new("Rounded folds","BEVEL");bevel.width=.48;bevel.segments=3
    shell.modifiers.new("Face normals","WEIGHTED_NORMAL")
    box("Top inset",(x,y,z+h+.06),(w-1.35,d-1.32,.34),"Walnut" if mat=="Walnut" else "Pulp shadow",.17)


def ribbon(name,a,b,width,mat):
    a,b=Vector(a),Vector(b)
    ob=box(name,(a+b)/2,(width,.52,(b-a).length),mat,.20)
    ob.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()


def harness(w,ice=False):
    for s in [-1,1]:
        a=(s*w,-1,0);b=(s*(w-6),4,21 if ice else 18.6)
        ribbon("Stitched carrying strap",a,b,2.2 if ice else 1.5,"Buff strap" if ice else "Webbing")
        for t in (.12,.43):
            pos=Vector(a).lerp(Vector(b),t)
            box("Buckle bar",pos,(2.8,.73,.64),"Brass",.18)


def lettering(text,at,size):
    data=bpy.data.curves.new(text,"FONT");data.body=text;data.align_x="CENTER";data.align_y="CENTER"
    font=Path("C:/Windows/Fonts/georgiab.ttf")
    if font.exists():data.font=bpy.data.fonts.load(str(font),check_existing=True)
    data.size=size;data.extrude=.035
    o=link(bpy.data.objects.new(text,data),"Ivory stock");o.location=at;o.rotation_euler.x=math.pi/2
    # Keep the lettering portable as outlines, without embedding a system font.
    bpy.context.view_layer.update()
    outline=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    plate=link(bpy.data.objects.new("Outlined ICES lettering",outline))
    plate.location=o.location;plate.rotation_euler=o.rotation_euler;plate["inscription"]=text
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.curves.remove(data)


def tub(x,y,z,flavor,spoon=True):
    ring("Pleated paper ice tub",x,y,z,z+5.8,3.6,5.0,"Ivory stock")
    ring("Cream rim",x,y,z+5.65,z+6.13,5.10,5.10,"Paper white")
    ring("Ice surface",x,y,z+6.12,z+6.25,4.63,4.54,flavor)
    for i in range(3):
        a=1.9*i;ball("Scoop ripple",(x+1.5*math.cos(a),y+1.4*math.sin(a),z+6.2),(1.65,1.20,.42),flavor)
    if spoon:
        o=box("Flat birch spoon",(x+1.8,y+1.7,z+8.9),(1.03,.34,6.7),"Birch spoon",.16)
        o.rotation_euler.y=.23
        ball("Spoon paddle",(x+2.55,y+1.7,z+12.15),(.88,.26,1.45),"Birch spoon")


def vendor_parts(name):
    if name=="vendor-tray":
        harness(25)
        crate("Walnut tray",0,0,-4.4,54,15,3.7,"Walnut")
        for s in [-1,1]:
            box("Tray side",(s*26.3,0,-.84),(1.22,14.6,2.2),"Raw edge",.28)
        box("Back rail",(0,7,-.7),(54,.85,2.1),"Raw edge",.25)
        for x in [-16.4,0,16.4]:
            ring("Cup recess",x,3,-.49,-.38,3.9,4.35,"Walnut")
    elif name=="vendor-lip":
        box("Low front fascia",(0,-7.45,-2.28),(53.9,1.24,3.6),"Walnut",.45)
        box("Brass rolled rim",(0,-7.82,-.55),(53.7,.75,.62),"Brass",.25)
        for x in (-25.5,25.5):ball("Corner rivet",(x,-8.10,-2.0),(.59,.27,.59),"Brass")
    elif name.startswith("cola"):
        cola((-16.4,0,16.4)[int(name[-1])-1],3.1,-.32,4.9,12.7)
    else:
        bucket((-8.0,8.0)[int(name[-1])-1],-3.1,-.37,5.9,8.5,random.Random(int(name[-1])))


def ices_parts(name):
    if name=="ices-tray":
        harness(27,True);crate("Oxblood cold box",0,0,-9,57,18,8.4,"Oxblood enamel")
        box("Cream enamel top moulding",(0,0,-.26),(56.3,17.7,.9),"Ivory stock",.43)
        for s in [-1,1]:
            box("Raised side edging",(s*27.5,0,.14),(1.2,15.7,1.66),"Ivory stock",.52)
            ball("Strap stud",(s*26.9,-3.0,1.26),(.58,.58,.56),"Brass")
        for x,flavor,spoon in [(-20,"Vanilla",True),(7,"Cocoa",True),(20,"Strawberry",False)]:
            tub(x,1,0,flavor,spoon)
        ring("Removable tub socket",-3.5,1,.19,.3,5.30,5.35,"Pulp shadow")
    elif name=="ices-stock":tub(-3.5,1,0,"Strawberry",False)
    elif name=="ices-lip":
        box("Curved front enamel fascia",(0,-8.7,-4.15),(56.5,1.65,9.1),"Oxblood enamel",.80)
        for z in [-7.85,-.45]:box("Fine gold lining",(0,-9.53,z),(42,.19,.30),"Brass",.08)
        for x in [-21,21]:box("Plaque ends",(x,-9.53,-4.15),(.27,.19,7.6),"Brass",.08)
        for s in [-1,1]:
            for z in (-7.15,-1.32):ball("Corner brass pin",(s*26.3,-9.50,z),(.43,.24,.43),"Brass")
        lettering("I C E S",(0,-9.69,-4.2),6.4)
    elif name=="ices-serving":tub(0,0,-3,"Strawberry",False)
    elif name=="ices-spoon":
        ribbon("Serving spoon",(-2,0,-5),(1,0,5),.9,"Birch spoon")
        ball("Wooden paddle",(1,0,5),(.98,.52,1.55),"Birch spoon")
    else:
        ball("Taste of strawberry",(1,-.42,5.54),(1.04,.69,.89),"Strawberry")


def folded_sheet(kind,variant,rng):
    wrap=kind=="wrapper"
    cols,rows=(17,9) if wrap else (9,7)
    verts=[]
    for j in range(rows):
        v=j/(rows-1)
        for i in range(cols):
            u=i/(cols-1)
            x=(u-.5)*(22 if wrap else 16)
            y=(v-.5)*(11 if wrap else 13)
            if wrap:
                # Corrugations peak at both heat seals, with a broken longitudinal ridge.
                crimp=(1 if i<3 or i>=cols-3 else .10)
                y+=.63*math.sin(i*1.6+variant)+rng.uniform(-.42,.42)
                z=.28+crimp*(j%2)*.88+(1-abs(u-.5)*1.55)*3.3*abs(math.sin(v*9.3+u*6+variant))
                x+=.7*(j%2)*crimp
            else:
                y+=rng.uniform(-1.1,1.1);x+=rng.uniform(-.9,.9)
                rad=max(0,1-(2*u-1)**2-(2*v-1)**2)
                z=.4+rad*(1.4+4.1*abs(math.sin(i*.96-j*1.21+variant)))+rng.uniform(0,.65)
                if i==0 and j<3:z+=3
            verts.append((x,y,z))
    faces=[]
    for j in range(rows-1):
        for i in range(cols-1):
            a=j*cols+i;b=a+1;c=a+cols;d=c+1
            faces.extend([(a,b,d),(a,d,c)] if (i+j)%2 else [(a,b,c),(b,d,c)])
    ob=mesh("Crimped empty flow wrap" if wrap else "Crumpled paper napkin",verts,faces,"Film "+str(variant) if wrap else "Paper white")
    ob.rotation_euler.z=(-.18,.12,.29,-.31)[variant]
    if wrap:
        # A narrow doubled seam runs down the film, with a sliver of the
        # unprinted metallic back visible where the loose edge turns over.
        seam=[]
        for i in range(cols):
            x,y,z=verts[(rows//2)*cols+i]
            seam.extend([(x,y,z+.18),(x,y+.95,z+.60+.35*math.sin(i))])
        strip=mesh("Folded fin seal",seam,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(cols-1)],"Film "+str(variant))
        strip.rotation_euler=ob.rotation_euler
        strip.data.materials.append(MAT["Silver paper"])
        for f in strip.data.polygons:
            if f.index in (1,2,14):f.material_index=1
    else:
        # Fine creases change continuously across the folded sheet.
        for p in ob.data.polygons:p.use_smooth=True
        mod=ob.modifiers.new("Folded tissue","SUBSURF");mod.levels=1;mod.render_levels=1
        mod=ob.modifiers.new("Paper edge","SOLIDIFY");mod.thickness=.12
        flap=mesh("Folded napkin corner",[(-7,-4,1),(-2,-5.6,1.4),(4,-2.9,4.7),(3.2,.4,6.1),
                  (.1,-.6,4.4),(-4.8,1.6,4.9),(-7.5,.45,2.5)],[(0,1,4),(1,2,4),(2,3,4),(0,4,5),(0,5,6)],"Ivory stock")
        flap.rotation_euler=ob.rotation_euler;flap.modifiers.new("Doubled tissue edge","SOLIDIFY").thickness=.12


def spill_box(variant,rng):
    p=group("Carton lying on its side",(-5,0,5.1))
    p.rotation_euler=(1.38,.13,(.72,.92,.60,.83)[variant])
    # Interior and outside are separate stock faces; the open end faces the camera.
    for side in range(4):
        q=group("Carton face",parent=p);q.rotation_euler.z=side*math.pi/2
        for i in range(9):
            a,b=i/9*2-1,(i+1)/9*2-1
            mesh("Printed stripe",[(a*3.8,-3.8,-7),(b*3.8,-3.8,-7),(b*5.4,-5.4,7),(a*5.4,-5.4,7)],[(0,1,2,3)],"Carmine stripe" if i%2 else "Ivory stock",q)
        mesh("Unprinted inner ply",[(-3.77,-3.77,-6.95),(3.77,-3.77,-6.95),(5.35,-5.35,6.96),(-5.35,-5.35,6.96)],[(3,2,1,0)],"Pulp shadow",q)
    box("Carton base",(0,0,-6.94),(7.55,7.55,.18),"Pulp shadow",parent=p)
    for i in range(4):kernel(3+i*2.2+rng.uniform(-1,1),-3-rng.random()*4,.72,1.2,rng)


def litter(kind,variant):
    rng=random.Random(773+variant+KINDS.index(kind)*31)
    fading_plane("Contact "+kind+str(variant),0,0,.02,13 if kind!="kernels" else 16,7,(.008,.006,.010),.26)
    if kind=="kernels":
        for i in range(7+variant%3):
            a=i*2.39996+variant*.73
            d=math.sqrt((i+.35)/(7+variant%3))
            x=13*d*math.cos(a)+rng.uniform(-.85,.85)
            y=7*d*math.sin(a)+rng.uniform(-.85,.85)
            kernel(x,y,1.25,rng.uniform(1.45,1.90),rng)
    elif kind=="cup":
        p=group("Fallen cup",(-4,0,3.45));p.rotation_euler=(1.39,.23,(.88,.74,1.02,.64)[variant])
        cola(0,0,-5.5,4.05,13,("Carmine stripe","Cola blue","Honey straw","Cola blue")[variant],False,p)
    elif kind=="box":spill_box(variant,rng)
    else:folded_sheet(kind,variant,rng)


def phone():
    fading_plane("Screen spill on lower face",.4,16,-1.93,24,23,(.22,.48,.84),.22,True)
    body=group("Handset",(.0,-.5,-1.3))
    body.rotation_euler.x=math.radians(-13);body.rotation_euler.y=.06
    for nm,cz,w,h,r,y,depth,mat in [("Graphite phone casing",0,11.5,22,3,0,3.55,"Rubber"),
          ("Receiver trim",2.6,10.3,13.1,2,-1.66,.55,"Keytops"),("Cool blue display",3.1,8.8,7.7,1.35,-2.0,.5,"Screen phosphor")]:
        profile=round_rect(0,cz,w,h,r);n=len(profile)
        vs=[(x,yy,z) for yy in (y-depth/2,y+depth/2) for x,z in profile]
        faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        o=mesh(nm,vs,faces,mat,body);b=o.modifiers.new("Rolled casing","BEVEL");b.width=.14;b.segments=3
        o.modifiers.new("Normals","WEIGHTED_NORMAL")
    for i in range(3):box("Speaker opening",(0,-1.98,8.08+i*.64),(3.8,.28,.30),"Rubber",.12,body)
    for j in range(4):
        for i in range(3):ball("Keypad",(2.75*(i-1),-1.82,-2.56-j*1.65),(1.08,.39,.63),"Keytops",parent=body)
    rod("Stub aerial",(3.72,0,9.7),(3.80,0,13.9),.76,"Rubber",body)
    for s in [-1,1]:
        palm=ball("Cupped hand",(s*6.20,.40,-6.95),(3.62,2.8,7.0),"Palm")
        palm.rotation_euler.y=s*.33
        o=ball("Thumb catching display",(s*5.45,-1.78,-2.33),(1.32,1.22,3.34),"Thumb")
        o.rotation_euler.y=s*.29
        for j in range(2):
            ball("Finger pad",(s*(5.28+.28*j),-.41,-.6+j*2.08),(1.14,1.15,1.34),"Palm")
    # A practical close to the display supplies the cool rim on both hands.
    data=bpy.data.lights.new("Handset practical","POINT");data.energy=4600;data.color=(.30,.68,1);data.shadow_soft_size=4.0
    light=link(bpy.data.objects.new("Screen bounce on hands",data));light.location=(0,-6.2,2.8)
    light.light_linking.receiver_collection=collection


def round_rect(cx,cz,w,h,r):
    coords=[]
    for dx,dz,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for i in range(6):
            a=math.radians(angle+90*i/5)
            coords.append((cx+dx*(w/2-r)+r*math.cos(a),cz+dz*(h/2-r)+r*math.sin(a)))
    return coords


def glasses():
    # The cyan lens is on image left, as in wearGlasses().
    data=bpy.data.curves.new("Die-cut front with two apertures","CURVE")
    data.dimensions="2D";data.fill_mode="BOTH";data.extrude=.19;data.bevel_depth=.075;data.bevel_resolution=2
    def contour(points):
        spline=data.splines.new("POLY");spline.points.add(len(points)-1)
        for p,(x,z) in zip(spline.points,points):p.co=(x,z,0,1)
        spline.use_cyclic_u=True
    outline=round_rect(0,0,45.4,14.2,2.15)
    contour(outline[:18]+[(-4.3,-7.1),(-2.55,-4.7),(-1.25,-2.48),(0,-2.10),(1.25,-2.48),(2.55,-4.7),(4.3,-7.1)]+outline[18:])
    frame=link(bpy.data.objects.new("Ivory cut and folded board",data),"Ivory stock")
    frame.rotation_euler.x=math.pi/2;frame.location.y=-.23
    for s,film in [(-1,"Cyan filter"),(1,"Red filter")]:
        cx=s*11.3
        inner=round_rect(cx,.25,17.5,9.2,1.65);n=len(inner)
        contour(list(reversed(inner)))
        mesh("Dyed acetate",[(x,.12,z) for x,z in inner],[tuple(range(n))],film)
        vs=[(s*22.2,.22,-4.3),(s*22.2,.22,5.5),(s*20.6,8.2,4.6),(s*19.8,11,1.8),(s*20,11,-.1),(s*20.8,6,1.2)]
        t=mesh("Scored temple",vs,[tuple(range(6))],"Ivory stock")
        t.modifiers.new("Board thickness","SOLIDIFY").thickness=.36


def fit_head():
    # Anonymous emote-sized fit model for the draft only. The overlay uses
    # the same percentages for any production emote the page selects.
    g=group("Review-only spectator");g.rotation_euler.x=math.radians(-30)
    ball("Amber face",(0,0,0),(10.4,5.2,10.0),"Butter",parent=g)
    for s in [-1,1]:
        ball("Brow",(s*3.8,-4.55,4.15),(2.0,.38,.42),"Walnut",parent=g)
        ball("Eye",(s*3.9,-5,2.4),(1.48,.45,1.66),"Paper white",parent=g)
        ball("Pupil",(s*3.9,-5.43,2.47),(.69,.24,.97),"Rubber",parent=g)
    ball("Nose",(0,-5.6,-.12),(1.15,1.17,1.38),"Butter",parent=g)
    for a,b in [((-2.5,-4.9,-3.3),(-1.3,-5.15,-4.0)),((-1.3,-5.15,-4.0),(1.3,-5.15,-4.0)),((1.3,-5.15,-4.0),(2.65,-4.9,-3.2))]:
        rod("Smile",a,b,.25,"Walnut",g)


def build():
    global collection,pivot
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name="Screen 1 auditorium sprites"
    root=sc.collection;rig=bpy.data.objects.new("Draft 14 auditorium axes",None);root.objects.link(rig)
    rx,_,rz=LAYOUT["camera"]["rotation_degrees"]
    rig.rotation_euler.z=math.radians(rz)
    palette()
    for i,name in enumerate(NAMES):
        collection=bpy.data.collections.new(f"{i:02}  {name}");root.children.link(collection)
        pivot=bpy.data.objects.new(name,None);collection.objects.link(pivot);pivot.parent=rig
        pivot.location=((i%COLS-(COLS-1)/2)*W,((ROWS-1)/2-i//COLS)*H/math.cos(math.radians(rx)),0)
        if name=="phone":phone()
        elif name=="glasses":glasses()
        elif name=="fit-head":fit_head()
        elif name in VENDOR:vendor_parts(name)
        elif name in ICES:ices_parts(name)
        else:k,v=name.split("-");litter(k,int(v))
    def sun(name,color,power,source):
        light=bpy.data.lights.new(name,"SUN");light.color=color;light.energy=power;light.angle=math.radians(26)
        o=bpy.data.objects.new(name,light);root.objects.link(o);o.parent=rig
        o.rotation_euler=(-Vector(source)).to_track_quat("-Z","Y").to_euler()
    sun("House | broad overhead pool",(1,.87,.78),2.05,(-.55,-.66,1.75))
    sun("Screen | diffuse front return",(.63,.73,.96),.46,(.48,-1.35,.78))
    camera=bpy.data.cameras.new("Draft 14 orthographic projection");camera.type="ORTHO";camera.ortho_scale=COLS*W
    o=bpy.data.objects.new("Atlas camera",camera);root.objects.link(o);o.parent=rig;o.rotation_euler.x=math.radians(rx)
    o.location=(0,-850*math.sin(math.radians(rx)),850*math.cos(math.radians(rx)));camera.clip_end=2000;sc.camera=o
    sc.world=bpy.data.worlds.new("Auditorium ambient");sc.world.use_nodes=True
    sc.world.node_tree.nodes.get("Background").inputs[0].default_value=(.23,.23,.27,1)
    sc.world.node_tree.nodes.get("Background").inputs[1].default_value=.34
    sc.render.engine="CYCLES";sc.cycles.samples=48;sc.cycles.transparent_max_bounces=12
    sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA";sc.render.image_settings.color_depth="8"
    sc.render.resolution_x=W*COLS*SS;sc.render.resolution_y=H*ROWS*SS;sc.render.resolution_percentage=100
    sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
    sc["Stage camera"]="qa11/cinema_layout_14.json. Local axes rotate 45 degrees. Orthographic camera elevated 30 degrees."
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND),compress=True)


def render(state, frame=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    sc=bpy.context.scene
    if frame is not None:sc.frame_set(frame)
    pref=bpy.context.preferences.addons["cycles"].preferences
    pref.compute_device_type="OPTIX";pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=="OPTIX"
    if not any(d.use for d in pref.devices):raise RuntimeError("OptiX GPU unavailable")
    sc.cycles.device="GPU"
    if state=="dark":
        bpy.data.lights["House | broad overhead pool"].energy=.12
        bpy.data.lights["Screen | diffuse front return"].energy=.245
        sc.world.node_tree.nodes.get("Background").inputs[1].default_value=.10
    sc.render.filepath=str(QA/(state+"-master.png"))
    t=time.perf_counter();bpy.ops.render.render(write_still=True)
    (QA/(state+"-time.json")).write_text(json.dumps({"seconds":round(time.perf_counter()-t,2)}))


# Runtime cells are registered in the original drawing's coordinate system.
# Bounds are in design units within each 80 x 64 master tile.
TRAY_CROP=(10,9.1,70,41.1)
ICE_CROP=(7.5,4.8,72.5,49.8)
PHONE_CROP=(11,0,69,58)
GLASS_CROP=(16.5,21,63.5,40.6)
LITTER_SIZES=[(28,13),(22,12),(18,9),(9,6),(9,6)]


def build_layers(masters,phone_states=None):
    from PIL import Image
    R=Image.Resampling.LANCZOS
    groups={}
    exports={}
    def cell(state,name):
        i=NAMES.index(name);left=i%COLS*W*SS;top=i//COLS*H*SS
        return masters[state].crop((left,top,left+W*SS,top+H*SS))
    def registered(im,rect):
        return im.crop(tuple(round(p*SS) for p in rect))
    def subject_bounds(ims):
        boxes=[im.getchannel("A").point(lambda x:255 if x>48 else 0).getbbox() for im in ims]
        return (min(b[0] for b in boxes)-5,min(b[1] for b in boxes)-5,
                max(b[2] for b in boxes)+5,max(b[3] for b in boxes)+5)
    def put(key,names,states,cellsize,rect=None):
        w,h=cellsize
        groups[key]={"cell":[w,h],"columns":len(names),"rows":len(states),"column_names":names,"row_names":states}
        arrays={scale:Image.new("RGBA",(len(names)*w*scale,len(states)*h*scale)) for scale in [1,2]}
        for i,name in enumerate(names):
            full=[cell(state,name) for state in states]
            bb=subject_bounds(full) if rect is None else None
            for j,(state,im) in enumerate(zip(states,full)):
                # Keep one registration for the lit and dim version of every floor prop.
                raw=im.crop(bb) if bb else registered(im,rect)
                exports[state,name]=raw
                for scale,atlas in arrays.items():
                    size=(w*scale,h*scale)
                    if bb:
                        factor=min((size[0]-2*scale)/raw.width,(size[1]-2*scale)/raw.height)
                        obj=raw.resize((max(1,round(raw.width*factor)),max(1,round(raw.height*factor))),R)
                        pic=Image.new("RGBA",size);pic.alpha_composite(obj,((size[0]-obj.width)//2,(size[1]-obj.height)//2))
                    else:pic=raw.resize(size,R)
                    atlas.paste(pic,(i*size[0],j*size[1]))
        for scale,atlas in arrays.items():
            atlas.save(LAYERS/(key+("" if scale==1 else "@2x")+".png"))
    both=["lit","dark"]
    put("phone",["phone"],phone_states or ["dark"],(29,29),PHONE_CROP)
    for kind,size in zip(KINDS,LITTER_SIZES):put("litter-"+kind,[f"{kind}-{i}" for i in range(4)],both,size)
    put("vendor",VENDOR,both,(60,32),TRAY_CROP)
    put("ices",ICES[:3],both,(65,45),ICE_CROP)
    # Register the service pieces to the page's 38 x 42 SVG. Its tub is at
    # (19,29.3), and its animated spoon tip is at (32.6,6.3).
    service=Image.new("RGBA",(38*3*2,42*2*2))
    for row,state in enumerate(both):
        for i,name in enumerate(ICES[3:]):
            raw=cell(state,name)
            if i==0:
                raw=registered(raw,(34.45,26.4,45.55,37.85));size=(20,19);at=(9,23)
            else:
                raw=registered(raw,(37.1,25.9,42.95,37.9));size=(15,27);at=(20,3)
            exports[state,name]=raw
            service.paste(raw.resize(tuple(2*v for v in size),R),((38*i+at[0])*2,(42*row+at[1])*2))
    groups["serving"]={"cell":[38,42],"columns":3,"rows":2,"column_names":ICES[3:],"row_names":both}
    service.save(LAYERS/"serving@2x.png")
    # Downsample cells individually to avoid bleeding across frames.
    one=Image.new("RGBA",(114,84))
    for j in range(2):
        for i in range(3):
            piece=service.crop((76*i,84*j,76*(i+1),84*(j+1))).resize((38,42),R)
            one.paste(piece,(38*i,42*j))
    one.save(LAYERS/"serving.png")
    put("glasses",["glasses"],both,(72,30),GLASS_CROP)
    return groups,exports


def read_cell(groups,key,index=0,row=0,scale=1):
    from PIL import Image
    spec=groups[key];w,h=[x*scale for x in spec["cell"]]
    with Image.open(LAYERS/(key+("@2x" if scale==2 else "")+".png")) as im:
        return im.crop((index*w,row*h,(index+1)*w,(row+1)*h))


def stack(parts):
    out=parts[0].copy()
    for p in parts[1:]:out.alpha_composite(p)
    return out


def stage_point(u,v,z):
    c=LAYOUT["camera"];k=c["k"]
    return (round(c["Ox"]+(u-v)*60*k),round(c["Oy"]+((u+v)*30-z)*k))


def auditorium_draft(groups,fit):
    from PIL import Image, ImageChops
    import numpy as np
    import hashlib
    base=Image.open(ROOM/"cinema_draft_14.png").convert("RGB")
    scene=base.convert("RGBA");permitted=Image.new("L",scene.size)
    layers=LAYOUT["page_layers"];placements=[]
    def place(label,im,left,top,u,v,z):
        left,top=round(left),round(top);zi=1000+round(100*(u+v+z/layers["key_z_divisor"]))
        alpha=im.getchannel("A")
        # A plate is already fully composited. Attenuate only the insert by
        # the transmittance of nearer room art to preserve underlying RGB.
        for sl in layers["slices"]:
            if sl["z_index"]<=zi:continue
            sx,sy=sl["x"],sl["y"];x1=max(left,sx);y1=max(top,sy)
            x2=min(left+im.width,sx+sl["w"]);y2=min(top+im.height,sy+sl["h"])
            if x1>=x2 or y1>=y2:continue
            with Image.open(ROOM/sl["file"]) as depth:
                occ=depth.getchannel("A").crop((x1-sx,y1-sy,x2-sx,y2-sy))
            patch=(x1-left,y1-top,x2-left,y2-top)
            alpha.paste(ImageChops.multiply(alpha.crop(patch),ImageChops.invert(occ)),patch)
        im=im.copy();im.putalpha(alpha);scene.alpha_composite(im,(left,top))
        permitted.paste(255,(left,top,left+im.width,top+im.height))
        placements.append({"part":label,"uvz":[u,v,z],"xywh":[left,top,im.width,im.height],"depth":zi,
                           "visible_pixels":int((np.asarray(alpha)>16).sum())})
    R=Image.Resampling.LANCZOS
    for label,u,v,z,k,var in [("crumpled napkin",4.1,4.38,24,"napkin",2),("spilled popcorn",9.5,4.27,24,"kernels",1),
                               ("tipped carton",13.75,4.16,24,"box",0),("sideways soda",6.23,1.82,24,"cup",1),
                               ("foil wrapper",12.45,1.9,24,"wrapper",0)]:
        x,y=stage_point(u,v,z);im=read_cell(groups,"litter-"+k,var)
        place(label,im,x-im.width/2,y-im.height*.62,u,v,z)
    u,v,z=6.15,4.14,24;x,y=stage_point(u,v,z)
    body=Image.open(REFERENCES/"FLIPMYBURGER.png").convert("RGBA").resize((32,32),R)
    place("FLIPMYBURGER aisle vendor",body,x-16,y-32,u,v,z)
    tw=round(32*.95);tray=stack([read_cell(groups,"vendor",i,scale=2) for i in range(len(VENDOR))]).resize((tw,round(tw*32/60)),R)
    place("fully stocked vendor tray",tray,x-tw/2,y+4-tray.height,u,v,z)
    for row_id,u,part in [("F",6.1,"phone"),("D",11.7,"glasses")]:
        row=next(r for r in LAYOUT["rows"] if r["row"]==row_id);v=row["v"];z=row["floor_zpx_world"]
        x,y=stage_point(u,v+.2,z+48);_,yb=stage_point(u,v+.29,z+62);grow=1.2;side=round(45*LAYOUT["camera"]["k"]*grow)
        actor=fit if part=="glasses" else Image.open(REFERENCES/"FeelsGoodMan.png").convert("RGBA")
        head=actor.resize((side,side),R)
        if part=="glasses":
            g=read_cell(groups,"glasses",scale=2).resize((round(.66*side),round(.66*side*30/72)),R)
            head.alpha_composite(g,(round(side*.17),round(side*.24)))
        a=np.array(head);yy,xx=np.mgrid[:side,:side]
        a[:,:,3][yy>(side-(y-yb))+.5*(xx-side/2)]=0
        place("seated "+part+" fit",Image.fromarray(a),x-side/2,y-side,u,v+.2,z+48)
        if part=="phone":
            im=read_cell(groups,"phone",scale=2).resize((round(29*grow),round(29*grow)),R)
            # Phone housing center sits at the center of the previous 7 x 10 CSS box.
            cx=x-.18*side+.5*grow;cy=yb-8*grow
            place("phone",im,cx-im.width*.5,cy-im.height*.56,u,v+.2,z+48)
    still=OUT/f"items-d-draft{REVISION}.png";scene.convert("RGB").save(still)
    actual=np.array(Image.open(still));delta=(actual!=np.asarray(base)).any(axis=2);mask=np.asarray(permitted)>0
    verify={"baseline":"qa11/cinema_draft_14.png","sha256":hashlib.sha256((ROOM/"cinema_draft_14.png").read_bytes()).hexdigest(),
            "size":list(base.size),"outside_pixels":int((~mask).sum()),"outside_changed":int((delta&~mask).sum()),
            "inside_changed":int(delta.sum()),"placements":placements}
    assert verify["outside_changed"]==0 and all(p["visible_pixels"]>0 for p in placements)
    return verify


def comparison_sheets(exports,show_dark_glasses=False):
    from PIL import Image,ImageDraw,ImageFont,ImageOps
    R=Image.Resampling.LANCZOS
    w,h=570,380;bg=(33,30,35)
    def board():return Image.new("RGBA",(w,h),bg+(255,))
    def fit(panel,im,center,size):
        im=ImageOps.contain(im,size,R);panel.alpha_composite(im,(round(center[0]-im.width/2),round(center[1]-im.height/2)))
    def tight(rgba,threshold=24):
        box=rgba.getchannel("A").point(lambda a:255 if a>threshold else 0).getbbox()
        if not box:raise ValueError("Empty review image")
        return rgba.crop(box)
    font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",19)
    titlefont=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",24)
    for key,title in [("phone","Phone in the dark"),("litter","Auditorium litter"),("vendor","Aisle vendor"),("ices","Interval ices"),("glasses","Cardboard 3-D glasses")]:
        panel=board()
        if key=="litter":
            for k,i,c,sz in [("kernels",1,(91,119),(132,98)),("box",0,(283,112),(141,120)),("cup",1,(465,116),(140,110)),
                              ("wrapper",0,(183,263),(157,92)),("napkin",2,(389,258),(137,109))]:
                fit(panel,tight(exports["lit",f"{k}-{i}"]),c,sz)
        elif key=="glasses" and show_dark_glasses:
            labels=ImageDraw.Draw(panel)
            for j,(state,caption) in enumerate([("lit","House lights up"),("dark","Lights down")]):
                labels.text((18,9+j*184),caption,font=font,fill=(223,218,219))
                fit(panel,tight(exports[state,key]),(w/2,110+j*180),(450,143))
        else:
            if key=="phone":im=exports["dark","phone"]
            elif key=="glasses":im=exports["lit","glasses"];size=(466,180)
            else:
                names=VENDOR if key=="vendor" else ICES[:3]
                im=stack([exports["lit",n] for n in names]);size=(460,326)
            if key=="phone":
                # Frame the handset at concept scale without clipping the halo to a crop.
                bb=im.getchannel("A").point(lambda a:255 if a>110 else 0).getbbox()
                scale=249/(bb[3]-bb[1])
                pos=(round(w/2-(bb[0]+bb[2])*scale/2),round(h*.53-(bb[1]+bb[3])*scale/2))
                panel.alpha_composite(im.resize((round(im.width*scale),round(im.height*scale)),R),pos)
            else:fit(panel,tight(im),(w/2,h/2),size)
        with Image.open(REFERENCES/(key+"-today.jpg")) as current:
            original=current.copy()
            if key=="phone":original=original.crop((219,144,501,332))
        images=[original,Image.open(REFERENCES/(key+"-concept.jpg")),panel.convert("RGB")]
        sheet=Image.new("RGB",(w*3+24,h+78),(23,21,27));d=ImageDraw.Draw(sheet)
        d.text((6,4),title,font=titlefont,fill=(246,239,226))
        for i,(im,label) in enumerate(zip(images,["1. Current page drawing","2. Researched ImageGen draft","3. Blender render"])):
            x=6+i*(w+6);d.text((x,38),label,font=font,fill=(223,218,219))
            sheet.paste(ImageOps.fit(im,(w,h),method=R),(x,70))
        sheet.save(OUT/(key+"-compare"+REVISION+".jpg"),quality=94,subsampling=0)


def assemble(preserve_layers=None,show_dark_glasses=False):
    from PIL import Image
    import numpy as np
    guard();masters={s:Image.open(QA/(s+"-master.png")).convert("RGBA") for s in ("lit","dark")}
    groups,exports=build_layers(masters)
    if preserve_layers:preserve_layers(groups)
    i=NAMES.index("fit-head");x=i%COLS*W*SS;y=i//COLS*H*SS
    fit=masters["lit"].crop((x,y,x+W*SS,y+H*SS));fit=fit.crop(fit.getchannel("A").getbbox())
    verify=auditorium_draft(groups,fit);comparison_sheets(exports,show_dark_glasses)
    for key,spec in groups.items():
        for scale in [1,2]:
            with Image.open(LAYERS/(key+("@2x" if scale==2 else "")+".png")) as atlas:
                assert atlas.size==(spec["cell"][0]*spec["columns"]*scale,spec["cell"][1]*spec["rows"]*scale)
            for row in range(spec["rows"]):
                cells=[np.asarray(read_cell(groups,key,i,row,scale)) for i in range(spec["columns"])]
                assert all(np.any(c[:,:,3]>32) for c in cells),(key,scale,row)
                assert len({c.tobytes() for c in cells})==len(cells),(key,scale,row)
            if spec["rows"]==2:
                lit=np.asarray(read_cell(groups,key,0,0,scale));dark=np.asarray(read_cell(groups,key,0,1,scale))
                mask=(lit[:,:,3]>64)&(dark[:,:,3]>64)
                assert lit[:,:,:3][mask].mean()>dark[:,:,:3][mask].mean(),key
    # The page can sell the first remaining cola or popcorn independently.
    # Exercise every subset against the actual files, including 2x and dark.
    verify["vendor_distinct_stock_states"]={}
    verify["ices_stock_pixel_changes"]={}
    for scale in (1,2):
        for row,state in enumerate(("lit","dark")):
            tag=f"{scale}x-{state}"
            parts=[read_cell(groups,"vendor",i,row,scale) for i in range(len(VENDOR))]
            states={stack([parts[0]]+[parts[j+1] for j in range(5) if bits&(1<<j)]+[parts[-1]]).tobytes()
                    for bits in range(32)}
            assert len(states)==32
            verify["vendor_distinct_stock_states"][tag]=len(states)
            base,tub,lip=[read_cell(groups,"ices",i,row,scale) for i in range(3)]
            difference=(np.asarray(stack([base,tub,lip]))!=np.asarray(stack([base,lip]))).any(axis=2)
            assert difference.any() and not difference[np.asarray(tub)[:,:,3]==0].any()
            verify["ices_stock_pixel_changes"][tag]=int(difference.sum())
    spec={"stage":[1920,1080],"scales":[1,2],"sheets":groups,"compositing":"straight RGBA source-over; cells indexed from top left",
          "vendor_order":VENDOR,"ices_order":ICES[:3],"serving_order":"tub at the page point, spoon under the tub at rest, scoop follows spoon with event opacity",
          "phone":{"screen_box_center_in_cell":[14.5,16.2],"place_at":"center of original 7 x 10 CSS border box"},
          "litter":{"anchor":[.50,.62],"scale":"use existing litterImage dimensions, K * 2.6"},
          "glasses":{"emote_left":.17,"emote_top":.24,"emote_width":.66},
          "vendor":{"width":"max(20, emW * .95)","left":"-width/2","top":"4-height"},
          "ices":{"left":-32.5,"top":"-max(33, emH * .93)","tub_handoff":[29,22]}}
    (LAYERS/"layers.json").write_text(json.dumps(spec,indent=2)+"\n")
    (QA/"verify.json").write_text(json.dumps(verify,indent=2)+"\n")
    print({k:v for k,v in verify.items() if k!="placements"})


if __name__=="__main__":
    guard()
    OUT.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    if "--assemble" in sys.argv:
        LAYERS.mkdir(exist_ok=True)
        assemble()
    elif sys.argv[-1]=="build":build()
    elif sys.argv[-1] in ("lit","dark"):render(sys.argv[-1])
    else:raise ValueError("Choose build, lit, dark, or --assemble")
