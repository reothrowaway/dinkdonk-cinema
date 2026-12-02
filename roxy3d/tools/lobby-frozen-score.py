"""Score the same-frame --compare-surface capture with the job 12 RGB metric."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


root = Path(sys.argv[1])
scores = {}
sheet = Image.new("RGB", (4 * 400, 2 * 250))
draw = ImageDraw.Draw(sheet)
for row, view in enumerate(("wide", "close")):
    labels = ("all-dom", "all-aa", "reference-gl", "candidate-gl")
    images = [Image.open(root / f"{view}-{name}.png").convert("RGB") for name in labels]
    reference = np.asarray(images[0], dtype=np.int16)
    scores[view] = {}
    for column, (name, image) in enumerate(zip(labels, images)):
        rgb = np.asarray(image, dtype=np.int16)
        delta = np.max(np.abs(reference - rgb), axis=2)
        scores[view][name] = float(100 * np.mean(delta > 8))
        sheet.paste(image.resize((400, 225), Image.Resampling.LANCZOS), (400 * column, 250 * row))
        draw.text((400 * column + 5, 250 * row + 229), f"{view} {name}  {scores[view][name]:.3f}%", fill="white")
sheet.save(root / "comparison.jpg", quality=91)
(root / "scores.json").write_text(json.dumps(scores, indent=2) + "\n", encoding="utf-8")
print(json.dumps(scores, indent=2))
