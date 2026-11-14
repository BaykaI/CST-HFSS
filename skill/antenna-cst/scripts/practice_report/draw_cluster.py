# -*- coding: utf-8 -*-
"""Схема вычислительного кластера CST DC: контроллер PISHE-510 + 11 узлов PISH-511."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1800, 1100
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
F = "C:/Windows/Fonts/times.ttf"
f_big = ImageFont.truetype(F, 40)
f_mid = ImageFont.truetype(F, 34)
f_sml = ImageFont.truetype(F, 28)


def box(x0, y0, x1, y1, lines, fill="white", width=4, fonts=None):
    d.rectangle([x0, y0, x1, y1], outline="black", width=width, fill=fill)
    fonts = fonts or [f_mid] * len(lines)
    hs = [d.textbbox((0, 0), t, font=f)[3] for t, f in zip(lines, fonts)]
    total = sum(hs) + 8 * (len(lines) - 1)
    y = (y0 + y1) / 2 - total / 2
    for t, f, h in zip(lines, fonts, hs):
        w = d.textbbox((0, 0), t, font=f)[2]
        d.text(((x0 + x1) / 2 - w / 2, y), t, font=f, fill="black")
        y += h + 8


# Контроллер
cx0, cy0, cx1, cy1 = 560, 40, 1240, 250
box(cx0, cy0, cx1, cy1,
    ["Управляющая ЭВМ PISHE-510", "DC Main Controller (порт 36900)",
     "DC Solver Server (порт 36901)", "CST Studio Suite 2026, Python 3.12"],
    fill=(235, 235, 235), width=5, fonts=[f_big, f_sml, f_sml, f_sml])

# Коммутатор
sx0, sy0, sx1, sy1 = 480, 350, 1320, 440
box(sx0, sy0, sx1, sy1, ["Коммутатор Ethernet 1 Гбит/с, сеть 172.16.40.0/22"], fonts=[f_mid])
d.line([(900, cy1), (900, sy0)], fill="black", width=5)

# Узлы
names = ["PISH-511-01", "PISH-511-02", "PISH-511-03", "PISH-511-04", "PISH-511-05", "PISH-511-06",
         "PISH-511-07", "PISH-511-08", "PISH-511-09", "PISH-511-10", "PISH-511-11"]
bw, bh = 270, 150
gap = 20
per_row = 6
row_y = [560, 800]
bus_y = 500
d.line([(900, sy1), (900, bus_y)], fill="black", width=5)
x_left = (W - (per_row * bw + (per_row - 1) * gap)) / 2
d.line([(x_left + bw / 2, bus_y), (x_left + (per_row - 1) * (bw + gap) + bw / 2, bus_y)], fill="black", width=5)
for i, n in enumerate(names):
    r, c = divmod(i, per_row)
    if r == 1:
        c += 0.5  # вторая строка - 5 узлов, по центру
    x0 = x_left + c * (bw + gap)
    y0 = row_y[r]
    box(x0, y0, x0 + bw, y0 + bh, ["Узел " + n[-2:].lstrip("0").rjust(2, " ").strip(), n, "DC Solver Server"],
        fonts=[f_mid, f_sml, f_sml])
    if r == 0:
        d.line([(x0 + bw / 2, bus_y), (x0 + bw / 2, y0)], fill="black", width=4)
    else:
        # ко второму ряду - от нижней кромки верхнего ряда через общую шину
        pass
# шина второго ряда
bus2 = row_y[0] + bh + 45
xa = x_left + 0.5 * (bw + gap) + bw / 2
xb = x_left + 4.5 * (bw + gap) + bw / 2
d.line([(xa, bus2), (xb, bus2)], fill="black", width=5)
d.line([(x_left + bw / 2, bus_y), (x_left + bw / 2, bus_y)], fill="black", width=4)
# вертикаль от первой шины к второй - слева от узлов первого ряда
xv = x_left - 40
d.line([(x_left + bw / 2, bus_y), (xv, bus_y)], fill="black", width=5)
d.line([(xv, bus_y), (xv, bus2)], fill="black", width=5)
d.line([(xv, bus2), (xa, bus2)], fill="black", width=5)
for i in range(5):
    x0 = x_left + (i + 0.5) * (bw + gap)
    d.line([(x0 + bw / 2, bus2), (x0 + bw / 2, row_y[1])], fill="black", width=4)

d.text((40, H - 70), "Всего 12 ЭВМ: 1 управляющая + 11 расчётных узлов; задания — параметрические переборы CST",
       font=f_sml, fill="black")
im.save("C:/WORK/practice_report/img/cluster.png")
print("ok")
