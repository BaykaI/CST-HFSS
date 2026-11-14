# -*- coding: utf-8 -*-
"""Доп. вырезки (доли кадра) для слайдов"""
from PIL import Image
C = {"ku_viv8": (0.20, 0.02, 0.82, 0.98), "x48_3d": (0.22, 0.06, 0.80, 0.96), "rod_3d": (0.10, 0.10, 0.88, 0.95),
     "fv2_cut": (0.04, 0.10, 0.98, 0.95), "rex_3d": (0.26, 0.10, 0.72, 0.80), "ku_asm": (0.0, 0.0, 1.0, 0.92),
     "lsc_helix": (0.25, 0.15, 0.80, 0.85)}
for n, (a, b, c, d) in C.items():
    im = Image.open("img_s/%s.png" % n)
    w, h = im.size
    im.crop((int(a * w), int(b * h), int(c * w), int(d * h))).save("img_s/%s_c.png" % n)
im = Image.open("img_s/tee5_model.png"); w, h = im.size
im.crop((0, 0, int(0.245 * w), h)).save("img_s/tee5_cst.png")
from PIL import ImageDraw, ImageFont
fs = ["ku_viv8_c", "x48_3d_c", "rod_3d_c", "fv2_cut_c", "rex_3d_c", "tee5_cst", "lsc_helix_c", "rod_meas"]
th = 360; font = ImageFont.truetype("arial.ttf", 15)
sh = Image.new("RGB", (4 * th, 2 * (th + 24)), "white"); dr = ImageDraw.Draw(sh)
for j, f in enumerate(fs):
    im = Image.open("img_s/%s.png" % f).convert("RGB"); im.thumbnail((th - 8, th - 8))
    x, y = (j % 4) * th, (j // 4) * (th + 24); sh.paste(im, (x + 4, y + 4)); dr.text((x + 4, y + th + 2), f, fill="black", font=font)
sh.save("cand_crop.png")
