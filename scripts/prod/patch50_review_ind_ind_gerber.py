# -*- coding: utf-8 -*-
"""НЕЗАВИСИМАЯ проверка Gerber/Excellon патча 5-6 ГГц: свой разбор RS-274X, растр, сверка с геометрией,
вычисленной напрямую из параметров .bas/истории (без geom50/gerber50)."""
import math, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

PKG = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Patch_Uslot_5.0-6.0GHz_KB6160")
OUTD = Path(r"C:\WORK\prod\patch50\review_ind")
bas = (PKG / "02_CST" / "Patch_Uslot_5.0-6.0GHz_KB6160_build_CST2024.bas").read_text(encoding="utf-8", errors="replace")
P = {}
for k, v in re.findall(r'StoreParameter "(\w+)", "([^"]+)"', bas):
    try:
        P[k] = float(v)
    except ValueError:
        pass
S = 40.0   # px/мм
W = int(35 * S)


def parse_gerber(fn):
    txt = fn.read_text(encoding="ascii")
    fs = re.search(r"%FSLAX(\d)(\d)Y(\d)(\d)\*%", txt)
    dec = int(fs.group(2))
    assert "%MOMM*%" in txt
    ap = {int(n): float(d) for n, d in re.findall(r"%ADD(\d+)C,([\d.]+)\*%", txt)}
    ops = []; pol = "D"; reg = None; cur = None; x = y = 0.0
    for blk in re.findall(r"%[^%]*%|[^%*\n]+\*", txt):
        b = blk.strip()
        if b.startswith("%LP"):
            pol = b[3]
        elif b == "G36*":
            reg = []
        elif b == "G37*":
            ops.append((pol, "poly", reg)); reg = None
        elif re.fullmatch(r"D(\d+)\*", b) and int(b[1:-1]) >= 10:
            cur = int(b[1:-1])
        elif b.startswith("X") or b.startswith("Y"):
            m = re.fullmatch(r"(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])\*", b)
            if m.group(1) is not None: x = int(m.group(1)) / 10 ** dec
            if m.group(2) is not None: y = int(m.group(2)) / 10 ** dec
            d = m.group(3)
            if reg is not None:
                if d == "2":
                    reg.append([(x, y)])
                else:
                    reg[-1].append((x, y))
            elif d == "3":
                ops.append((pol, "circ", (x, y, ap[cur])))
            elif d == "1":
                ops.append((pol, "line", (x, y)))
    return ops


def raster(ops):
    im = Image.new("L", (W, W), 0); dr = ImageDraw.Draw(im)
    for pol, kind, g in ops:
        val = 255 if pol == "D" else 0
        if kind == "poly":
            for contour in g:
                dr.polygon([(px * S, (35 - py) * S) for px, py in contour], fill=val)
        elif kind == "circ":
            cx, cy, d = g
            dr.ellipse([(cx - d / 2) * S, (35 - cy - d / 2) * S, (cx + d / 2) * S, (35 - cy + d / 2) * S], fill=val)
    return np.array(im) > 127


def rect_mask(x1, x2, y1, y2, im=None, val=255):
    im = im or Image.new("L", (W, W), 0)
    ImageDraw.Draw(im).rectangle([x1 * S, (35 - y2) * S, x2 * S, (35 - y1) * S], fill=val)
    return im


def circ(im, cx, cy, d, val):
    ImageDraw.Draw(im).ellipse([(cx - d / 2) * S, (35 - cy - d / 2) * S, (cx + d / 2) * S, (35 - cy + d / 2) * S], fill=val)


def poly(im, pts, val):
    ImageDraw.Draw(im).polygon([(x * S, (35 - y) * S) for x, y in pts], fill=val)


def trace_rects(pts, w):
    """TraceFromCurve, прямые углы (GapType 2 = 'extended'): каждое звено - прямоугольник шириной w,
    звенья продлены на w/2 в местах стыка (концы - без продления)."""
    out = []
    n = len(pts)
    for i in range(n - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        e1 = w / 2 if i > 0 else 0.0; e2 = w / 2 if i < n - 2 else 0.0
        if abs(y1 - y2) < 1e-12:
            xa, xb = sorted([x1, x2]); s1 = e1 if x1 < x2 else e2; s2 = e2 if x1 < x2 else e1
            out.append((xa - s1, xb + s2, y1 - w / 2, y1 + w / 2))
        else:
            ya, yb = sorted([y1, y2]); s1 = e1 if y1 < y2 else e2; s2 = e2 if y1 < y2 else e1
            out.append((x1 - w / 2, x1 + w / 2, ya - s1, yb + s2))
    return out


C = 17.5
a, b, a0 = P["a"], P["b"], P["a0"]
# ---- ожидание: плата Б верх
eB = Image.new("L", (W, W), 0)
rect_mask(C - a / 2 + a0, C + a / 2 + a0, C - b / 2, C + b / 2, eB)
s1 = [(a / 2 - P["c1"] - P["a1"], P["b1"] / 2), (a / 2 - P["c1"], P["b1"] / 2), (a / 2 - P["c1"], -P["b1"] / 2), (a / 2 - P["c1"] - P["a1"], -P["b1"] / 2)]
s2 = [(-a / 2 + P["c2"] + P["a2"], P["b2"] / 2), (-a / 2 + P["c2"], P["b2"] / 2), (-a / 2 + P["c2"], -P["b2"] / 2), (-a / 2 + P["c2"] + P["a2"], -P["b2"] / 2)]
for pts, w in ((s1, P["w1"]), (s2, P["w2"])):
    for x1, x2, y1, y2 in trace_rects(pts, w):
        rect_mask(C + x1 + a0, C + x2 + a0, C + y1, C + y2, eB, 0)
eB = np.array(eB) > 127
# ---- плата А верх (в модели линия от торца; в Gerber - от 0,25)
eA = Image.new("L", (W, W), 0)
rect_mask(C - P["w0"] / 2, C + P["w0"] / 2, 0.25, C - P["L_T"], eA)
rect_mask(C - P["w_T"] / 2, C + P["w_T"] / 2, C - P["L_T"], C, eA)
circ(eA, C, C, P["d_T"], 255)
g0 = P["w0"] / 2 + P["sma_g"]; g1 = g0 + P["sma_w"]
for sx in (1, -1):
    xa, xb = sorted([C + sx * g0, C + sx * g1])
    rect_mask(xa, xb, P["sma_e"], P["sma_e"] + P["sma_l"], eA)
eA = np.array(eA) > 127
# ---- плата А низ: земля с отступом 0,3 (в модели - на всю плату), вырезы d4 и so_d+2so_cl
eG = Image.new("L", (W, W), 0)
rect_mask(0.3, 34.7, 0.3, 34.7, eG)
circ(eG, C, C, P["d4"], 0)
for sx in (1, -1):
    for sy in (1, -1):
        circ(eG, C + sx * P["so_x"], C + sy * P["so_x"], P["so_d"] + 2 * P["so_cl"], 0)
eG = np.array(eG) > 127

res = []
GD = PKG / "01_Gerber_Rezonit"
cmp = (("B_PATCH/B_PATCH_Top.gtl", eB), ("A_FEED/A_FEED_Top.gtl", eA), ("A_FEED/A_FEED_Bot.gbl", eG))
rend = {}
for fn, exp in cmp:
    got = raster(parse_gerber(GD / fn))
    rend[fn] = got
    diff = got ^ exp
    res.append("%-24s медь %.3f мм2 (ожид. %.3f), несовпадающих пикселей %d (%.3f мм2)" % (
        fn, got.sum() / S ** 2, exp.sum() / S ** 2, diff.sum(), diff.sum() / S ** 2))
got = raster(parse_gerber(GD / "B_PATCH/B_PATCH_Bot.gbl")); rend["B_PATCH/B_PATCH_Bot.gbl"] = got
res.append("B_PATCH_Bot: медь %.3f мм2 (ожид. 0)" % (got.sum() / S ** 2))


def drl(fn):
    t = fn.read_text().splitlines(); tools = {}; cur = None; out = []
    for ln in t:
        m = re.fullmatch(r"T(\d+)C([\d.]+)", ln)
        if m: tools[m.group(1)] = float(m.group(2)); continue
        m = re.fullmatch(r"T(\d+)", ln)
        if m: cur = tools[m.group(1)]; continue
        m = re.fullmatch(r"X([-\d.]+)Y([-\d.]+)", ln)
        if m: out.append((float(m.group(1)), float(m.group(2)), cur))
    return out


exp_holes = {"A_FEED_PTH": sorted([(round(C + sx * (g0 + P["sma_w"] / 2), 4), round(yy, 4), 0.6) for sx in (1, -1)
                                   for yy in (P["sma_e"] + 0.8, P["sma_e"] + P["sma_l"] - 0.8)]),
             "A_FEED_NPTH": sorted([(C, C, 1.6)] + [(C + sx * 14, C + sy * 14, 2.7) for sx in (1, -1) for sy in (1, -1)]),
             "B_PATCH_NPTH": sorted([(C, C, 1.6)] + [(C + sx * 14, C + sy * 14, 2.7) for sx in (1, -1) for sy in (1, -1)])}
for k, e in exp_holes.items():
    g = sorted((round(x, 4), round(y, 4), d) for x, y, d in drl(GD / k.split("_")[0].replace("A", "A_FEED").replace("B", "B_PATCH") / (k + ".drl")) ) if False else \
        sorted((round(x, 4), round(y, 4), d) for x, y, d in drl(GD / ("A_FEED" if k.startswith("A") else "B_PATCH") / (k + ".drl")))
    res.append("%-13s %s" % (k, "совпадает (%d отв.)" % len(g) if g == e else "РАСХОЖДЕНИЕ: %s vs %s" % (g, e)))
# вырезы/отверстия: металл. переходы должны лежать в меди площадок SMA, NPTH штыря - в площадке D2,0 и в меди патча
for x, y, d in exp_holes["A_FEED_PTH"]:
    res.append("переход (%.2f;%.2f) в площадке SMA: %s; в земле низа: %s" % (x, y, bool(rend["A_FEED/A_FEED_Top.gtl"][int((35 - y) * S), int(x * S)]),
                                                                       bool(rend["A_FEED/A_FEED_Bot.gbl"][int((35 - y) * S), int(x * S)])))
# контур
for k in ("A_FEED", "B_PATCH"):
    ops = parse_gerber(GD / k / (k + "_Contour.gko"))
    res.append("%s контур: %d отрезков" % (k, len([o for o in ops if o[1] == "line"])))
# отступы меди от контура
for fn, m in rend.items():
    if m.any():
        ys, xs = np.nonzero(m)
        res.append("%-24s медь X %.3f..%.3f Y %.3f..%.3f" % (fn, xs.min() / S, (xs.max() + 1) / S, 35 - (ys.max() + 1) / S, 35 - ys.min() / S))
print("\n".join(res))
Path(OUTD / "ind_gerber.txt").write_text("\n".join(res), encoding="utf-8")
# PNG: четыре слоя + сверловка
cols = {"A_FEED/A_FEED_Top.gtl": (200, 120, 40), "A_FEED/A_FEED_Bot.gbl": (60, 110, 200), "B_PATCH/B_PATCH_Top.gtl": (200, 120, 40), "B_PATCH/B_PATCH_Bot.gbl": (60, 110, 200)}
tiles = []
for fn, col in cols.items():
    rgb = np.zeros((W, W, 3), np.uint8); rgb[:] = (215, 230, 200)
    rgb[rend[fn]] = col
    im = Image.fromarray(rgb); dr = ImageDraw.Draw(im)
    brd = fn.split("/")[0]
    for k in ("PTH", "NPTH"):
        f = GD / brd / ("%s_%s.drl" % (brd, k))
        if f.exists():
            for x, y, d in drl(f):
                dr.ellipse([(x - d / 2) * S, (35 - y - d / 2) * S, (x + d / 2) * S, (35 - y + d / 2) * S], fill=(255, 255, 255), outline=(0, 0, 0))
    dr.text((10, 10), fn + " (вид сверху)", fill=(0, 0, 0))
    tiles.append(im)
big = Image.new("RGB", (2 * W + 20, 2 * W + 20), (255, 255, 255))
for i, t in enumerate(tiles):
    big.paste(t, ((i % 2) * (W + 20), (i // 2) * (W + 20)))
big.save(OUTD / "ind_gerber.png")
