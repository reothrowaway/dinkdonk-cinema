"""Revise the three reviewed parts of Batch B. Blender: build, main. Python: --assemble."""
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_items_b02 as previous

first = previous.first
OUT = first.OUT
QA = first.QA / "draft03"
SCENE = OUT / "items_b03.blend"


def project(root, local):
    scene = first.bpy.context.scene
    v = first.world_to_camera_view(scene, scene.camera, root.matrix_world @ first.Vector(local))
    return (1920 * v.x, 1080 * (1 - v.y))


def build():
    from mathutils import Matrix, Vector

    bpy = first.bpy
    bpy.ops.wm.open_mainfile(filepath=str(previous.SCENE))
    bpy.context.preferences.filepaths.save_version = 0
    phone = previous.component("payphone", "placement")
    hood = first.material("03 dark blue-grey folded steel", (.133,.151,.164), .49,.36, glow=.135, grain=.10)
    face = first.material("03 shaded satin stainless", (.409,.373,.334), .65,.35, glow=.091, grain=.14)
    for obj in previous.objects("payphone"):
        if "hood" in obj.name:
            previous.finish(obj, hood)
        elif "brushed coin housing" in obj.name or "return flap" in obj.name:
            previous.finish(obj, face)
    shirt = first.material("03 buttercream shirt fabric", (.87,.695,.395), rough=.73, glow=.20)
    previous.finish(previous.component("gnome", "shirt tucked under lapels"), shirt)

    # The rendered projector has a subpixel step along its right edge. A tiny
    # camera-facing return connects its two ends. Painting the narrow shadow
    # in the layer also prevents the old pale poster print bleeding through.
    poster = previous.component("j6", "placement")
    depth = -.032
    origin = Vector(project(poster, (0,depth,0)))
    x_axis = Vector(project(poster, (1,depth,0))) - origin
    z_axis = Vector(project(poster, (0,depth,1))) - origin
    inverse = Matrix((x_axis,z_axis)).transposed().inverted()
    outline = [(806.65,271.1),(808.55,270.15),(808.55,288.25),(806.65,289.20)]
    scene = bpy.context.scene
    camera_axis = scene.camera.matrix_world.to_quaternion() @ Vector((0,0,1))
    front = max(camera_axis.dot(obj.matrix_world @ Vector(corner))
                for obj in scene.objects if obj.type == "MESH" and obj.name.startswith("B95 projector")
                for corner in obj.bound_box) + .002
    verts = []
    for point in outline:
        x,z = inverse @ (Vector(point) - origin)
        world = poster.matrix_world @ Vector((x,depth,z))
        verts.append(poster.matrix_world.inverted() @ (world + camera_axis*(front-camera_axis.dot(world))))
    mesh = bpy.data.meshes.new("Right projector edge on J6")
    mesh.from_pydata(verts, [], [(0,1,2,3)])
    mesh.update()
    edge = bpy.data.objects.new("A04 j6 | projector shadow edge", mesh)
    bpy.data.collections["A04 j6"].objects.link(edge)
    edge.parent = poster
    edge["batch_b_part"] = "j6"
    shade = bpy.data.materials.new("A04 projector edge in shadow")
    shade.use_nodes = True
    tree = shade.node_tree
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (.0007,.0011,.00145,1)
    tree.links.new(emission.outputs[0],tree.nodes.get("Material Output").inputs["Surface"])
    mesh.materials.append(shade)
    for ray in ("diffuse","glossy","transmission","volume_scatter","shadow"):
        setattr(edge, "visible_" + ray, False)

    # Sample bare metal away from the card, screws, keypad and handset.
    samples = {"faceplate": [], "hood": []}
    for x0,x1,z0,z1 in [(.142,.177,.128,.328),(-.08,.020,.410,.451),(-.167,-.131,.078,.126)]:
        samples["faceplate"].append([project(phone,(x,-.095,z)) for x,z in
                                     [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]])
    samples["hood"].append([project(phone,(x,y,.535)) for x,y in
                           [(-.16,-.12),(.16,-.12),(.16,-.033),(-.16,-.033)]])
    # Right-hand blank interior of the TICKETS lightbox in out10t/full.png.
    samples["TICKETS"] = [[(755,534),(775,524),(775,535),(755,545)]]
    (QA/"sample-polygons.json").write_text(json.dumps(samples, indent=2))
    # Lock already approved pixels outside the changed details. Keep just
    # enough margin for the pixel filter, denoising and nearby light bounce.
    details = {"j6": (804,268,811,292)}
    shirt_front = previous.component("gnome","shirt tucked under lapels")
    xs,ys = zip(*(project(shirt_front,v.co) for v in shirt_front.data.vertices))
    # All seven share this mesh and orientation. Hidden instances have no
    # evaluated world matrix until the exposure enables them.
    for i,(u,v) in enumerate(first.SPOTS,1):
        dx = 900+60*(u-v)-previous.SPOT[0]
        dy = 350+30*(u+v)-previous.SPOT[1]
        details["gnome-"+str(i)] = (math.floor(min(xs)+dx)-2,math.floor(min(ys)+dy)-2,
                                     math.ceil(max(xs)+dx)+2,math.ceil(max(ys)+dy)+2)
    (QA/"detail-bounds.json").write_text(json.dumps(details,indent=2))
    bpy.context.scene["Batch B"] = "Draft 03. Darker phone steel, straight projector shadow edge and cream shirt."
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENE), compress=True)


def brightness(image, polygons):
    """Sample at pixel centers inside the stage-space polygons on the delivered 720p grid."""
    import numpy as np
    from PIL import Image, ImageDraw

    sampling = 6
    mask = Image.new("1", (image.width * sampling,image.height * sampling))
    draw = ImageDraw.Draw(mask)
    for polygon in polygons:
        draw.polygon([(x*4,y*4) for x,y in polygon], fill=1)
    selected = np.asarray(mask)[sampling//2::sampling,sampling//2::sampling]
    rgb = np.asarray(image)[selected].astype(float) / 255
    weights = (.2126,.7152,.0722)
    linear = np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4)
    return {"pixels": len(rgb), "median_luma_255": round(float(np.median(rgb @ weights)*255),2),
            "median_linear_Y": round(float(np.median(linear @ weights)),6)}


def assemble():
    import numpy as np
    from PIL import Image, ImageChops, ImageDraw
    from PIL.Image import Resampling

    old = OUT/"draft-layers02"
    layers = OUT/"draft-layers03"
    layers.mkdir(exist_ok=True)
    art = first.ROOT/"out10t"
    native = Image.open(art/"full.png").convert("RGBA")
    stage = Image.open(art/"full@2x.png").convert("RGBA")
    baseline = native.convert("RGB").resize((1280,720), Resampling.BOX)
    prior = Image.open(OUT/"items-b-draft02.png").convert("RGB")
    atlas = Image.open(QA/"main-exposure.png").convert("RGBA")
    prior_atlas = Image.open(previous.QA/"main-exposure.png").convert("RGBA")
    meta = json.loads((QA/"main-render.json").read_text())
    left,top,right,bottom = meta["bounds"]
    assert meta["scale"] == 3 and atlas.size == ((right-left)*3,(bottom-top)*3)
    assert prior_atlas.size == atlas.size
    details = json.loads((QA/"detail-bounds.json").read_text())
    approved = [p for p in old.glob("*.png") if p.name.startswith(("gumball","soda","nachos"))]
    assert len(approved) == 10
    for path in approved:
        shutil.copyfile(path, layers/path.name)
        assert path.read_bytes() == (layers/path.name).read_bytes()
    allowed = Image.new("L",native.size)
    changed_parts = Image.new("L",native.size)
    rects = dict(first.RECTS)
    for i,(u,v) in enumerate(first.SPOTS, 1):
        x,y = round(900+60*(u-v)), math.floor(350+30*(u+v)+.5)
        rects["gnome-"+str(i)] = (x-17,y-25,34,32)
    sx,sy = previous.SPOT
    rects["head"] = (sx-11,sy-37,22,24)
    for name,(x,y,w,h) in rects.items():
        updated = name in ("payphone","j6") or name.startswith("gnome-")
        if updated:
            box = ((x-left)*3,(y-top)*3,(x+w-left)*3,(y+h-top)*3)
            tile = atlas.crop(box)
            if name in details:
                a,b,c,d = details[name]
                assert x <= a < c <= x+w and y <= b < d <= y+h, (name,details[name])
                change_box = ((a-x)*3,(b-y)*3,(c-x)*3,(d-y)*3)
                preserved = prior_atlas.crop(box)
                preserved.paste(tile.crop(change_box),change_box)
                tile = preserved
            if name == "j6":
                mask = Image.new("L",tile.size)
                polygon = [(0,0),(47.2,0),(47.2,64),(22.3,64),(0,42.4)]
                ImageDraw.Draw(mask).polygon([((767.8+u-x)*3,(291.3-.47*u+v-y)*3)
                                              for u,v in polygon],fill=255)
                tile.putalpha(ImageChops.multiply(tile.getchannel("A"),mask))
            for k,suffix in [(1,""),(2,"@2x")]:
                tile.resize((w*k,h*k),Resampling.LANCZOS).save(layers/(name+suffix+".png"))
        if name.startswith("gnome-") and name != "gnome-5":
            continue
        for k,suffix,dest in [(1,"",native),(2,"@2x",stage)]:
            if name == "head":
                tile = Image.open(first.QA/"NiceMeMe.png").convert("RGBA").resize((w*k,h*k),Resampling.LANCZOS)
            else:
                tile = Image.open(layers/(name+suffix+".png")).convert("RGBA")
            dest.alpha_composite(tile,(x*k,y*k))
        extent = (x,y,x+w-1,y+h-1)
        ImageDraw.Draw(allowed).rectangle(extent,fill=255)
        if updated:
            ImageDraw.Draw(changed_parts).rectangle(extent,fill=255)

    target = OUT/"items-b-draft03.png"
    native.convert("RGB").resize((1280,720),Resampling.BOX).save(target)
    delivered = Image.open(target).convert("RGB")
    def compare(reference, regions):
        diff = np.any(np.asarray(delivered) != np.asarray(reference), axis=2)
        inside = np.asarray(regions.resize(delivered.size,Resampling.BOX)) != 0
        return {"outside_pixels":int((~inside).sum()),"outside_changed":int((diff & ~inside).sum()),
                "inside_changed":int((diff & inside).sum())}
    checks = {"out10t":compare(baseline,allowed),"draft02":compare(prior,changed_parts),
              "out10t_sha256":hashlib.sha256((art/"full.png").read_bytes()).hexdigest(),
              "approved_files_byte_identical":sorted(p.name for p in approved)}
    assert checks["out10t"]["outside_changed"] == checks["draft02"]["outside_changed"] == 0
    assert checks["draft02"]["inside_changed"] > 0
    samples = json.loads((QA/"sample-polygons.json").read_text())
    for rev,img in [("01", Image.open(OUT/"items-b-draft01.png").convert("RGB")),
                    ("02",prior),("03",delivered)]:
        checks["samples"+rev] = {name:brightness(img,regions) for name,regions in samples.items()}
    old_face = checks["samples02"]["faceplate"]["median_linear_Y"]
    face = checks["samples03"]["faceplate"]["median_linear_Y"]
    checks["faceplate_change_stops"] = round(math.log2(face/old_face),2)
    assert face < checks["samples03"]["TICKETS"]["median_linear_Y"]
    assert abs(checks["faceplate_change_stops"] + 1) <= .15
    first.comparison_sheets(stage,2,"03",items={"payphone","gnome","j6"})
    (QA/"verify03.json").write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    if shutil.disk_usage(OUT).free < 2*1024**3:
        raise RuntimeError("BLOCKED disk")
    QA.mkdir(exist_ok=True)
    if "--assemble" in sys.argv:
        assemble()
    elif sys.argv[-1] == "build":
        build()
    elif sys.argv[-1] == "main":
        first.SCENE,first.QA = SCENE,QA
        first.render("main")
    else:
        raise ValueError("Use build, main or --assemble")
