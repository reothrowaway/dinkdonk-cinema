"""Encode the full-length H.264 drafts and assemble a sheet of their cut frames."""
import argparse
import bisect
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True
cli = argparse.ArgumentParser()
cli.add_argument('root', type=Path)
args = cli.parse_args()
root = args.root.resolve()
fly, aud = root / 'fly/v11', root / 'aud111'
logs = root / 'qa-night/videos-29nov'
result = fly / 'cloud-drafts/flythrough67-draft'
ffmpeg = next((root / 'qa-night/page-filters-28nov/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
receipts = json.loads((result / 'frames.json').read_bytes())['frames']
assert [r['global_frame'] for r in receipts] == list(range(1, 2474, 2))
assert all(r['probe']['passed'] for r in receipts)
report = {}


def encode(path, rows, count):
    poses = [r['source_global_frame'] for r in rows]
    inputs = [result / 'frames' / ('%05d.png' % r['global_frame']) for r in rows]
    pending = path.with_name(path.stem + '.partial.mp4')
    cmd = [str(ffmpeg), '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30',
           '-vcodec', 'png', '-i', 'pipe:0', '-an', '-c:v', 'libx264', '-threads', '3',
           '-pix_fmt', 'yuv420p', '-crf', '20', '-maxrate', '2800k', '-bufsize', '5000k',
           '-movflags', '+faststart', str(pending)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as worker:
        for f in range(1, count + 1):
            worker.stdin.write(inputs[bisect.bisect_right(poses, f) - 1].read_bytes())
        worker.stdin.close()
        if worker.wait():
            raise RuntimeError(f'Encoding failed for {path}')
    assert pending.stat().st_size < 25_000_000
    pending.replace(path)


def decode(path, count, cuts):
    saved = {}
    frame_bytes = 960 * 540 * 3
    cmd = [str(ffmpeg), '-v', 'error', '-xerror', '-i', str(path),
           '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as worker:
        for i in range(1, count + 1):
            pixels = worker.stdout.read(frame_bytes)
            if len(pixels) != frame_bytes:
                raise ValueError(f'{path.name} ended before frame {i} was complete')
            if i in cuts:
                saved[i] = Image.frombytes('RGB', (960, 540), pixels)
        if worker.stdout.read(1) or worker.wait() != 0:
            raise ValueError(f'{path.name} did not decode to exactly {count} frames')
    report[path.name] = {'codec': 'H.264', 'frames': count, 'fps': 30,
                         'seconds': round(count / 30, 6), 'bytes': path.stat().st_size}
    return saved


fly_video = fly / 'flythrough-draft01.mp4'
shot_video = aud / 'shots-draft01.mp4'
encode(fly_video, receipts[:800], 1600)
encode(shot_video, receipts[800:], 873)
fly_images = decode(fly_video, 1600, {1, 1600})
shot_images = decode(shot_video, 873, {1, 241, 242, 542, 543, 873})


def plate(path):
    with Image.open(path) as im:
        return im.convert('RGB').resize((960, 540), Image.Resampling.BOX)


def idle_lobby():
    # The closed poll roll is page furniture added after the Brief 104
    # master. Include it in the comparison, with the page's depth bands.
    base = Image.open(fly/'endpoints/first_final.png').convert('RGBA')
    blockers = []
    for pack, manifest in [('out10t','manifest.json'),('out10tm','marquee.json'),
                           ('out10tl','leader.json'),('out10tps','props.json')]:
        for layer in json.loads((root/pack/manifest).read_bytes())['render_layers']:
            if layer.get('blend','source-over') == 'source-over':
                blockers.append((root/pack/layer['file'], layer))
    poll = root/'out10tpoll'
    layers = json.loads((poll/'manifest.json').read_bytes())['render_layers']
    for item in sorted((v for v in layers if v['state']=='motion'), key=lambda v:v['z_index']):
        x,y,w,h = (item[k] for k in ('x','y','w','h'))
        with Image.open(poll/item['file']) as atlas:
            cell = atlas.convert('RGBA').crop((0,0,w,h))
        alpha = np.array(cell.getchannel('A'), dtype=float)
        for path, layer in blockers:
            if layer['z_index'] <= item['z_index']:
                continue
            x0,y0 = max(x,layer['x']), max(y,layer['y'])
            x1,y1 = min(x+w,layer['x']+layer['w']), min(y+h,layer['y']+layer['h'])
            if x1 <= x0 or y1 <= y0:
                continue
            with Image.open(path) as img:
                mask = img.convert('RGBA').getchannel('A').crop(
                    (x0-layer['x'], y0-layer['y'], x1-layer['x'], y1-layer['y']))
            alpha[y0-y:y1-y,x0-x:x1-x] *= 1-np.asarray(mask)/255
        cell.putalpha(Image.fromarray(np.rint(alpha).astype('uint8')))
        base.alpha_composite(cell,(x,y))
    return base.convert('RGB').resize((960,540), Image.Resampling.BOX)


green = Image.new('RGB', (960, 540), (0, 255, 0))
pairs = [
    ('Lobby to fly-through', fly_images[1], idle_lobby(), 'Moody lobby page, poll screen closed'),
    ('Fly-through to seating', fly_images[1600], plate(root / 'qa11/cinema_draft_15.png'), 'Draft 15, lights up'),
    ('Film to T1', shot_images[1], plate(aud / 'endpoints/t1_first_final.png'), 'Film framing, lights down'),
    ('T1 to fullscreen', shot_images[241], green, 'Fullscreen film key'),
    ('Fullscreen to T2', shot_images[242], green, 'Fullscreen film key'),
    ('T2 hold to T3', shot_images[542], shot_images[543], 'T3 start, same hold camera'),
    ('T3 to wide', shot_images[873], plate(root / 'qa11/cinema_draft_15_dim.png'), 'Draft 15, lights down'),
]
canvas = Image.new('RGB', (1024, 7 * 320), '#17171b')
draw = ImageDraw.Draw(canvas)
font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 19)
for i, (name, video, ref, caption) in enumerate(pairs):
    y = i * 320
    draw.text((8, y + 3), name, font=font, fill='white')
    draw.text((520, y + 3), caption, font=font, fill='white')
    for x, im in [(0, video), (512, ref)]:
        canvas.paste(im.resize((512, 288), Image.Resampling.LANCZOS), (x, y+30))
canvas.save(fly / 'cuts-draft01.jpg', quality=92)
report['cut_pairs'] = len(pairs)
(logs / 'draft-review.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
