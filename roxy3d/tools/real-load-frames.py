"""Verify the recording at the auditorium screen and measure output changes around each cut."""
import argparse
import io
import json
import pathlib
import subprocess

from PIL import Image, ImageChops, ImageStat


def decode(exe, video, seconds, *options):
    args = [exe, "-hide_banner", "-loglevel", "error", "-ss", f"{seconds:.3f}",
            "-i", str(video), "-an", "-sn", *options, "-threads", "1", "pipe:1"]
    return subprocess.check_output(args)


def mean_change(a, b):
    return ImageStat.Stat(ImageChops.difference(a, b)).mean[0]


def cut(exe, video, r):
    # Keep the original 60-Hz timestamps. Gray 240x135 is sufficient for a scene change.
    raw = decode(exe, video, max(0, r["cut0"]["recMs"]/1000 - 0.5), "-t", "3",
                 "-vf", "scale=240:135", "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo")
    size = 240 * 135
    frames = [Image.frombytes("L", (240, 135), raw[i:i+size]) for i in range(0, len(raw)-size+1, size)]
    changes = [mean_change(a, b) for a, b in zip(frames, frames[1:])]
    # Compare against an image just before the request. Find first decisive scene change.
    ref = frames[20]
    switch = next((i for i in range(23, min(100, len(frames)))
                   if mean_change(ref, frames[i]) >= 10), None)
    if switch is None:
        return {"detected": False}
    repeat = longest = 0
    for delta in changes[switch:switch+120]:
        repeat = repeat + 1 if delta < 0.20 else 0
        longest = max(longest, repeat)
    return {"detected": True, "switchMs": round((switch/60-0.5)*1000),
            "longestNearDuplicateMs": round((longest+1)*1000/60)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=pathlib.Path)
    parser.add_argument("label")
    parser.add_argument("ffmpeg", nargs="?", help="FFmpeg executable, defaults to ffmpeg-a15.exe in the capture directory")
    args = parser.parse_args()
    if not args.ffmpeg:
        args.ffmpeg = str(args.directory / "ffmpeg-a15.exe")
    data = json.loads((args.directory / (args.label+".json")).read_text())
    paths = {pathlib.Path(row["path"]) for line in (args.directory / "recordings.jsonl").read_text().splitlines()
             if (row := json.loads(line))["label"] == args.label}
    if len(paths) != 1:
        raise ValueError("Expected one recording from OBS for this leg")
    video = paths.pop()
    r = data["rooms"]["auditorium"]
    x, y, w, h = r["screen"]
    if min(w, h) <= 0:
        raise ValueError("Missing screen geometry")
    # The central 25% of the projected bounding box sits inside its quadrilateral.
    crop = tuple(round(v*.75) for v in (x+.375*w, y+.375*h, x+.625*w, y+.625*h))
    crops = []
    sheet = Image.new("RGB", (960, 270))
    for i, offset in enumerate((5, 9)):
        t = r["steps"][0]["stats"]["recMs"]/1000 + offset
        frame = Image.open(io.BytesIO(decode(args.ffmpeg, video, t, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png"))).convert("RGB")
        if frame.size != (1920, 1080):
            raise ValueError("Unexpected output dimensions")
        crops.append(frame.crop(crop).convert("L"))
        sheet.paste(frame.resize((480, 270)), (480*i, 0))
    sheet.save(args.directory / (args.label+"-film.jpg"))
    if data["mode"] in ("30", "60"):
        framing = Image.new("RGB", (960, 540))
        for i, step in enumerate(("settled wide", "zoom 2.6 follow #1", "lights down", "lights up + zoom follow")):
            sample = next(s for s in r["steps"] if s["name"] == step)
            t = sample["stats"]["recMs"]/1000 + 3
            image = decode(args.ffmpeg, video, t, "-frames:v", "1", "-vf", "scale=480:270",
                           "-f", "image2pipe", "-vcodec", "png")
            framing.paste(Image.open(io.BytesIO(image)).convert("RGB"), (480*(i%2), 270*(i//2)))
        framing.save(args.directory / (args.label+"-framing.jpg"))
    evidence = {"filmCrop": crop, "filmLumaMeans": [round(ImageStat.Stat(c).mean[0], 2) for c in crops],
                "filmChange": round(mean_change(*crops), 2),
                "cuts": {room: cut(args.ffmpeg, video, rr) for room, rr in data["rooms"].items()}}
    (args.directory / (args.label+"-pixels.json")).write_text(json.dumps(evidence))
    print(args.label, json.dumps(evidence))


if __name__ == "__main__":
    main()
