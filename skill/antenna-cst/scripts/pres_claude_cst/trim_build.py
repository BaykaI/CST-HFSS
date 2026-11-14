# -*- coding: utf-8 -*-
"""Обрезка снимков CST (белый фон) -> img_s/b<NN>.png + контактный лист"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

D = Path(r"C:\WORK\pres_claude_cst")
for f in sorted((D / "img_build").glob("[0-9]*.png")):
    im = Image.open(f).convert("RGB")
    ImageDraw.Draw(im).rectangle((1290, 870, 1400, 1000), fill="white")     # значок осей
    b = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L").point(lambda v: 255 if v > 10 else 0).getbbox()
    x0, y0, x1, y1 = b
    p = 20
    im.crop((max(0, x0 - p), max(0, y0 - p), min(im.width, x1 + p), min(im.height, y1 + p))).save(D / "img_s" / ("b" + f.name))
    print(f.name, b)
th = 300
font = ImageFont.truetype("arial.ttf", 14)
gs = sorted((D / "img_s").glob("b[0-9]*.png"))
sh = Image.new("RGB", (5 * th, 2 * (th + 20)), "white")
d = ImageDraw.Draw(sh)
for j, f in enumerate(gs):
    im = Image.open(f).convert("RGB")
    im.thumbnail((th - 6, th - 6))
    x, y = (j % 5) * th, (j // 5) * (th + 20)
    sh.paste(im, (x + 3, y + 3))
    d.text((x + 3, y + th + 2), f.name, fill="black", font=font)
sh.save(D / "cand_build.png")
