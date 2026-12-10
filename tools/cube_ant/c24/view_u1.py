# -*- coding: utf-8 -*-
"""Наглядный вид антенны C24U_c1 под колпаком PETG на ящике 300: изометрия (колпак прозрачный) и разрез с размерами."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from pathlib import Path
R = Path(r"C:\WORK\cube_ant")
P = json.load(open(R / "runs" / "C24U_c1" / "metrics.json", encoding="utf-8"))["params"]
z0 = float(P["g_air"]) + float(P["t_p"])            # верх нижней платы над гранью (уровни h от него)

def box(x1, x2, y1, y2, z1, z2):
    v = np.array([[x1, y1, z1], [x2, y1, z1], [x2, y2, z1], [x1, y2, z1], [x1, y1, z2], [x2, y1, z2], [x2, y2, z2], [x1, y2, z2]])
    f = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return [v[i] for i in f]

def disk(xc, yc, r, z, n=48):
    a = np.linspace(0, 2 * np.pi, n)
    return [np.c_[xc + r * np.cos(a), yc + r * np.sin(a), np.full(n, z)]]

def cyl(xc, yc, r, z1, z2, n=16):
    a = np.linspace(0, 2 * np.pi, n + 1)
    return [np.array([[xc + r * np.cos(a[i]), yc + r * np.sin(a[i]), z1], [xc + r * np.cos(a[i + 1]), yc + r * np.sin(a[i + 1]), z1],
                      [xc + r * np.cos(a[i + 1]), yc + r * np.sin(a[i + 1]), z2], [xc + r * np.cos(a[i]), yc + r * np.sin(a[i]), z2]]) for i in range(n)]

fig = plt.figure(figsize=(15, 7))
ax = fig.add_subplot(1, 2, 1, projection="3d")
add = lambda polys, fc, ec="k", a=1.0, lw=0.3: ax.add_collection3d(Poly3DCollection(polys, facecolor=fc, edgecolor=ec, alpha=a, linewidths=lw))
add([np.array([[-150, -150, 0], [150, -150, 0], [150, 150, 0], [-150, 150, 0]])], "#c8c8c8", ec="#808080", a=0.35)  # верх ящика
for s in P["slabs"]:                                                       # платы FR4, стойки, головки
    z = z0 + s["h"]
    if "rect" in s:
        x1, x2, y1, y2 = s["rect"]; add(box(x1, x2, y1, y2, z, z + s["t"]), "#7fae6e", a=0.85)
    elif "poly" in s:
        c = np.mean(s["poly"], axis=0); add(cyl(c[0], c[1], 2.75, z, z + s["t"], 6), "#f2f2f2", a=1)
    elif "circ" in s:
        x, y, r = s["circ"]; add(cyl(x, y, r, z, z + s["t"], 8), "#f2f2f2", a=1)
add(box(-50, 50, -50, 50, 0, z0), "#7fae6e", a=0.85)                         # нижняя плата
for sh in P["sheets"]:                                                     # медь шляпы и диска
    if sh.get("cut"): continue
    z = z0 + sh.get("h", 0) + 0.05
    if "rect" in sh:
        x1, x2, y1, y2 = sh["rect"]; add([np.array([[x1, y1, z], [x2, y1, z], [x2, y2, z], [x1, y2, z]])], "#d98c3a", a=1)
    else:
        x, y, r = sh["circ"]; add(disk(x, y, r, z), "#e0a050", a=1)
for p in P["pins"]:
    add(cyl(p["x"], p["y"], max(p["r"], 0.8), z0 + p["h1"], z0 + p["h2"], 8), "#c07020", a=1)
for e in [((-62,-62,0),(-62,-62,37)),((62,-62,0),(62,-62,37)),((62,62,0),(62,62,37)),((-62,62,0),(-62,62,37)),
          ((-62,-62,37),(62,-62,37)),((62,-62,37),(62,62,37)),((62,62,37),(-62,62,37)),((-62,62,37),(-62,-62,37)),
          ((-62,-62,0),(62,-62,0)),((62,-62,0),(62,62,0)),((62,62,0),(-62,62,0)),((-62,62,0),(-62,-62,0))]:
    ax.plot(*zip(*e), color="#2050a0", lw=1.2)
ax.text(62, -62, 40, "колпак PETG 124x124x37", color="#2050a0", fontsize=9)
ax.set(xlim=(-90, 90), ylim=(-90, 90), zlim=(0, 60)); ax.set_box_aspect((180, 180, 75))
ax.view_init(elev=28, azim=-55); ax.set_axis_off()
ax.set_title("Антенна под колпаком PETG на верхней грани ящика 300 мм\n(колпак показан прозрачным)", fontsize=11)

# разрез по y = 0 с размерами
b = fig.add_subplot(1, 2, 2)
def r2(x1, x2, z1, z2, fc, ec="k", a=1, lw=0.6):
    b.add_patch(plt.Rectangle((x1, z1), x2 - x1, z2 - z1, facecolor=fc, edgecolor=ec, alpha=a, lw=lw))
r2(-150, 150, -25, 0, "#b0b0b0")
r2(-50, 50, 0, z0, "#7fae6e")
for s in P["slabs"]:
    z = z0 + s["h"]
    if "rect" in s:
        x1, x2, _, _ = s["rect"]; r2(x1, x2, z, z + s["t"], "#7fae6e")
    elif "poly" in s:
        c = np.mean(s["poly"], axis=0)
        if abs(c[1] - 46) < 1 or abs(c[1] - 27.65) < 1:
            r2(c[0] - 2.75, c[0] + 2.75, z, z + s["t"], "#ffffff")
for sh in P["sheets"]:
    if sh.get("cut"): continue
    z = z0 + sh.get("h", 0)
    if "rect" in sh: x1, x2 = sh["rect"][0], sh["rect"][1]
    else: x1, x2 = sh["circ"][0] - sh["circ"][2], sh["circ"][0] + sh["circ"][2]
    r2(x1, x2, z, z + 0.3, "#d98c3a", ec="#d98c3a")
for p in P["pins"]:
    if abs(p["y"]) < 1e-6 or abs(abs(p["x"]) - abs(p["y"])) < 1e-6:
        r2(p["x"] - p["r"], p["x"] + p["r"], z0 + p["h1"], z0 + p["h2"], "#c07020", ec="#c07020")
r2(-62, -60, 0, 37, "#5b8fd9", a=0.6); r2(60, 62, 0, 37, "#5b8fd9", a=0.6); r2(-62, 62, 35, 37, "#5b8fd9", a=0.6)
def dim(x1, y1, x2, y2, t, off=(0, 0)):
    b.annotate("", (x1, y1), (x2, y2), arrowprops=dict(arrowstyle="<->", lw=0.8))
    b.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], t, ha="center", va="center", fontsize=9, backgroundcolor="w")
dim(-62, 47, 62, 47, "124 (колпак снаружи)")
dim(70, 0, 70, 37, "37", (6, 0))
dim(-50, -8, 50, -8, "100 (платы)")
dim(-85, 0, -85, z0 + 22.66, "23", (-6, 0))
b.text(0, 31, "колпак PETG, стенка 2 мм", ha="center", fontsize=9, color="#2050a0")
b.text(-140, -15, "верх ящика (металл)", fontsize=9)
b.set(xlim=(-150, 150), ylim=(-25, 55), aspect="equal", xlabel="мм", title="Разрез, размеры в мм")
b.set_yticks([]); b.grid(alpha=0.2)
fig.tight_layout()
out = R / "c24" / "вид_антенна_под_колпаком.png"
fig.savefig(out, dpi=130); print(out)
