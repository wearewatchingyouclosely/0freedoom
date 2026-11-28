#!/usr/bin/env python3
"""Extract a lump from a Doom WAD and save it as PNG (Doom picture format)."""
import struct, sys
from PIL import Image

def read_wad(path):
    data = open(path, "rb").read()
    magic, count, diroff = struct.unpack_from("<4sii", data, 0)
    lumps = {}
    order = []
    for i in range(count):
        off, size, name = struct.unpack_from("<ii8s", data, diroff + i * 16)
        name = name.rstrip(b"\0").decode("ascii", "replace")
        lumps[name] = data[off:off + size]
        order.append(name)
    return lumps, order

def palette(lumps):
    pal = lumps["PLAYPAL"][:768]
    return [tuple(pal[i*3:i*3+3]) for i in range(256)]

def picture_to_image(lump, pal):
    w, h, lo, to = struct.unpack_from("<hhhh", lump, 0)
    cols = struct.unpack_from("<%di" % w, lump, 8)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for x in range(w):
        p = cols[x]
        while True:
            topdelta = lump[p]
            if topdelta == 0xFF:
                break
            length = lump[p + 1]
            p += 3                      # skip topdelta, length, pad byte
            for y in range(length):
                if 0 <= topdelta + y < h:
                    px[x, topdelta + y] = pal[lump[p + y]] + (255,)
            p += length + 1             # skip pixels and trailing pad byte
    return img

if __name__ == "__main__":
    wad, lumpname, out = sys.argv[1], sys.argv[2], sys.argv[3]
    lumps, order = read_wad(wad)
    if lumpname == "--list":
        print(" ".join(order[:int(out)]))
        sys.exit(0)
    img = picture_to_image(lumps[lumpname], palette(lumps))
    img.save(out)
    print(f"{lumpname}: {img.size[0]}x{img.size[1]} -> {out}")
