"""Compare same-page A/B/A2 stills, including drift between reference grabs."""
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageStat

root = Path("roxy3d/perf32")
for tag in sys.argv[1:]:
    for a in sorted(root.glob(f"trace-{tag}-*-A.png")):
        ref = Image.open(a).convert("RGB")
        assert ref.size == (2560, 1440)
        for arm in ("B", "A2"):
            other = Image.open(a.with_name(a.name[:-5] + arm + ".png")).convert("RGB")
            diff = ImageChops.difference(ref, other)
            peak = max(x[1] for x in diff.getextrema())
            channels = diff.split()
            high = ImageChops.lighter(ImageChops.lighter(*channels[:2]), channels[2])
            hist = high.histogram()
            print(a.stem, arm, "mean", round(sum(ImageStat.Stat(diff).mean)/3, 5),
                  "max", peak, "changed", sum(hist[1:]), "over8", sum(hist[9:]),
                  "over32", sum(hist[33:]), "box", diff.getbbox())
