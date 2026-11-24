# -*- coding: utf-8 -*-
"""Быстрое вырезание фона моделью u2netp (onnxruntime) с уточнением края направляемым фильтром.
u2_cut.py <фото> <имя> x0 y0 x1 y1 [r=12] [gain=8]
Модель видит только вырезку вокруг предмета (так выше эффективное разрешение), маска уточняется по самому снимку.
Выход в папку stage: <имя>_u2.png (RGBA, по габариту), <имя>_u2_white.jpg, <имя>_u2_dark.jpg, <имя>_u2_mag.jpg."""
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image
from scipy import ndimage as ndi

W = Path(r"C:\WORK\patch24\photo_2026-11")
src, name = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = [int(v) for v in sys.argv[3:7]]
opt = dict(a.split("=", 1) for a in sys.argv[7:])
R, GAIN = int(opt.get("r", 12)), float(opt.get("gain", 8))

im = Image.open(src).convert("RGB")
crop = im.crop((x0, y0, x1, y1))
cw, ch = crop.size


def u2(img, size=320):
    a = np.asarray(img.resize((size, size), Image.LANCZOS)).astype(np.float32)
    a = a / max(a.max(), 1e-6)
    a = (a - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    x = a.transpose(2, 0, 1)[None].astype(np.float32)
    sess = ort.InferenceSession(str(W / "models" / "u2netp.onnx"), providers=["CPUExecutionProvider"])
    out = sess.run(None, {sess.get_inputs()[0].name: x})[0][0, 0]
    out = (out - out.min()) / max(out.max() - out.min(), 1e-6)
    return np.asarray(Image.fromarray((out * 255).astype(np.uint8)).resize(img.size, Image.BICUBIC)).astype(np.float32) / 255


def guided(I, p, r, eps):
    """Направляемый фильтр (He и др.): p - грубая маска, I - опорное изображение (1 канал), окно (2r+1)."""
    box = lambda z: ndi.uniform_filter(z, size=2 * r + 1, mode="nearest")
    mI, mp = box(I), box(p)
    a = (box(I * p) - mI * mp) / (box(I * I) - mI * mI + eps)
    b = mp - a * mI
    return box(a) * I + box(b)


p = u2(crop)
rgb = np.asarray(crop).astype(np.float32) / 255
gray = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
yb = (rgb[..., 0] + rgb[..., 1]) / 2 - rgb[..., 2]
q = (guided(gray, p, R, 1e-4) + guided(yb, p, R, 1e-4)) / 2
alpha = np.clip((q - 0.5) * GAIN + 0.5, 0, 1)
# крупнейшая связная область
lab, n = ndi.label(alpha > 0.5)
if n > 1:
    sizes = ndi.sum(alpha > 0.5, lab, range(1, n + 1))
    keep = lab == (1 + int(np.argmax(sizes)))
    alpha = alpha * ndi.binary_dilation(keep, iterations=3)
# сжатие на 1 пиксель и замена цвета краевых пикселей на ближайший внутренний (без ореола фона)
alpha = ndi.minimum_filter(alpha, size=3)
alpha = ndi.gaussian_filter(alpha, 0.6)
inner = alpha > 0.98
idx = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True)
rgb2 = rgb[idx[0], idx[1]]
edge = (alpha > 0) & ~inner
rgb_out = np.where(edge[..., None], rgb2, rgb)
rgba = np.dstack([np.clip(rgb_out * 255, 0, 255), alpha * 255]).astype(np.uint8)
ys, xs = np.nonzero(alpha > 0.02)
m = 40
bx = (max(xs.min() - m, 0), max(ys.min() - m, 0), min(xs.max() + m, cw), min(ys.max() + m, ch))
cut = Image.fromarray(rgba, "RGBA").crop(bx)
st = W / "stage"
st.mkdir(exist_ok=True)
cut.save(st / ("%s_u2.png" % name))
for bgname, col in (("white", (255, 255, 255)), ("dark", (60, 60, 64)), ("mag", (255, 0, 255))):
    bg = Image.new("RGB", cut.size, col)
    bg.paste(cut, (0, 0), cut)
    s = 1800 / max(bg.size)
    if s < 1:
        bg = bg.resize((int(bg.width * s), int(bg.height * s)), Image.LANCZOS)
    bg.save(st / ("%s_u2_%s.jpg" % (name, bgname)), quality=90)
Image.fromarray((p * 255).astype(np.uint8)).save(st / ("%s_u2_raw.png" % name))
Image.fromarray((alpha * 255).astype(np.uint8)).save(st / ("%s_alpha.png" % name))
print("начало вырезки в исходнике", x0 + bx[0], y0 + bx[1], "альфа в координатах кадра", x0, y0)
print(name, "вырезка", cut.size, "доля предмета %.1f %%" % (100 * (alpha > 0.5).mean()))
