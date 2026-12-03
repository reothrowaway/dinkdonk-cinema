import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2] / "roxy3d"
SOURCE = ROOT / "out10t"
DEST = ROOT / "out10tbake"
# CSS clips between the two pictures, independent opacities, or optional art replacements.
EXCLUDE = {"partition_left", "restroom_closet_wall", "restroom_side_wall",
           "glass_left", "glass_right", "entrance_neon", "bridge_board"}

def write_json(name, data):
    (DEST / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")

def build(check=False):
    if not check:
        DEST.mkdir(exist_ok=True)
    pairs = {}
    files = []
    for obj in json.loads((SOURCE / "manifest.json").read_bytes())["occluders"]:
        slices = obj.get("depth_slices")
        if not slices or obj["name"] in EXCLUDE:
            continue
        first = slices[0]
        assert first["z_index"] == min(s["z_index"] for s in slices)
        assert not any(s.get("anim") or s.get("blend", "source-over") != "source-over" for s in [obj, first])
        for scale, key in [(1, "file"), (2, "file_2x")]:
            base = Image.open(SOURCE / obj[key]).convert("RGBA")
            face = Image.open(SOURCE / first[key]).convert("RGBA")
            dx, dy = (first["x"]-obj["x"])*scale, (first["y"]-obj["y"])*scale
            assert base.size == (obj["w"]*scale, obj["h"]*scale)
            assert face.size == (first["w"]*scale, first["h"]*scale)
            assert dx >= 0 and dy >= 0 and dx+face.width <= base.width and dy+face.height <= base.height
            base.alpha_composite(face, (dx, dy))
            target = DEST / obj[key]
            if check:
                with Image.open(target) as baked:
                    assert baked.size == base.size and baked.convert("RGBA").tobytes() == base.tobytes(), target
            else:
                base.save(target)
            files.append(target)
        pairs[obj["file"]] = first["file"]
    manifest = {"pairs":pairs}
    if check:
        assert json.loads((DEST / "manifest.json").read_bytes()) == manifest
    else:
        write_json("manifest.json", manifest)
    files.append(DEST / "manifest.json")
    checksums = [{"file":p.name,"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)]
    if check:
        assert checksums == json.loads((DEST / "checksums.json").read_bytes())
    else:
        write_json("checksums.json", checksums)
    print(len(pairs), "equal-depth pairs;", sum(p.stat().st_size for p in files), "bytes")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build or verify both densities of the staged lobby bake.")
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
