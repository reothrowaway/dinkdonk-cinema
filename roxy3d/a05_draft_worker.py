"""Route the two draft timelines through one guarded, draft-only RunPod queue."""
import fcntl
import importlib.util
import json
import os
import sys
from functools import lru_cache
from pathlib import Path


ROOT = Path(__file__).resolve().parent
assert os.environ.get('FLY_MODE') == 'draft'
MAKE_PROBE = False


@lru_cache(None)
def module(room):
    folder = ROOT / room
    sys.path.insert(0, str(folder))
    spec = importlib.util.spec_from_file_location('a05_' + room, folder / 'render67.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.path.remove(str(folder))
    return mod


def sha(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@lru_cache(None)
def signature(part, mode):
    return sha(ROOT / 'bundle-manifest.json') + part + mode


def atomic_json(path, value):
    path = Path(path)
    temp = path.with_suffix('.partial')
    temp.write_text(json.dumps(value) + '\n')
    temp.replace(path)


class Renderer:
    def __init__(self, part, out, smoke=False, mode='draft'):
        assert not smoke and mode == 'draft'
        self.part, self.out = part, out
        self.engine = None
        self.scene = None

    def setup(self, scene):
        room = 'shots' if scene == 'film' else 'fly'
        part = 'A' if scene == 'film' else scene
        mod = module(room)
        # A CPU reference and an OptiX reference are not interchangeable at
        # the worker's block tolerance. Seed once for this immutable queue.
        refs = Path(os.environ['MULTI_ROOT']) / 'references'
        refs.mkdir(exist_ok=True)
        shared = refs / (scene + '.npz')
        mod.PROBE_PATH = mod.ROOT / f'probe-{scene}-{os.getpid()}.npz'
        with (refs / (scene + '.lock')).open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not shared.is_file():
                mod.MAKE_PROBE = True
                try:
                    mod.Renderer(part, self.out, mode='draft')
                finally:
                    mod.MAKE_PROBE = False
                pending = shared.with_suffix('.partial')
                pending.write_bytes(mod.PROBE_PATH.read_bytes())
                pending.replace(shared)
            mod.PROBE_PATH.write_bytes(shared.read_bytes())
        self.engine = mod.Renderer(part, self.out, mode='draft')
        if scene == 'film':
            self.engine.opaque_frames.update((241, 242, 401, 542, 543, 873))
        self.scene = scene

    def render(self, frame):
        g = frame + (1100 if self.part == 'B' else 0)
        scene = self.part if g <= 1600 else 'film'
        if scene != self.scene:
            self.setup(scene)
        local = g - 1600 if scene == 'film' else frame
        if scene == 'A':
            self.engine.opaque_depth = local <= 89
        # 15 fps selects odd global frames. Include the exact hold at the T2
        # boundary and retain its shot-frame identity in the frame receipt.
        if scene == 'film':
            local = {243: 242, 541: 542}.get(local, local)
        receipt = self.engine.render(local, f'{g:05d}')
        receipt['source_global_frame'] = receipt['global_frame']
        receipt['global_frame'] = g
        receipt['signature'] = signature(self.part, 'draft')
        atomic_json(self.out / f'{g:05d}.json', receipt)
