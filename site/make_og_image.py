#!/usr/bin/env python3
"""Draw the 1200 x 630 social-card image (Open Graph / Twitter) used by every page.

Pure Python (no imaging library): the site logo, the wordmark in a block font and the domain. site/build_site.py
calls draw() on every build and writes /assets/og-image.png (binary files are not committed to the repository).

Usage (to preview it): python site/make_og_image.py [--domain xenograph.org] [--out og-image.png]
"""
from __future__ import annotations

import argparse
import math
import os
import struct
import zlib

W, H = 1200, 630
BG, DARK, TEAL, LIGHT = (0xF4, 0xF5, 0xF2), (0x12, 0x14, 0x17), (0x0F, 0x6E, 0x6A), (0xF4, 0xF5, 0xF2)

FONT = {  # 5 x 7 block letters
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00000", "00100"],
    " ": ["00000"] * 7,
}


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def logo_colour(u, v):
    """Colour of the logo at (u, v) in its 64 x 64 drawing space, or None (painter's order, as the SVG)."""
    col = None
    d = math.hypot(u - 32, v - 32)
    if abs(d - 29) <= 1.5:
        col = DARK
    if seg_dist(u, v, 17, 17, 47, 47) <= 1.6 or seg_dist(u, v, 47, 17, 17, 47) <= 1.6:
        col = DARK
    for y in (17, 47):                       # dashed teal lines: dash 2, gap 4, round caps
        for k in range(6):
            x0 = 17 + 6 * k
            if x0 > 47:
                break
            if seg_dist(u, v, x0, y, min(x0 + 2, 47), y) <= 1.0:
                col = TEAL
    for cx, cy, c in ((17, 17, TEAL), (47, 17, DARK), (17, 47, DARK), (47, 47, TEAL)):
        if math.hypot(u - cx, v - cy) <= 4.5:
            col = c
    if d <= 7.0:
        col = LIGHT if d <= 4.0 else DARK
    return col


def draw(out_path, domain="xenograph.org"):
    """Write the PNG to out_path; returns its size in bytes. Drawing pixel by pixel takes several seconds, so the
    PNG is kept in the repository's ignored cache/ folder, keyed by this script's own text and the domain."""
    import hashlib
    import os
    key = hashlib.sha256(open(__file__, "rb").read() + b"\0" + domain.encode("utf-8")).hexdigest()[:24]
    cached = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "og-image", key + ".png")
    try:
        with open(cached, "rb") as fh:
            png = fh.read()
    except OSError:
        png = _render(domain)
        try:
            os.makedirs(os.path.dirname(cached), exist_ok=True)
            with open(cached + ".tmp", "wb") as fh:
                fh.write(png)
            os.replace(cached + ".tmp", cached)
        except OSError:
            pass   # no cache is fine
    with open(out_path, "wb") as fh:
        fh.write(png)
    return len(png)


def _render(domain):
    px = [[BG] * W for _ in range(H)]

    # logo, supersampled 3 x 3
    size, top = 270, 70
    left = (W - size) // 2
    k = 64 / size
    for y in range(size):
        for x in range(size):
            acc, n = [0, 0, 0], 0
            for sy in (1 / 6, 0.5, 5 / 6):
                for sx in (1 / 6, 0.5, 5 / 6):
                    c = logo_colour((x + sx) * k, (y + sy) * k) or BG
                    acc = [acc[i] + c[i] for i in range(3)]
                    n += 1
            px[top + y][left + x] = tuple(round(v / n) for v in acc)

    def text(s, scale, y0, colour):
        adv = 6 * scale
        x0 = (W - (len(s) * adv - scale)) // 2
        for i, ch in enumerate(s):
            for r, bits in enumerate(FONT[ch]):
                for c, b in enumerate(bits):
                    if b == "1":
                        for yy in range(scale):
                            row = px[y0 + r * scale + yy]
                            for xx in range(scale):
                                row[x0 + i * adv + c * scale + xx] = colour

    text("THE XENOGRAPH", 10, 390, DARK)
    for y in range(480, 486):                 # teal rule
        for x in range(W // 2 - 60, W // 2 + 60):
            px[y][x] = TEAL
    text("".join(ch for ch in domain.upper() if ch in FONT)[:30], 5, 515, TEAL)

    raw = b"".join(b"\x00" + bytes(v for p in row for v in p) for row in px)
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    return png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", default="xenograph.org")
    ap.add_argument("--out", default="og-image.png")
    a = ap.parse_args()
    print(f"wrote {a.out} ({draw(a.out, a.domain)} bytes)")


if __name__ == "__main__":
    main()
