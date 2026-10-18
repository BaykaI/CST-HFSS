# -*- coding: utf-8 -*-
"""Схема размеров антенны по фото: известные (чёрные) и нужные (медные «?»). -> dims_sheet.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle

plt.rcParams.update({"font.family": "Arial", "font.size": 11})
INK, COP, GR = "#1A2328", "#C9783A", "#7A8C94"
fig, ax = plt.subplots(figsize=(13, 7.8), dpi=150)
ax.set_aspect("equal")
ax.axis("off")
gR, tp, Rf, tw, hf, tfl, rh = 50.95, 5.6, 25.21, 3.0, 37.3, 2.0, 11.5
ax.add_patch(Rectangle((-gR, -tp), 2 * gR, tp, fc="#C9D1D6", ec=INK, lw=1))
ax.add_patch(Rectangle((-8, -tp - 18), 16, 18, fc="#E3E7EA", ec=INK, lw=0.8))
ax.add_patch(Rectangle((-12.7, -tp - 3), 25.4, 3, fc="#D5DADE", ec=INK, lw=0.8))
ax.text(0, -tp - 22, "розетка N по центру экрана", ha="center", va="top", fontsize=10, color=INK)
ax.add_patch(Rectangle((-Rf, 0), tw, hf, fc="#F2EEDF", ec=INK, lw=0.8))
ax.add_patch(Rectangle((Rf - tw, 0), tw, hf, fc="#F2EEDF", ec=INK, lw=0.8))
ax.add_patch(Rectangle((-(Rf - tw), 0), Rf - tw - rh, tfl, fc="#F2EEDF", ec=INK, lw=0.8))
ax.add_patch(Rectangle((rh, 0), Rf - tw - rh, tfl, fc="#F2EEDF", ec=INK, lw=0.8))
for z in [7.0, 15.0, 23.3, 31.5]:
    ax.add_patch(Circle((Rf, z), 0.6, fc=COP, ec="none"))
    ax.add_patch(Circle((-Rf, z + 4.15), 0.6, fc=COP, ec="none"))
# ввод: низкий участок у экрана и отверстие в экране снаружи каркаса
ax.add_patch(Circle((-Rf - 4, -tp / 2), 1.2, fc="white", ec=COP, lw=1))
ax.plot([-Rf - 4, -Rf - 4, -Rf], [-tp / 2, 2.5, 2.5], color=COP, lw=1.5)
ax.annotate("провод уходит в отверстие\nэкрана снаружи каркаса:\nжила? куда идёт под экраном?", (-Rf - 4, -tp), (-gR - 28, -16),
            color=COP, fontsize=10, ha="left", arrowprops=dict(arrowstyle="->", color=COP, lw=0.8))
ax.add_patch(Polygon([(-44, 0), (-44, 30), (-3, 78), (3, 78), (44, 30), (44, 0)], closed=False, fill=False,
                     ec=GR, lw=1.2, ls="--"))
ax.text(0, 52, "обтекатель:\nформа, высота,\nстенка, материал — ?", color=COP, fontsize=10.5, weight="bold", ha="center")


def dim(x1, y1, x2, y2, txt, off=(0, 0), col=INK, rot=0):
    ax.annotate("", (x1, y1), (x2, y2), arrowprops=dict(arrowstyle="<->", color=col, lw=0.9))
    ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], txt, color=col, ha="center", va="center", fontsize=10.5,
            rotation=rot, bbox=dict(fc="white", ec="none", pad=0.6))


dim(-gR, -tp - 34, gR, -tp - 34, "Ø 101,9 — экран (фото 2)")
dim(-Rf, 44, Rf, 44, "Ø 50,4 — каркас (фото 6)")
dim(gR + 6, 0, gR + 6, -tp, "", col=COP)
ax.text(gR + 2, -tp - 6, "≈5,6?", color=COP, fontsize=10.5)
dim(gR + 34, hf, gR + 34, -tp, "42,9 — верх каркаса…низ экрана (фото 3)", off=(4, 0), rot=90)
dim(gR + 18, 32.0, gR + 18, -tp, "36,9 — верх. виток…низ экрана (фото 5)", off=(4, 0), rot=90)
dim(Rf + 4, 7.0, Rf + 4, 15.0, "шаг 8,3", off=(9, 0))
dim(-gR + 4, 0, -gR + 4, hf, "≈ 37,3 (фото 7)", off=(-4, 4), rot=90)
ax.text(-Rf + 4, 33, "стенка ≈ 3?", color=COP, fontsize=10, ha="left")
ax.text(0, 9, "дно?\nотв. ≈ Ø23?", color=COP, fontsize=10, ha="center")
ax.text(Rf + 3, 26, "провод\n≈ Ø1,0?", color=COP, fontsize=10)
txt = ("Тип: цилиндрическая спираль осевой моды над экраном,\n"
       "ЛЕВАЯ навивка по фото 3, 4, 7 (→ LHCP вверх!),\n"
       "≈ 3 витка + низкий участок у экрана (согласование по Краусу),\n"
       "шаг 8,3 мм (угол подъёма ≈ 3°), C/λ = 0,79…0,95 в 1,5–1,8 ГГц\n\n"
       "Нужно уточнить (медным):\n"
       "1. Навивка: если смотреть сверху, провод от нижнего\n"
       "    конца поднимается по часовой стрелке? (= левая)\n"
       "2. Ввод: что в отверстии экрана у нижнего винта —\n"
       "    жила кабеля от N? как кабель идёт к разъёму?\n"
       "3. Число витков, высота низкого участка над экраном\n"
       "4. Провод: диаметр, глубина паза\n"
       "5. Каркас: стенка, дно, отверстие, материал\n"
       "6. Экран: толщина; обтекатель: высота, Ø, стенка, материал")
ax.text(gR + 52, 95, txt, fontsize=10.5, va="top", color=INK, linespacing=1.35)
ax.set_xlim(-gR - 30, gR + 215)
ax.set_ylim(-tp - 44, 98)
ax.set_title("Антенна 1,5–1,8 ГГц: размеры по фото (мм)", loc="left", fontsize=15, weight="bold", color=INK)
fig.tight_layout()
fig.savefig(r"C:\WORK\gnss_helix\dims_sheet.png")
print("ok")
