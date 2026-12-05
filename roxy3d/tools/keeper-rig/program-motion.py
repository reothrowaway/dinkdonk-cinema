"""Measure visible changes in the first 12 program slots preserved at the native room edge."""
from pathlib import Path
import json

import numpy as np
from PIL import Image, ImageFilter

root = Path(__file__).resolve().parent
rows = []
for strip in sorted(root.glob('real*-??-*-cut-sequence.jpg')):
    tag = strip.name.removesuffix('-cut-sequence.jpg')
    if not (root/(tag+'.film.json')).is_file():
        continue
    decoded = json.loads((root/(tag+'.decoded.json')).read_bytes())
    # The strips retain the final three outgoing slots. For the two early recordings
    # below the original end-look detector marked a later filter change. The retained
    # strip was reviewed visually to identify the native cut from the auditorium.
    if decoded['betweenRooms'] and tag not in ('real30-03-B', 'real30-04-A'):
        continue
    with Image.open(strip) as sheet:
        def frame(slot):
            x = slot % 6 * 240
            y = slot // 6 * 152
            box = (x, y, x + 240, y + 135)
            return np.asarray(sheet.crop(box).filter(ImageFilter.GaussianBlur(1)), dtype=float)
        first = frame(3)
        differences = []
        for offset in range(1, 13):
            delta = np.abs(frame(3 + offset) - first).mean(axis=2)
            differences.append(round(float(100 * np.mean(delta > 10)), 3))
    substantial = next((i for i, percent in enumerate(differences, 1) if percent >= 1), None)
    rows.append({'label':tag, 'firstSlotWithOnePercentChanged':substantial,
                 'percentOfPixelsChangedFromFirstLobby':differences})

(root/'program-motion.json').write_bytes((json.dumps(rows, indent=2)+'\n').encode())
