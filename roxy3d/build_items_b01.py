"""Build the local Batch B review scene and its two transparent draft exposures.

Run with Blender 5.2.3 in background mode. Select build, main or alternate
after --. The two render modes open the saved model read-only. Coordinates in
the receiver survey and crop rectangles use the page's 1920 x 1080 stage.
"""
import json
import math
import random
import shutil
import sys
import time
from pathlib import Path

if "--assemble" not in sys.argv:
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view


ROOT = Path(__file__).resolve().parents[2] / "standby" / "roxy3d"
OUT = ROOT / "items-b"
QA = ROOT / "qa-night/items-b-28nov"
SOURCE = ROOT / "lobby104/bundle104/bundle/pipe/scene.blend"
SCENE = OUT / "items_b01.blend"
ZPX = math.sqrt(5400)
SPOTS = [(12.2, 6.1), (10.55, 8.45), (10.6, 5.6), (12.6, 4.35),
         (9.2, 5.6), (11.6, 7.6), (8, 1.2)]
RECTS = {"payphone": (794, 483, 50, 75), "gumball": (1165, 645, 41, 64),
         "j6": (761, 261, 59, 99), "soda": (1178, 590, 112, 76),
         "nachos": (1295, 648, 116, 78)}


def material(label, color, metal=0, rough=.43, glow=0, grain=0):
    m = bpy.data.materials.new("A04 " + label)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes.get("Principled BSDF")
    for key, value in {"Base Color": (*color, 1), "Metallic": metal,
                       "Roughness": rough, "Emission Color": (*color, 1),
                       "Emission Strength": glow}.items():
        shader.inputs[key].default_value = value
    if grain:
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 96
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = grain
        bump.inputs["Distance"].default_value = .0005
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return m


def glass():
    m = material("clear soda-lime globe", (.89, .95, 1), rough=.07)
    tree = m.node_tree
    fresnel = tree.nodes.new("ShaderNodeFresnel")
    fresnel.inputs["IOR"].default_value = 1.49
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    gloss = tree.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Roughness"].default_value = .065
    mix = tree.nodes.new("ShaderNodeMixShader")
    for out, inp in [(fresnel.outputs[0], mix.inputs[0]), (clear.outputs[0], mix.inputs[1]),
                     (gloss.outputs[0], mix.inputs[2]),
                     (mix.outputs[0], tree.nodes.get("Material Output").inputs["Surface"])]:
        tree.links.new(out, inp)
    return m


def contact_material():
    m = material("soft contact penumbra", (.01, .007, .016))
    t = m.node_tree
    uv = t.nodes.new("ShaderNodeTexCoord")
    dist = t.nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (.5, .5, 0)
    t.links.new(uv.outputs["UV"], dist.inputs[0])
    ramp = t.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].color = (.7, .7, .7, 1)
    ramp.color_ramp.elements[1].position = .5
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    t.links.new(dist.outputs["Value"], ramp.inputs[0])
    mix = t.nodes.new("ShaderNodeMixShader")
    t.links.new(ramp.outputs[0], mix.inputs[0])
    t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    t.links.new(t.nodes.get("Principled BSDF").outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], t.nodes.get("Material Output").inputs["Surface"])
    return m


class Prop:
    """A local modeling frame. Front is local -Y, width is X, height is Z."""

    def __init__(self, key, origin, angle, receiver):
        self.key = key
        self.collection = bpy.data.collections.new("A04 " + key)
        batch.children.link(self.collection)
        self.root = bpy.data.objects.new("A04 " + key + " | placement", None)
        self.root.empty_display_size = .1
        self.root.location = origin
        self.root.rotation_euler.z = angle
        self.collection.objects.link(self.root)
        self.links = [c for c in bpy.data.objects[receiver].users_collection
                      if c.name.startswith(("B104 interior", "D11 cinema", "D12 unchanged"))]

    def add(self, name, data, loc, mat):
        obj = bpy.data.objects.new("A04 " + self.key + " | " + name, data)
        self.collection.objects.link(obj)
        for receiver in self.links:
            receiver.objects.link(obj)
        obj.parent = self.root
        obj.location = loc
        obj["batch_b_part"] = self.key
        if mat and not data.materials:
            data.materials.append(mat)
        return obj

    def mesh(self, name, verts, faces, loc, mat):
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts, [], faces)
        data.update()
        return self.add(name, data, loc, mat)

    def box(self, name, loc, dims, mat, bevel=.002, taper=1):
        x, y, z = [d / 2 for d in dims]
        verts = [(a*x*k, b*y*k, c*z) for c, k in [(-1, 1), (1, taper)]
                 for a, b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        obj = self.mesh(name, verts, [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                                     (2,3,7,6),(3,0,4,7)], loc, mat)
        if bevel:
            mod = obj.modifiers.new("Rolled edge", "BEVEL")
            mod.width, mod.segments = bevel, 3
            obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        return obj

    def lathe(self, name, loc, rings, mat, stretch=(1, 1, 1), sides=36):
        verts = [(r*math.cos(i*math.tau/sides), r*math.sin(i*math.tau/sides), z)
                 for z, r in rings for i in range(sides)]
        faces = [(j*sides+i, j*sides+(i+1)%sides, (j+1)*sides+(i+1)%sides, (j+1)*sides+i)
                 for j in range(len(rings)-1) for i in range(sides)]
        faces.extend([tuple(reversed(range(sides))), tuple(range(len(verts)-sides,len(verts)))])
        obj = self.mesh(name, verts, faces, loc, mat)
        obj.scale = stretch
        for poly in obj.data.polygons[:-2]:
            poly.use_smooth = True
        return obj

    def oval(self, name, loc, radii, mat):
        # Rings stop just short of the poles to keep the mesh manifold.
        rings = [(math.sin(a), math.cos(a)) for a in
                 [math.radians(-89 + 178*i/18) for i in range(19)]]
        return self.lathe(name, loc, rings, mat, radii)

    def pipe(self, name, points, radius, mat):
        c = bpy.data.curves.new(name, "CURVE")
        c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", radius, 3
        c.resolution_u = 10
        spline = c.splines.new("BEZIER")
        spline.bezier_points.add(len(points)-1)
        for p, coords in zip(spline.bezier_points, points):
            p.co = coords
            p.handle_left_type = p.handle_right_type = "AUTO"
        return self.add(name, c, (0,0,0), mat)

    def type(self, text, loc, w, h, mat, bold=False):
        font = bpy.data.curves.new(text, "FONT")
        font.body, font.font = text, fonts[bold]
        font.align_x, font.align_y = "CENTER", "CENTER"
        font.extrude = .0002
        obj = self.add(text, font, loc, mat)
        obj.rotation_euler.x = math.pi/2
        # Read the evaluated local bounds once, then size as real printer's type.
        bpy.context.view_layer.update()
        xs, ys, _ = zip(*obj.bound_box)
        obj.scale.x = w / max(.01, max(xs)-min(xs))
        obj.scale.y = h / max(.01, max(ys)-min(ys))
        obj.location.x -= (min(xs)+max(xs))*.5*obj.scale.x
        obj.location.z -= (min(ys)+max(ys))*.5*obj.scale.y
        return obj

    def shadow(self, w, d):
        obj = self.mesh("contact shadow", [(-w/2,-d/2,0),(w/2,-d/2,0),
                                           (w/2,d/2,0),(-w/2,d/2,0)],
                        [(0,1,2,3)], (0,0,.0005), shadow)
        uv = obj.data.uv_layers.new()
        for loop, xy in zip(uv.data, [(0,0),(1,0),(1,1),(0,1)]):
            loop.uv = xy
        obj.visible_shadow = False


def phone():
    p = Prop("payphone", (3.106,-4.528,.545), math.pi/2, "partition_left plaster")
    p.box("mounting backplate", (0,0,.26), (.50,.024,.52), ink,.008)
    p.box("hood roof", (0,-.073,.524), (.505,.16,.022), hood,.006)
    for side in [-1,1]:
        p.box("folded hood cheek", (side*.245,-.073,.26), (.016,.16,.525), hood,.005)
    p.box("black housing gasket", (0,-.038,.26), (.404,.064,.484), ink,.012)
    p.box("brushed coin housing", (0,-.076,.263), (.39,.038,.47), silver,.012)
    for x in [-.173,.173]:
        for z in [.052,.473]:
            p.oval("captive screw", (x,-.098,z), (.009,.003,.009), chrome)
            p.box("screw slot", (x,-.101,z),(.01,.001,.0015),ink,0)
    for z in [.175,.371]:
        p.oval("receiver cup",(-.096,-.128,z),(.052,.054,.057),rubber)
    p.pipe("molded handset grip",[(-.096,-.141,.175),(-.087,-.174,.20),
           (-.082,-.176,.332),(-.096,-.153,.371)],.029,rubber)
    p.box("cradle hook",(-.105,-.118,.337),(.086,.06,.018),chrome,.006)
    cord = [(-.099,-.134,.135),(-.112,-.14,.036),(-.113,-.121,-.048),
            (-.067,-.109,-.066),(-.021,-.086,-.039),(-.013,-.075,.035)]
    p.pipe("armored handset cord",cord,.0075,silver)
    # Narrow ribs wrap the visible U rather than reading like a rubber cable.
    for a,b in zip(cord,cord[1:]):
        a,b = Vector(a),Vector(b)
        count = max(1,round((b-a).length/.012))
        for i in range(count):
            rib=p.oval("armored ferrule",a.lerp(b,i/count),(.0084,.0084,.003),chrome)
            rib.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    p.oval("coin bezel",(.092,-.099,.445),(.039,.006,.035),chrome)
    p.box("single coin slot",(.092,-.106,.445),(.008,.003,.044),ink,.001)
    p.box("instruction-card window",(.084,-.10,.373),(.167,.008,.050),ivory)
    p.type("LOCAL CALL",(.084,-.105,.378),.118,.017,ink,True)
    p.box("keypad rim",(.083,-.101,.228),(.145,.012,.17),chrome)
    for i,k in enumerate("123456789*0#"):
        x=.038+i%3*.044
        z=.287-i//3*.039
        p.box("key "+k,(x,-.114,z),(.034,.016,.031),rubber,.004)
        p.type(k,(x,-.123,z),.016,.019,ivory)
    p.box("return recess",(.083,-.099,.088),(.139,.009,.070),ink)
    flap=p.box("coin return flap",(.083,-.111,.084),(.121,.017,.047),silver,.004)
    flap.rotation_euler.x=-.18


def gum():
    p = Prop("gumball", (8.824,-4.074,.600), 0, "Snack granite top")
    p.shadow(.41,.39)
    p.box("enameled foot",(0,0,.018),(.25,.25,.033),red,.009)
    p.box("die-cast tapered body",(0,0,.123),(.244,.244,.19),red,.011,.78)
    p.lathe("globe gasket",(0,0,.216),[(0,.103),(.006,.113),(.025,.113),(.029,.10)],silver)
    p.oval("blown glass globe",(0,0,.367),(.151,.151,.163),clear_glass)
    rng=random.Random(10404)
    palette=[material("gum "+name,color,rough=.23) for name,color in [
        ("cherry",(.73,.014,.028)),("lemon",(.95,.50,.015)),("blue",(.014,.17,.63)),
        ("lime",(.24,.51,.035)),("orange",(.9,.16,.012))]]
    for layer,z in enumerate([.245,.278,.311,.344]):
        limit=.14*math.sqrt(1-((z-.367)/.161)**2)-.015
        for row in range(-4,5):
            for col in range(-4,5):
                x=(col+(row%2)*.5+(.3 if layer%2 else 0))*.039
                y=(row+(.45 if layer%2 else 0))*.034
                if math.hypot(x,y)>limit or (layer==3 and rng.random()<.45):
                    continue
                p.oval("loose gumball",(x+rng.uniform(-.002,.002),y,z+rng.uniform(-.003,.003)),
                       (.020,.020,.020),rng.choice(palette))
    p.lathe("spun metal cap",(0,0,.49),[(0,.095),(.007,.102),(.018,.102),
            (.030,.09),(.043,.055),(.048,.017)],red)
    p.oval("cap lock",(0,0,.538),(.018,.018,.007),chrome)
    p.box("lock slot",(0,0,.545),(.018,.003,.001),ink,0)
    plate=p.box("coin mechanism escutcheon",(0,-.114,.121),(.145,.018,.16),silver,.009)
    plate.rotation_euler.x=-.14
    p.oval("crank spindle",(0,-.132,.154),(.036,.014,.032),chrome)
    p.box("butterfly crank",(0,-.15,.155),(.096,.023,.021),chrome,.008)
    p.box("coin entrance",(0,-.123,.186),(.051,.003,.006),ink,0)
    p.box("delivery throat",(0,-.131,.082),(.085,.016,.062),ink,.004)
    lid=p.box("chute flap",(0,-.152,.088),(.087,.054,.010),silver)
    lid.rotation_euler.x=.52
    for x in [-.06,.06]:
        for z in [.055,.185]:
            p.oval("escutcheon screw",(x,-.128,z),(.005,.003,.005),chrome)


def poster():
    x=.085
    left=(767.8-900)/60-x
    bottom=(350+30*(x-left)-355.3)/ZPX
    w,h=47.2/60,64/ZPX
    p=Prop("j6",(x,left+w/2,bottom),math.pi/2,"D3 junction one-sheet two paper")
    navy=material("midnight ink on stock",(.017,.021,.061),rough=.64,glow=.22,grain=.21)
    foil=material("blind VHS relief",(.039,.042,.085),.22,.46,glow=.16)
    p.box("metal insert rim",(0,0,h/2),(w,.013,h),silver,.004)
    p.box("letterpress stock",(0,-.010,h/2),(w-.017,.010,h-.016),navy,.002)
    p.type("C O M I N G   S O O N",(0,-.024,.466),.48,.037,gold,True)
    p.box("blind embossed cassette",(0,-.018,.587),(.501,.008,.164),foil,.014)
    p.box("cassette window",(0,-.023,.588),(.421,.006,.098),navy,.010)
    for xx in [-.135,.135]:
        p.oval("cassette hub",(xx,-.028,.586),(.043,.004,.040),foil)
        p.oval("hub center",(xx,-.033,.586),(.017,.002,.016),navy)
    p.box("cassette label",(0,-.030,.588),(.196,.004,.074),foil)
    for word,z,width in [("THE J6",.371,.385),("VIDEO",.251,.381)]:
        p.type(word,(0,-.023,z),width,.116,print_light,True)
    p.box("date-sticker band",(0,-.018,.132),(.758,.005,.077),ink)
    p.type("A DESTINY PRODUCTION",(.064,-.024,.056),.498,.029,gold)


def menu(key,left,top,width,lines):
    v=3.175
    u=(left-900)/60+v
    w=width/60
    h=14.5/ZPX
    z=(350+30*(u+v)-top)/ZPX
    p=Prop(key,(u+w/2,-v,z-h/2),0,"Menu glowing paper.001")
    p.box("folded bronze case",(0,0,0),(w,.021,h),bronze,.004)
    p.box("opal diffuser",(0,-.014,0),(w-.026,.009,h-.019),opal,.003)
    for height in [-.070,.072]:
        p.box("clear letter retaining track",(0,-.020,height),(w-.042,.006,.004),rail,.001)
    for state,line in enumerate(lines):
        o=p.type(line,(0,-.024,0),min(w-.14,len(line)*.075),.112,letter,True)
        o["menu_state"]=state
        for frame,visible in [(1,state==0),(481,state==1),(961,state==0)]:
            o.hide_render=not visible
            o.keyframe_insert(data_path="hide_render",frame=frame)
            o.hide_viewport=not visible
            o.keyframe_insert(data_path="hide_viewport",frame=frame)


def gnome():
    u,v=SPOTS[4]
    p=Prop("gnome",(u,-v,0),.65,"Main lobby carpet")
    p.shadow(.33,.28)
    p.oval("thin fired foot base",(0,.002,.010),(.110,.072,.009),clay)
    for side in [-1,1]:
        p.oval("boot welt",(side*.050,-.007,.023),(.050,.070,.014),leather)
        p.oval("rounded boot",(side*.050,-.012,.041),(.049,.068,.031),boot)
    p.lathe("blue glazed flared coat",(0,0,0),[(.055,.079),(.059,.099),(.071,.105),
            (.118,.092),(.151,.081),(.177,.083),(.194,.064),(.200,.044)],blue,(1,.78,1))
    p.lathe("waist belt",(0,0,0),[(.114,.096),(.118,.097),(.134,.092),(.136,.090)],leather,(1,.79,1))
    p.box("brass belt buckle",(0,-.076,.126),(.043,.008,.029),gold,.004)
    p.box("buckle opening",(0,-.082,.126),(.026,.005,.016),leather,.002)
    p.box("buckle tongue",(.006,-.085,.126),(.015,.003,.003),gold,.001)
    p.oval("neck at emote seam",(0,-.004,.193),(.046,.040,.026),clay)
    p.mesh("cream shirt at collar",[(-.042,-.055,.191),(.042,-.055,.191),
           (0,-.080,.146)],[(0,2,1)],(0,0,0),ivory)
    for side in [-1,1]:
        sleeve=p.oval("round sleeve",(side*.077,-.014,.150),(.032,.045,.052),blue)
        sleeve.rotation_euler.y=side*.28
        p.oval("hand in pocket",(side*.081,-.048,.122),(.020,.019,.02),clay)
        p.oval("coat pocket",(side*.076,-.049,.106),(.025,.013,.023),blue)
        p.pipe("turned pocket rim",[(side*.054,-.057,.113),(side*.077,-.066,.109),
               (side*.092,-.051,.116)],.0035,blue_edge)
        p.mesh("folded lapel",[(side*.038,-.054,.196),(side*.065,-.055,.181),
               (side*.047,-.066,.174),(side*.056,-.062,.165),(0,-.082,.145)],
               [(0,1,2),(0,2,4),(2,3,4)],(0,0,0),blue_edge)
    # A single mobile figure is visible when the saved scene is opened.
    # The other six placements share the same meshes and material edits.
    children=list(p.root.children) if p.root.children else [o for o in p.collection.objects if o.parent==p.root]
    for i,(u,v) in enumerate(SPOTS):
        if i==4:
            continue
        copy=Prop("gnome-%d"%(i+1),(u,-v,0),.65,"Main lobby carpet")
        for child in children:
            inst=copy.add(child.name.split(" | ")[-1],child.data,child.location, None)
            inst.rotation_euler=child.rotation_euler.copy()
            inst.scale=child.scale.copy()
            inst.hide_render=inst.hide_viewport=True
            for mod in child.modifiers:
                new=inst.modifiers.new(mod.name,mod.type)
                if mod.type=="BEVEL":
                    new.width,new.segments=mod.width,mod.segments


def build():
    global batch,fonts,ink,hood,silver,chrome,rubber,ivory,red,clear_glass,shadow
    global gold,print_light,bronze,opal,rail,letter,clay,leather,boot,blue,blue_edge
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    bpy.context.preferences.filepaths.save_version=0
    batch=bpy.data.collections.new("Batch B | five lobby items")
    bpy.context.scene.collection.children.link(batch)
    fonts=[bpy.data.fonts.load("C:/Windows/Fonts/DejaVuSansCondensed"+s+".ttf") for s in ["","-Bold"]]
    ink=material("black edge and recess",(.013,.012,.019),.17)
    hood=material("hood gunmetal",(.079,.092,.108),.43,.38,glow=.085,grain=.12)
    silver=material("satin stainless steel",(.52,.51,.48),.72,.34,grain=.15)
    chrome=material("polished hardware",(.69,.68,.65),.79,.23)
    rubber=material("receiver phenolic",(.044,.040,.038),.12,.34,glow=.09)
    ivory=material("instruction card",(.82,.72,.52),glow=.15)
    red=material("cherry enamel",(.22,.008,.026),.34,.28,grain=.065)
    clear_glass=glass()
    shadow=contact_material()
    gold=material("warm brass",(.82,.52,.16),.39,.32,glow=.24)
    print_light=material("ivory screen print",(.93,.82,.60),rough=.57,glow=.87)
    bronze=material("bronze case",(.105,.059,.032),.72,.31)
    opal=material("lit opal acrylic",(1,.73,.44),rough=.44,glow=1.65)
    rail=material("translucent track edge",(.76,.54,.33),rough=.37,glow=.85)
    letter=material("opaque menu type",(.035,.018,.021),rough=.45)
    clay=material("glazed terracotta",(.64,.34,.19),rough=.30)
    leather=material("painted leather",(.068,.030,.017),rough=.39)
    boot=material("chestnut shoe glaze",(.17,.061,.030),rough=.23)
    blue=material("cobalt glaze",(.024,.108,.56),.12,.29,grain=.1)
    blue_edge=material("lapel highlights",(.095,.22,.63),.10,.33,glow=.15)
    phone()
    gum()
    poster()
    menu("soda",1181.5,594,105,["POLITICS SLOP  $2.75","CODE DESTINY: 0% OFF"])
    menu("nachos",1298.5,652.5,109,["DRAMA SLOP  $5.25","NOTHINGBURGERS  $3.50"])
    gnome()
    sc=bpy.context.scene
    sc.frame_set(1)
    sc.render.fps=24
    sc.frame_end=960
    sc.render.filepath="//items-b-model-preview.png"
    sc["Batch B"]="Review at frame 1. Menu alternate at 481. Gnome at spot 5; six hidden linked alternatives."
    bpy.context.view_layer.update()
    for world,stage in [((0,0,0),(900,350)),((9.2,-5.6,0),(1116,794))]:
        v=world_to_camera_view(sc,sc.camera,Vector(world))
        assert math.dist((1920*v.x,1080*(1-v.y)),stage)<.1, (v,stage)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE),compress=True)
    print("Saved",SCENE,flush=True)


def render(mode, samples=192, minimum=48, threshold=.012):
    if shutil.disk_usage(OUT).free < 2*1024**3:
        raise RuntimeError("BLOCKED disk")
    bpy.ops.wm.open_mainfile(filepath=str(SCENE))
    sc=bpy.context.scene
    sc.frame_set(481 if mode=="alternate" else 1)
    # Preserve the production room for bounce, reflection and light linking.
    # The projector alone holds out the upper poster; the exact page cut is
    # applied at composition. Gnome exports must be whole for depth sorting.
    for o in sc.objects:
        key=o.get("batch_b_part")
        if key and key.startswith("gnome-"):
            o.hide_render=o.hide_viewport=False
        if not key and o.type in {"MESH","FONT","CURVE","SURFACE","VOLUME"}:
            if o.name.startswith("B95 projector"):
                o.is_holdout=True
            else:
                o.visible_camera=False
    sc.render.engine="CYCLES"
    sc.cycles.device="GPU"
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type="OPTIX"
    prefs.get_devices()
    devices=[d for d in prefs.devices if d.type=="OPTIX"]
    if not devices:
        raise RuntimeError("Local OptiX device unavailable")
    for device in prefs.devices:
        device.use=device.type=="OPTIX"
    sc.cycles.samples=samples
    sc.cycles.adaptive_min_samples=minimum
    sc.cycles.adaptive_threshold=threshold
    sc.cycles.use_denoising=True
    sc.cycles.seed=1701
    sc.render.resolution_percentage=100
    scale=3
    sc.render.resolution_x,sc.render.resolution_y=1920*scale,1080*scale
    bounds=(740,249,1424,958) if mode=="main" else (1174,586,1417,727)
    l,t,r,b=bounds
    sc.render.use_border=sc.render.use_crop_to_border=True
    sc.render.border_min_x,sc.render.border_max_x=l/1920,r/1920
    sc.render.border_min_y,sc.render.border_max_y=1-b/1080,1-t/1080
    sc.render.film_transparent=True
    sc.render.use_compositing=False
    sc.render.use_sequencer=False
    sc.render.image_settings.file_format="PNG"
    sc.render.image_settings.color_mode="RGBA"
    sc.render.image_settings.color_depth="8"
    sc.render.filepath=str(QA/(mode+"-exposure.png"))
    start=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    (QA/(mode+"-render.json")).write_text(json.dumps(dict(bounds=bounds,scale=scale,
        seconds=round(time.perf_counter()-start,2),devices=[d.name for d in devices]),indent=2))


def assemble():
    """Compose the unchanged weather plate, the Blender layers and real emote.

    Run with the project's Pillow-enabled Python and --assemble. The originals
    and ImageGen crops in QA are fixed inputs, independent of Blender.
    """
    from PIL import Image, ImageChops, ImageDraw, ImageFont
    from PIL.Image import Resampling

    scale=3
    raw={}
    for mode in ["main","alternate"]:
        meta=json.loads((QA/(mode+"-render.json")).read_text())
        raw[mode]=(Image.open(QA/(mode+"-exposure.png")).convert("RGBA"),meta["bounds"][:2])
        l,t,r,b=meta["bounds"]
        assert raw[mode][0].size==((r-l)*scale,(b-t)*scale)
    weather=Image.open(ROOT/"qa10/draft37-gamer-lobby.png").convert("RGBA")
    assert weather.size==(1280,720)
    stage=weather.resize((1920*scale,1080*scale),Resampling.LANCZOS)
    proofs=OUT/"draft-layers"
    proofs.mkdir(exist_ok=True)
    layers={}

    def layer(name,rect,mode="main"):
        x,y,w,h=rect
        atlas,(l,t)=raw[mode]
        tile=atlas.crop(((x-l)*scale,(y-t)*scale,(x+w-l)*scale,(y+h-t)*scale))
        if name.startswith(("soda","nachos")):
            # Strip is diagonal. Its left end's empty lower margin overlaps
            # the counter machine in a rectangular camera crop.
            left,top=(1181.5,594) if name.startswith("soda") else (1298.5,652.5)
            mask=Image.new("L",tile.size)
            corners=[(u,top+.5*(u-left)+dy) for u,dy in
                     [(x,-4),(x+w,-4),(x+w,19),(x,19)]]
            ImageDraw.Draw(mask).polygon([((u-x)*scale,(v-y)*scale) for u,v in corners],fill=255)
            tile.putalpha(ImageChops.multiply(tile.getchannel("A"),mask))
        if name=="j6":
            # Page clip, expressed in the original .pst local coordinates.
            polygon=[(0,0),(47.2,0),(47.2,64),(22.3,64),(0,42.4)]
            mask=Image.new("L",tile.size)
            ImageDraw.Draw(mask).polygon([((767.8+u-x)*scale,(291.3-.47*u+v-y)*scale)
                                         for u,v in polygon],fill=255)
            tile.putalpha(ImageChops.multiply(tile.getchannel("A"),mask))
        assert tile.getchannel("A").getbbox(),name
        layers[name]=(tile,(x*scale,y*scale))
        # One draft rendering supplies both review scales; no pack manifest.
        for k,suffix in [(1,""),(2,"@2x")]:
            tile.resize((w*k,h*k),Resampling.LANCZOS).save(proofs/(name+suffix+".png"))

    for key,rect in RECTS.items():
        layer(key,rect)
        if key in ["soda","nachos"]:
            layer(key+"-alternate",rect,"alternate")
    for i,(u,v) in enumerate(SPOTS):
        x,y=round(900+60*(u-v)),math.floor(350+30*(u+v)+.5)
        layer("gnome-%d"%(i+1),(x-17,y-25,34,32))
    for key in ["j6","payphone","soda","nachos","gumball","gnome-5"]:
        tile,at=layers[key]
        stage.alpha_composite(tile,at)
    head=Image.open(QA/"NiceMeMe.png").convert("RGBA")
    head=head.resize((round(24*27/30*scale),24*scale),Resampling.LANCZOS)
    stage.alpha_composite(head,(1116*scale-head.width//2,(794-37)*scale))
    # Preserve every pixel of 104d outside the changed rectangles, avoiding
    # even resampling differences in the weather, surrounding art or marquee.
    merged=weather.copy()
    for key in ["j6","payphone","soda","nachos","gumball","gnome-5"]:
        tile,(x,y)=layers[key]
        l,t=x//scale,y//scale
        w,h=tile.width//scale,tile.height//scale
        if key=="gnome-5":
            t-=13
            h+=13
        box=(math.floor(l*2/3)-1,math.floor(t*2/3)-1,math.ceil((l+w)*2/3)+1,math.ceil((t+h)*2/3)+1)
        # Resize the same full-stage buffer with subpixel-perfect output bounds.
        pic=stage.resize((box[2]-box[0],box[3]-box[1]),Resampling.LANCZOS,
                         box=tuple(v*scale*1.5 for v in box))
        merged.paste(pic,box[:2])
    merged.convert("RGB").save(OUT/"items-b-draft01.png")

    comparison_sheets(stage, scale, "01")


def comparison_sheets(stage, scale, revision, items=None):
    from PIL import Image, ImageDraw, ImageFont
    from PIL.Image import Resampling

    audit=ROOT/"lobby-items"
    # Audit coordinates are 3x. These origins were registered against the
    # 1920-wide capture. The gnome is visible in A03's real-chat still.
    cases=[
        ("payphone","Payphone",audit/"crop-payphone-ticket.png",(760,450),3,(72,78,270,324)),
        ("gumball","Counter gumball machine",audit/"crop-snack-slop-tv-gumball.png",(991,520),3,(500,371,675,568)),
        ("j6","The J6 Video",audit/"crop-poll-projector-j6.png",(700,178),3,(149,226,375,522)),
        ("slop","Concession menu boards",audit/"crop-snack-slop-tv-gumball.png",(991,520),3,(548,205,1274,600)),
        ("gnome","Garden gnome",ROOT/"qa-night/lobby-items-28nov/today.png",(0,0),1,(1092,751,1140,804))]
    for key,title,path,origin,magnification,box in cases:
        if items is not None and key not in items:
            continue
        today=Image.open(path).convert("RGB").crop(box)
        render_box=tuple(round((origin[i%2]+v/magnification)*scale) for i,v in enumerate(box))
        panels=[today,Image.open(QA/(key+"-concept.jpg")).convert("RGB"),stage.crop(render_box)]
        w=510 if key!="slop" else 660
        h=round(w*today.height/today.width)
        margin,gap=18,12
        unit=w/510
        image_top=round(198*unit)
        sheet=Image.new("RGB",(margin*2+3*w+2*gap,h+image_top+margin),(22,23,31))
        paint=ImageDraw.Draw(sheet)
        bold=ImageFont.truetype("C:/Windows/Fonts/DejaVuSansCondensed-Bold.ttf",round(52*unit))
        label=ImageFont.truetype("C:/Windows/Fonts/DejaVuSansCondensed.ttf",round(48*unit))
        paint.text((margin,8),title,font=bold,fill=(251,237,212))
        for i,(panel,caption) in enumerate(zip(panels,["1. Today\n(page drawing)","2. ImageGen\ndraft","3. Blender\nrender"])):
            x=margin+i*(w+gap)
            paint.multiline_text((x,round(75*unit)),caption,font=label,spacing=0,fill=(232,230,233))
            sheet.paste(panel.resize((w,h),Resampling.LANCZOS).convert("RGB"),(x,image_top))
        sheet.save(OUT/(key+"-compare"+revision+".jpg"),quality=95,subsampling=0)


if __name__=="__main__" and "--assemble" in sys.argv:
    assemble()
elif __name__=="__main__":
    mode=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "build"
    OUT.mkdir(exist_ok=True)
    QA.mkdir(exist_ok=True,parents=True)
    if mode=="build":
        build()
    elif mode in ("main","alternate"):
        render(mode)
    else:
        raise ValueError("Choose build, main or alternate")
