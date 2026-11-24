# -*- coding: utf-8 -*-
"""Оформленное изображение: вырезанный предмет на светлом фоне с мягкой тенью.
compose.py <имя> <выход.jpg> [W=2400] [H=1800] [fill=0.80] [shadow=1]
Берёт stage/<имя>_final.png (RGBA). Фон: светлый тёплый серый с лёгким радиальным градиентом.
Тень: размытая альфа, смещённая вниз (контактная + рассеянная)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ST = Path(r"C:\WORK\patch24\photo_2026-11\stage")
name, out = sys.argv[1], sys.argv[2]
opt = dict(a.split("=", 1) for a in sys.argv[3:])
W, H = int(opt.get("W", 2400)), int(opt.get("H", 1800))
FILL = float(opt.get("fill", 0.80))
SH = float(opt.get("shadow", 1))

cut = Image.open(ST / (name + "_final.png")).convert("RGBA")
a = np.asarray(cut)[..., 3]
ys, xs = np.nonzero(a > 8)
cut = cut.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
k = min(FILL * W / cut.width, FILL * H / cut.height)
cut = cut.resize((int(cut.width * k), int(cut.height * k)), Image.LANCZOS)
ox, oy = (W - cut.width) // 2, int((H - cut.height) * 0.46)

# фон: радиальный градиент от #f7f6f3 в центре к #e6e5e0 по краям
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (0.75 * W)) ** 2 + ((yy - H * 0.45) / (0.75 * H)) ** 2)
t = np.clip(r, 0, 1) ** 1.6
c0, c1 = np.array([247, 246, 243], np.float32), np.array([228, 227, 222], np.float32)
bg = (c0[None, None, :] * (1 - t[..., None]) + c1[None, None, :] * t[..., None]).astype(np.uint8)
canvas = Image.fromarray(bg, "RGB").convert("RGBA")

if SH > 0:
    al = cut.split()[3]
    base = Image.new("L", (W, H), 0)
    base.paste(al, (ox, oy))
    soft = base.filter(ImageFilter.GaussianBlur(max(8, int(0.022 * H))))
    soft = Image.fromarray((np.asarray(soft).astype(np.float32) * 0.30 * SH).astype(np.uint8))
    soft = soft.transform(soft.size, Image.AFFINE, (1, 0, -int(0.006 * W), 0, 1, -int(0.022 * H)))
    cont = base.filter(ImageFilter.GaussianBlur(max(3, int(0.004 * H))))
    cont = Image.fromarray((np.asarray(cont).astype(np.float32) * 0.28 * SH).astype(np.uint8))
    cont = cont.transform(cont.size, Image.AFFINE, (1, 0, 0, 0, 1, -int(0.005 * H)))
    for m in (soft, cont):
        dark = Image.new("RGBA", (W, H), (60, 55, 45, 0))
        dark.putalpha(m)
        canvas = Image.alpha_composite(canvas, dark)
canvas.alpha_composite(cut, (ox, oy))
canvas.convert("RGB").save(out, quality=93, subsampling=0)
print(out, (W, H), "масштаб %.3f" % k)
