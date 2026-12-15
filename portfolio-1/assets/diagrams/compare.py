"""Package matched ParaView 0.50 contour exports from two oil emitter cases.

Usage: python compare.py geometric/views algebraic/views
Use 1440 x 820 PNGs, numbered from zero with matching camera parameters.
Raw case data is not required. The views must have frame-times.json and frames/.
"""
import json
import math
from pathlib import Path
import argparse
from PIL import Image

def make_strip(views, destination):
    times = json.loads((views / "frame-times.json").read_text())
    strip = Image.new("RGB", (1392, 169 * 24))
    for row, index in enumerate(range(104, 174, 3)):
        if not math.isclose(times[index], (index + 1) * 12.5e-6):
            raise ValueError("Check the saved-frame cadence.")
        with Image.open(views / "frames" / f"frame-{index:04d}.png") as frame:
            if frame.size != (1440, 820):
                raise ValueError("Check camera and frame dimensions.")
            strip.paste(frame.crop((24, 327, 1416, 496)), (0, 169 * row))
    strip.save(destination, lossless=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometric", type=Path)
    parser.add_argument("algebraic", type=Path)
    args = parser.parse_args()
    for i, views in enumerate((args.geometric, args.algebraic)):
        make_strip(views, f"jet-{i}.webp")
