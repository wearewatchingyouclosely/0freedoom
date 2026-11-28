#!/usr/bin/env python3
"""Turn device captures into store-ready screenshots.

The store contract wants exactly 320x170 PNGs. Crispy's own screenshots come
out 320x169 here, because widescreen match-screen rounds the render height
down a row, so they need fixing up rather than using raw.
"""
import sys
from PIL import Image

W, H = 320, 170

def prep(src, dst):
    im = Image.open(src).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    im.save(dst, optimize=True)
    print(f"{src} -> {dst}  {im.size[0]}x{im.size[1]}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) % 2:
        sys.exit("usage: prep_screenshots.py <src> <dst> [<src> <dst> ...]")
    for i in range(0, len(args), 2):
        prep(args[i], args[i + 1])
