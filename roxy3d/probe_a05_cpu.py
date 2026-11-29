"""Build independent 320x180 lighting references without initializing a GPU."""
import os
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root, name = sys.argv[sys.argv.index('--')+1:]
root = Path(root).resolve()
fly = name in ('A','B')
folder = root/('fly/v11' if fly else 'aud111')
logs = root/'qa-night/videos-29nov'
os.environ['B97_MAKE_PROBE' if fly else 'B101_MAKE_PROBE'] = '1'
sys.path.insert(0,str(folder))
import render67


def cpu(scene):
    scene.cycles.device = 'CPU'
    scene.render.compositor_device = 'CPU'
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    return ['CPU, two threads']


class Reference(render67.Renderer):
    def shoot(self, stem, kind, want_color):
        assert kind == 'probe' and self.sc.cycles.device == 'CPU'
        result = super().shoot(stem, kind, want_color)
        shutil.copyfile(result[1], logs/f'cpu-reference-{name}.png')
        return result


render67.gpu = cpu
Reference(name if fly else 'A', logs/'cpu-probes', mode='final')
