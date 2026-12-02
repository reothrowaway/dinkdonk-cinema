"""Check moving film at the measured screen corners in a real-load MP4. Images stay local."""
import argparse
import io
import json
import pathlib
from itertools import groupby
from runpy import run_path
from statistics import correlation

from PIL import Image, ImageChops, ImageDraw, ImageStat

decode = run_path(str(pathlib.Path(__file__).with_name("real-load-frames.py")))["decode"]


def decode_frame(exe, video, seconds):
    raw = decode(exe, video, seconds, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png")
    image = Image.open(io.BytesIO(raw)).convert("RGB")
    if image.size != (1920, 1080):
        raise ValueError(f"Unexpected recording dimensions {image.size}")
    return image


def screen_patch(image, quad):
    # PIL samples TL, BL, BR, TR. Use the same interior on both shots even if the camera moves.
    corners = tuple(coord for i in [0, 3, 2, 1] for coord in quad[i])
    size = (300, 180)
    sample = image.transform(size, Image.Transform.QUAD, corners, Image.Resampling.BILINEAR)
    visible = Image.new("L", image.size, 255).transform(size, Image.Transform.QUAD, corners)
    interior = (30, 18, 270, 162)
    return sample.crop(interior), visible.crop(interior)


def compare_pair(exe, video, pair):
    images = [decode_frame(exe, video, item["recMs"] / 1000) for item in pair]
    patches, masks = zip(*(screen_patch(im, item["quad"]) for im, item in zip(images, pair)))
    shared = ImageChops.darker(*masks)
    fraction = ImageStat.Stat(shared).mean[0] / 255
    change = None
    if fraction:
        delta = ImageChops.difference(*(p.convert("L") for p in patches))
        change = round(ImageStat.Stat(delta, shared).mean[0], 2)
    return {"visibleFraction": round(fraction, 3), "meanLumaChange": change,
            "recMs": [p["recMs"] for p in pair]}, images[0], patches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=pathlib.Path)
    parser.add_argument("label")
    parser.add_argument("ffmpeg")
    args = parser.parse_args()
    dest, label = args.directory, args.label
    data = json.loads((dest / (label + ".json")).read_text())
    paths = {pathlib.Path(row["path"]) for line in (dest / "recordings.jsonl").read_text().splitlines()
             if (row := json.loads(line))["label"] == label}
    if len(paths) != 1:
        raise ValueError("Expected one recording")
    video = paths.pop()
    results = {}
    for name, items in groupby(data["rooms"]["auditorium"]["filmSamples"], key=lambda s: s["name"]):
        pair = list(items)
        if len(pair) != 2:
            raise ValueError("Expected two timestamped screen quads for " + name)
        results[name] = compare_pair(args.ffmpeg, video, pair)
    # A follow can frame a patron entirely away from the screen. Choose by visible area alone.
    close = max((name for name in results if name.startswith("zoom")),
                key=lambda name: results[name][0]["visibleFraction"])
    sheet = Image.new("RGB", (978, 5 * 294), "#151515")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(["settled wide", close, "lights down", "lights up"]):
        metric, scene, patches = results[name]
        scene.save(dest / f"{label}-proof-{i}.jpg", quality=94)
        y = 294 * i
        draw.text((8, y+4), f"{label} | {name} | shared screen interior {metric['visibleFraction']:.0%}"
                  f" | mean luma change {metric['meanLumaChange']}", fill="white")
        sheet.paste(scene.resize((480, 270), Image.Resampling.LANCZOS), (0, y+23))
        for j, patch in enumerate(patches):
            sheet.paste(patch, (486 + 246*j, y + 70))
    lobby = data["rooms"]["lobby"]
    for j, (name, seconds) in enumerate([("Lobby cut +1 s", lobby["cut0"]["recMs"]/1000 + 1),
                                        ("Lobby zoom", lobby["steps"][1]["stats"]["recMs"]/1000 + 3)]):
        scene = decode_frame(args.ffmpeg, video, seconds)
        draw.text((8 + j*488, 4*294 + 4), name, fill="white")
        sheet.paste(scene.resize((480, 270), Image.Resampling.LANCZOS), (j*488, 4*294 + 23))
    sheet.save(dest / (label + "-proof.jpg"), quality=92)
    summary = {k: v[0] for k, v in results.items()}
    # Independent end-of-scenario check. OBS captures the source just before the composed scene.
    # Both use a settled wide camera here. A cut in the movie between the requests can lower the score.
    source = Image.open(dest / (label + "-capture.jpg")).convert("L")
    program = Image.open(dest / (label + "-scene.jpg")).convert("L")
    scale = program.width / 1920
    wide_quad = data["rooms"]["auditorium"]["filmSamples"][0]["quad"]
    program_patch, _ = screen_patch(program, [[x*scale, y*scale] for x, y in wide_quad])
    source_patch = source.resize((300, 180), Image.Resampling.BILINEAR).crop((30, 18, 270, 162))
    a = source_patch.resize((60, 36)).tobytes()
    b = program_patch.resize((60, 36)).tobytes()
    summary["sourceToSceneLumaCorrelation"] = (
        round(correlation(a, b), 3) if max(a) > min(a) and max(b) > min(b) else None)
    (dest / (label + "-proof.json")).write_text(json.dumps(summary))
    print(label, close, json.dumps(summary))


if __name__ == "__main__":
    main()
