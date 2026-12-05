"""Stage the tested controllers in the private job directory, from the worktree root."""
import subprocess
from pathlib import Path

previous = 'e8f1a75fa3a323041a25e329af5db67a7ee71d20'
source = Path(__file__).resolve().parent
root = source.parents[2]
out = root / 'roxy3d/qa-night/a24'
out.mkdir(parents=True, exist_ok=True)
inherited = ('services.ps1', 'open.ps1', 'close.ps1', 'close-qa.py', 'finish-closed-obs.ps1',
             'prepare.mjs', 'bridge.cjs', 'series.ps1', 'probe-vlc.ps1', 'real-start.ps1',
             'real-stop.ps1', 'chat-check.mjs')

def install(name, data):
    dest = out / name
    data = data.replace(b'\r\n', b'\n')
    if dest.exists():
        if dest.read_bytes().replace(b'\r\n', b'\n') != data:
            raise SystemExit(f'Existing {dest.name} differs. Preserve the active job directory.')
        return
    dest.write_bytes(data)

for name in inherited:
    if (source / name).is_file():
        continue
    data = subprocess.check_output(['git', 'show', previous+':roxy3d/tools/lobby-walker-rig/'+name], cwd=root)
    data = data.replace(b'A23', b'A24').replace(b'a23', b'a24').replace(b'job 23', b'job 24')
    if name == 'prepare.mjs':
        assert data.count(b'{wwc:0,w2d:1}') == 1
        data = data.replace(b'{wwc:0,w2d:1}', b'{keep:1}')
    install(name, data)
for file in sorted(source.iterdir()):
    if file.is_file() and file.name != 'materialize.py' and file.suffix in ('.mjs','.py','.ps1'):
        install(file.name, file.read_bytes())
print('Staged Job 24 tools in', out)
