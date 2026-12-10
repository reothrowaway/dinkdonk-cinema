"""Screen 1 door sheet, revision 2 (Claude): main's sheet with the poses re-rendered by render-door-claude.py patched in
wherever they differ from the original renders (door/original-NN.png). Closed endpoints stay transparent."""
from pathlib import Path
import hashlib, json
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = HERE / "staged-claude" / "out10x9" / "doors"
OUT.mkdir(parents=True, exist_ok=True)
report = {}

def rgb(path, size):
    with Image.open(path) as im:
        if im.size != size:
            assert im.size == (2 * size[0], 2 * size[1]), (path, im.size)
            im = im.resize(size, Image.Resampling.LANCZOS)
        return np.array(im.convert("RGB"))

for scale in (1, 2):
    suffix = "@2x" if scale == 2 else ""
    w, h = 115 * scale, 181 * scale
    with Image.open(HERE / "main-sheets" / f"screen_1{suffix}.png") as im:
        original = np.array(im.convert("RGBA"))
    assert original.shape == (4 * h, 4 * w, 4)
    patch = original.copy()
    closed = np.abs(rgb(HERE / "door" / "original-00.png", (w, h)).astype(np.int16) - rgb(HERE / "door-claude" / "closed-check.png", (w, h))).max(2)
    corrected = {}
    for frame in range(1, 6):
        before = rgb(HERE / "door" / f"original-{frame:02}.png", (w, h))
        after = rgb(HERE / "door-claude" / f"updated-{frame:02}.png", (w, h))
        delta = np.abs(before.astype(np.int16) - after).max(axis=2)
        mask = np.array(Image.fromarray(np.uint8(delta > 3) * 255).filter(ImageFilter.MaxFilter(2 * scale + 1))) > 0
        corrected[frame] = (after, mask)
    counts = []
    for i in range(16):
        frame = min(i, 15 - i, 5)
        if frame == 0:
            counts.append(0); continue
        col, row = i % 4, i // 4
        cell = patch[row * h:(row + 1) * h, col * w:(col + 1) * w]
        after, mask = corrected[frame]
        cell[mask, :3] = after[mask]
        cell[mask, 3] = 255
        counts.append(int(mask.sum()))
    assert counts == counts[::-1]
    assert not patch[:h, :w, 3].any(), "closed endpoint must stay transparent"
    path = OUT / f"screen_1{suffix}.png"
    Image.fromarray(patch).save(path)
    with Image.open(path) as im: assert np.array_equal(np.array(im.convert("RGBA")), patch)
    report[f"doors/screen_1{suffix}.png"] = dict(patched_pixels_by_frame=counts,
        closed_render_vs_original=dict(max=int(closed.max()), p99=float(np.percentile(closed, 99)), over_8=int((closed > 8).sum()), pixels=int(closed.size)),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(), size=path.stat().st_size)
(HERE / "patch-report-door-claude.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=1))
