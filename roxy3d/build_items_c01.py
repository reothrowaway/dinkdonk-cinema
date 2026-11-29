"""Batch C lobby review. Run Blender in background with -- survey/build/render;
run the same file under Pillow/NumPy Python with --assemble for review assets."""
import json
import math
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "standby" / "roxy3d"
PACK = ROOT/"out10t"
PIPE = ROOT/"lobby104/bundle104/bundle/pipe"
OUT = ROOT/"items-c"
QA = ROOT/"qa-night/items-c-29nov"
PIGEONS = [(448,153),(467,144),(561,97),(760,48)]
MANIFEST = json.loads((PACK/"manifest.json").read_text(encoding="utf8"))
LENSES = MANIFEST["brief95"]["baked_items_stage_px"]["searchlight_lenses"]
BOARD = next(o for o in MANIFEST["occluders"] if o["name"] == "bridge_board")
if "--assemble" not in sys.argv:
    import bpy
    from mathutils import Vector
    RIGHT = Vector((2**-.5,2**-.5,0))
    UP = Vector((-math.sqrt(.125),math.sqrt(.125),math.sqrt(.75)))
    NEAR = RIGHT.cross(UP)
PPU = 60*math.sqrt(2)


def plane(x,y,d):
    return RIGHT*((x-900)/PPU)+UP*((350-y)/PPU)+NEAR*d


def hit(x,y):
    sc = bpy.context.scene
    yes,loc,normal,_,ob,_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(),plane(x,y,25),-NEAR)
    return (ob.name,tuple(round(v,4) for v in loc),round(loc.dot(NEAR),4)) if yes else None


def survey():
    bpy.ops.wm.open_mainfile(filepath=str(PIPE/"scene.blend"))
    for pt in PIGEONS+LENSES+[(245,450),(255,450),(245,458),(100,15),(390,20),(690,10),(1400,35),(1650,35),(344,885)]:
        print("RAY",pt,hit(*pt))
    for o in bpy.context.scene.objects:
        if any(k in o.name.lower() for k in ["bridge board","bridge_board","searchlight","tv blue","television window","tv window"]):
            print("OBJECT",o.name,tuple(round(v,3) for v in o.matrix_world.translation),[c.name for c in o.users_collection])


if __name__ == "__main__" and sys.argv[-1] == "survey":
    survey()


BRIDGE_RECT = (264,754,204,216)
HAZE_RECT = (0,0,1920,220)
BEAM_RECTS = [(617,0,337,182),(1041,0,354,237)]
TV_RECT = (234,433,42,55)
CASES = {"haze":(0,0,810,192),"searchlights":(670,0,1340,260),
         "pigeons":(420,75,600,175),"tv":(205,409,292,498)}
BEAM_FRAMES = 25
TV_LEVELS = [.46,.83,.60,1,.70,.34,.82,.54,.94,.68,.40,.86,.57,.75]
TV_TIMES = [0,.06,.11,.19,.24,.31,.38,.45,.52,.61,.70,.78,.87,.94]
BIRD_POSES = [(0,0),(.05,-1),(.33,-.4),(.83,1),(1,1.7),
              (.45,2.0),(-.76,2),(-.40,2),(.32,2),(.90,2)]
SCENE = OUT/"items_c01.blend"


def group(key):
    collection = bpy.data.collections.new("A04C " + key)
    bpy.context.scene.collection.children.link(collection)
    return collection


def mesh(collection,name,verts,faces,ma=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    obj = bpy.data.objects.new("A04C "+name,data)
    collection.objects.link(obj)
    if ma:
        data.materials.append(ma)
    return obj


def paint(name,color,rough=.65,glow=.08):
    ma = bpy.data.materials.new("A04C "+name)
    ma.use_nodes = True
    shader = ma.node_tree.nodes.get("Principled BSDF")
    for k,v in [("Base Color",(*color,1)),("Roughness",rough),
                ("Emission Color",(*color,1)),("Emission Strength",glow)]:
        shader.inputs[k].default_value = v
    return ma


def ellipsoid(col,name,loc,radii,ma,parent=None):
    verts = []
    for j in range(11):
        lat = -math.pi/2+math.pi*j/10
        for i in range(18):
            lon = math.tau*i/18
            verts.append((math.cos(lat)*math.cos(lon)*radii[0],math.cos(lat)*math.sin(lon)*radii[1],math.sin(lat)*radii[2]))
    faces = [(j*18+i,j*18+(i+1)%18,(j+1)*18+(i+1)%18,(j+1)*18+i) for j in range(10) for i in range(18)]
    obj = mesh(col,name,verts,faces,ma)
    obj.parent = parent
    obj.location = loc
    for p in obj.data.polygons:
        p.use_smooth=True
    return obj


def empty(col,name,loc=(0,0,0)):
    obj = bpy.data.objects.new("A04C "+name,None)
    col.objects.link(obj)
    obj.empty_display_size=.05
    obj.location=loc
    return obj


def shader_math(tree,operation,a,b):
    node = tree.nodes.new("ShaderNodeMath")
    node.operation=operation
    for s,v in zip(node.inputs,(a,b)):
        if isinstance(v,(int,float)):
            s.default_value=v
        else:
            tree.links.new(v,s)
    return node.outputs[0]


def volume(name,beam):
    ma=bpy.data.materials.new("A04C "+name)
    ma.use_nodes=True
    t=ma.node_tree
    t.nodes.remove(t.nodes.get("Principled BSDF"))
    def calc(op,a,b):
        return shader_math(t,op,a,b)
    tc=t.nodes.new("ShaderNodeTexCoord")
    sep=t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(tc.outputs["Generated"],sep.inputs[0])
    x,y,z=sep.outputs
    def sq(v):
        return calc("MULTIPLY",v,v)
    radial=calc("ADD",sq(calc("SUBTRACT",x,.5)),sq(calc("SUBTRACT",y,.5)))
    if beam:
        # The emitting aperture and divergence are physical in both transverse axes.
        radius=calc("ADD",.041,calc("MULTIPLY",z,.455))
        r2=calc("DIVIDE",radial,sq(radius))
        center=calc("POWER",calc("MAXIMUM",calc("SUBTRACT",1,r2),0),2.0)
        energy=calc("DIVIDE",1,calc("ADD",.19,calc("MULTIPLY",z,2.8)))
        envelope=calc("MULTIPLY",center,calc("MULTIPLY",energy,calc("MINIMUM",1,calc("MULTIPLY",calc("SUBTRACT",1,z),8))))
    else:
        r2=calc("MULTIPLY",4,calc("ADD",radial,sq(calc("SUBTRACT",z,.5))))
        envelope=calc("POWER",calc("MAXIMUM",calc("SUBTRACT",1,r2),0),1.45)
    noise=t.nodes.new("ShaderNodeTexNoise")
    t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Position"],noise.inputs["Vector"])
    noise.inputs["Scale"].default_value=4.6 if beam else 1.15
    noise.inputs["Detail"].default_value=3.5
    drift=calc("ADD",.14,calc("MULTIPLY",calc("MAXIMUM",0,calc("SUBTRACT",noise.outputs["Fac"],.28)),3.8))
    if beam:
        stretch=t.nodes.new("ShaderNodeVectorMath")
        stretch.operation="MULTIPLY"
        stretch.inputs[1].default_value=(32,32,3.4)
        t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Position"],stretch.inputs[0])
        drops=t.nodes.new("ShaderNodeTexNoise")
        drops.inputs["Scale"].default_value=1
        drops.inputs["Detail"].default_value=1.2
        t.links.new(stretch.outputs[0],drops.inputs["Vector"])
        streaks=calc("MULTIPLY",8,calc("MAXIMUM",0,calc("SUBTRACT",drops.outputs["Fac"],.56)))
        drift=calc("MULTIPLY",drift,calc("ADD",.90,streaks))
    profile=calc("MULTIPLY",envelope,drift)
    v=t.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value=(.56,.66,.79,1) if beam else (.52,.26,.13,1)
    t.links.new(calc("MULTIPLY",profile,.016),v.inputs["Density"])
    v.inputs["Emission Color"].default_value=(.42,.60,.87,1) if beam else (.67,.225,.076,1)
    t.links.new(calc("MULTIPLY",profile,1.15 if beam else .26),v.inputs["Emission Strength"])
    t.links.new(v.outputs["Volume"],t.nodes.get("Material Output").inputs["Volume"])
    return ma


def box(col,name,size,ma):
    verts=[(x*size[0],y*size[1],z*size[2]) for z in (0,1) for y in (-.5,.5) for x in (-.5,.5)]
    return mesh(col,name,verts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],ma)


def sky():
    from mathutils import Matrix
    haze=group("haze")
    mat=volume("sodium light in low wet air",False)
    basis=Matrix((RIGHT,UP,NEAR)).transposed().to_quaternion()
    for i,(x,y,d,w,h,thick) in enumerate([(145,-9,-2.62,1110,430,.41),(484,30,-4.0,680,275,.88),
                      (133,-12,-6.1,1050,395,2.1),(1090,-58,-6.4,1020,365,2),(1710,-27,-4.8,870,355,2.1)]):
        obj=box(haze,"low cloud bank %d"%i,(w/PPU,h/PPU,thick),mat)
        obj.location=plane(x,y,d-thick/2)
        obj.rotation_mode="QUATERNION"
        obj.rotation_quaternion=basis
    beams=group("beams")
    mat=volume("xenon shaft in wet air",True)
    for i,letter in enumerate("AB"):
        loc=bpy.context.scene.objects["B95 searchlight "+letter+" lens"].matrix_world.translation
        incline=(.68,1.28)[i]
        ob=box(beams,"xenon shaft "+letter,(.53,.53,[360,390][i]*math.hypot(1,incline)/PPU),mat)
        ob.location=plane(*LENSES[i],loc.dot(NEAR)+.045)
        ob.rotation_mode="QUATERNION"
        for j in range(BEAM_FRAMES):
            tilt=math.radians([-58,19][i]+36*j/(BEAM_FRAMES-1))
            direction=RIGHT*math.sin(tilt)+UP*math.cos(tilt)+NEAR*incline
            ob.rotation_quaternion=direction.to_track_quat("Z","Y")
            ob.keyframe_insert(data_path="rotation_quaternion",frame=j+1)
        lens=ellipsoid(beams,"lit xenon aperture "+letter,ob.location,(.021,.021,.018),
                        paint("xenon lens "+letter,(.55,.72,1),.24,2.8))
        lens.location+=NEAR*.012


def birds():
    col=group("pigeons")
    breast=paint("slate pigeon breast",(.12,.144,.17),glow=.20)
    neck=paint("green-blue neck",(.065,.116,.129),.48,.18)
    wing=paint("blue ash coverts",(.14,.162,.19),glow=.20)
    bar=paint("charcoal flight feathers",(.058,.064,.077),glow=.23)
    pale=paint("silver underwing",(.205,.224,.25),glow=.21)
    toe=paint("dusky rose feet",(.203,.084,.07),glow=.22)
    for i,(x,y) in enumerate(PIGEONS):
        target=hit(x,y)
        assert target and ("WCAT" in target[0] or "billboard" in target[0]), target
        root=empty(col,"bird %d perch"%(i+1),target[1])
        root.rotation_euler.z=math.radians([64,211,40,193][i])
        body=empty(col,"bird %d body"%(i+1))
        body.parent=root
        def oval(label,loc,radius,ma):
            return ellipsoid(col,"bird %d "%(i+1)+label,loc,radius,ma,body)
        oval("breast",(0,0,.048),(.062,.032,.039),breast)
        oval("neck",(.034,0,.072),(.033,.027,.036),neck)
        oval("head",(.045,.002,.096),(.026,.023,.025),breast)
        oval("bill",(.069,.002,.094),(.019,.006,.006),bar)
        tail=oval("fan tail",(-.060,0,.037),(.045,.027,.009),bar)
        tail.rotation_euler.y=.19
        for side in (-1,1):
            oval("foot",(0,side*.016,.009),(.019,.005,.007),toe)
            # Shape keys share the shoulder. The pointed primaries fan out
            # sideways during the thrust, revealing a paler lower wing.
            def pose(s):
                spread=min(1,abs(s)*1.7)
                return [(xx*(1-.65*spread)-.008*span*spread,
                         side*(.025+span*(.014+.086*spread)),
                         .070+lift-.035*span*(1-spread)+s*.088*span)
                        for xx,span,lift in [(.031,0,0),(.006,.62,.007),(-.089,1,0),
                                              (-.067,.24,-.011),(-.02,0,-.009),(-.023,.53,.006)]]
            def feather_surface(s):
                vertices=list(map(Vector,pose(s)))
                for fraction in (.30,.57):
                    for f,g in [(fraction,0),(fraction+.075,0),(fraction+.075,1),(fraction,1)]:
                        lead=vertices[0].lerp(vertices[2],f)
                        trail=vertices[4].lerp(vertices[3],min(1,f*1.2))
                        v=lead.lerp(trail,g)
                        v.y+=side*.005
                        v.z+=.004
                        vertices.append(v)
                return vertices
            w=mesh(col,"bird %d articulated wing %d"%(i+1,side),feather_surface(0),
                   [(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5),(6,7,8,9),(10,11,12,13)],wing)
            w.parent=body
            w.data.materials.append(bar)
            w.data.polygons[2].material_index=1
            w.data.polygons[5].material_index=w.data.polygons[6].material_index=1
            w.data.materials.append(pale)
            w.data.polygons[0].material_index=2
            w.shape_key_add(name="Folded")
            for label,amount in [("Lift",1),("Drive",-1)]:
                key=w.shape_key_add(name=label)
                for vert,co in zip(key.data,feather_surface(amount)): vert.co=co
                for j,(flap,_) in enumerate(BIRD_POSES):
                    key.value=max(0,flap if amount>0 else -flap)
                    key.keyframe_insert(data_path="value",frame=j+1)
        for j,(_,lift) in enumerate(BIRD_POSES):
            body.location.z=lift/PPU
            body.rotation_euler.y=math.radians(-5*lift)
            body.keyframe_insert(data_path="location",frame=j+1)
            body.keyframe_insert(data_path="rotation_euler",frame=j+1)
    for obj in list(col.objects):
        if obj.type=="MESH":
            for groupname in ["P8 surroundings light receivers","P10 multiplex roof light receivers"]:
                c=bpy.data.collections.get(groupname)
                if c: c.objects.link(obj)


def television():
    col=group("tv")
    scrim=paint("powder blue voile",(.24,.36,.49),.83,.085)
    plaster=paint("blue ceiling reveal",(.36,.47,.54),.85,.08)
    blue=paint("unlit rear wall",(.145,.265,.37),.87,.13)
    left,right=-2.255,-1.745
    yy=-8.76
    bottom,top=1.021,1.456
    def surface(x,z,depth):
        return Vector((x,yy,z))+NEAR*depth
    mesh(col,"inner room",[surface(x,z,.004) for x,z in [(left,bottom),(right,bottom),(right,top),(left,top)]],[(0,1,2,3)],blue)
    verts=[]
    spans=52
    for i in range(spans+1):
        u=i/spans
        x=-2.003+u*.258
        fold=math.sin(u*math.tau*3.6+.42)
        for t in (0,1):
            verts.append(surface(x,bottom+(top-bottom)*t-(.012+.007*fold)*t,.029+.015*fold))
    drape=mesh(col,"three gathered voile folds",verts,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(spans)],scrim)
    for f in drape.data.polygons: f.use_smooth=True
    mesh(col,"ceiling catching the screen",[surface(x,z,d) for x,z,d in
            [(left,top,.051),(right,top,.051),(right,top-.036,.05),(left,top-.026,.05)]],[(0,1,2,3)],plaster)
    # Give the new shallow room its original foreground trim in camera registration.
    for name in ["P8 window centre mullion.003","D3 window lamp stem","D3 window interior lampshade"]:
        bpy.context.scene.objects[name].location+=NEAR*.12
    light=bpy.data.lights.new("Unseen changing CRT","AREA")
    source=bpy.data.objects.new("A04C unseen CRT",light)
    col.objects.link(source)
    source.location=(-1.93,-9.035,1.19)
    source.rotation_euler=(Vector((-1.95,yy,1.39))-source.location).to_track_quat("-Z","Y").to_euler()
    source.light_linking.receiver_collection=col
    light.shape="RECTANGLE"
    light.size=.21
    light.size_y=.16
    for i,level in enumerate(TV_LEVELS):
        light.energy=.21+level*.68
        light.color=(.32+.16*level,.64+.1*level,1)
        light.keyframe_insert(data_path="energy",frame=i+1)
        light.keyframe_insert(data_path="color",frame=i+1)


def build():
    bpy.ops.wm.open_mainfile(filepath=str(PIPE/"scene.blend"))
    bpy.context.preferences.filepaths.save_version=0
    for o in bpy.context.scene.objects:
        if o.name.startswith("B95 bridge board"):
            o.hide_render=o.hide_viewport=True
    birds()
    sky()
    television()
    sc=bpy.context.scene
    sc.frame_set(1)
    sc["Batch C"]="Billboard foot and roof lens anchors from the live pack. Beam orientations 1–25, bird poses 1–10, TV exposures 1–14. Page clocks are recorded in layers.json."
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE),compress=True)


def configure():
    sc=bpy.context.scene
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type="OPTIX"
    prefs.get_devices()
    devices=[d for d in prefs.devices if d.type=="OPTIX"]
    if not devices: raise RuntimeError("Local OptiX unavailable")
    for d in prefs.devices: d.use=d.type=="OPTIX"
    sc.render.engine="CYCLES"
    sc.cycles.device="GPU"
    sc.cycles.use_denoising=True
    sc.cycles.seed=1701
    sc.cycles.use_animated_seed=False
    sc.cycles.use_adaptive_sampling=True
    sc.render.use_persistent_data=True
    sc.render.use_sequencer=sc.render.use_compositing=False
    sc.render.image_settings.file_format="PNG"
    sc.render.image_settings.color_mode="RGBA"
    sc.render.image_settings.color_depth="8"
    return sc


def expose(label,rect,scale,samples,minimum=32,threshold=.018):
    if shutil.disk_usage(OUT).free < 2*1024**3: raise RuntimeError("BLOCKED disk")
    sc=bpy.context.scene
    x,y,w,h=rect
    sc.render.resolution_percentage=100
    sc.render.resolution_x,sc.render.resolution_y=1920*scale,1080*scale
    sc.render.use_border=sc.render.use_crop_to_border=True
    sc.render.border_min_x,sc.render.border_max_x=(x+.05)/1920,(x+w+.05)/1920
    sc.render.border_min_y,sc.render.border_max_y=(1080-y-h+.05)/1080,(1080-y+.05)/1080
    sc.cycles.samples=samples
    sc.cycles.adaptive_min_samples=min(minimum,samples)
    sc.cycles.adaptive_threshold=threshold
    sc.render.filepath=str(QA/(label+".png"))
    start=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    with (QA/"times.jsonl").open("a") as f:
        f.write(json.dumps({"frame":label,"seconds":round(time.perf_counter()-start,2)})+"\n")


def render(mode, prepare=None):
    bpy.ops.wm.open_mainfile(filepath=str(SCENE))
    sc=configure()
    originals=[o for o in sc.objects if not o.name.startswith("A04C")]
    for groupname in ("haze","beams","pigeons","tv"):
        for o in bpy.data.collections["A04C "+groupname].objects: o.hide_render=groupname!=mode
    if prepare:
        prepare(sc,mode)
    if mode=="bridge":
        sc.render.film_transparent=False
        for o in originals:
            if o.get("cloud_group","background")!="background":
                o.visible_camera=False
        boards=[o for o in originals if o.name.startswith("B95 bridge board")]
        assert len(boards)==10
        for variant,hidden in [("with",False),("clean",True)]:
            for o in boards:
                o.hide_render=hidden
                o.visible_camera=False
            expose("bridge-"+variant,BRIDGE_RECT,2,256)
        return
    sc.render.film_transparent=True
    for o in originals:
        if o.type not in {"MESH","FONT","CURVE","SURFACE","VOLUME"} or not o.visible_camera: continue
        if o.name=="P8 distant atmospheric volume" or o.name=="P8 enclosing indigo cloud sky":
            o.visible_camera=False
        else:
            o.is_holdout=True
    if mode in ("haze","beams"):
        # A holdout returns straight color with vanishing alpha for the air
        # in front of a solid. Black camera surfaces return its true additive
        # energy while keeping the physical occlusion and non-camera shading.
        touched=set()
        for ob in originals:
            if not ob.is_holdout or ob.type not in {"MESH","CURVE","FONT","SURFACE"}: continue
            ob.is_holdout=False
            for material in ob.data.materials:
                if not material or material in touched or not material.node_tree: continue
                touched.add(material)
                tree=material.node_tree
                dest=next((node for node in tree.nodes if node.type=="OUTPUT_MATERIAL" and node.is_active_output),None)
                if not dest or not dest.inputs["Surface"].links: continue
                old=dest.inputs["Surface"].links[0].from_socket
                mix=tree.nodes.new("ShaderNodeMixShader")
                black=tree.nodes.new("ShaderNodeEmission")
                black.inputs["Strength"].default_value=0
                tree.links.new(tree.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"],mix.inputs[0])
                tree.links.new(old,mix.inputs[1])
                tree.links.new(black.outputs[0],mix.inputs[2])
                tree.links.new(mix.outputs[0],dest.inputs["Surface"])
        # Black plate for additive light. Holdouts still cut the volumes
        # against actual geometry. The original lights illuminate the volume.
        sc.render.film_transparent=False
        t=sc.world.node_tree
        out=next(n for n in t.nodes if n.type=="OUTPUT_WORLD" and n.is_active_output)
        source=out.inputs["Surface"].links[0].from_socket
        mix=t.nodes.new("ShaderNodeMixShader")
        black=t.nodes.new("ShaderNodeBackground")
        black.inputs["Strength"].default_value=0
        t.links.new(t.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"],mix.inputs[0])
        t.links.new(source,mix.inputs[1])
        t.links.new(black.outputs[0],mix.inputs[2])
        t.links.new(mix.outputs[0],out.inputs["Surface"])
    if mode=="haze":
        expose("haze",HAZE_RECT,2,64)
    if mode=="beams":
        for j in ([12] if "--sample" in sys.argv else range(BEAM_FRAMES)):
            sc.frame_set(j+1)
            expose("beams-%02d"%j,(617,0,778,237),2,40)
    if mode=="pigeons":
        for j in ([0,4] if "--sample" in sys.argv else range(len(BIRD_POSES))):
            if j==2 or ("--sample" in sys.argv and j==4):
                # The bus trajectory carries the bird into clear air. Keep the
                # spot's indirect light, but export the entire airborne wing.
                for o in originals:
                    if o.is_holdout: o.visible_camera=False
            sc.frame_set(j+1)
            expose("birds-%02d"%j,(427,24,356,141),3,84)
    if mode=="tv":
        for j in ([3] if "--sample" in sys.argv else range(len(TV_LEVELS))):
            sc.frame_set(j+1)
            expose("tv-%02d"%j,TV_RECT,3,100)


if __name__=="__main__" and sys.argv[-1] in ("build","bridge","haze","beams","pigeons","tv"):
    if shutil.disk_usage(OUT).free < 2*1024**3: raise RuntimeError("BLOCKED disk")
    if sys.argv[-1]=="build": build()
    else: render(sys.argv[-1])


def bounds(rect,scale=1):
    x,y,w,h=rect
    return (x*scale,y*scale,(x+w)*scale,(y+h)*scale)


def today_panel(key, reference_folder=None):
    from PIL import Image
    audit=ROOT/"lobby-items"
    box=CASES[key]
    if key=="searchlights":
        # The zoomed skyline audit ends at x=900, short of both lamps. Use
        # the same auditor's full-size capture for this panel.
        wide=audit/"lobby-moody-wide.png"
        if "--audit-wide" in sys.argv:
            wide=Path(sys.argv[sys.argv.index("--audit-wide")+1])
        if wide.is_file():
            return Image.open(wide).crop(box)
        return Image.open((reference_folder or QA)/"searchlights-today.png")
    source,origin=("apartments",(56,229)) if key=="tv" else ("skyline-billboards",(0,0))
    return Image.open(audit/("crop-"+source+".png")).crop(tuple((p-origin[i%2])*3 for i,p in enumerate(box)))


def patch_bridge(scale,layers,reviewed_phase=None):
    import numpy as np
    from PIL import Image,ImageFilter
    from PIL.Image import Resampling
    x,y,w,h=BRIDGE_RECT
    suffix="@2x" if scale==2 else ""
    def get(name):
        return Image.open(PACK/(name+suffix+".png")).convert("RGB").crop(bounds(BRIDGE_RECT,scale))
    def trace(name):
        return np.asarray(Image.open(QA/("bridge-"+name+".png")).convert("RGB").resize((w*scale,h*scale),Resampling.BOX)).astype(float)
    delta=trace("clean")-trace("with")
    # Trust coherent cast-shadow/reflection changes in the sidewalk area.
    # Feather the residual to zero before the crop border. Retain the
    # production phase's grain and wet highlights everywhere else.
    ys,xs=np.mgrid[:h*scale,:w*scale]/scale
    edge=np.minimum.reduce([xs,w-xs,ys,h-ys])
    magnitude=np.max(abs(delta),axis=2)
    soft=np.asarray(Image.fromarray(np.uint8(np.minimum(magnitude*12,255))).filter(ImageFilter.GaussianBlur(2*scale))).astype(float)/12
    weight=np.clip((soft-.85)/2.4,0,1)*np.clip((edge-2)/8,0,1)*np.clip((ys-75)/20,0,1)
    offset=np.round(delta*weight[:,:,None]).astype(int)
    patches={}
    for name in ["base","lit_bg","lit_bg_dry"]:
        pixels=np.asarray(get(name)).astype(int)
        patches[name]=Image.fromarray(np.uint8(np.clip(pixels+offset,0,255)))
        patches[name].save(layers/("bridge-"+name+suffix+".png"))
    for spec in [BOARD]+BOARD["depth_slices"]:
        tile=Image.new("RGBA",(spec["w"]*scale,spec["h"]*scale))
        tile.save(layers/(Path(spec["file"]).stem+suffix+".png"))
    # Reconstruct the frozen frame using exactly its two sorted depth
    # pieces and its original 1080p rain. Nothing else overlaps this crop.
    parents=[e for e in MANIFEST["render_layers"] if e["x"]<x+w and e["x"]+e["w"]>x and e["y"]<y+h and e["y"]+e["h"]>y]
    assert len(parents)==2 and all(e["parent"]=="bridge_board" for e in parents)
    raw=np.array(get("lit_bg"))
    for spec in sorted(parents,key=lambda e:e["z_index"]):
        a=np.array(Image.open(PACK/spec["file" if scale==1 else "file_2x"]).convert("RGBA"))
        dx,dy=(spec["x"]-x)*scale,(spec["y"]-y)*scale
        target=raw[dy:dy+a.shape[0],dx:dx+a.shape[1]]
        alpha=a[:,:,3:]/np.float32(255)
        target[:]=np.rint(a[:,:,:3]*alpha+target*(1-alpha)).astype(np.uint8)
    if reviewed_phase:
        # The approved clean phase and original full plate share the identical
        # additive rain. Use both observations to recover clipped highlights.
        def reviewed(plate):
            return np.asarray(Image.open(reviewed_phase/("bridge-"+plate+suffix+".png")).convert("RGB")).astype(int)
        clean=reviewed("lit_bg")
        wet=reviewed("full")
        rain=np.maximum(wet-clean,np.asarray(get("full")).astype(int)-raw.astype(int))
        if scale==2:
            rain=rain.reshape(h,2,w,2,3).max(axis=(1,3)).repeat(2,axis=0).repeat(2,axis=1)
        assert np.array_equal(np.minimum(clean+rain,255),wet)
    else:
        rain=Image.open(ROOT/"out10r_work/products/weather/f000.png").convert("RGB").crop(bounds(BRIDGE_RECT))
        rain=np.asarray(rain.resize((w*scale,h*scale),Resampling.NEAREST)).astype(int)
    reconstructed=np.uint8(np.minimum(raw.astype(int)+rain,255))
    assert np.array_equal(reconstructed,np.asarray(get("full"))), "Wrong rain phase or foreground order"
    after=Image.fromarray(np.uint8(np.minimum(np.asarray(patches["lit_bg"]).astype(int)+rain,255)))
    after.save(layers/("bridge-full"+suffix+".png"))
    return after


def read_light(name):
    import numpy as np
    from PIL import Image
    a=np.array(Image.open(QA/(name+".png")).convert("RGBA")).astype(float)
    # The display transform dithers mathematical black to 0 or 1. A black
    # additive frame must leave pavement, roofs and letter faces bit-exact.
    return np.maximum(0,a[:,:,:3]*a[:,:,3:]/255-1)


def add_light(base,light):
    import numpy as np
    from PIL import Image
    return Image.fromarray(np.uint8(np.minimum(np.asarray(base.convert("RGB")).astype(int)+np.asarray(light.convert("RGB")),255)))


def light_tile(a,level):
    import numpy as np
    from PIL import Image
    return Image.fromarray(np.uint8(np.clip(np.rint(a*level),0,255)))


def crop_frames(layers,scale,selected,preview=False):
    """Export independent beam angles, all four birds and TV scene cuts."""
    from PIL import Image
    from PIL.Image import Resampling
    suffix="@2x" if scale==2 else ""
    for i,(x,y,w,h) in enumerate(BEAM_RECTS):
        atlas=Image.new("RGB",(5*w*scale,5*h*scale))
        for j in ([12] if preview else range(BEAM_FRAMES)):
            frame=light_tile(read_light("beams-%02d"%j),BEAM_GAIN)
            box=((x-617)*2,y*2,(x+w-617)*2,(y+h)*2)
            a=frame.crop(box).resize((w*scale,h*scale),Resampling.BOX)
            atlas.paste(a,(j%5*w*scale,j//5*h*scale))
            if j==12: selected["beam-"+str(i)]=(a,(x,y,w,h),"add")
        if not preview: atlas.save(layers/("beam-"+("a","b")[i]+suffix+".png"))
    w,h=32,34
    birds=Image.new("RGBA",(w*len(BIRD_POSES)*scale,h*4*scale))
    for j in ([0] if preview else range(len(BIRD_POSES))):
        a=Image.open(QA/("birds-%02d.png"%j)).convert("RGBA")
        for i,(cx,cy) in enumerate(PIGEONS):
            x,y=cx-16,cy-25
            tile=a.crop(((x-427)*3,(y-24)*3,(x-427+w)*3,(y-24+h)*3)).resize((w*scale,h*scale),Resampling.LANCZOS)
            # Adjacent birds are 19 pixels apart. The adjacent row can enter
            # the far corner of the cell. Gate by the actual bird's rendered
            # connected silhouette instead of copying its neighbour.
            tile=one_bird(tile,(16*scale,19*scale))
            birds.paste(tile,(j*w*scale,i*h*scale))
            if j==0:
                if not preview: tile.save(layers/("pigeon-%d"%(i+1)+suffix+".png"))
                selected["bird-"+str(i)]=(tile,(x,y,w,h),"over")
    if not preview: birds.save(layers/("pigeon-fly"+suffix+".png"))
    x,y,w,h=TV_RECT
    tv=Image.new("RGBA",(7*w*scale,2*h*scale))
    for j in ([3] if preview else range(len(TV_LEVELS))):
        tile=Image.open(QA/("tv-%02d.png"%j)).convert("RGBA").resize((w*scale,h*scale),Resampling.LANCZOS)
        tv.paste(tile,(j%7*w*scale,j//7*h*scale))
        if j==3: selected["tv"]=(tile,TV_RECT,"over")
    if not preview: tv.save(layers/("tv-flicker"+suffix+".png"))


def one_bird(image,anchor):
    import numpy as np
    from PIL import Image,ImageDraw,ImageFilter
    alpha=image.getchannel("A")
    support=alpha.point(lambda v: 255 if v>15 else 0).filter(ImageFilter.MaxFilter(3))
    yy,xx=np.where(np.asarray(support)>0)
    assert len(xx)
    n=np.argmin((xx-anchor[0])**2+(yy-anchor[1])**2)
    ImageDraw.floodfill(support,(int(xx[n]),int(yy[n])),128)
    mask=support.point(lambda v:255 if v==128 else 0).filter(ImageFilter.MaxFilter(3))
    image.putalpha(Image.fromarray(np.where(np.asarray(mask)>0,np.asarray(alpha),0).astype("uint8")))
    return image


def check_atlases(folder):
    import hashlib
    from PIL import Image
    result={}
    for k,suffix in [(1,""),(2,"@2x")]:
        for name,w,h,cols,rows in [("beam-a",337,182,5,5),("beam-b",354,237,5,5),
                                    ("pigeon-fly",32,34,10,4),("tv-flicker",42,55,7,2)]:
            img=Image.open(folder/(name+suffix+".png"))
            assert img.size==(w*k*cols,h*k*rows)
            hashes=set()
            for row in range(rows):
                for col in range(cols):
                    tile=img.crop(bounds((col*w,row*h,w,h),k))
                    hashes.add(hashlib.sha256(tile.tobytes()).digest())
                    if img.mode=="RGBA":
                        bb=tile.getchannel("A").getbbox()
                        assert bb and min(bb[:2])>0 and bb[2]<w*k and bb[3]<h*k
                    if name=="pigeon-fly" and col==0:
                        perch=Image.open(folder/("pigeon-"+str(row+1)+suffix+".png"))
                        assert perch.tobytes()==tile.tobytes()
            assert len(hashes)==cols*rows
            result[name+suffix]={"size":img.size,"unique_cells":len(hashes)}
    (QA/"atlas-check.json").write_text(json.dumps(result,indent=2))


def sheet(name,panels,captions,title):
    from PIL import Image,ImageDraw,ImageFont
    from PIL.Image import Resampling
    w=665 if len(panels)==3 else 505
    h=round(w*panels[-1].height/panels[-1].width)
    margin,gap,top=18,12,108
    out=Image.new("RGB",(2*margin+len(panels)*w+(len(panels)-1)*gap,top+h+margin),(22,23,31))
    draw=ImageDraw.Draw(out)
    bold=ImageFont.truetype("C:/Windows/Fonts/DejaVuSansCondensed-Bold.ttf",42)
    regular=ImageFont.truetype("C:/Windows/Fonts/DejaVuSansCondensed.ttf",31)
    draw.text((margin,7),title,font=bold,fill=(251,237,212))
    for j,(im,label) in enumerate(zip(panels,captions)):
        x=margin+j*(w+gap)
        draw.text((x,62),label,font=regular,fill=(232,230,233))
        out.paste(im.convert("RGB").resize((w,h),Resampling.LANCZOS),(x,top))
    out.save(OUT/(name+".jpg"),quality=94,subsampling=0)


HAZE_GAIN=.62
BEAM_GAIN=.72


def assemble(preview=False, revision="01", reference_folder=None, bridge_source=None):
    import hashlib
    import numpy as np
    from PIL import Image,ImageDraw
    from PIL.Image import Resampling
    reference_folder=reference_folder or QA
    layers=OUT/("draft-layers" if revision=="01" else "draft-layers"+revision)
    layers.mkdir(exist_ok=True)
    haze2=light_tile(read_light("haze"),HAZE_GAIN)
    for k in (1,2):
        s="@2x" if k==2 else ""
        scene=Image.open(PACK/("full"+s+".png")).convert("RGB")
        original=scene.copy()
        haze=haze2.resize((1920*k,220*k),Resampling.BOX)
        chosen={"haze":(haze,HAZE_RECT,"add")}
        if bridge_source:
            # Keep the approved before/after and its fourteen base, fallback
            # and depth patch pictures as they were reviewed.
            names=["bridge-"+plate for plate in ("base","lit_bg","lit_bg_dry","full")]
            names.extend(Path(spec["file"]).stem for spec in [BOARD]+BOARD["depth_slices"])
            for name in names:
                filename=name+s+".png"
                if not preview:
                    shutil.copyfile(bridge_source/filename,layers/filename)
                    assert (layers/filename).read_bytes()==(bridge_source/filename).read_bytes()
            bridge=Image.open(bridge_source/("bridge-full"+s+".png")).convert("RGB")
        else:
            bridge=patch_bridge(k,layers)
        chosen["bridge"]=(bridge,BRIDGE_RECT,"replace")
        crop_frames(layers,k,chosen,preview)
        if not preview:
            for plate in ("base","lit_bg","lit_bg_dry"):
                bg=Image.open(PACK/(plate+s+".png")).convert("RGB").crop(bounds(HAZE_RECT,k))
                add_light(bg,haze).save(layers/("haze-"+plate+s+".png"))
        mask=Image.new("L",scene.size)
        for key,(tile,rect,blend) in chosen.items():
            box=bounds(rect,k)
            if blend=="add": tile=add_light(scene.crop(box),tile)
            if blend=="over": scene.paste(tile,box[:2],tile.getchannel("A"))
            else: scene.paste(tile,box[:2])
            ImageDraw.Draw(mask).rectangle((box[0],box[1],box[2]-1,box[3]-1),fill=255)
        if k==1:
            still=scene.resize((1280,720),Resampling.BOX)
            if preview: still.save(QA/"work-preview.jpg",quality=92); continue
            path=OUT/("items-c-draft"+revision+".png")
            still.save(path)
            actual=np.asarray(Image.open(path).convert("RGB"))
            delta=np.any(actual!=np.asarray(original.resize(still.size,Resampling.BOX)),axis=2)
            allowed=np.asarray(mask.resize(still.size,Resampling.BOX))>0
            checks={"reference":"out10t/full.png","sha256":hashlib.sha256((PACK/"full.png").read_bytes()).hexdigest(),
                    "outside_pixels":int((~allowed).sum()),"outside_changed":int((delta & ~allowed).sum()),
                    "inside_changed":int(delta.sum()),"bridge_phase0_reconstruction":"exact at 1x and 2x"}
            assert checks["outside_changed"]==0 and checks["inside_changed"]>0
            if bridge_source:
                checks.pop("bridge_phase0_reconstruction")
                previous=Image.open(OUT/"items-c-draft01.png").convert("RGB")
                rect=tuple(round(v*2/3) for v in bounds(BRIDGE_RECT))
                assert previous.crop(rect).tobytes()==still.crop(rect).tobytes()
                checks["approved_bridge_files_byte_identical"]=14
            (QA/"verify.json").write_text(json.dumps(checks,indent=2))
        elif not preview:
            for key,title in [("haze","City haze"),("searchlights","Premiere searchlights"),
                             ("pigeons","Billboard pigeons"),("tv","Apartment TV light")]:
                box=CASES[key]
                now=today_panel(key,reference_folder)
                design=Image.open(reference_folder/(key+"-concept.jpg"))
                panel=scene.crop(tuple(v*k for v in box))
                sheet(key+"-compare"+revision,[now,design,panel],["1. Today (page drawing)","2. ImageGen draft","3. Blender render"],title)
            if not bridge_source:
                sheet("bridge-removed"+revision,[original.crop(bounds(BRIDGE_RECT,k)),scene.crop(bounds(BRIDGE_RECT,k))],
                      ["1. Before","2. After"],"Far sidewalk")
    if not preview:
        spec={"stage":[1920,1080],"scales":[1,2],"haze":{"rect":HAZE_RECT,"baked_into":["base/bg","lit_bg","lit_bg_dry"]},
              "beams":{"rects":BEAM_RECTS,"lens_anchors":LENSES,"frames_each":BEAM_FRAMES,"columns":5,"rows":5,
                       "degrees":[[-58,-22],[19,55]],"one_way_seconds":[13,16],"second_offset_seconds":5,
                       "playback":"ease in and out, interpolate adjacent angles, ping-pong","blend":"plus-lighter"},
              "pigeons":{"anchors":PIGEONS,"cell":[32,34],"foot_in_cell":[16,25],"columns":len(BIRD_POSES),"rows":4,
                         "poses":["perch","crouch","push","lift","up","downstroke","down","recover","lift","up"],
                         "bus_flight_ms":[5200,5700,6200,6700],"stagger_ms":140,
                         "playback":"Use the page's bus-stop trajectory. Play 0–4 over the first 180 ms, cycle 4–9 at 30 poses/s in flight, reverse 4–0 over the last 180 ms."},
              "tv":{"rect":TV_RECT,"columns":7,"rows":2,"frames":14,"seconds":6.1,"start_fractions":TV_TIMES},
              "bridge":{"rect":BRIDGE_RECT,"clear":[[s["file"],s["x"],s["y"],s["w"],s["h"]] for s in [BOARD]+BOARD["depth_slices"]],
                        "replace":["base/bg","lit_bg","lit_bg_dry","full"]}}
        (layers/"layers.json").write_text(json.dumps(spec,indent=2))
        check_atlases(layers)
        print(json.dumps(checks))


if __name__=="__main__" and "--assemble" in sys.argv:
    assemble("--preview" in sys.argv)
