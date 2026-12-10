# -*- coding: utf-8 -*-
"""Цветная схема установки на ящик: разрез по оси и вид сверху (размеры из модели C24V_ssf, мм)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch

C = dict(box="#b9bcc2", col="#d7301f", cap="#3a7bd5", skirt="#9ecae1", frame="#6a3d9a", fr4="#4a9a4a",
         cu="#c46a1e", pa="#f2efe6", bump="#222222", scr="#555555")


def R(ax, x0, z0, x1, z1, c, ec="k", lw=0.5, **kw):
    ax.add_patch(Rectangle((min(x0, x1), min(z0, z1)), abs(x1 - x0), abs(z1 - z0), fc=c, ec=ec, lw=lw, **kw))


fig = plt.figure(figsize=(15, 10.5))
ax = fig.add_axes([0.03, 0.40, 0.94, 0.52])
ax2 = fig.add_axes([0.03, 0.02, 0.45, 0.36])
axl = fig.add_axes([0.52, 0.02, 0.45, 0.36]); axl.axis("off")
fig.suptitle("Установка антенны на ящик: что есть что (разрез по оси и вид сверху, мм)", fontsize=14, x=0.03,
             ha="left")

# ---------------- разрез
R(ax, -150, -95, 150, 0, C["box"], lw=0.8)                       # ящик
ax.text(0, -60, "ящик 300 × 300 × 300 (металл)", ha="center", fontsize=11)
for s in (-1, 1):
    # воротник: фланец на грани и стенка вниз с зазором 10
    R(ax, s * 130, 0, s * 161, 1.2, C["col"], lw=0.6)
    R(ax, s * 160, 1.2, s * 161.2, -80, C["col"], lw=0.6)
    R(ax, s * 140 - 1.5, 1.2, s * 140 + 1.5, 4, C["scr"], lw=0)      # винт воротника
    # юбка PETG
    R(ax, s * 78.2, 0, s * 125, 2, C["skirt"])
    R(ax, s * 80, 2, s * 125, 20, C["skirt"])
    # колпак: стенки, фланец
    R(ax, s * 60, 0, s * 62, 37, C["cap"])
    R(ax, s * 62, 0, s * 78, 2, C["cap"])
    # рамка
    R(ax, s * 50.3, 0, s * 59.8, 2, C["frame"])
    # антенна: стойки, упоры и бамперы (за плоскостью разреза, у ±46)
    R(ax, s * 46 - 2.75, 0.6, s * 46 + 2.75, 14.6, C["pa"])
    R(ax, s * 46 - 2.75, 15.4, s * 46 + 2.75, 17.5, C["pa"])
    R(ax, s * 46 - 5, 17.5, s * 46 + 5, 19.4, C["bump"], lw=0)
    R(ax, s * 46 - 5, 19.4, s * 46 + 5, 35, C["cap"])
    R(ax, s * 28 - 2.75, 15.4, s * 28 + 2.75, 20.4, C["pa"])
    R(ax, s * 24.3 - 1, 0.6, s * 24.3 + 1, 15.4, C["cu"], lw=0)
R(ax, -62, 35, 62, 37, C["cap"])                                  # крыша
R(ax, -50, 0, 50, 0.6, C["fr4"], lw=0.4)                          # нижняя плата
R(ax, -50, 14.6, 50, 15.4, C["fr4"], lw=0.4)                      # плата шляпы
R(ax, -31.3, 20.4, 31.3, 21.2, C["fr4"], lw=0.4)                  # плата диска
R(ax, -0.65, -3, 0.65, 21.2, C["cu"], lw=0)                       # штырь питания
ax.plot([0, 0, -4], [-3, -12, -25], color="#333", lw=2)
# выноски
def lab(xy, txt, xyt, c):
    ax.annotate(txt, xy=xy, xytext=xyt, fontsize=10.5, color=c, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=c, lw=1.2))
lab((160.6, -40), "ВОРОТНИК (АМг2 1 мм)\nстенка 80 мм вниз,\nзазор 10 мм до ящика", (170, -30), C["col"])
lab((145, 0.6), "фланец воротника\nна грани, 16 винтов М4", (150, 28), C["col"])
lab((-100, 14), "юбка PETG\n(2 половины)", (-150, 40), "#2b6c9e")
lab((-61, 30), "колпак PETG", (-110, 52), C["cap"])
lab((-46, 27), "упор колпака", (-60, 60), C["cap"])
lab((-46, 18.4), "бампер", (-95, -12), C["bump"])
lab((-55, 1), "рамка PETG", (-85, -22), C["frame"])
lab((15, 15), "антенна (3 платы FR4)", (20, 50), C["fr4"])
ax.annotate("", xy=(150, -75), xytext=(160, -75), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(155, -79, "10", ha="center", va="top", fontsize=9)
ax.set_xlim(-180, 235); ax.set_ylim(-97, 68); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Разрез по оси (антенна условно, упоры и бамперы за плоскостью разреза)", loc="left", fontsize=11)

# ---------------- вид сверху
a2 = ax2
R(a2, -150, -150, 150, 150, C["box"], lw=0.8)
R(a2, -161, -161, 161, 161, C["col"], lw=0.6)                     # воротник с окном
R(a2, -130, -130, 130, 130, C["box"], lw=0.6)
R(a2, -125, -125, 125, 125, C["skirt"], lw=0.6)
a2.plot([-125, -78], [0, 0], "k", lw=0.8); a2.plot([78, 125], [0, 0], "k", lw=0.8)
R(a2, -78, -78, 78, 78, C["cap"], lw=0.6, alpha=0.55)
R(a2, -62, -62, 62, 62, C["cap"], lw=0.6)
for x, y in [(x, sy * 140) for sy in (-1, 1) for x in (-140, -70, 0, 70, 140)] + \
            [(sx * 140, y) for sx in (-1, 1) for y in (-70, 0, 70)]:
    a2.plot(x, y, "o", ms=3, color="k")
a2.text(0, 143, "16 винтов воротника", ha="center", va="bottom", fontsize=8)
a2.text(0, -100, "юбка (стык половин по оси)", ha="center", fontsize=8.5)
a2.text(0, 0, "колпак", ha="center", va="center", fontsize=10, color="white", fontweight="bold")
a2.set_xlim(-170, 170); a2.set_ylim(-170, 170); a2.set_aspect("equal"); a2.axis("off")
a2.set_title("Вид сверху", loc="left", fontsize=11)

# ---------------- легенда и пояснение
items = [("воротник, АМг2 1 мм (металл)", C["col"]), ("колпак с упорами, PETG", C["cap"]),
         ("юбка, PETG, 2 половины", C["skirt"]), ("рамка установки, PETG", C["frame"]),
         ("бамперы, полиуретан", C["bump"]), ("платы антенны, FR4", C["fr4"]), ("штыри, латунь", C["cu"]),
         ("стойки и винты, полиамид", C["pa"]), ("ящик (металл)", C["box"])]
axl.legend(handles=[Patch(fc=c, ec="k", label=t) for t, c in items], loc="upper left", fontsize=10.5, frameon=False)
axl.text(0.0, 0.30, "Воротник: лист АМг2 1 мм, 322 × 322 × 81, окно 260 × 260.\n"
         "Фланец лежит на грани и замкнут на неё, стенка опущена на 80 мм\n"
         "с зазором 10 мм: щель глубиной около λ/4 на 920 МГц не пускает\n"
         "ток вниз по боковым стенкам ящика. Итог: у горизонта\n"
         "в 880-960 МГц примерно +1,5 дБ, на K_стU почти не влияет.",
         fontsize=10, va="top", transform=axl.transAxes)
out = r"C:\WORK\cube_ant\c24\установка_цветом.png"
fig.savefig(out, dpi=110)
print(out)
