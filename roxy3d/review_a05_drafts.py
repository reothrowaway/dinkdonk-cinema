"""Encode verified cloud frames and compare the decoded H.264 cuts on the CPU."""
import argparse
import bisect
import json
import runpy
import subprocess
import sys
import tarfile
import tempfile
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
qa = runpy.run_path(str(root / 'aud101/qa101.py'))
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


def decode(path, count, cuts, segments):
    saved, metrics = {}, []
    cmd = [str(ffmpeg), '-v', 'error', '-i', str(path), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as worker:
        for i in range(1, count + 1):
            pixels = worker.stdout.read(960 * 540 * 3)
            assert len(pixels) == 960 * 540 * 3, (path, i)
            image = np.frombuffer(pixels, np.uint8).reshape(540, 960, 3)
            if i in cuts:
                saved[i] = Image.fromarray(image.copy())
            metrics.append(qa['measures'](image))
        assert not worker.stdout.read(1) and worker.wait() == 0
    for name, first, last in segments:
        rows = metrics[first-1:last]
        report[name] = {key: qa['jumps'](rows, key) for key in ['luma', 'luma_no_screen']}
    return saved


fly_video = fly / 'flythrough-draft01.mp4'
shot_video = aud / 'shots-draft01.mp4'
encode(fly_video, receipts[:800], 1600)
encode(shot_video, receipts[800:], 873)
fly_images = decode(fly_video, 1600, [1, 3, 1569, 1600], [('fly', 1, 1600)])
shot_images = decode(shot_video, 873, [1, 9, 241, 242, 542, 543, 867, 873],
                     [('T1', 1, 241), ('T2', 242, 542), ('T3', 543, 873)])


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
report['cuts'] = {}
for i, (name, video, ref, caption) in enumerate(pairs):
    y = i * 320
    draw.text((8, y + 3), name, font=font, fill='white')
    draw.text((520, y + 3), caption, font=font, fill='white')
    for x, im in [(0, video), (512, ref)]:
        canvas.paste(im.resize((512, 288), Image.Resampling.LANCZOS), (x, y+30))
    report['cuts'][name] = round(float(np.abs(np.asarray(video, float) - np.asarray(ref, float)).mean()), 3)
canvas.save(fly / 'cuts-draft01.jpg', quality=92)
for name, im, ref in [('fly depart frame 3', fly_images[3], pairs[0][2]),
                      ('fly arrival before hold', fly_images[1569], pairs[1][2]),
                      ('Film after opening blend', shot_images[9], pairs[2][2])]:
    report['cuts'][name] = round(float(np.abs(np.asarray(im,float) - np.asarray(ref,float)).mean()), 3)
for name, path in [('fly', fly_video), ('shots', shot_video)]:
    report[name + '_bytes'] = path.stat().st_size
report['worker_seconds'] = sum(r['total_seconds'] for r in receipts)
report['worker_devices'] = sorted({device for r in receipts for device in r['devices']})
report['opening_depth'] = [{k: r['depth'][k] for k in ['policy', 'near', 'far', 'valid_fraction', 'min_z', 'max_z']}
                           for r in receipts[:45]]
assert all('opaque' in r['policy'] and r['max_z'] - r['min_z'] > 1 for r in report['opening_depth'])
for name, original, candidate in [('fly', root/'fly/v10', fly), ('film', root/'aud101', aud)]:
    assert (original/'camera_path.json').read_bytes() == (candidate/'camera_path.json').read_bytes()
for name in ('campath', 'screenspeed'):
    command = [sys.executable, str(root/f'tools/qa-fly/{name}.py'), str(fly/'camera_path.json')]
    if name == 'campath':
        command.append(str(logs/'motion.npy'))
    output = subprocess.check_output(command, text=True)
    (logs / f'{name}.txt').write_text(output)
report['shot_motion'] = qa['campath']()
assert all(x['exit'] == 0 and x['port_rows_identical'] for x in report['shot_motion'].values())
report['opaque_screen_depth'] = {}
report['screen_corners'] = {}
shot_route = json.loads((aud / 'camera_path.json').read_bytes())
film_rows = {row['global_frame']: row for part in shot_route['parts'] for row in part['frames']}
corners = {c['global_frame']: c for stem in ('t1','t2','t3')
           for c in json.loads((aud / (stem+'_screen_corners.json')).read_bytes())['corners']}
for r in receipts[800:]:
    g = r['source_global_frame']
    c = corners[g]
    with Image.open(result / 'frames' / ('%05d.png' % r['global_frame'])) as im:
        rgb = np.array(im.convert('RGB'))
    poly = [[c[k][0]/2, c[k][1]/2] for k in qa['NAMES']]
    mask = qa['poly_mask'](poly, 960, 540)
    green = (rgb[...,1]>=250) & (rgb[...,0]<=6) & (rgb[...,2]<=6)
    excess = int((green & ~qa['grow'](mask, 2)).sum())
    # Seats can legitimately occlude the keyed plane. Record both sides.
    missing = int((qa['shrink'](mask,2) & ~green).sum())
    report['screen_corners'][g] = [excess, missing]
needed = {r['global_frame']:r for r in receipts[800:] if 'opaque' in r['depth']['policy']}
with tempfile.TemporaryDirectory(dir=logs) as scratch:
    tmp = Path(scratch) / 'sample.png'
    with tarfile.open(result/'depth_pngs.tar.gz', 'r|gz') as depths:
        for item in depths:
            if not item.name.startswith('depth/') or not item.name.endswith('.png'):
                continue
            r = needed.get(int(Path(item.name).stem))
            if not r:
                continue
            tmp.write_bytes(depths.extractfile(item).read())
            g = r['source_global_frame']
            report['opaque_screen_depth'][g] = qa['one_depth'](
                qa['decode16'](tmp), r['depth'], film_rows[g], r['shot'], g)
assert len(report['opaque_screen_depth']) == len(needed)
(logs / 'draft-review.json').write_text(json.dumps(report, indent=2))
print(json.dumps({k: report[k] for k in ['cuts','fly_bytes','shots_bytes','worker_seconds']}, indent=2))
