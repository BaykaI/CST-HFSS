# -*- coding: utf-8 -*-
"""График КСВН плеч тройника в PNG без сторонних библиотек."""
import struct
import zlib
from pathlib import Path

SRC = Path(r"C:\WORK\tee\final")
OUT = SRC.parent / "tee_vswr.png"
W, H, L, R, T, B = 1100, 620, 70, 20, 40, 55
FMIN, FMAX, VMAX = 12.0, 16.0, 4.0
CURVES = [("3,3", "H-arm", (42, 120, 214)), ("4,4", "E-arm", (235, 104, 52)),
          ("1,1", "side", (27, 175, 122))]

WHITE, GRID, AXIS, TEXT = (255, 255, 255), (225, 225, 225), (120, 120, 120), (60, 60, 60)
FONT = {"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
        "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
        "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
        "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
        "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
        ".": ["000", "000", "000", "000", "010"], "-": ["000", "000", "111", "000", "000"],
        " ": ["000", "000", "000", "000", "000"],
        "H": ["101", "101", "111", "101", "101"], "E": ["111", "100", "110", "100", "111"],
        "V": ["101", "101", "101", "101", "010"], "S": ["111", "100", "111", "001", "111"],
        "W": ["101", "101", "101", "111", "101"], "R": ["110", "101", "110", "101", "101"],
        "G": ["111", "100", "101", "101", "111"], "z": ["000", "111", "010", "100", "111"],
        "a": ["000", "011", "101", "101", "011"], "r": ["000", "110", "101", "100", "100"],
        "m": ["000", "110", "111", "101", "101"], "s": ["000", "011", "110", "001", "110"],
        "i": ["010", "000", "010", "010", "010"], "d": ["001", "011", "101", "101", "011"],
        "e": ["000", "010", "101", "110", "011"]}

px = bytearray(WHITE * (W * H))


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, c)


def line(x0, y0, x1, y1, c, w=1):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        for ox in range(-(w // 2), w - w // 2):
            for oy in range(-(w // 2), w - w // 2):
                put(x0 + ox, y0 + oy, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def text(x, y, s, c, k=3):
    for ch in s:
        for r, row in enumerate(FONT.get(ch, FONT[" "])):
            for q, bit in enumerate(row):
                if bit == "1":
                    rect(x + q * k, y + r * k, x + q * k + k, y + r * k + k, c)
        x += 4 * k


def vswr(s):
    g = 10 ** (s / 20.0)
    return 99.0 if g >= 0.999 else (1 + g) / (1 - g)


def X(f): return L + (f - FMIN) / (FMAX - FMIN) * (W - L - R)
def Y(v): return (H - B) - (min(v, VMAX) - 1) / (VMAX - 1) * (H - T - B)


for v10 in range(10, int(VMAX * 10) + 1, 5):
    v = v10 / 10.0
    line(L, Y(v), W - R, Y(v), GRID)
    text(L - 34, Y(v) - 7, "%.1f" % v, TEXT)
for f10 in range(int(FMIN * 10), int(FMAX * 10) + 1, 5):
    f = f10 / 10.0
    line(X(f), T, X(f), H - B, GRID)
    text(X(f) - 22, H - B + 8, "%.1f" % f, TEXT)
line(L, H - B, W - R, H - B, AXIS)
line(L, T, L, H - B, AXIS)
line(L, Y(2.0), W - R, Y(2.0), AXIS)
text(W - R - 110, Y(2.0) - 22, "VSWR 2", AXIS)
text(W // 2 - 40, H - 22, "GHz", TEXT)

lx = L + 20
for sp, name, col in CURVES:
    d = []
    for ln in (SRC / ("magnitudedb_S%s.txt" % sp.replace(",", "_"))).read_text(errors="replace").splitlines():
        t = ln.replace(",", ".").split()
        if len(t) >= 2:
            try:
                d.append((float(t[0]), vswr(float(t[1]))))
            except ValueError:
                pass
    d = [(f, v) for f, v in d if FMIN <= f <= FMAX]
    for i in range(1, len(d)):
        line(X(d[i - 1][0]), Y(d[i - 1][1]), X(d[i][0]), Y(d[i][1]), col, 3)
    rect(lx, T - 26, lx + 26, T - 20, col)
    text(lx + 34, T - 30, name, col, 3)
    lx += 190

raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))


def chunk(tag, d):
    return struct.pack(">I", len(d)) + tag + d + struct.pack(">I", zlib.crc32(tag + d) & 0xffffffff)


OUT.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
print(OUT)
