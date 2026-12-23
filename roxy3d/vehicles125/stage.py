"""python roxy3d/vehicles125/stage.py <folder build.py wrote> : puts vehicles.glb into the 3D pack under its hash, and into the loader and the manifest"""
import hashlib, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
data = (pathlib.Path(sys.argv[1]) / 'vehicles.glb').read_bytes()
sha = hashlib.sha256(data).hexdigest()
rel = f'roxy3d/three/vehicles125/vehicles-{sha[:12]}.glb'
(root / rel).parent.mkdir(exist_ok=True)
for old in (root / rel).parent.glob('vehicles-*.glb'):
    old.unlink()
(root / rel).write_bytes(data)
p = root / 'shared/three-model.js'
s, n = re.subn(r'vehicles125/vehicles-[0-9a-f]+\.glb', rel[len('roxy3d/three/'):], p.read_bytes().decode('utf8'))
assert n == 1
p.write_bytes(s.encode('utf8'))
p = root / 'package/three-v1.sha256'
lines = [l for l in p.read_bytes().decode('utf8').splitlines() if l and 'lobby/extras.glb' not in l and 'vehicles125/' not in l]   # the old cars and bus are replaced
lines.append(f'{sha}  {rel}')
lines.sort(key=lambda l: l[66:])
p.write_bytes(('\n'.join(lines) + '\n').encode('utf8'))
print(rel, len(data), len(lines), 'files')
