# -*- coding: utf-8 -*-
"""Сборочный чертёж однослойной платы-носителя (v2): лист A3, масштаб 2:1, рамка и штамп по ЕСКД (drawlib)."""
import sys, os
sys.path.insert(0, r"C:\WORK\calkit")
import drawlib
from drawlib import Sheet, LW_MAIN, LW_THIN
from matplotlib.backends.backend_pdf import PdfPages

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_1l")
os.makedirs(OUT, exist_ok=True)

K = 2.0                       # масштаб 2:1
OX, OY = 30.0, 92.0           # левый нижний угол платы на листе
BW, BH = 104.0, 72.0
def X(x): return OX + K * x
def Y(y): return OY + K * (BH - y)          # плата рисуется в своих координатах (y вниз)
def P(x, y): return (X(x), Y(y))

sh = Sheet("A3", title="Сигнализация лодки\nПлата-носитель модулей\nСборочный чертёж", code="СГЛ.687281.001 СБ",
           material="", scale="2:1", mass="—")

# ---------------------------------------------------------------- контур, отверстия
sh.rect(X(0), Y(BH), K * BW, K * BH, 0.7)
HOLES = [(5, 5), (97, 8), (5, 67), (99, 66)]
for (x, y) in HOLES:
    sh.circle(P(x, y), K * 1.6, LW_MAIN)
    sh.cross(P(x, y), K * 1.6)

def pad(x, y, d=1.9, square=False):
    if square:
        sh.rect(X(x) - K * d / 2, Y(y) - K * d / 2, K * d, K * d, LW_MAIN)
    else:
        sh.circle(P(x, y), K * d / 2, LW_MAIN)
    sh.circle(P(x, y), K * 0.45, LW_THIN)

def body(x1, y1, x2, y2, lw=LW_MAIN, ls="-"):
    pts = [P(x1, y1), P(x2, y1), P(x2, y2), P(x1, y2)]
    seq = pts + [pts[0]]
    for a, b in zip(seq[:-1], seq[1:]):
        sh.line(a, b, lw, ls=ls)

def t(x, y, s, size=0.714, rot=0, ha="center", va="center"):
    sh.text(X(x), Y(y), s, size=size, rot=rot, ha=ha, va=va)

# ---------------------------------------------------------------- Wio-E5 mini: гнёзда JW1, JW2
WX0, WT, WB = 17.46, 10.0, 33.0
top = ["5V", "3V3", "DIO", "CLK", "RST", "GND", "MOSI", "MISO", "NSS", "SCK", "D10", "D9"]
bot = ["TX2", "RX2", "TX1", "RX1", "D0", "TX", "RX", "A3", "A4", "SDA", "SCL", "GND"]   # от антенны к USB
for i in range(12):
    pad(WX0 + i * 2.54, WT, square=(i == 0)); pad(WX0 + i * 2.54, WB, square=(i == 11))
body(WX0 - 1.27, WT - 1.27, WX0 + 11 * 2.54 + 1.27, WT + 1.27)
body(WX0 - 1.27, WB - 1.27, WX0 + 11 * 2.54 + 1.27, WB + 1.27)
for i, nm in enumerate(top):
    t(WX0 + i * 2.54, WT + 3.6, nm, 0.6, rot=90, va="top")
for i, nm in enumerate(bot):
    t(WX0 + (11 - i) * 2.54, WB - 3.6, nm, 0.6, rot=90, va="bottom")
# силуэт самой платы Wio (ставится сверху на гнёзда): 50 × 23, USB слева
body(WX0 - 16.19, WT, WX0 - 16.19 + 50.0, WB, LW_THIN, ls=(0, (6, 3)))
t(WX0 + 10, 21.5, "Wio-E5 mini  (USB ◄  антенна ►)", 0.714)
t(WX0 - 7.0, 21.5, "USB", 0.6, rot=90)

# ---------------------------------------------------------------- ADuM1201: U1..U3
AXL, AXR = 58.0, 78.32
AY0 = [8.0, 22.0, 36.0]
FLIP = [False, True, False]
for k, y0 in enumerate(AY0, 1):
    l = ["VDD1", "VOA", "VIB", "GND1"]; r = ["VDD2", "VIA", "VOB", "GND2"]
    if FLIP[k - 1]:
        l, r = l[::-1], r[::-1]
    for i in range(4):
        pad(AXL, y0 + i * 2.54, square=(l[i] == "VDD1")); pad(AXR, y0 + i * 2.54, square=(r[i] == "VDD2"))
        t(AXL - 2.6, y0 + i * 2.54, l[i], 0.55, ha="right")
        t(AXR - 2.6, y0 + i * 2.54, r[i], 0.55, ha="right")
    body(AXL - 1.6, y0 - 1.6, AXR + 1.6, y0 + 9.2, LW_THIN, ls=(0, (6, 3)))
    t(68.0, y0 + 3.0, "U%d" % k, 1.0)
    t(68.0, y0 + 5.8, "ADuM1201", 0.6)
    if FLIP[k - 1]:
        t(68.0, y0 + 8.2, "перевёрнут", 0.6)

# ---------------------------------------------------------------- DC-DC PS1
DCX, DCY = 60.0, 58.0
for i, nm in enumerate(["+Vin", "−Vin", "+Vo", "−Vo"]):
    pad(DCX + i * 2.54, DCY, square=(i == 0))
    t(DCX + i * 2.54, DCY - 3.4, nm, 0.45, rot=90, va="bottom")
body(57.97, 55.0, 69.65, 61.0, LW_THIN, ls=(0, (6, 3)))
t(63.8, 64.6, "PS1  B0505S-1W", 0.714)

# ---------------------------------------------------------------- LDO JL
LDX, LDY = 88.0, 51.5
for i, nm in enumerate(["G", "O", "I"]):
    pad(LDX, LDY + i * 2.54, square=(i == 0))
body(LDX - 1.27, LDY - 1.27, LDX + 1.27, LDY + 5.08 + 1.27)
t(88.5, 59.7, "JL: G, O, I сверху вниз", 0.55)

# ---------------------------------------------------------------- LIS3DH JS
LX, LY0 = 90.0, 19.46
lis = ["VCC", "GND", "SCL", "SDA", "SDO", "CS", "INT1", "INT2", "ADC1", "ADC2", "ADC3"]
for i, nm in enumerate(lis):
    pad(LX, LY0 + i * 2.54, square=(i == 0))
    if nm in ("CS", "INT1", "INT2"):
        t(LX + 2.4, LY0 + i * 2.54, nm, 0.55, ha="left")
    else:
        t(LX - 2.4, LY0 + i * 2.54, nm, 0.55, ha="right")
body(LX - 1.27, LY0 - 1.27, LX + 1.27, LY0 + 10 * 2.54 + 1.27)
body(LX - 1.3, LY0 - 1.5, LX + 12.5, LY0 + 27.0, LW_THIN, ls=(0, (6, 3)))     # силуэт модуля LIS
t(LX + 7.0, LY0 + 7.0, "JS", 1.0); t(LX + 7.0, LY0 + 9.8, "LIS3DH", 0.55)

# ---------------------------------------------------------------- шлейф и пассив
def axial(ref, val, x1, y1, x2, y2):
    pad(x1, y1); pad(x2, y2)
    if x1 == x2:
        body(x1 - 1.2, min(y1, y2) + 1.6, x1 + 1.2, max(y1, y2) - 1.6)
        if ref in ("R1", "R2"):
            t(x1, max(y1, y2) + 2.6 + (1.9 if ref == "R1" else 0), "%s %s" % (ref, val), 0.55)
        elif ref == "C1":
            t(x1 - 2.3, (y1 + y2) / 2, "%s %s" % (ref, val), 0.55, rot=90)
        elif ref == "C3":
            t(x1 - 2.6, (y1 + y2) / 2 + 1.0, "%s %s" % (ref, val), 0.55, rot=90)
        else:
            t(x1 + 2.3, (y1 + y2) / 2, "%s %s" % (ref, val), 0.55, rot=90)
    else:
        body(min(x1, x2) + 1.6, y1 - 1.2, max(x1, x2) - 1.6, y1 + 1.2)
        t((x1 + x2) / 2, y1 - 2.3, "%s %s" % (ref, val), 0.55)
axial("R2", "100", 92.6, 39.4, 92.6, 47.02)
axial("R1", "1k8", 96.0, 39.4, 96.0, 47.02)
axial("C3", "100n", 84.0, 47.02, 84.0, 49.56)
axial("C1", "10u", 85.4, 58.0, 85.4, 55.46)
axial("C2", "22u", 90.54, 54.04, 90.54, 51.5)
# клеммник JX: pin1 (узел) 78.58, pin2 (земля) 73.5, y=59; корпус 10,2 × ~8
pad(78.58, 59.0, square=True); pad(73.5, 59.0)
body(71.0, 55.2, 81.1, 63.4)
t(76.0, 65.2, "JX  ШЛЕЙФ", 0.714)
t(78.58, 61.6, "1 узел", 0.5); t(73.5, 61.6, "2 GND", 0.5)

# ---------------------------------------------------------------- перемычки
JUMP = [("J1", (61.0, 18.8), (61.0, 41.0)), ("J2", (87.2, 17.3), (97.6, 19.46)),
        ("J3", (76.3, 33.0), (76.3, 4.5)), ("J4", (83.5, 38.54), (87.3, 36.4))]
for ref, a, b in JUMP:
    pad(*a); pad(*b)
    sh.line(P(*a), P(*b), 1.0)
for ref, a, b in JUMP:
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if ref == "J1": t(62.6, 24.6, ref, 0.714, ha="left")
    elif ref == "J2": t(mx + 1.5, my - 2.2, ref, 0.714)
    elif ref == "J3": t(mx - 2.0, my, ref, 0.714, ha="right")
    else: t(85.4, 34.3, ref, 0.714)

# барьер изоляции
for (ya, yb) in [(1.5, 6.4), (17.2, 20.4), (31.2, 34.4), (45.2, 47.8)]:
    sh.line(P(67.0, ya), P(67.0, yb), LW_THIN, ls=(0, (10, 4)))
sh.line(P(63.8, 64.0), P(63.8, 70.5), LW_THIN, ls=(0, (10, 4)))
t(66.0, 49.0, "граница развязки", 0.6)
t(30.0, 44.0, "сторона 1: питание и земля от Wio", 0.714)
t(90.0, 68.6, "сторона 2: развязана", 0.714)

# ---------------------------------------------------------------- размеры (мм платы)
sh.dim(P(0, BH), P(BW, BH), -8, "104", "h")
sh.dim(P(0, 0), P(0, BH), -10, "72", "v")
sh.dim(P(0, 5), P(5, 5), 16, "5", "h"); sh.dim(P(5, 0), P(5, 5), -20, "5", "v")
sh.dim(P(97, 0), P(97, 8), 16, "8", "v"); sh.dim(P(97, 8), P(BW, 8), 14, "7", "h")
sh.dim(P(0, 67), P(5, 67), -18, "5", "h"); sh.dim(P(5, 67), P(5, BH), -32, "5", "v")
sh.dim(P(99, 66), P(BW, 66), -22, "5", "h"); sh.dim(P(99, 66), P(99, BH), 8, "6", "v")
sh.dim(P(0, WT), P(WX0, WT), 24, "17,46", "h")
sh.dim(P(WX0, WT), P(WX0 + 11 * 2.54, WT), 24, "11×2,54=27,94", "h")
sh.dim(P(WX0, WT), P(WX0, WB), -16, "23", "v", tpos=0.5)
sh.dim(P(AXL, AY0[0]), P(AXR, AY0[0]), 18, "20,32", "h")
sh.dim(P(BW, AY0[0]), P(AXR, AY0[0]), 8, "25,68", "h")
sh.dim(P(AXR, AY0[0]), P(AXR, AY0[1]), 4.5, "14", "v", tpos=0.22)
sh.dim(P(AXR, AY0[1]), P(AXR, AY0[2]), 4.5, "14", "v", tpos=0.22)
sh.dim(P(LX, LY0), P(LX, LY0 + 10 * 2.54), 26, "10×2,54=25,4", "v")
sh.dim(P(LX, BH), P(LX, LY0 + 10 * 2.54), 26, "27,14", "v")
sh.dim(P(LX, BH), P(BW, BH), -14, "14", "h")
sh.dim(P(DCX, DCY), P(DCX + 7.62, DCY), -22, "7,62", "h", tpos=0.5, size=0.8)
sh.dim(P(0, DCY), P(DCX, DCY), -22, "60", "h")
sh.dim(P(DCX, DCY), P(DCX, BH), -26, "14", "v")

# ---------------------------------------------------------------- таблицы справа
tx, ty = 245, 290
sh.text(tx + 85, ty + 4.0, "Состав (что куда вставляется)", size=1.0)
cols = ["Поз.", "Что ставится", "Кол."]
rows = [
    ["JW1, JW2", "гнёзда 1×12, шаг 2,54 — под отладку Wio-E5 mini (ряды 23,0)", "2"],
    ["U1…U3", "модули ADuM1201 на гнёздах 2×(1×4), ряды 20,32; U2 — перевёрнут", "3"],
    ["JS", "гнездо 1×11 — модуль LIS3DH (VCC сверху)", "1"],
    ["JL", "гнездо 1×3 — модуль AMS1117-3.3 (G, O, I сверху вниз)", "1"],
    ["PS1", "B0505S-1W впаять, вывод 1 (+Vin) слева", "1"],
    ["JX", "клеммник 2 конт. 5,08 — кабель-шлейф", "1"],
    ["R1 / R2", "1,8 кОм / 100 Ом, 0,25 Вт, шаг 7,62", "2"],
    ["C3", "100 нФ, шаг 2,54", "1"],
    ["C1 / C2", "10 мкФ / 22 мкФ, шаг 2,54 — не ставить, если есть на модуле LDO", "2"],
    ["J1…J4", "перемычки проводом в изоляции, сверху", "4"],
    ["H", "отверстия Ø3,2 под М3", "4"],
]
sh.table(tx, ty, cols, rows, [18, 140, 12], h=6.5, size=0.6)
ty2 = ty - 6.5 * (len(rows) + 1) - 12
sh.text(tx + 85, ty2 + 4.0, "Сигналы: Wio-E5 → ADuM → LIS3DH", size=1.0)
cols2 = ["Wio-E5", "ADuM", "LIS3DH", "назначение"]
rows2 = [
    ["D10 (PB10)", "U1 VIB→VOB", "CS", "выбор кристалла SPI"],
    ["D9 (PA9)", "U1 VOA←VIA", "INT1", "прерывание от движения"],
    ["SCK (PB13)", "U2 VIB→VOB", "SCL", "тактовая SPI"],
    ["NSS (PB9)", "U2 VOA←VIA=VDD2", "—", "не используется, читает 1"],
    ["MOSI (PA10)", "U3 VIB→VOB", "SDA", "данные к LIS"],
    ["MISO (PB14)", "U3 VOA←VIA", "SDO", "данные от LIS"],
    ["3V3 / GND", "VDD1 / GND1", "—", "питание стороны 1"],
    ["5V", "— (PS1 +Vin)", "—", "вход DC-DC"],
    ["—", "VDD2 / GND2", "VCC / GND", "3V3_ISO от LDO"],
]
sh.table(tx, ty2, cols2, rows2, [30, 42, 22, 76], h=6.5, size=0.6)

# ---------------------------------------------------------------- технические требования
notes = [
    "Плата односторонняя: медь снизу, все детали и перемычки сверху. Нормы: дорожка 0,6, зазор 0,6, площадки Ø1,9/0,9.",
    "Земли сторон 1 и 2 не соединять; граница развязки показана штриховой линией.",
    "Шлейф: 3V3_ISO → R1 → узел → R2 → ADC1; узел → C3 → GND_ISO; узел → JX-1; JX-2 → GND_ISO. В кабеле резистор 1 кОм.",
    "Порядок проверки: без модулей — обрыв между GND и GND_ISO; затем Wio и USB — 3,3 В на JL «O»; затем ADuM, LIS, прошивка.",
]
yy = 84
for i, s in enumerate(notes, 1):
    sh.text(245, yy - 6 * (i - 1), "%d. %s" % (i, s), ha="left", size=0.6)

bad = sh.check()
print("наездов:", len(bad))
import io
open(os.path.join(OUT, "drawing_check.txt"), "w", encoding="utf-8").write(chr(10).join(bad))
pdf = PdfPages(os.path.join(OUT, "assembly_drawing.pdf"))
sh.save(pdf, os.path.join(OUT, "assembly_drawing.png"))
pdf.close()
print("saved", OUT)
