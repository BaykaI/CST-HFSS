# -*- coding: utf-8 -*-
"""Расчёт текущей лучшей точки поиска и график КСВН всех четырёх портов (PNG)."""
import json
import shutil
import struct
import sys
import zlib
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5

STATE = Path(r"C:\WORK\tee5\ps_h\state.json")
DST = Path(r"C:\WORK\tee5\plt.cst")
OUT = Path(r"C:\WORK\tee5\plot")
OUT.mkdir(exist_ok=True)
PNG = Path(r"C:\WORK\tee5\tee5_vswr.png")

# ---------------------------------------------------------------- расчёт
if "--noplot-solve" not in sys.argv:
    cur = json.loads(STATE.read_text(encoding="utf-8"))["cur"]
    for p in (DST, DST.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(t5.SRC, DST)
    shutil.copytree(t5.SRC.with_suffix(""), DST.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))
    de = ci.DesignEnvironment()
    try:
        de.set_quiet_mode(True)
    except Exception:
        pass
    prj = de.open_project(str(DST))
    t5.MESH_STEPS = 20
    t5.BAND = (13.6, 14.4)
    t5.set_params(prj, cur)
    m = t5.solve_eval(prj, OUT, "best")
    de.close()
    print("1:%.3f 2:%.3f 3:%.3f 4:%.3f" % tuple(m["p%d" % k][0] for k in (1, 2, 3, 4)), flush=True)

# ---------------------------------------------------------------- график
W, H, L, R, T, B = 1100, 640, 70, 20, 50, 55
FMIN, FMAX, VMIN, VMAX = 13.0, 15.0, 1.0, 1.5
CURVES = [(1, "port1 H", (42, 120, 214)), (2, "port2 E", (235, 104, 52)),
          (3, "port3", (27, 175, 122)), (4, "port4", (150, 90, 200))]
FONT = {"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
        "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
        "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
        "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
        "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
        ".": ["000", "000", "000", "000", "010"], " ": ["000", "000", "000", "000", "000"],
        "-": ["000", "000", "111", "000", "000"],
        "p": ["000", "110", "101", "110", "100"], "o": ["000", "010", "101", "101", "010"],
        "r": ["000", "110", "101", "100", "100"], "t": ["010", "111", "010", "010", "011"],
        "H": ["101", "101", "111", "101", "101"], "E": ["111", "100", "110", "100", "111"],
        "V": ["101", "101", "101", "101", "010"], "S": ["111", "100", "111", "001", "111"],
        "W": ["101", "101", "101", "111", "101"], "R": ["110", "101", "110", "101", "101"],
        "G": ["111", "100", "101", "101", "111"], "z": ["000", "111", "010", "100", "111"],
        "M": ["101", "111", "101", "101", "101"]}
px = bytearray(b"\xff\xff\xff" * (W * H))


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


def X(f): return L + (f - FMIN) / (FMAX - FMIN) * (W - L - R)
def Y(v): return (H - B) - (min(max(v, VMIN), VMAX) - VMIN) / (VMAX - VMIN) * (H - T - B)


rect(X(13.6), T, X(14.4), H - B, (220, 240, 230))
for v100 in range(100, 151, 5):
    v = v100 / 100.0
    line(L, Y(v), W - R, Y(v), (225, 225, 225))
    text(L - 52, Y(v) - 7, "%.2f" % v, (60, 60, 60))
for f10 in range(130, 151, 2):
    f = f10 / 10.0
    line(X(f), T, X(f), H - B, (225, 225, 225))
    text(X(f) - 22, H - B + 8, "%.1f" % f, (60, 60, 60))
line(L, Y(1.2), W - R, Y(1.2), (200, 40, 40), 2)
text(W - R - 130, Y(1.2) - 22, "VSWR 1.2", (200, 40, 40))
text(W // 2 - 30, H - 22, "GHz", (60, 60, 60))
lx = L + 10
for k, name, col in CURVES:
    d = []
    for ln in (OUT / ("best_S%d%d.txt" % (k, k))).read_text(errors="replace").splitlines():
        t = ln.replace(",", ".").split()
        if len(t) >= 2:
            try:
                d.append((float(t[0]), t5.vswr(float(t[1]))))
            except ValueError:
                pass
    for i in range(1, len(d)):
        line(X(d[i - 1][0]), Y(d[i - 1][1]), X(d[i][0]), Y(d[i][1]), col, 3)
    rect(lx, T - 34, lx + 26, T - 28, col)
    text(lx + 34, T - 38, name, col)
    lx += 250
raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))


def chunk(tag, dd):
    return struct.pack(">I", len(dd)) + tag + dd + struct.pack(">I", zlib.crc32(tag + dd) & 0xffffffff)


PNG.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
print(PNG)
