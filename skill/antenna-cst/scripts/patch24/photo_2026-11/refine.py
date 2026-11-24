# -*- coding: utf-8 -*-
"""Уточнение маски платы прямыми кромками: refine.py <фото> <имя> cx0 cy0 [q=0.7] [r=18] [tol=6] [minlen=90]
Берёт stage/<имя>_alpha.png (координаты кадра с началом cx0, cy0), строит выпуклый многоугольник стопки плат
по ядру маски, подгоняет каждую длинную сторону по точкам контура (квантиль q расстояний наружу), добавляет
выступы (винты, разъём) из исходной маски. Результат: stage/<имя>_final.png (RGBA по габариту), _final_alpha.png,
_poly.json и просмотры на трёх фонах."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull

ST = Path(r"C:\WORK\patch24\photo_2026-11\stage")
src, name, cx0, cy0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
opt = dict(a.split("=", 1) for a in sys.argv[5:])
Q, R, TOL, MINLEN = float(opt.get("q", 0.7)), int(opt.get("r", 18)), float(opt.get("tol", 6)), float(opt.get("minlen", 90))
SS = 4

alpha = np.asarray(Image.open(ST / (name + "_alpha.png"))).astype(np.float32) / 255
H, W = alpha.shape
rgb = np.asarray(Image.open(src).convert("RGB").crop((cx0, cy0, cx0 + W, cy0 + H))).astype(np.float32) / 255

M = alpha > 0.5
lab, n = ndi.label(M)
if n > 1:
    M = lab == 1 + int(np.argmax(ndi.sum(M, lab, range(1, n + 1))))
M = ndi.binary_fill_holes(M)
yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
disk = xx * xx + yy * yy <= R * R
core = ndi.binary_opening(M, structure=disk)
ys, xs = np.nonzero(core ^ ndi.binary_erosion(core))
pts = np.c_[xs, ys].astype(float)
hull = pts[ConvexHull(pts).vertices]


def dp(p, tol):
    """Дуглас-Пекер для замкнутого многоугольника."""
    def rec(a):
        if len(a) < 3:
            return a
        s, e = a[0], a[-1]
        d = e - s
        L = np.hypot(*d) + 1e-9
        dist = np.abs(d[0] * (a[:, 1] - s[1]) - d[1] * (a[:, 0] - s[0])) / L
        i = int(np.argmax(dist))
        if dist[i] > tol:
            return np.vstack([rec(a[:i + 1])[:-1], rec(a[i:])])
        return np.vstack([s, e])
    i0 = int(np.argmax(p[:, 0] + p[:, 1]))
    p = np.roll(p, -i0, axis=0)
    j = int(np.argmax(np.hypot(*(p - p[0]).T)))          # самая дальняя точка делит замкнутый контур на две ломаные
    a1 = rec(p[:j + 1])
    a2 = rec(np.vstack([p[j:], p[:1]]))
    return np.vstack([a1[:-1], a2[:-1]])


poly = dp(hull, TOL)
# контурные точки исходной маски
by, bx = np.nonzero(M ^ ndi.binary_erosion(M))
B = np.c_[bx, by].astype(float)
cen = poly.mean(0)
lines = []
for i in range(len(poly)):
    a, b = poly[i], poly[(i + 1) % len(poly)]
    d = b - a
    L = np.hypot(*d)
    if L < MINLEN:
        continue
    t = d / L
    nrm = np.array([t[1], -t[0]])
    if np.dot(nrm, (a + b) / 2 - cen) < 0:
        nrm = -nrm
    rel = B - a
    s = rel @ t
    off = rel @ nrm
    sel = (s > 0.12 * L) & (s < 0.88 * L) & (np.abs(off) < 30)
    o = float(np.quantile(off[sel], Q)) if sel.sum() > 20 else 0.0
    lines.append((a + nrm * o, t, nrm, o, int(sel.sum()), L))


def inter(l1, l2):
    p1, t1 = l1[0], l1[1]
    p2, t2 = l2[0], l2[1]
    A = np.array([t1, -t2]).T
    if abs(np.linalg.det(A)) < 1e-6:
        return None
    u = np.linalg.solve(A, p2 - p1)
    return p1 + t1 * u[0]


verts = []
for i in range(len(lines)):
    v = inter(lines[i - 1], lines[i])
    if v is not None:
        verts.append(v)
verts = np.array(verts)
# многоугольник с запасом разрешения
img = Image.new("L", (W * SS, H * SS), 0)
ImageDraw.Draw(img).polygon([(float(x) * SS + SS / 2, float(y) * SS + SS / 2) for x, y in verts], fill=255)
P = np.asarray(img.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
Pb = P > 0.5
# выступы за многоугольником: винты, разъём (из исходной маски, без тонких зубцов)
rr = 5
yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
pr = M & ~ndi.binary_dilation(Pb, iterations=3)
pr = ndi.binary_opening(pr, structure=xx * xx + yy * yy <= rr * rr)
lab, n = ndi.label(pr)
near = ndi.binary_dilation(Pb, iterations=10)
keep = np.zeros_like(pr)
for k in range(1, n + 1):
    c = lab == k
    if c.sum() > 400 and (c & near).any():
        keep |= c
keep = ndi.binary_dilation(keep, iterations=3) & (alpha > 0.05)
A = np.maximum(P, np.where(keep, alpha, 0))
A = np.where(Pb, 1.0, A)
# цвет краевых пикселей: от ближайших внутренних (без ореола фона)
inner = ndi.binary_erosion(A > 0.98, iterations=2)
idx = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True)
col = np.where(((A > 0) & ~inner)[..., None], rgb[idx[0], idx[1]], rgb)
rgba = np.dstack([np.clip(col * 255, 0, 255), A * 255]).astype(np.uint8)
ys, xs = np.nonzero(A > 0.02)
m = 40
bxx = (max(xs.min() - m, 0), max(ys.min() - m, 0), min(xs.max() + m, W), min(ys.max() + m, H))
cut = Image.fromarray(rgba, "RGBA").crop(bxx)
cut.save(ST / (name + "_final.png"))
Image.fromarray((A * 255).astype(np.uint8)).save(ST / (name + "_final_alpha.png"))
json.dump(dict(origin=[cx0, cy0], verts=verts.tolist(), offsets=[l[3] for l in lines], npts=[l[4] for l in lines],
               bbox=[int(v) for v in bxx]), open(ST / (name + "_poly.json"), "w"), indent=1)
for bgname, c in (("white", (255, 255, 255)), ("dark", (60, 60, 64)), ("mag", (255, 0, 255))):
    bg = Image.new("RGB", cut.size, c)
    bg.paste(cut, (0, 0), cut)
    s = 1800 / max(bg.size)
    if s < 1:
        bg = bg.resize((int(bg.width * s), int(bg.height * s)), Image.LANCZOS)
    bg.save(ST / ("%s_final_%s.jpg" % (name, bgname)), quality=90)
print(name, "вершин", len(verts), "сдвиги сторон, px:", " ".join("%.1f(%d)" % (l[3], l[4]) for l in lines),
      "| выступов", int(ndi.label(keep)[1]), "| габарит", cut.size)
