"""Render approved poll layers. Open lobby_items03.blend with background Blender twice:
-- SCRATCH surfaces, then -- SCRATCH lights. Each pass starts with a fresh scene.
Run package_pollscreen_prod01.py with the same scratch folder to stage and verify the pack.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
SCENE = bpy.context.scene
TMP = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
SCREEN = (870, 200, 252, 288)
LIGHT = (734, 245, 180, 122)
PROPS = bpy.data.collections["A03 | Projector on - additive pass"]
SCREEN_OBJECTS = bpy.data.collections["A03 | Screen and hardware"]
WEATHER = bpy.data.collections.get("104d weather | frame 0")


def preflight():
    creation = {"creationflags": subprocess.CREATE_NO_WINDOW}
    print(subprocess.check_output(["bash", "-c", "df -h /c"], text=True, **creation).strip(), flush=True)
    if shutil.disk_usage(TMP).free < 2 * 1024**3:
        raise RuntimeError("disk under 2 GB")
    for path in (ROOT / "WORKING-ON.md", ROOT.parent / "standby/WORKING-ON.md"):
        claims = path.read_text(encoding="utf-8-sig")
        for line in claims.splitlines():
            ours = re.match(r"^\s*[-*]?\s*Astra job 0?3\b", line, re.I)
            queued = re.search(r"waits? for (?:Astra )?job 0?3\b", line, re.I)
            if re.search(r"blender|\bGPU\b", line, re.I) and not (ours or queued or re.search(
                    r"no GPU|no Blender|ImageGen only", line, re.I)):
                raise RuntimeError("Check GPU reservation: " + line)
    cmd = "(Get-Process -Name blender -ErrorAction SilentlyContinue).Id"
    listing = subprocess.run(["powershell.exe", "-NoProfile", "-Command", cmd],
                             capture_output=True, text=True, **creation)
    pids = [int(x) for x in listing.stdout.split() if x.isdecimal()]
    gpu = subprocess.check_output(["nvidia-smi"], text=True, errors="replace", **creation)
    if os.getpid() not in pids or any(pid != os.getpid() for pid in pids):
        raise RuntimeError("Check other Blender processes: " + str(pids))
    for line in gpu.splitlines():
        if "blender.exe" in line.lower() and not re.search(rf"\b{os.getpid()}\b", line):
            raise RuntimeError("Another Blender GPU process: " + line)
    report = subprocess.check_output(["bash", "roxy3d/tools/codex-usage.sh"], cwd=ROOT,
                                     text=True, **creation)
    used = float(re.search(r"weekly used:\s*([\d.]+)%", report)[1])
    print(f"GPU reservation checked. Blender PID {os.getpid()}. Weekly {used}%.", flush=True)
    if used >= 95:
        raise RuntimeError("PAUSED-USAGE")


def configure():
    assert Path(bpy.data.filepath).name == "lobby_items03.blend"
    dev = bpy.context.preferences.addons["cycles"].preferences
    dev.compute_device_type = "OPTIX"
    dev.refresh_devices()
    assert any(d.type == "OPTIX" for d in dev.devices)
    for d in dev.devices:
        d.use = d.type == "OPTIX"
    c = SCENE.cycles
    c.device = "GPU"
    c.samples, c.adaptive_min_samples, c.adaptive_threshold = 256, 64, .01
    c.use_adaptive_sampling = c.use_denoising = c.denoising_use_gpu = True
    c.denoiser, c.seed, c.use_animated_seed = "OPTIX", 1701, False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 10, 4, 6
    c.transmission_bounces, c.transparent_max_bounces = 8, 24
    c.sample_clamp_direct = c.sample_clamp_indirect = 0
    c.pixel_filter_type, c.filter_width = "BLACKMAN_HARRIS", 2.5
    r = SCENE.render
    r.engine, r.resolution_x, r.resolution_y = "CYCLES", 3840, 2160
    r.resolution_percentage = 100
    r.use_persistent_data = r.use_border = r.use_crop_to_border = True
    r.use_motion_blur = r.use_sequencer = False
    r.dither_intensity = 0
    if WEATHER is not None:
        WEATHER.hide_render = True


def linear_pixels(path):
    im = bpy.data.images.load(str(path), check_existing=False)
    w, h = im.size
    a = np.empty((h, w, 4), np.float32)
    im.pixels.foreach_get(a.ravel())
    bpy.data.images.remove(im)
    return a


def save_display(name, pixels, scale):
    h, w = pixels.shape[:2]
    im = bpy.data.images.new(name, width=w, height=h, alpha=True, float_buffer=True)
    im.alpha_mode = "PREMUL"
    im.pixels.foreach_set(np.ascontiguousarray(pixels).ravel())
    im.update()
    fmt = SCENE.render.image_settings
    fmt.file_format, fmt.color_depth, fmt.color_mode = "PNG", "8", "RGBA"
    im.save_render(str(TMP / f"{name}-{scale}.png"), scene=SCENE)
    bpy.data.images.remove(im)


def capture(name, rect, position=False):
    preflight()
    r = SCENE.render
    x, y, w, h = rect
    r.border_min_x, r.border_max_x = (x+.1)/1920, (x+w+.1)/1920
    r.border_min_y, r.border_max_y = (1080-y-h+.1)/1080, (1080-y+.1)/1080
    fmt = r.image_settings
    fmt.file_format, fmt.color_depth, fmt.color_mode = "OPEN_EXR", "32", "RGBA"
    fmt.exr_codec = "ZIP"
    raw = TMP / "capture.exr"
    r.filepath = str(raw)
    start = time.monotonic()
    bpy.ops.render.render(write_still=True)
    a = linear_pixels(raw)
    assert a.shape == (2*h, 2*w, 4), (name, a.shape)
    save_display(name, a, 2)
    save_display(name, a.reshape(h, 2, w, 2, 4).mean((1, 3)), 1)
    if position:
        path, = (TMP / "uv").glob("*.exr")
        uv = linear_pixels(path)[::-1]
        # Coverage-weighted world position. Use the visible silhouette as a
        # fallback only for subpixel samples lacking any world-position output.
        coverage = uv[:, :, 3]
        depth = uv[:, :, 0] + uv[:, :, 1]
        fallback = (x + (np.arange(w*2)+.5)/2 - 900)/60 + 2*.455
        for scale in (2, 1):
            if scale == 1:
                coverage = coverage.reshape(h, 2, w, 2).mean((1, 3))
                depth = depth.reshape(h, 2, w, 2).mean((1, 3))
                fallback = fallback.reshape(w, 2).mean(1)
            floor = np.broadcast_to(fallback, depth.shape).astype(np.float32).copy()
            np.divide(depth, coverage, out=floor, where=coverage > 1e-5)
            np.save(TMP / f"{name}-z{scale}.npy", floor)
        path.unlink()
    seconds = round(time.monotonic()-start, 2)
    with (TMP / "timings.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps([name, seconds])+"\n")
    print(f"COMPLETE {name}: {seconds}s", flush=True)


def position_tree():
    aov = SCENE.view_layers[0].aovs.add()
    aov.name, aov.type = "PollFloorUV", "COLOR"
    materials = {m.material for o in SCREEN_OBJECTS.all_objects for m in o.material_slots if m.material}
    for mat in materials:
        tree = mat.node_tree
        geometry = tree.nodes.new("ShaderNodeNewGeometry")
        uv = tree.nodes.new("ShaderNodeVectorMath")
        uv.operation = "MULTIPLY"
        uv.inputs[1].default_value = (1, -1, 1)
        out = tree.nodes.new("ShaderNodeOutputAOV")
        out.aov_name = aov.name
        tree.links.new(geometry.outputs["Position"], uv.inputs[0])
        tree.links.new(uv.outputs[0], out.inputs["Color"])
    tree = bpy.data.node_groups.new("Poll sprite and floor position", "CompositorNodeTree")
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layer = tree.nodes.new("CompositorNodeRLayers")
    layer.scene = SCENE
    tree.links.new(layer.outputs["Image"], tree.nodes.new("NodeGroupOutput").inputs["Image"])
    output = tree.nodes.new("CompositorNodeOutputFile")
    output.format.media_type = "IMAGE"
    output.format.file_format, output.format.color_depth = "OPEN_EXR", "32"
    output.directory, output.file_name = str(TMP/"uv"), "uv"
    output.file_output_items.new("RGBA", "uv")
    tree.links.new(layer.outputs[aov.name], output.inputs["uv"])
    return tree


def surfaces():
    holdouts = [o for o in SCENE.objects if o.name.startswith("B95 poll screen")]
    keep = set(SCREEN_OBJECTS.all_objects)
    for o in SCENE.objects:
        if o not in keep and o not in holdouts and o.type not in {"LIGHT", "CAMERA"}:
            o.visible_camera = False
    for o in holdouts:
        o.is_holdout = True
    PROPS.hide_render = True
    sc = SCENE
    sc.render.film_transparent = sc.render.use_compositing = True
    sc.compositing_node_group = position_tree()
    tree = bpy.data.materials["A03 | matte warm ivory vinyl"].node_tree
    shutter = next(n for n in tree.nodes if n.label == "Projector shutter").outputs[0]
    tree.animation_data_clear()
    shutter.default_value = 0
    for frame in range(1, 17):
        sc.frame_set(frame)
        capture(f"pose{frame:02}", SCREEN, position=True)
    shutter.default_value = 1
    capture("hold", SCREEN, position=True)


def depth_gate(mat, volume):
    # Integrate the actual shaft up to a movable u+v plane. Successive
    # differences give the light in each band, including overlapping rays.
    tree = mat.node_tree
    geo = tree.nodes.new("ShaderNodeNewGeometry")
    dot = tree.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (1, -1, 0)
    tree.links.new(geo.outputs["Position"], dot.inputs[0])
    gate = tree.nodes.new("ShaderNodeMath")
    gate.operation = "LESS_THAN"
    tree.links.new(dot.outputs["Value"], gate.inputs[0])
    if volume:
        medium = next(n for n in tree.nodes if n.type == "PRINCIPLED_VOLUME")
        target = medium.inputs["Emission Strength"]
        mul = tree.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        tree.links.new(target.links[0].from_socket, mul.inputs[0])
        tree.links.new(gate.outputs[0], mul.inputs[1])
        tree.links.new(mul.outputs[0], target)
    else:
        out = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
        target = out.inputs["Surface"]
        mix = tree.nodes.new("ShaderNodeMixShader")
        tree.links.new(target.links[0].from_socket, mix.inputs[2])
        tree.links.new(tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
        tree.links.new(gate.outputs[0], mix.inputs[0])
        tree.links.new(mix.outputs[0], target)
    return gate.inputs[1]


def lights():
    groups = {}
    info = {}
    SCENE.frame_set(16)
    SCENE.render.use_compositing = True
    SCENE.render.film_transparent = False
    for o in sorted(PROPS.all_objects, key=lambda obj: obj.name):
        name = o.name
        key = ("pilot" if "pilot" in name else "vents" if "slit" in name else
               "lens" if "pupil" in name else "beam")
        groups.setdefault(key, []).append(o)
        o.animation_data_clear()
        o.hide_render = True
        points = [o.matrix_world @ v.co for v in o.data.vertices]
        rows = []
        for p in points:
            q = world_to_camera_view(SCENE, SCENE.camera, p)
            rows.append([1920*q.x, 1080*(1-q.y), p.x-p.y])
        info.setdefault(key, []).extend(rows)
    (TMP/"geometry.json").write_text(json.dumps(dict(
        projected=info, corners=json.loads(SCENE["A03_face_TL_TR_BR_BL_stage_px"]))), encoding="utf-8")
    capture("off", LIGHT)
    for key in ("pilot", "vents", "lens"):
        for o in groups[key]:
            o.hide_render = False
        capture(key, LIGHT)
    gates = []
    for o in groups["beam"]:
        o.hide_render = False
        gates.append(depth_gate(o.data.materials[0], "shaft" in o.name))
    for i, end in enumerate((1.35, 2.05, 4.0)):
        for gate in gates:
            gate.default_value = end
        capture(f"beam{i}", LIGHT)


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    configure()
    {"surfaces": surfaces, "lights": lights}[sys.argv[sys.argv.index("--")+2]]()
