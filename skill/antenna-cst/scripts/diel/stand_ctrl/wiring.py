# -*- coding: utf-8 -*-
"""Схема подключения блока управления стендом -> Схема_подключения.png / .pdf"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

fig, ax = plt.subplots(figsize=(16.5, 11.5))
ax.set_xlim(0, 165)
ax.set_ylim(0, 115)
ax.axis("off")


def box(x, y, w, h, title, sub=None, fc="#eef3f8"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=fc, ec="#24384d", lw=1.4))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=10, weight="bold")
    if sub:
        ax.text(x + w / 2, y + h - 4.8, sub, ha="center", va="top", fontsize=8.3, color="#3b4b5c")


def pin(x, y, label, side):
    """side: 'l' - вывод на левой грани, 'r' - на правой, 'b' - на нижней/верхней (подпись над)."""
    ax.add_patch(Circle((x, y), 0.55, fc="white", ec="#24384d", lw=1.0, zorder=5))
    if side == "l":
        ax.text(x + 1.4, y, label, ha="left", va="center", fontsize=8.5)
    elif side == "r":
        ax.text(x - 1.4, y, label, ha="right", va="center", fontsize=8.5)
    elif label:
        ax.text(x, y - 1.6, label, ha="center", va="top", fontsize=8.5)


def dot(x, y):
    ax.add_patch(Circle((x, y), 0.7, fc="#24384d", ec="none", zorder=6))


def wire(pts, c="#24384d", lw=1.6):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round", zorder=3)


RED, BLK, BLU, GRN, ORG, VIO, MOT = "#c0392b", "#222222", "#1f5f8b", "#2e8b57", "#d35400", "#7d3c98", "#6b5b3e"

# ---- ESP32-C3
box(60, 30, 32, 56, "ESP32-C3", "SuperMini / DevKitM-1\nрадио не включается")
for k, y in (("GPIO3", 78), ("GPIO10", 73), ("GPIO6", 60), ("GPIO7", 55), ("3V3", 48), ("5V", 42), ("GND", 36)):
    pin(60, y, k, "l")
for k, y in (("GPIO4", 78), ("GPIO5", 73), ("GND", 40)):
    pin(92, y, k, "r")
ax.text(76, 32.5, "GPIO8 - светодиод (встроенный)", ha="center", fontsize=7.8, color="#3b4b5c")
pin(76, 86.4, "", "b")
ax.text(74.5, 88.6, "USB-C", ha="right", fontsize=8.5)
wire([(76, 86.4), (76, 99), (30.4, 99)], c=BLK, lw=2.4)
box(4, 93, 26, 11, "ПК: ВАЦ + stand.py", "USB: питание 5 В и команды", fc="#f4f6ee")

# ---- кнопки
for i, (nm, y) in enumerate((("ОТКРЫТЬ", 78), ("ЗАКРЫТЬ", 73))):
    yb = 80 - i * 10
    box(4, yb, 26, 7, f"Кнопка {nm}", "пока нажата - ход" if i else "открыть до конца", fc="#f6f0f8")
    wire([(30.4, yb + 3.5), (38 + i * 3, yb + 3.5), (38 + i * 3, y), (60, y)], c=BLU)
    wire([(3.6, yb + 1.2), (1.5, yb + 1.2)], c=BLK, lw=1.0)
    dot(1.5, yb + 1.2) if i else None
wire([(1.5, 81.2), (1.5, 20), (51, 20), (51, 36)], c=BLK, lw=1.0)

# ---- датчики Холла
for i, (nm, yb, yo) in enumerate((("ЗАКРЫТО (0°)", 49, 60), ("ОТКРЫТО (180°)", 24, 55))):
    box(5, yb, 25, 10, f"Датчик {nm}", "Холл A3144: VCC, GND, OUT", fc="#eef6f0")
    xo = 40 if i == 0 else 43
    wire([(30.4, yb + 7), (xo, yb + 7), (xo, yo), (60, yo)], c=GRN)
    wire([(30.4, yb + 4.2), (47, yb + 4.2), (47, 42), (60, 42)], c=RED, lw=1.3)
    wire([(30.4, yb + 1.4), (51, yb + 1.4), (51, 36), (60, 36)], c=BLK, lw=1.3)
    ax.text(31.2, yb + 7.6, "OUT", fontsize=7.5, color=GRN)
    ax.text(31.2, yb + 4.8, "5 В", fontsize=7.5, color=RED)
    ax.text(31.2, yb + 2.0, "GND", fontsize=7.5)
dot(47, 42)
dot(51, 36)
dot(51, 25.4)
ax.text(33, 64.5, "у GPIO6, GPIO7: 10 кОм к 3V3 и 100 нФ на GND\n(выход A3144 - открытый коллектор)",
        fontsize=7.8, color=GRN)

# ---- DRV8871
box(110, 62, 26, 26, "DRV8871", "модуль, ILIM ≈ 2 А")
for k, y in (("IN1", 78), ("IN2", 73), ("GND", 67)):
    pin(110, y, k, "l")
for k, y in (("VM", 78), ("GND", 72)):
    pin(136, y, k, "r")
for k, x in (("OUT1", 117), ("OUT2", 129)):
    pin(x, 62, "", "b")
    ax.text(x, 63.6, k, ha="center", fontsize=8.5)
wire([(92, 78), (110, 78)], c=ORG)
wire([(92, 73), (110, 73)], c=VIO)
wire([(92, 40), (104, 40), (104, 67), (110, 67)], c=BLK, lw=2.0)
ax.text(105, 50, "общая\nземля", fontsize=8)
ax.text(123, 58.5, "C 100 мкФ 25 В на VM-GND", fontsize=7.8, ha="center", color="#3b4b5c")

# ---- 12 В
box(141, 93, 20, 11, "Блок питания", "12 В, 2 А", fc="#f8efe9")
wire([(156, 93), (156, 78), (136, 78)], c=RED, lw=2.2)
wire([(146, 93), (146, 72), (136, 72)], c=BLK, lw=2.2)
ax.text(157, 85, "+12 В", color=RED, fontsize=9)
ax.text(140.5, 84, "0 В", color=BLK, fontsize=9)

# ---- мотор
ax.add_patch(Circle((123, 44), 7, fc="#fbf3e6", ec="#24384d", lw=1.4))
ax.text(123, 44, "M", ha="center", va="center", fontsize=16, weight="bold")
wire([(117, 61.4), (117, 47.6)], c=MOT, lw=1.8)
wire([(129, 61.4), (129, 47.6)], c=MOT, lw=1.8)
ax.text(123, 35.5, "мотор-редуктор 5840-31ZY\n12 В, 10 об/мин, ≥ 60 кг·см, вал Ø8\nC 100 нФ на клеммах", ha="center",
        va="top", fontsize=8.3)

# ---- примечания
notes = ("Примечания\n"
         "1. ESP32-C3 питается от USB ПК; 12 В идёт только на DRV8871 и мотор. Земли объединены у модуля DRV8871.\n"
         "2. Направление: OPEN = IN1=1, IN2=0 (кулачок 0° -> 180° через нижнюю половину). Если вал крутится не туда - "
         "поменять местами провода мотора.\n"
         "3. Магнит Ø3×2 (NdFeB) на флажке вала МГТУ.715111.179 (размещение - паспорт п. 9); датчики напротив друг друга, зазор 1-2 мм,\n"
         "    южный полюс к датчику. Вместо A3144 годятся концевики или щелевые оптопары (выход на землю). Настройка: stand.py jog ±200, stand.py state.\n"
         "4. В покое оба входа DRV8871 = 0 (сон, выходы отключены) - во время развёртки ВАЦ мотор и драйвер не шумят.\n"
         "5. Провода датчиков - экранированный 3-жильный кабель, экран на GND со стороны блока.\n"
         "6. Второй контакт кнопок - на GND (общий провод).")
ax.text(4, 0.5, notes, fontsize=8.6, va="bottom", ha="left", linespacing=1.45)
ax.text(82.5, 112, "Блок управления стендом 16×8: схема подключения", ha="center", fontsize=14, weight="bold")
fig.savefig(r"C:\WORK\diel\stand_ctrl\Схема_подключения.png", dpi=120, bbox_inches="tight")
fig.savefig(r"C:\WORK\diel\stand_ctrl\Схема_подключения.pdf", bbox_inches="tight")
print("ok")
