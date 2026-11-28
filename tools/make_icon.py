#!/usr/bin/env python3
"""Build launcher/store icons from the Freedoom title screen (BSD-3-Clause art)."""
import sys
from PIL import Image

src, out256, out100 = sys.argv[1], sys.argv[2], sys.argv[3]
img = Image.open(src).convert("RGB")

# Doom art is 320x200 with non-square pixels; correct to 4:3 first.
img = img.resize((320, 240), Image.LANCZOS)

# Crop a square on the marine (centre figure), in corrected coordinates.
cx, cy, half = 159, 122, 56
img = img.crop((cx - half, cy - half, cx + half, cy + half))

img.resize((256, 256), Image.LANCZOS).save(out256)
img.resize((100, 100), Image.LANCZOS).save(out100)
print(f"wrote {out256} and {out100}")
