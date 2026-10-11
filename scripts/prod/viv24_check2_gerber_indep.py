# -*- coding: utf-8 -*-
"""Независимая проверка Gerber/Excellon пакета против DXF_corr (свой парсер, без dxfgeom/pkg_geom).
Растр 50 пикс/мм, XOR медь Gerber vs медь DXF (DXF: заливка even-odd всех замкнутых контуров, дыры-переходы
закрашиваются обратно - в Gerber переходы не вырезаны). Картинка check2\\gerber_render.png.
  gerber_indep.py [папка_пакета]"""
import math
import re
import sys
from pathlib import Path

import ezdxf
import numpy as np
from PIL import Image, ImageDraw

PKG = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Vivaldi_2.4GHz_91x171")
GD = PKG / "01_Gerber_Rezonit" / "ANT_VIV24"
DXF = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\!На обработку\2.4 Вивальди + измерения\DXF_corr")
OUT = Path(r"C:\WORK\prod\viv24\check2")
S = 50.0            # пикс/мм
W, L = 91.0, 170.88


def parse_gerber(p):
    txt = p.read_text(encoding="ascii")
    fs = re.search(r"%FSLAX(\d)(\d)Y(\d)(\d)\*%", txt); dec = int(fs.group(2))
    assert "%MOMM*%" in txt
    regions, lines, pol = [], [], "D"
    cur = None; x = y = 0.0; inreg = False; reg = []
    for blk in re.findall(r"%[^%]*%|[^%*]+\*", txt.replace("\n", "")):
        b = blk.strip()
        if b.startswith("%"):
            if "LPD" in b: pol = "D"
            if "LPC" in b: pol = "C"
            continue
        b = b.rstrip("*")
        if b == "G36": inreg = True; reg = []; continue
        if b == "G37": inreg = False; regions.append((pol, reg)); continue
        m = re.match(r"(?:G01)?(?:X(-?\d+))?(?:Y(-?\d+))?D0?([123])$", b)
        if m:
            nx = int(m.group(1)) / 10 ** dec if m.group(1) else x
            ny = int(m.group(2)) / 10 ** dec if m.group(2) else y
            d = m.group(3)
            if inreg:
                if d == "2":
                    reg.append(None)
                reg.append((nx, ny))
            elif d == "1":
                lines.append(((x, y), (nx, ny)))
            x, y = nx, ny
    return regions, lines


def split_contours(reg):
    out, cur = [], []
    for p in reg:
        if p is None:
            if cur: out.append(cur)
            cur = []
        else:
            cur.append(p)
    if cur: out.append(cur)
    return out


def raster(polys_by_pol, shape):
    im = Image.new("1", shape, 0); dr = ImageDraw.Draw(im)
    for pol, poly in polys_by_pol:
        dr.polygon([(px * S, (L - py) * S) for px, py in poly], fill=1 if pol == "D" else 0)
    return np.array(im, dtype=bool)


def dxf_loops(path):
    """Цепочки LINE/ARC -> замкнутые контуры (свой алгоритм), дуги - шаг 1°; CIRCLE/POLYLINE - сразу."""
    doc = ezdxf.readfile(str(path)); segs, loops = [], []
    for e in doc.modelspace():
        t = e.dxftype()
        if t == "LINE":
            segs.append([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)])
        elif t == "ARC":
            c, r = e.dxf.center, e.dxf.radius; a0, a1 = e.dxf.start_angle, e.dxf.end_angle
            sw = (a1 - a0) % 360 or 360; n = max(2, int(sw) + 1)
            segs.append([(c.x + r * math.cos(math.radians(a0 + sw * k / (n - 1))), c.y + r * math.sin(math.radians(a0 + sw * k / (n - 1))))
                         for k in range(n)])
        elif t == "CIRCLE":
            c, r = e.dxf.center, e.dxf.radius
            loops.append([(c.x + r * math.cos(a), c.y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 361)[:-1]])
        elif t in ("POLYLINE", "LWPOLYLINE"):
            pts = [(v[0], v[1]) for v in (e.points() if t == "POLYLINE" else e.get_points("xy"))]
            loops.append(pts)
        else:
            print("  неизвестный объект", t)
    used = [False] * len(segs); tol = 2e-3
    def close(a, b): return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol
    for i in range(len(segs)):
        if used[i]: continue
        used[i] = True; ch = list(segs[i])
        while not close(ch[0], ch[-1]) or len(ch) < 3:
            for j in range(len(segs)):
                if used[j]: continue
                s = segs[j]
                if close(ch[-1], s[0]): ch += s[1:]; used[j] = True; break
                if close(ch[-1], s[-1]): ch += s[::-1][1:]; used[j] = True; break
            else:
                print("  незамкнутая цепочка", ch[0], ch[-1], len(ch)); break
        loops.append(ch)
    return loops


def area(p):
    a = np.array(p); return 0.5 * float(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]))


shape = (int(round(W * S)), int(round(L * S)))
rep = []
# ---- контур
_, ol = parse_gerber(GD / "ANT_VIV24_Contour.gko")
xs = [p[0] for l in ol for p in l]; ys = [p[1] for l in ol for p in l]
rep.append("Контур Gerber: X %.3f..%.3f, Y %.3f..%.3f, отрезков %d" % (min(xs), max(xs), min(ys), max(ys), len(ol)))
ko = dxf_loops(DXF / "KeepOut.dxf"); a = np.array(ko[0])
rep.append("KeepOut.dxf: x %.3f..%.3f, y %.3f..%.3f (+45,5 -> %.3f..%.3f)" % (a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(),
                                                                         a[:, 0].min() + 45.5, a[:, 0].max() + 45.5))
# ---- отверстия
drl = (GD / "ANT_VIV24_PTH.drl").read_text()
tools = dict(re.findall(r"^T(\d+)C([\d.]+)", drl, re.M))
holes = [(float(x), float(y)) for x, y in re.findall(r"^X([\d.]+)Y([\d.]+)", drl, re.M)]
rep.append("Excellon: инструменты %s, отверстий %d, METRIC=%s" % (tools, len(holes), "METRIC" in drl))
res = {}
for lay, gf in (("Top", "ANT_VIV24_Top.gtl"), ("Bottom", "ANT_VIV24_Bot.gbl")):
    regs, _ = parse_gerber(GD / gf)
    gp = [(pol, c) for pol, r in regs for c in split_contours(r)]
    G_r = raster(gp, shape)
    loops = dxf_loops(DXF / (lay + ".dxf"))
    # даём DXF-медь: even-odd по всем контурам
    D_r = np.zeros_like(G_r)
    circ = []
    for lp in loops:
        im = Image.new("1", shape, 0); ImageDraw.Draw(im).polygon([((px + 45.5) * S, (L - py) * S) for px, py in lp], fill=1)
        D_r ^= np.array(im, dtype=bool)
        aa = np.array(lp); dx = aa[:, 0].max() - aa[:, 0].min()
        if abs(dx - 1.0) < 0.01 and abs(aa[:, 1].max() - aa[:, 1].min() - 1.0) < 0.01:
            circ.append((round((aa[:, 0].max() + aa[:, 0].min()) / 2 + 45.5, 3), round((aa[:, 1].max() + aa[:, 1].min()) / 2, 3)))
    # переходы в DXF - дыры в меди; в Gerber не вырезаны -> закрашиваем обратно для сравнения
    D_fill = D_r.copy()
    for cx, cy in circ:
        im = Image.new("1", shape, 0); ImageDraw.Draw(im).ellipse([(cx - 0.52) * S, (L - cy - 0.52) * S, (cx + 0.52) * S, (L - cy + 0.52) * S], fill=1)
        D_fill |= np.array(im, dtype=bool)
    diff = G_r ^ D_fill
    # пиксели расхождения дальше 0,03 мм от кромки (эрозия): грубая метрика
    from scipy import ndimage
    core = ndimage.binary_erosion(diff, iterations=2)
    res[lay] = (G_r, D_fill, diff)
    pa = G_r.sum() / S ** 2; da = D_fill.sum() / S ** 2
    ys_, xs_ = np.nonzero(G_r)
    rep.append("%s: Gerber регионов %d (LPC %d); площадь меди Gerber %.2f мм2, DXF %.2f мм2 (%.3f %%); XOR %d пикс, "
               "после эрозии 2 пикс: %d; медь X %.3f..%.3f Y %.3f..%.3f; кругов D1,0 в DXF %d, совпадают с Excellon: %s"
               % (lay, len(gp), sum(1 for p, _ in gp if p == "C"), pa, da, 100 * (pa - da) / da, diff.sum(), core.sum(),
                  xs_.min() / S, (xs_.max() + 1) / S, L - (ys_.max() + 1) / S, L - ys_.min() / S, len(circ),
                  sorted(circ) == sorted((round(x, 3), round(y, 3)) for x, y in holes)))
    # зеркальная проверка: XOR с зеркальным по X
    rep.append("   %s: XOR зеркала Gerber по X с DXF: %d пикс (большое -> слой не зеркален)" % (lay, (G_r[:, ::-1] ^ D_fill).sum()))
# сторона: микрополоска с площадками должна быть на Top, полоса земли 40 мм - на Bot
G_t, G_b = res["Top"][0], res["Bottom"][0]
row = int(round((L - 2.6) * S))
def spans(r):
    v = r[row].astype(int); d = np.diff(np.r_[0, v, 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
    return ["%.2f..%.2f" % (a / S - 45.5, b / S - 45.5) for a, b in zip(s, e)]
rep.append("Сечение y=2,6 (координаты модели): Top %s; Bot %s" % (spans(G_t), spans(G_b)))
row = int(round((L - 150) * S))
rep.append("Сечение y=150: Top %s; Bot %s" % (spans(G_t), spans(G_b)))
print("\n".join(rep))
(OUT / "gerber_indep.txt").write_text("\n".join(rep), encoding="utf-8")
# картинка: Top оранжевый, Bot синий полупрозрачный, отверстия, контур
img = np.full((shape[1], shape[0], 3), 235, np.uint8)
img[res["Bottom"][0]] = (60, 110, 200)
img[res["Top"][0]] = (205, 125, 50)
img[res["Top"][0] & res["Bottom"][0]] = (120, 80, 120)
im = Image.fromarray(img); dr = ImageDraw.Draw(im)
for x, y in holes:
    dr.ellipse([(x - 0.5) * S, (L - y - 0.5) * S, (x + 0.5) * S, (L - y + 0.5) * S], fill=(255, 255, 255), outline=(0, 0, 0))
for (x1, y1), (x2, y2) in ol:
    dr.line([(x1 * S, (L - y1) * S), (x2 * S, (L - y2) * S)], fill=(0, 0, 0), width=3)
im.resize((shape[0] // 5, shape[1] // 5)).save(OUT / "gerber_render.png")
im.crop((int(35 * S), int((L - 8) * S), int(56 * S), int(L * S))).resize((1050, 400)).save(OUT / "gerber_render_feed.png")
for lay in ("Top", "Bottom"):
    d = res[lay][2]
    Image.fromarray((~d * 255).astype(np.uint8)).resize((shape[0] // 5, shape[1] // 5)).save(OUT / ("xor_%s.png" % lay))
