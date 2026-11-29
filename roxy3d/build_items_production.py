"""Production exposures from the two approved, editable lobby scenes."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_items_b01 as b
import build_items_c01 as c
import build_items_c02 as revised

QA = c.ROOT / "qa-night/items-production-29nov"
QA.mkdir(exist_ok=True)


def render(mode):
    if mode in ("main", "alternate"):
        b.QA, b.SCENE = QA, b.OUT / "items_b03.blend"
        b.render(mode, samples=384, minimum=96, threshold=.008)
        return
    c.QA, c.SCENE = QA, revised.SCENE
    expose = c.expose

    def final_exposure(label, rect, scale, samples):
        expose(label, rect, scale, max(128, samples * 2), minimum=64, threshold=.009)

    c.expose = final_exposure
    c.render(mode, revised.isolate)


if __name__ == "__main__":
    render(sys.argv[-1])
