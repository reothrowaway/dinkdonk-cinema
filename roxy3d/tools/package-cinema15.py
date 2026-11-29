"""Assemble the native 4K production renders using draft 14's registered coverage.

The two rooms share geometry. A depth slice and each trimmed band take RGB from
the corresponding new beauty plate and alpha from their original coverage map.
Door sheets use the five rendered hinge poses and the original per-frame masks.
"""
import copy
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

from PIL import Image


ROXY = Path(__file__).resolve().parents[3] / 'standby' / 'roxy3d'
QA = ROXY / 'qa11'
RUN = ROXY / 'qa-night/moody-aud-28nov'


def production_path(name):
    result, count = re.subn(r'^draft1[34](?=[/_])', 'draft15', name)
    assert count == 1, name
    return result


def image(rel):
    with Image.open(QA / rel) as img:
        return img.copy()


def box(x, y, w, h, scale):
    return x*scale, y*scale, (x+w)*scale, (y+h)*scale


def save(img, rel):
    path = QA / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, compress_level=5)


def masked_plate(plate, part, scale, field):
    rel = part[field]
    mask = image(rel).getchannel('A')
    crop = plate.crop(box(*(part[k] for k in ('x', 'y', 'w', 'h')), scale))
    assert crop.size == mask.size, rel
    crop.putalpha(mask)
    part[field] = production_path(rel)
    save(crop, part[field])


def door_sheet(plate, door, state, scale, old):
    x,y,w,h = [door[k] for k in ('x', 'y', 'frame_width', 'frame_height')]
    poses = [plate.crop(box(x, y, w, h, scale))]
    for index in range(1, 6):
        with Image.open(RUN / f'draft15-{state}-pose{index}.png') as render:
            assert render.size == (2*w, 2*h)
            poses.append(render.convert('RGB').resize((w*scale,h*scale), Image.Resampling.BOX))
    alpha = image(old).getchannel('A')
    sheet = Image.new('RGBA', alpha.size)
    assert door['frames'] == 16 and door['columns'] == 4
    for index in range(door['frames']):
        sheet.paste(poses[min(index, 15-index, 5)], ((index%4)*w*scale, (index//4)*h*scale))
    sheet.putalpha(alpha)
    save(sheet, production_path(old))


def inventory(obj):
    if isinstance(obj, str):
        if obj.endswith('.png'):
            yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from inventory(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from inventory(value)


def main(stage):
    original = json.loads((QA / 'cinema_layout_14.json').read_bytes())
    # Keep spatial metadata and runtime art. Old draft audit inventories contain
    # thousands of unrelated image names which the package collector also walks.
    layout = {k: original[k] for k in ('camera','room','rows','row_pairs','total_seats',
              'aisles','stairs','screen','walk_route','tunnel','rails_kept')}
    layout['corridor'] = {k: v for k, v in original['corridor'].items()
                          if k not in ('brief','art','depth','lights_down')}
    p = layout['page_layers'] = copy.deepcopy(original['page_layers'])
    p['baked_house_lights'] = True
    door = p['entrance_door']
    for state, art in [('up',p), ('down',p['dim'])]:
        suffix = '_dim' if state == 'down' else ''
        art['image'] = f'cinema_draft_15{suffix}.png'
        art['image_2x'] = f'cinema_draft_15{suffix}@2x.png'
        full = image(art['image_2x']).convert('RGB')
        assert full.size == (3840,2160)
        small = full.resize((1920,1080),Image.Resampling.BOX)
        if stage != 'doors':
            save(small,art['image'])
        for scale, field, plate in [(1,'file',small),(2,'file_2x',full)]:
            for layer in art['slices']:
                for part in (layer, *layer['pieces']):
                    if stage == 'doors':
                        part[field] = production_path(part[field])
                    else:
                        masked_plate(plate, part, scale, field)
            if stage == 'depth':
                continue
            if state == 'up':
                moving, move_field = door, field
                cutout, mask_field = door['static_slice_cutout'], field
            else:
                moving, move_field = art, 'door_'+field
                cutout, mask_field = art, 'door_static_cutout_'+field
            old = moving[move_field]
            door_sheet(plate, door, state, scale, old)
            moving[move_field] = production_path(old)
            old = cutout[mask_field]
            cutout[mask_field] = production_path(old)
            shutil.copyfile(QA/old, QA/cutout[mask_field])
        print('Packed',state,stage,flush=True)
    if stage == 'depth':
        return
    for key in ('slices_dir','slices_dir_2x'):
        p['dim'][key] = 'draft15_dim/slices'
    layout_name = 'cinema_layout_15.json'
    (QA/layout_name).write_text(json.dumps(layout,indent=2)+'\n', encoding='utf-8', newline='\n')
    files = sorted({layout_name,*inventory(p)})
    assert all(re.match(r'^(cinema_(draft|layout)_15|draft15[/_])', name) for name in files)
    hashes = {}
    for name in files:
        with (QA/name).open('rb') as f:
            hashes[name] = hashlib.file_digest(f,'sha256').hexdigest()
    checksum = QA/'draft15-checksums.json'
    checksum.write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8',newline='\n')
    for name, digest in json.loads(checksum.read_bytes()).items():
        with (QA/name).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest() == digest, name
    print('Verified',len(files),'SHA-256 entries',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', nargs='?', default='all', choices=('all','depth','doors'),
                        help='Run depth while the doors render, then doors to finish the pack.')
    main(parser.parse_args().stage)
