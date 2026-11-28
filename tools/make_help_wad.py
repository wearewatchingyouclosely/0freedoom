#!/usr/bin/env python3
"""Build 0freedoom-help.wad: a PWAD overriding HELP1/HELP2 with our own screens.

Doom shows HELP1/HELP2 on the help key. Freedoom's originals describe DOS-era
keyboard defaults, which are wrong for this device, so we replace them. Text is
drawn with the IWAD's own STCFN font lumps so the screens look native.
"""
import struct, sys, os

BG = 0  # palette index 0 is black in the Doom palette

def read_wad(path):
    data = open(path, "rb").read()
    _, count, diroff = struct.unpack_from("<4sii", data, 0)
    lumps = {}
    for i in range(count):
        off, size, name = struct.unpack_from("<ii8s", data, diroff + i * 16)
        lumps[name.rstrip(b"\0").decode("ascii", "replace")] = data[off:off + size]
    return lumps

def decode(lump):
    """Doom picture -> (w, h, {(x, y): palette_index})."""
    w, h, _, _ = struct.unpack_from("<hhhh", lump, 0)
    cols = struct.unpack_from("<%di" % w, lump, 8)
    px = {}
    for x in range(w):
        p = cols[x]
        while lump[p] != 0xFF:
            top, length = lump[p], lump[p + 1]
            p += 3
            for y in range(length):
                px[(x, top + y)] = lump[p + y]
            p += length + 1
    return w, h, px

def encode(canvas, w, h):
    """Opaque index canvas -> Doom picture format."""
    cols, body = [], b""
    for x in range(w):
        cols.append(len(body))
        pixels = bytes(canvas[y][x] for y in range(h))
        body += bytes([0, h, pixels[0]]) + pixels + bytes([pixels[-1], 0xFF])
    head = struct.pack("<hhhh", w, h, 0, 0)
    offs = 8 + 4 * w
    return head + b"".join(struct.pack("<i", offs + c) for c in cols) + body

class Font:
    def __init__(self, lumps):
        self.g = {}
        for code in range(33, 127):
            name = "STCFN%03d" % code
            if name in lumps:
                self.g[chr(code)] = decode(lumps[name])
        self.height = max(h for _, h, _ in self.g.values())

    def width(self, text):
        return sum(4 if c == " " else self.g[c][0] for c in text.upper() if c == " " or c in self.g)

    def draw(self, canvas, x, y, text):
        for c in text.upper():
            if c == " ":
                x += 4
                continue
            if c not in self.g:
                continue
            w, h, px = self.g[c]
            for (gx, gy), idx in px.items():
                cy, cx = y + gy, x + gx
                if 0 <= cy < len(canvas) and 0 <= cx < len(canvas[0]):
                    canvas[cy][cx] = idx
            x += w

def screen(font, title, rows, w=320, h=200, top=34, step=9, gap=4):
    """Lay out one help page.

    The engine draws these with V_DrawPatchFullScreen: all 200 rows land in the
    logical buffer and the whole frame is then scaled to the panel, so nothing
    is cropped vertically -- but anything past row 200 is simply lost.
    """
    canvas = [[BG] * w for _ in range(h)]
    font.draw(canvas, (w - font.width(title)) // 2, 14, title)
    y = top
    for left, right in rows:
        if not left and not right:
            y += gap
            continue
        font.draw(canvas, 30, y, left)
        font.draw(canvas, 126, y, right)
        y += step
    assert y <= h, f"layout overflows {h} rows (ends at {y})"
    return encode(canvas, w, h)

def write_pwad(path, lumps):
    body, directory, off = b"", [], 12
    for name, data in lumps:
        directory.append((off + len(body), len(data), name))
        body += data
    out = struct.pack("<4sii", b"PWAD", len(lumps), 12 + len(body)) + body
    for o, size, name in directory:
        out += struct.pack("<ii8s", o, size, name.encode().ljust(8, b"\0"))
    open(path, "wb").write(out)
    return len(out)

CONTROLS = [
    ("F / X", "MOVE FORWARD / BACK"),
    ("Z / C", "TURN LEFT / RIGHT"),
    ("D / G", "STRAFE LEFT / RIGHT"),
    ("", ""),
    ("SPACE", "FIRE"),
    ("E", "USE / OPEN DOORS"),
    ("M", "JUMP"),
    ("SHIFT", "RUN  (HOLD)"),
    ("ALT", "STRAFE  (HOLD)"),
    ("", ""),
    ("1 - 7", "SELECT WEAPON"),
    (", / .", "CYCLE WEAPONS"),
    ("TAB", "AUTOMAP"),
    ("", ""),
    ("ESC", "MENU"),
    ("P", "PAUSE"),
    ("K", "SCREENSHOT"),
    ("H", "THIS SCREEN"),
]
ABOUT = [
    ("ENGINE", "CRISPY DOOM"),
    ("", "GPL-2.0-OR-LATER"),
    ("", ""),
    ("GAME", "FREEDOOM 0.13.0"),
    ("", "BSD-3-CLAUSE"),
    ("", "(C) 2001-2024 THE"),
    ("", "FREEDOOM PROJECT"),
    ("", ""),
    ("", "NO ID SOFTWARE GAME DATA IS"),
    ("", "INCLUDED OR REQUIRED."),
    ("", ""),
    ("", "LICENCE TEXTS IN"),
    ("", "/USR/SHARE/0FREEDOOM"),
]

def titlepic_with_hint(lumps, font, text="PRESS  H  FOR  CONTROLS", y=170):
    """Freedoom's title screen with a one-line hint, so the help is findable.

    Freedoom's art is BSD-3-Clause, which permits modification; the copyright
    notice ships in COPYING.freedoom.txt and on the HELP2 page. The line sits
    above Freedoom's own copyright strip at the foot of the image.
    """
    w, h, px = decode(lumps["TITLEPIC"])
    canvas = [[px.get((x, yy), BG) for x in range(w)] for yy in range(h)]
    x = (w - font.width(text)) // 2
    for dy in range(-2, font.height + 2):          # dark plate for legibility
        for dx in range(-3, font.width(text) + 3):
            cx, cy = x + dx, y + dy
            if 0 <= cx < w and 0 <= cy < h:
                canvas[cy][cx] = BG
    font.draw(canvas, x, y, text)
    return encode(canvas, w, h)

if __name__ == "__main__":
    iwad, out = sys.argv[1], sys.argv[2]
    lumps = read_wad(iwad)
    font = Font(lumps)
    size = write_pwad(out, [
        ("HELP1", screen(font, "FREEDOOM ZERO - CONTROLS", CONTROLS)),
        ("HELP2", screen(font, "FREEDOOM ZERO", ABOUT)),
        ("TITLEPIC", titlepic_with_hint(lumps, font)),
    ])
    print(f"{out}: {size} bytes, HELP1 + HELP2 + TITLEPIC")
