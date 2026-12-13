"""Job 30. Background Blender on xmas_doors30b.blend, -- poses, -- off or -- full.
One native exposure per distinct position. The archived rendering helpers
and metadata live in xmasdoors30/work. Never save the input scene.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy

ART = Path(__file__).resolve().parent
WORK = ART / "xmasdoors30" / "work"
OUT = WORK / "native03"
sys.path.insert(0, str(WORK))
from winter_render26 import Circuits, capture, pose, setup

SC = bpy.context.scene
SOURCE = "fb9feb1018f44b22fdeb5b1e509c6782a71921696d86c4da1a1fdbe4fdc175a4"
DOORS = json.loads((WORK / "manifest-input.json").read_bytes())["door_anims"]


def expose(d, label):
    name = d["id"] + "-" + label
    marker = OUT / (name + ".json")
    # Constant borders keep the same ray sampling around each moving leaf.
    x = round(900 + 60*d["at"])
    y = round(350 + 30*d["at"])
    rect = (x-90, y-164, 174, 204)
    file = OUT / (name + ".png")
    if marker.exists() and file.exists():
        record = json.loads(marker.read_bytes())
        if (record["sha256"] == hashlib.sha256(file.read_bytes()).hexdigest()
                and record["rect"] == list(rect) and record["scene"] == SOURCE):
            return
    if (WORK / "pause03").exists():
        raise RuntimeError("Paused between exposures")
    seconds = capture(SC, name, OUT, 3840, 256, rect)
    record = dict(scene=SOURCE, rect=rect, seconds=seconds,
                  sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    marker.write_text(json.dumps(record, indent=2), encoding="utf-8")


def trim_matte():
    # First-hit coverage for the low wall cord. It has to pass in front
    # of page posters. The paint behind it belongs to the closed plate.
    for obj in SC.objects:
        if obj.type in {"MESH", "CURVE", "FONT", "SURFACE", "VOLUME"}:
            obj.pass_index = int(obj.name.startswith("rear fascia holiday mini lights.001")
                                 or " low tie " in obj.name
                                 or obj.name in ("individual warm miniature bulb lenses",
                                                 "individually mounted Christmas glass on garlands"))
    mat = bpy.data.materials.new("Wall trim coverage")
    mat.use_nodes = True
    nt = mat.node_tree
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(nt.nodes.new("ShaderNodeObjectInfo").outputs["Object Index"], emit.inputs[0])
    nt.links.new(emit.outputs[0], nt.nodes["Material Output"].inputs[0])
    SC.view_layers[0].material_override = mat
    SC.render.use_compositing = SC.render.use_sequencer = False
    SC.view_settings.view_transform = "Raw"
    SC.view_settings.look = "None"
    SC.view_settings.exposure = SC.render.dither_intensity = 0
    SC.world = bpy.data.worlds.new("Black for trim")
    SC.world.color = (0, 0, 0)
    SC.cycles.max_bounces = 0
    capture(SC, "trim", OUT, 3840, 16, (1098, 330, 558, 396), denoise=False)


def main():
    mode = sys.argv[-1]
    assert mode in ("poses", "off", "full")
    assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == SOURCE
    OUT.mkdir(exist_ok=True)
    print("Device", setup(SC), flush=True)
    circuit = Circuits(SC, json.loads((WORK/"production.json").read_bytes())["brief104"])
    circuit.set(0)
    if mode == "full":
        # Match draft 02's still visibility. In particular, keep the soldiers
        # in front of the cord where it passes the first two openings.
        for obj in SC.objects:
            group = obj.get("cloud_group")
            if group in ("09_deer", "09_santa", "09_snowman", "09_icicle"):
                obj.hide_render = False
            if group == "09_train" and obj.name.startswith("09c | train "):
                obj.hide_render = False
            if group in ("xmas_tree", "corridor_standee_1", "corridor_standee_2", "xmas_festoon"):
                obj.visible_camera = True
        for d in DOORS:
            expose(d, "full")
        return
    if mode == "off":
        circuit.set(0, True)
        circuit.dark_room_controls(json.loads((WORK/"street-plan.json").read_bytes())["brief96"]["items"])
        for d in DOORS:
            expose(d, "off")
        trim_matte()
        return
    for o in SC.objects:
        if o.get("cloud_group") == "xmas_festoon":
            o.hide_render = True
    for d in DOORS:
        group = [o for o in SC.objects if o.get("anim_id") == d["id"]]
        rings = [o for o in SC.objects if o.parent in group and "whole wreath" in o.name]
        assert len(rings) == 2 and rings[0].parent != rings[1].parent
        for k in range(6):
            pose(group, .5-.5*math.cos(math.pi*k/5))
            expose(d, str(k))
        pose(group, 0)


if __name__ == "__main__":
    main()
