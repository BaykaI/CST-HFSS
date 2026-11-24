# -*- coding: utf-8 -*-
"""Маска предмета из геометрических деталей (координаты исходника): prims.py <фото> <spec.json> <имя>
spec: {"box": [x0, y0, x1, y1], "add": [деталь, ...], "sub": [деталь, ...], "u2": {"alpha": путь, "origin": [x, y],
       "clip": [деталь, ...]}}  деталь: {"poly": [[x, y], ...]} | {"rect": [x0, y0, x1, y1], "r": [tl, tr, br, bl]} |
       {"ell": [cx, cy, ax, ay]}
Выход: stage/<имя>_final.png (RGBA по габариту), _final_alpha.png, просмотры, _edge.jpg (контур поверх исходника)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ST = Path(r"C:\WORK\patch24\photo_2026-11\stage")
src, spec, name = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")), sys.argv[3]
x0, y0, x1, y1 = spec["box"]
W, H = x1 - x0, y1 - y0
SS = 4
im = Image.open(src).convert("RGB")
rgb = np.asarray(im.crop((x0, y0, x1, y1))).astype(np.float32) / 255


def draw(parts):
    img = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(img)
    T = lambda x, y: ((x - x0) * SS, (y - y0) * SS)
    for p in parts:
        if "poly" in p:
            d.polygon([T(*q) for q in p["poly"]], fill=255)
        elif "rect" in p:
            a, b, c, e = p["rect"]
            r = p.get("r", [0, 0, 0, 0])
            if max(r) == 0:
                d.rectangle([T(a, b), T(c, e)], fill=255)
            else:
                # прямоугольник со своим радиусом каждого угла: tl, tr, br, bl
                tl, tr, br, bl = [v * SS for v in r]
                (A, B), (C, E) = T(a, b), T(c, e)
                d.polygon([(A + tl, B), (C - tr, B), (C, B + tr), (C, E - br), (C - br, E), (A + bl, E), (A, E - bl), (A, B + tl)], fill=255)
                for (cx, cy, rr) in ((A + tl, B + tl, tl), (C - tr, B + tr, tr), (C - br, E - br, br), (A + bl, E - bl, bl)):
                    if rr > 0:
                        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=255)
        elif "ell" in p:
            cx, cy, ax, ay = p["ell"]
            (A, B), (C, E) = T(cx - ax, cy - ay), T(cx + ax, cy + ay)
            d.ellipse([A, B, C, E], fill=255)
    return np.asarray(img.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255


REF = ("lum", "yb", "dark")
A = draw([p for p in spec.get("add", []) if not any(k in p for k in REF)])
# детали с уточнением края по признаку (светлое на тёмном фоне - яркость "lum", золото на сером - желтизна "yb"):
# в полосе ширины w у края альфа = clip((признак-lo)/(hi-lo))
L = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
YB = (rgb[..., 0] + rgb[..., 1]) / 2 - rgb[..., 2]
for p in spec.get("add", []):
    if not any(k in p for k in REF):
        continue
    w, lo, hi = p.get("lum") or p.get("yb") or p.get("dark")
    pm = draw([p])
    inner = ndi.binary_erosion(pm > 0.5, iterations=int(w)) if w >= 1 else np.zeros(pm.shape, bool)
    if "dark" in p:
        f = np.clip((hi - L) / (hi - lo), 0, 1)          # тёмное на светлом фоне: L <= lo -> 1, L >= hi -> 0
    else:
        f = np.clip(((L if "lum" in p else YB) - lo) / (hi - lo), 0, 1)
    f = ndi.gaussian_filter(f, 0.7)
    A = np.maximum(A, np.where(inner, pm, pm * f))
if spec.get("u2"):
    u = spec["u2"]
    ua = np.asarray(Image.open(u["alpha"])).astype(np.float32) / 255
    ox, oy = u["origin"]
    full = np.zeros((H, W), np.float32)
    sx0, sy0 = max(ox, x0), max(oy, y0)
    sx1, sy1 = min(ox + ua.shape[1], x1), min(oy + ua.shape[0], y1)
    full[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = ua[sy0 - oy:sy1 - oy, sx0 - ox:sx1 - ox]
    if u.get("fill"):
        full = np.maximum(full, ndi.binary_fill_holes(full > 0.5).astype(np.float32))
    clip = draw(u["clip"]) if u.get("clip") else 1.0
    A = np.maximum(A, full * clip)
if spec.get("sub"):
    A = A * (1 - draw(spec["sub"]))
A = np.clip(A, 0, 1)
inner = ndi.binary_erosion(A > 0.98, iterations=2)
idx = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True)
col = np.where(((A > 0) & ~inner)[..., None], rgb[idx[0], idx[1]], rgb)
rgba = np.dstack([np.clip(col * 255, 0, 255), A * 255]).astype(np.uint8)
ys, xs = np.nonzero(A > 0.02)
m = 40
bb = (max(xs.min() - m, 0), max(ys.min() - m, 0), min(xs.max() + m, W), min(ys.max() + m, H))
cut = Image.fromarray(rgba, "RGBA").crop(bb)
cut.save(ST / (name + "_final.png"))
Image.fromarray((A * 255).astype(np.uint8)).save(ST / (name + "_final_alpha.png"))
for bgname, c in (("white", (255, 255, 255)), ("dark", (60, 60, 64)), ("mag", (255, 0, 255))):
    bg = Image.new("RGB", cut.size, c)
    bg.paste(cut, (0, 0), cut)
    s = 1800 / max(bg.size)
    if s < 1:
        bg = bg.resize((int(bg.width * s), int(bg.height * s)), Image.LANCZOS)
    bg.save(ST / ("%s_final_%s.jpg" % (name, bgname)), quality=90)
# контур поверх исходника (для проверки совмещения)
ov = (rgb * 255).astype(np.uint8).copy()
m2 = A > 0.5
ov[m2 ^ ndi.binary_erosion(m2)] = (0, 255, 255)
Image.fromarray(ov).save(ST / (name + "_ovl.png"))
print(name, "габарит", cut.size, "начало", x0 + bb[0], y0 + bb[1])
