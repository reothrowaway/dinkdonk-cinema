"""Batch C draft 02. Blender: build/haze/beams/pigeons/tv. Pillow: --assemble."""
import math
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_items_c01 as first

REFERENCES=first.QA
QA=REFERENCES/"draft02"
SCENE=first.OUT/"items_c02.blend"
LAMPS={"D7 WCAT warm downlight","D7 WCAT warm downlight.001","D8 EatFresh apartment billboard downlight"}


def obj(name):
    return first.bpy.data.objects["A04C "+name]


def smooth(tree,source,lo,hi):
    n=tree.nodes.new("ShaderNodeMapRange")
    n.interpolation_type="SMOOTHERSTEP"
    n.clamp=True
    n.inputs["From Min"].default_value=lo
    n.inputs["From Max"].default_value=hi
    tree.links.new(source,n.inputs["Value"])
    return n.outputs["Result"]


def revise_tv():
    from mathutils import Matrix,Vector
    col=first.bpy.data.collections["A04C tv"]
    frame=first.empty(col,"window opening coordinates")
    frame.matrix_world=Matrix((Vector((.51,0,0)),first.NEAR,Vector((0,0,.435)))).transposed().to_4x4()
    frame.matrix_world.translation=(-2.255,-8.76,1.021)
    curtain=obj("three gathered voile folds")
    # Two broad pleats turn softly along their height. All edges still project
    # into the original glazing under its mullion, lampshade and sill.
    for j,v in enumerate(curtain.data.vertices):
        u=(j//2)/52
        top=j%2
        fold=math.cos(math.tau*(u*1.85+.10*top)-.24)
        x=-2.006+u*.261+.009*(1-u)*(1-top)
        z=1.021+(.435-.014-.006*fold)*top
        v.co=Vector((x,-8.76,z))+first.NEAR*(.026+.009*fold)
    curtain.data.update()
    for name,color in [("inner room",(.158,.188,.223)),("ceiling catching the screen",(.26,.30,.34)),
                       ("three gathered voile folds",(.43,.46,.486))]:
        ma=obj(name).data.materials[0]
        t=ma.node_tree
        p=t.nodes.get("Principled BSDF")
        p.inputs["Emission Strength"].default_value=0
        p.inputs["Roughness"].default_value=.96
        p.inputs["Specular IOR Level"].default_value=.11
        uv=t.nodes.new("ShaderNodeTexCoord")
        uv.object=frame
        sep=t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(uv.outputs["Object"],sep.inputs[0])
        u,_,v=sep.outputs
        def calc(op,a,b): return first.shader_math(t,op,a,b)
        side=calc("MINIMUM",u,calc("SUBTRACT",1,u))
        topbottom=calc("MINIMUM",v,calc("SUBTRACT",1,v))
        surround=smooth(t,calc("MINIMUM",side,topbottom),0,.22)
        edge_floor=calc("ADD",.46,calc("MULTIPLY",.36,smooth(t,v,.10,.30)))
        gain=calc("ADD",edge_floor,calc("MULTIPLY",calc("SUBTRACT",1,edge_floor),surround))
        if name=="three gathered voile folds":
            # Top, inward-facing shoulder of the curtain catches the screen.
            dx=calc("SUBTRACT",u,.65)
            dy=calc("SUBTRACT",v,.77)
            dist=calc("ADD",calc("MULTIPLY",14,calc("MULTIPLY",dx,dx)),
                      calc("MULTIPLY",5,calc("MULTIPLY",dy,dy)))
            peak=calc("SUBTRACT",1,smooth(t,dist,0,1))
            gain=calc("MULTIPLY",gain,calc("ADD",.68,calc("MULTIPLY",peak,.48)))
        tint=t.nodes.new("ShaderNodeVectorMath")
        tint.operation="SCALE"
        tint.inputs["Vector"].default_value=color
        t.links.new(gain,tint.inputs["Scale"])
        t.links.new(tint.outputs[0],p.inputs["Base Color"])
    lamp=obj("unseen CRT")
    for name in ["P8 window centre mullion.003","D3 window lamp stem","D3 window interior lampshade"]:
        # These foreground silhouettes sit outside the virtual room. The CRT
        # illuminates the cloth from inside the apartment.
        first.bpy.data.objects[name].visible_shadow=False
    lamp.location=(-1.995,-9.17,1.335)
    lamp.rotation_euler=(Vector((-1.99,-8.76,1.33))-lamp.location).to_track_quat("-Z","Y").to_euler()
    lamp.data.size=.28
    lamp.data.size_y=.22
    for i,level in enumerate(first.TV_LEVELS,1):
        lamp.data.energy=.49+level*1.12
        lamp.data.color=(.48+.07*level,.68+.045*level,.90)
        lamp.data.keyframe_insert(data_path="energy",frame=i)
        lamp.data.keyframe_insert(data_path="color",frame=i)


def revise_pigeons():
    bpy=first.bpy
    feathers={"slate pigeon breast":(.070,.086,.109),"green-blue neck":(.039,.048,.065),
              "blue ash coverts":(.078,.094,.119),"charcoal flight feathers":(.032,.038,.048),
              "silver underwing":(.117,.125,.134),"dusky rose feet":(.085,.048,.043)}
    for name,color in feathers.items():
        p=bpy.data.materials["A04C "+name].node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*color,1)
        p.inputs["Emission Strength"].default_value=0
        p.inputs["Roughness"].default_value=.94
        p.inputs["Specular IOR Level"].default_value=.08
    for i in range(1,5):
        obj("bird %d head"%i).data.materials[0]=bpy.data.materials["A04C green-blue neck"]
    birds=bpy.data.collections["A04C pigeons"]
    for o in list(birds.objects):
        for collection in list(o.users_collection):
            if collection!=birds: collection.objects.unlink(o)
    # Exclude the inserts from other unlinked practicals in the saved full
    # room. Existing linked lamps retain their established receiver sets.
    exclude=bpy.data.collections.new("A04C existing room receivers except inserts")
    for c in [birds,bpy.data.collections["A04C tv"]]:
        exclude.children.link(c)
    for child in exclude.collection_children:
        child.light_linking.link_state="EXCLUDE"
    for light in bpy.context.scene.objects:
        if light.type=="LIGHT" and light.name not in LAMPS and light.light_linking.receiver_collection is None:
            light.light_linking.receiver_collection=exclude
    # The metal cap catches spill from the existing WCAT apertures. Give
    # their diffusers a broad, bird-only lobe at the upper reflector lip.
    third=bpy.data.collections.new("A04C third perch lamp receivers")
    for part in birds.objects:
        if part.type=="MESH" and part.name.startswith("A04C bird 3 "):
            third.objects.link(part)
    for name,target,share,label,receivers in [
        ("D7 WCAT warm downlight",3,.44,"3",birds),
        ("D7 WCAT warm downlight.001",2,.095,"2",birds),
        ("D7 WCAT warm downlight.001",3,.75,"cross rail",third),
    ]:
        lamp=bpy.data.objects[name]
        data=bpy.data.lights.new("WCAT diffuser "+label,"AREA")
        spill=bpy.data.objects.new("A04C WCAT diffuser "+label,data)
        birds.objects.link(spill)
        spill.location=lamp.matrix_world.translation+first.Vector((-.12,-.075,.115))
        spill.rotation_euler=(obj("bird %d perch"%target).location+first.Vector((0,0,.08))-spill.location).to_track_quat("-Z","Y").to_euler()
        spill.light_linking.receiver_collection=receivers
        data.color=lamp.data.color
        data.energy=lamp.data.energy*share
        data.shape="DISK"
        data.size=.48


def revise_beams():
    bpy=first.bpy
    col=bpy.data.collections["A04C beams"]
    for i,l in enumerate("AB"):
        ob=obj("xenon shaft "+l)
        ob.scale.x=ob.scale.y=1.78
        mat=ob.data.materials[0].copy()
        mat.name="A04C soft xenon "+l
        ob.data.materials[0]=mat
        t=mat.node_tree
        vol=next(n for n in t.nodes if n.bl_idname=="ShaderNodeVolumePrincipled")
        emission=vol.inputs["Emission Strength"]
        previous=emission.links[0].from_socket
        world=t.nodes.new("ShaderNodeNewGeometry")
        dot=t.nodes.new("ShaderNodeVectorMath")
        dot.operation="DOT_PRODUCT"
        t.links.new(world.outputs["Position"],dot.inputs[0])
        dot.inputs[1].default_value=first.UP
        # Normalize by the visible camera height of THIS lamp, so the damp
        # air loses the tip even at orientations whose true endpoint is offscreen.
        y=first.shader_math(t,"SUBTRACT",350,first.shader_math(t,"MULTIPLY",first.PPU,dot.outputs["Value"]))
        fade=smooth(t,y,0,.37*first.LENSES[i][1])
        strength=first.shader_math(t,"MULTIPLY",previous,first.shader_math(t,"MULTIPLY",fade,.59))
        t.links.new(strength,emission)
        glow=first.volume("xenon lens halo "+l,False)
        g=next(n for n in glow.node_tree.nodes if n.bl_idname=="ShaderNodeVolumePrincipled")
        g.inputs["Emission Color"].default_value=(.69,.80,.96,1)
        intensity=g.inputs["Emission Strength"]
        glow.node_tree.links.new(first.shader_math(glow.node_tree,"MULTIPLY",intensity.links[0].from_socket,10),intensity)
        ball=first.box(col,"mist at lens "+l,(.16,.16,.16),glow)
        ball.location=obj("lit xenon aperture "+l).location+first.NEAR*.052-first.Vector((0,0,.08))


def revise_haze():
    # At the top of this isometric view the distant blocks fill most sightlines.
    # Put the light between depth rows and taper it before the near roof return.
    for i,(x,y,d,w,h,thick) in enumerate([(165,-12,-2.30,870,251,1.62),(247,10,-4.2,485,206,1.45),
                                           (149,-32,-6.6,800,317,2.4)]):
        o=obj("low cloud bank %d"%i)
        span=[max(v.co[a] for v in o.data.vertices)-min(v.co[a] for v in o.data.vertices) for a in range(3)]
        o.scale=(w/first.PPU/span[0],h/first.PPU/span[1],thick/span[2])
        o.location=first.plane(x,y,d-thick/2)
    # Camera-registered lower boundary of the distant air. The profile
    # follows the concept parapets above the pack's unchanged lit windows.
    # This only modulates fog. All roof and facade RGB remains in out10t.
    profile=[(0,32),(17,28),(20,16),(54,5),(60,8),(63,18),(82,24),(86,20),(94,25),
             (126,39),(142,32),(145,27),(166,21),(178,26),(181,29),(183,69),(214,66),
             (220,54),(244,42),(249,37),(261,34),(282,41),(284,56),(317,59),(321,34),
             (339,24),(355,27),(364,24),(376,28),(379,33),(402,37),(406,21),(430,13),
             (451,9),(475,1),(520,0)]
    material=obj("low cloud bank 0").data.materials[0].copy()
    material.name="A04C sodium cloud beyond parapets"
    for i in range(3): obj("low cloud bank %d"%i).data.materials[0]=material
    t=material.node_tree
    pos=t.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    def coord(axis,origin,scale):
        dot=t.nodes.new("ShaderNodeVectorMath")
        dot.operation="DOT_PRODUCT"
        dot.inputs[1].default_value=axis
        t.links.new(pos,dot.inputs[0])
        return first.shader_math(t,"ADD",origin,first.shader_math(t,"MULTIPLY",scale,dot.outputs["Value"]))
    x=coord(first.RIGHT,900,first.PPU)
    y=coord(first.UP,350,-first.PPU)
    curve=t.nodes.new("ShaderNodeFloatCurve")
    curve.label="Distant parapets above the existing window rows"
    curve.mapping.initialize()
    pts=curve.mapping.curves[0].points
    pts[0].location=(0,profile[0][1]/100)
    pts[-1].location=(1,0)
    for px,py in profile[1:-1]:
        pts.new(px/520,py/100).handle_type="VECTOR"
    curve.mapping.update()
    t.links.new(first.shader_math(t,"DIVIDE",x,520),curve.inputs["Value"])
    height=first.shader_math(t,"MULTIPLY",100,curve.outputs[0])
    above=smooth(t,first.shader_math(t,"SUBTRACT",height,y),-3,2)
    taper=first.shader_math(t,"SUBTRACT",1,smooth(t,x,395,485))
    mask=first.shader_math(t,"MULTIPLY",taper,first.shader_math(t,"ADD",.023,first.shader_math(t,"MULTIPLY",.977,above)))
    vol=next(n for n in t.nodes if n.bl_idname=="ShaderNodeVolumePrincipled")
    for socket in ("Density","Emission Strength"):
        field=vol.inputs[socket]
        t.links.new(first.shader_math(t,"MULTIPLY",field.links[0].from_socket,mask),field)


def build():
    bpy=first.bpy
    bpy.ops.wm.open_mainfile(filepath=str(first.OUT/"items_c01.blend"))
    bpy.context.preferences.filepaths.save_version=0
    revise_tv()
    revise_pigeons()
    revise_beams()
    revise_haze()
    sc=bpy.context.scene
    sc.frame_set(1)
    sc["Batch C draft 02"]="Warm billboard lamps on the birds. Isolated CRT on the curtain. Xenon falloff in the visible upper third."
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE),compress=True)


def isolate(sc,mode):
    if mode not in ("tv","pigeons"): return
    lamps=LAMPS|{"A04C WCAT diffuser 3","A04C WCAT diffuser 2","A04C WCAT diffuser cross rail"} if mode=="pigeons" else {"A04C unseen CRT"}
    for o in sc.objects:
        if o.type=="LIGHT": o.hide_render=o.name not in lamps
    for n in sc.world.node_tree.nodes:
        if n.type=="BACKGROUND": n.inputs["Strength"].default_value=0
    # The production scene also contains neon emission meshes. Keep their
    # geometry as receivers and blockers but suppress their practical emission
    # for these two source-specific exposures.
    for m in first.bpy.data.materials:
        if not m.node_tree or m.name.startswith("A04C"): continue
        for n in m.node_tree.nodes:
            if n.type not in ("EMISSION","BSDF_PRINCIPLED"): continue
            field=n.inputs["Strength" if n.type=="EMISSION" else "Emission Strength"]
            for link in list(field.links): m.node_tree.links.remove(link)
            field.default_value=0


if __name__=="__main__":
    if shutil.disk_usage(first.OUT).free<2*1024**3: raise RuntimeError("BLOCKED disk")
    QA.mkdir(exist_ok=True)
    first.QA,first.SCENE=QA,SCENE
    if "--assemble" in sys.argv:
        first.assemble("--preview" in sys.argv,"02",REFERENCES,first.OUT/"draft-layers")
    elif sys.argv[-1]=="build": build()
    elif sys.argv[-1] in ("tv","pigeons","beams","haze"): first.render(sys.argv[-1],isolate)
    else: raise ValueError("Use build, tv, pigeons, beams, haze or --assemble")
