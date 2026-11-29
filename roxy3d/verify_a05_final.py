"""Check full decodes and player coordinates against the live transition packs."""
import json
import math
import re
import subprocess

from PIL import Image


def load(path):
    return json.loads(path.read_bytes())


def decode(ffmpeg, path, count):
    result = subprocess.run(
        [ffmpeg, '-hide_banner', '-nostats', '-xerror', '-progress', 'pipe:1',
         '-i', path, '-map', '0:v:0', '-fps_mode', 'passthrough', '-f', 'null', '-'],
        capture_output=True, text=True, check=True)
    stream = next(s for s in result.stderr.splitlines() if 'Video:' in s)
    assert 'Video: vp9' in stream and '1920x1620' in stream and '30 fps' in stream, stream
    frames = re.findall(r'^frame=(\d+)$', result.stdout, re.MULTILINE)
    assert frames and int(frames[-1]) == count and 'progress=end' in result.stdout, path
    return {'frames': count, 'fps': 30, 'size': [1920, 1620], 'bytes': path.stat().st_size}


def verify(ffmpeg, folder, live, receipts, shots):
    sequences = [('T1', 241), ('T2', 301), ('T3', 331)] if shots else [('transition', 1600)]
    result = {}
    offset = 0
    for stem, count in sequences:
        name = stem + '-camera.json'
        current, previous = load(folder / name), load(live / name)
        assert current.keys() == previous.keys(), name
        assert {k: v for k, v in current.items() if k != 'cam'} == {
            k: v for k, v in previous.items() if k != 'cam'}, name
        assert len(current['cam']) == len(previous['cam']) == current['frames'] == count
        for i, (actual, original) in enumerate(zip(current['cam'], previous['cam'])):
            # The color camera is fixed. The depth tiles have per-frame ranges
            # measured from the new geometry and must use their own receipts.
            assert actual.keys() == original.keys()
            assert all(actual[k] == original[k] for k in actual if k not in ('near', 'far')), (name, i)
            depth = receipts[offset + i]['depth']
            assert 0 < actual['near'] == depth['near'] < actual['far'] == depth['far']
            assert math.isfinite(actual['far'])
        offset += count
        result[stem] = decode(ffmpeg, folder / (stem + '.webm'), count)
        if shots:
            corners = stem.lower() + '_screen_corners.json'
            assert (folder / corners).read_bytes() == (live / corners).read_bytes(), corners
    if shots:
        a, b = load(folder / 'hold_t2_camera.json'), load(live / 'hold_t2_camera.json')
        assert a.keys() == b.keys() and all(a[k] == b[k] for k in a if k not in ('near', 'far'))
        hold = load(folder / 'hold_t2.json')
        assert all(a[k] == hold['depth'][k] for k in ('near', 'far'))
        assert hold['global_frame'] == 542 and hold['screen_corners_1x'] == a['screen_corners_1x']
        for name, size in [('hold_t2.png', (1920, 1080)), ('hold_t2@2x.png', (3840, 2160)),
                           ('hold_t2_depth_tiles.png', (1920, 540))]:
            with Image.open(folder / name) as im:
                im.load()
                assert im.size == size, (name, im.size)
    return result
