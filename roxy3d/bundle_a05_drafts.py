"""Seal one draft-only archive so both films share startup, watchdog and credit guard."""
import hashlib
import json
import sys
import tarfile
from pathlib import Path

sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve()
fly, shots = root / 'fly/v11', root / 'aud111'
out = fly / 'draft-bundle'
out.mkdir(exist_ok=True)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name, body):
    path = out / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding='utf-8', newline='\n')
    files[name] = path


files = {}
for room, folder, scenes, extra in [
    ('fly', fly, ['production_A.blend', 'production_B.blend'], ['bus_path.json', 'car_path.json']),
    ('shots', shots, ['aud111.blend'], ['t1_screen_corners.json', 't2_screen_corners.json', 't3_screen_corners.json'])
]:
    for name in [*scenes, *extra, 'compress_depth65.py', 'camera_path.json', 'probe_reference.npz', 'endpoints/provenance.json']:
        files[room + '/' + name] = folder / name
    plates = sorted((folder / 'endpoints').glob('*.png'))
    assert len(plates) == 6
    for p in plates:
        files[f'{room}/endpoints/{p.name}'] = p
    code = (folder / 'render67.py').read_text()
    assert code.count("ref_path=ROOT/'probe_reference.npz'") == 1
    code = code.replace("ref_path=ROOT/'probe_reference.npz'", 'ref_path=PROBE_PATH')
    code = code.replace("'samples':24,'min':8,'threshold':.05", "'samples':8,'min':4,'threshold':.07")
    write(room + '/render67.py', code)
for name in ['bus_path.json', 'car_path.json', 'mapping.json', 'README.md', 'run.sh', 'watchdog.sh']:
    files[name] = fly / name
files['render67.py'] = Path(__file__).with_name('a05_draft_worker.py')
write('camera_path.json', json.dumps({'total_frames': 2473, 'fly': [1, 1600], 'shots': [1601, 2473]}))
pipeline = (fly / 'pipeline.py').read_text()
anchor = "for name in ['camera_path.json','bus_path.json','car_path.json','mapping.json','README.md']:tar.add"
assert pipeline.count(anchor) == 1
pipeline = pipeline.replace(anchor, """for key in ('A','B','film'):
                ref = Path(os.environ['MULTI_ROOT'])/'references'/(key+'.npz')
                tar.add(ref,arcname=f'flythrough67-{QUALITY}/references/{key}.npz')
            """ + anchor)
write('pipeline.py', pipeline)
manifest = {name: sha(path) for name, path in files.items()}
write('bundle-manifest.json', json.dumps(manifest, indent=2) + '\n')
write('BUNDLE-SHA256SUMS', ''.join(f'{sha(path)}  {name}\n' for name, path in sorted(files.items())))
target = fly / 'a05-drafts.tar.gz'
pending = target.with_suffix('.partial')
with tarfile.open(pending, 'w:gz', compresslevel=3) as tar:
    for name, path in files.items():
        tar.add(path, arcname='bundle/' + name)
sys.path.insert(0, str(root / 'cloud'))
from multi import validate_archive
digest, total = validate_archive(pending)
assert total == 2473
pending.replace(target)
target.with_suffix('.gz.sha256').write_text(f'{digest}  {target.name}\n', newline='\n')
print('Verified', target.name, total, 'timeline frames', digest)
