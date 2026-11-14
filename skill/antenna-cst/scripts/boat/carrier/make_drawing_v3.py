# -*- coding: utf-8 -*-
"""Сборочный чертёж платы-носителя v3: A3, М 2:1, рамка и штамп по ЕСКД (drawlib). Координаты — из make_carrier_v3.py."""
import sys, os
sys.path.insert(0, r"C:\WORK\calkit")
from drawlib import Sheet, LW_MAIN, LW_THIN
from matplotlib.backends.backend_pdf import PdfPages

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_v3")
os.makedirs(OUT, exist_ok=True)
K = 2.0
OX, OY = 30.0, 92.0
BW, BH = 104.0, 72.0
def X(x): return OX + K * x
def Y(y): return OY + K * (BH - y)
def P(x, y): return (X(x), Y(y))

sh = Sheet("A3", title="Сигнализация лодки\nПлата-носитель модулей v3\nСборочный чертёж", code="СГЛ.687281.002 СБ",
           material="", scale="2:1", mass="—")
sh.rect(X(0), Y(BH), K * BW, K * BH, 0.7)

def pad(x, y, d=1.9, square=False):
    if square:
        sh.rect(X(x) - K * d / 2, Y(y) - K * d / 2, K * d, K * d, LW_MAIN)
    else:
        sh.circle(P(x, y), K * d / 2, LW_MAIN)
    sh.circle(P(x, y), K * 0.45, LW_THIN)

def body(x1, y1, x2, y2, lw=LW_MAIN, ls="-"):
    pts = [P(x1, y1), P(x2, y1), P(x2, y2), P(x1, y2)]
    for a, b in zip(pts + [pts[0]], (pts + [pts[0]])[1:]):
        sh.line(a, b, lw, ls=ls)

def t(x, y, s, size=0.714, rot=0, ha="center", va="center"):
    sh.text(X(x), Y(y), s, size=size, rot=rot, ha=ha, va=va)

# ---------------- Wio-E5 mini вертикально
WXC, WXA, WY1 = 9.0, 26.78, 41.2
wio_A = ["5V", "3V3", "DIO", "CLK", "RST", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"]
wio_C = ["GND", "SCL", "SDA", "A4", "A3", "RX", "TX", "D0", "RX1", "TX1", "RX2", "TX2"]
for i in range(12):
    pad(WXA, WY1 + i * 2.54, square=(i == 0)); pad(WXC, WY1 + i * 2.54, square=(i == 0))
    t(WXA + 2.6, WY1 + i * 2.54, wio_A[i], 0.55, ha="left"); t(WXC - 2.6, WY1 + i * 2.54, wio_C[i], 0.55, ha="right")
body(WXA - 1.27, WY1 - 1.27, WXA + 1.27, WY1 + 11 * 2.54 + 1.27)
body(WXC - 1.27, WY1 - 1.27, WXC + 1.27, WY1 + 11 * 2.54 + 1.27)
body(WXC, 25.0, WXA, 75.0, LW_THIN, ls=(0, (6, 3)))        # силуэт Wio: USB-торец y=25, антенный торец y=75 (за краем)
t(15.3, 48.0, "Wio-E5 mini", 0.5); t(15.3, 51.2, "USB ▲ антенна ▼", 0.5)
t(15.3, 54.4, "SMA за краем", 0.5)
t(WXC + 1.6, 38.3, "JWC", 0.714, ha="left"); t(WXA - 1.6, 38.3, "JWA", 0.714, ha="right")

# ---------------- ADuM1201
AXL, AXR = 45.5, 65.82
AY0 = [30.0, 44.0, 58.0]
FLIP = [True, False, True]
for k, y0 in enumerate(AY0, 1):
    l = ["VDD1", "VOA", "VIB", "GND1"]; r = ["VDD2", "VIA", "VOB", "GND2"]
    if FLIP[k - 1]:
        l, r = l[::-1], r[::-1]
    for i in range(4):
        pad(AXL, y0 + i * 2.54, square=(l[i] == "VDD1")); pad(AXR, y0 + i * 2.54, square=(r[i] == "VDD2"))
        t(AXL - 2.6, y0 + i * 2.54, l[i], 0.5, ha="right")
        t(AXR - 2.6, y0 + i * 2.54, r[i], 0.5, ha="right")
    body(AXL - 1.6, y0 - 1.6, AXR + 1.6, y0 + 9.2, LW_THIN, ls=(0, (6, 3)))
    t(55.7, y0 + 2.6, "U%d" % k, 1.0); t(55.7, y0 + 5.2, "ADuM1201", 0.55)
    if FLIP[k - 1]:
        t(55.7, y0 + 7.4, "перевёрнут", 0.55)

# ---------------- DC-DC
DCX, DCY = 48.0, 8.0
for i, nm in enumerate(["GND", "+Vin", "0V", "+Vo"]):
    pad(DCX + i * 2.54, DCY, square=(i == 0)); t(DCX + i * 2.54, DCY + 5.0 + (1.6 if i % 2 else 0), nm, 0.5)
body(46.0, 5.0, 57.7, 11.0)
t(46.0, 16.5, "PS1 B0505S-1W: вывод 1 у точки; ось выводов 8 мм от верха", 0.55)

# ---------------- LDO
LDX, LDY, LDR = 71.0, 4.4, 21.4
pad(LDX, LDY, square=True); pad(LDX, LDY + 2.54); pad(LDX + LDR, LDY, square=True); pad(LDX + LDR, LDY + 2.54)
t(LDX - 2.4, LDY, "VIN", 0.5, ha="right"); t(LDX - 2.4, LDY + 2.54, "GND", 0.5, ha="right")
t(LDX + LDR + 2.4, LDY, "VOUT", 0.5, ha="left"); t(LDX + LDR + 2.4, LDY + 2.54, "GND", 0.5, ha="left")
body(LDX - 1.27, LDY - 1.27, LDX + 1.27, LDY + 2.54 + 1.27); body(LDX + LDR - 1.27, LDY - 1.27, LDX + LDR + 1.27, LDY + 2.54 + 1.27)
body(LDX - 1.8, LDY - 3.1, LDX + LDR + 1.8, LDY + 2.54 + 3.1, LW_THIN, ls=(0, (6, 3)))
t(LDX + LDR / 2, LDY + 1.27, "JLI  AMS1117  JLO", 0.6)

# ---------------- LIS3DH
LX, LY0 = 77.5, 24.92
lis = ["VCC", "GND", "SCL", "SDA", "SDO", "CS", "INT1", "INT2", "ADC1", "ADC2", "ADC3"]
for i, nm in enumerate(lis):
    pad(LX, LY0 + i * 2.54, square=(i == 0))
    t(LX + 2.4, LY0 + i * 2.54, nm, 0.5, ha="left")
body(LX - 1.27, LY0 - 1.27, LX + 1.27, LY0 + 10 * 2.54 + 1.27)
body(LX - 1.3, LY0 - 1.5, LX + 12.5, LY0 + 27.0, LW_THIN, ls=(0, (6, 3)))
t(85.0, 53.6, "JS  LIS3DH", 0.714)

# ---------------- клеммник
pad(92.5, 62.0, square=True); pad(97.58, 62.0)
body(90.0, 56.8, 100.1, 66.0)
t(95.0, 70.8, "JX  ШЛЕЙФ", 0.714); t(92.5, 51.5, "1 ADC1", 0.5); t(97.58, 51.5, "2 GND", 0.5)

# ---------------- перемычки
JUMP = [("J1", (48.0, 30.0), (48.0, 55.0)), ("J3", (68.0, 25.0), (68.0, 41.0)), ("J4", (70.6, 37.2), (70.6, 30.4))]
for ref, a, b in JUMP:
    pad(*a); pad(*b); sh.line(P(*a), P(*b), 1.0)
t(49.6, 40.8, "J1", 0.714, ha="left"); t(65.0, 23.0, "J3", 0.714); t(70.6, 28.2, "J4", 0.6)

# барьер
for ya, yb in [(5.0, 14.8), (26.0, 28.4), (39.2, 42.4), (53.2, 56.4), (67.2, 69.8)]:
    sh.line(P(57.0, ya), P(57.0, yb), LW_THIN, ls=(0, (10, 4)))
t(57.0, 71.0, "граница развязки", 0.55)
t(12.0, 6.5, "сторона 1: питание от Wio", 0.714); t(80.0, 13.5, "сторона 2: развязана", 0.6)

# ---------------- размеры
sh.dim(P(0, BH), P(BW, BH), -16, "104", "h")
sh.dim(P(0, 0), P(0, BH), -10, "72", "v")
YB = WY1 + 11 * 2.54
sh.dim(P(0, YB), P(WXC, YB), -13.7, "9", "h", tpos=0.5)
sh.dim(P(WXC, YB), P(WXA, YB), -13.7, "17,78", "h")
sh.dim(P(WXA, YB), P(AXL, YB), -13.7, "18,72", "h")
sh.dim(P(AXL, AY0[0]), P(AXR, AY0[0]), 18, "20,32", "h")
sh.dim(P(AXR, AY0[0]), P(BW, AY0[0]), 18, "38,18", "h")
sh.dim(P(WXA, 0), P(WXA, WY1), -4, "41,2", "v")
sh.dim(P(WXA, WY1), P(WXA, WY1 + 11 * 2.54), -4, "11×2,54=27,94", "v")
sh.dim(P(AXR, 0), P(AXR, AY0[1]), 20, "44", "v", tpos=0.8)
sh.dim(P(AXR, AY0[1]), P(AXR, AY0[2]), 20, "14", "v", tpos=0.75)
sh.dim(P(LX, 0), P(LX, LY0), -9, "24,92", "v", tpos=0.8)
sh.dim(P(LX, LY0), P(LX, LY0 + 10 * 2.54), -9, "10×2,54=25,4", "v", tpos=0.9)
sh.dim(P(0, DCY), P(DCX, DCY), -5, "48", "h")
sh.dim(P(DCX, DCY), P(DCX + 7.62, DCY), 5, "7,62", "h", size=0.8)
sh.dim(P(LDX, LDY), P(LDX + LDR, LDY), 14, "21,4", "h")
sh.dim(P(LDX + LDR, 0), P(LDX + LDR, LDY), 13, "4,4", "v", size=0.8)
sh.dim(P(LDX + LDR, BH), P(BW, BH), -14, "11,6", "h")
sh.dim(P(97.58, 62), P(97.58, BH), 10, "10", "v")
sh.dim(P(92.5, 62), P(97.58, 62), -13, "5,08", "h", size=0.6)

# ---------------- таблицы
tx, ty = 245, 290
sh.text(tx + 85, ty + 4.0, "Состав (что куда вставляется)", size=1.0)
rows = [
    ["JWA, JWC", "гнёзда 1×12 — Wio-E5 mini (ряды 17,78); ряд 5V…D9 справа, USB вверх, SMA вниз за край", "2"],
    ["U1…U3", "модули ADuM1201 на гнёздах 2×(1×4), ряды 20,32; U1 и U3 перевёрнуты", "3"],
    ["JS", "гнездо 1×11 — модуль LIS3DH, VCC сверху", "1"],
    ["JLI, JLO", "гнёзда 1×2 — модуль AMS1117-3.3 вдоль кромки: слева VIN/GND (вход), справа VOUT/GND (выход); 21,4", "2"],
    ["PS1", "B0505S-1W впаять; 1 = GND(−Vin), 2 = +Vin, 3 = 0V, 4 = +Vo; 1 у точки, слева", "1"],
    ["JX", "клеммник 2 конт. 5,08: 1 = ADC1 LIS, 2 = GND развязанной стороны", "1"],
    ["J1, J3, J4", "перемычки проводом в изоляции, сверху", "3"],
]
sh.table(tx, ty, ["Поз.", "Что ставится", "Кол."], rows, [20, 138, 12], h=6.5, size=0.6)
ty2 = ty - 6.5 * (len(rows) + 1) - 12
sh.text(tx + 85, ty2 + 4.0, "Сигналы: Wio-E5 → ADuM → LIS3DH", size=1.0)
rows2 = [
    ["MOSI (PA10)", "U1 VIB→VOB", "SDA", "данные к LIS"],
    ["MISO (PB14)", "U1 VOA←VIA", "SDO", "данные от LIS"],
    ["SCK (PB13)", "U2 VIB→VOB", "SCL", "тактовая SPI (через J4)"],
    ["NSS (PB9)", "U2 VOA←VIA=VDD2", "—", "не используется, читает 1"],
    ["D10 (PB10)", "U3 VIB→VOB", "CS", "выбор кристалла"],
    ["D9 (PA9)", "U3 VOA←VIA", "INT1", "прерывание от движения"],
    ["3V3 / GND / 5V", "VDD1 / GND1 / PS1", "—", "питание стороны 1"],
    ["—", "VDD2 / GND2", "VCC / GND", "3V3_ISO с LDO"],
]
sh.table(tx, ty2, ["Wio-E5", "ADuM", "LIS3DH", "назначение"], rows2, [32, 42, 22, 74], h=6.5, size=0.6)

notes = [
    "Плата односторонняя: медь снизу, детали и перемычки сверху. Дорожка 0,6, зазор 0,6, площадки Ø1,9/0,9 (B0505S Ø1,0).",
    "Комплект для фрезы (boat_v3_FREZA_zerkalo.zip) уже зеркальный — резать без зеркалирования.",
    "Земли сторон 1 и 2 не соединять; граница развязки показана штриховой. Крепёжные отверстия сверлить по месту.",
    "Шлейф: JX-1 = вход ADC1 акселерометра, JX-2 = GND_ISO; делитель (1,8 кОм к 3V3_ISO) собирается снаружи.",
]
yy = 96
for i, s in enumerate(notes, 1):
    sh.text(245, yy - 6 * (i - 1), "%d. %s" % (i, s), ha="left", size=0.6)

bad = sh.check()
open(os.path.join(OUT, "drawing_check.txt"), "w", encoding="utf-8").write(chr(10).join(bad))
print("overlaps:", len(bad))
pdf = PdfPages(os.path.join(OUT, "assembly_drawing_v3.pdf"))
sh.save(pdf, os.path.join(OUT, "assembly_drawing_v3.png"))
pdf.close()
print("saved")
