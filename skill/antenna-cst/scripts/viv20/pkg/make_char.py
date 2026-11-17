# -*- coding: utf-8 -*-
"""04_Характеристики пакета Вивальди L (вариант 20): готовые графики C:\\WORK\\viv20\\out под русскими именами,
K_стU перерисован тем же скриптом plot_ksvn.py (те же расчёты) с десятичной запятой на осях, и рисунок модели
Модель_3D.png (построен из геометрии модели geom20, решатель не запускался).
  python make_char.py   (Python 3.12)"""
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, r"C:\WORK\viv20\pkg")
sys.path.insert(0, r"C:\WORK\gostlib")
import geom20 as g                                   # noqa: E402
import libpath                                       # noqa: E402

NAME = "Вивальди_экспоненциальная_FR4_160x223_1.20-1.78ГГц_1.5ГГц"
D4 = libpath.pkg_dir(NAME) / "04_Характеристики"
D4.mkdir(parents=True, exist_ok=True)
SRC = Path(r"C:\WORK\viv20\out")
for a, b in (("viv20_dn_E.png", "ДН_E.png"), ("viv20_dn_H.png", "ДН_H.png"), ("viv20_ku_kpd.png", "КУ_КПД.png"),
             ("viv20_vid.png", "Внешний_вид.png")):
    shutil.copy2(SRC / a, D4 / b)

COMMA = FuncFormatter(lambda v, p=None: ("%g" % round(v, 6)).replace(".", ","))

# K_стU: как C:/WORK/viv20/plot_ksvn.py (те же формулы и оформление), 4 кривые, оси с десятичной запятой
R = "C:/WORK/viv20/runs/%s/data.npz"
RUNS = [("vC_003", "без цепи", dict(color="0.55", lw=1.4, ls=":")),
        ("n1_fd", "с цепью, обычная сетка", dict(color="#1f4e8c", lw=1.6)),
        ("f20_fdx", "с цепью, плотная сетка", dict(color="#e07b00", lw=1.5, ls="--")),
        ("f20_fill_fdx", "изготавливаемая геометрия, стык заполнен", dict(color="#c0392b", lw=2.2))]
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
ax.axvspan(1312.5, 1687.5, color="#dfe9f5", zorder=0, label="полоса ТЗ 1312,5-1687,5 МГц (25 %)")
ax.axhline(1.7, color="#b03030", lw=1.2, ls="--", label=r"предел ТЗ $K_{\mathrm{стU}}$ = 1,7")
for tag, lab, sty in RUNS:
    dd = np.load(R % tag)
    f, gg = dd["f"] * 1000, np.abs(dd["s11"])
    vv = (1 + gg) / (1 - np.minimum(gg, 0.999))
    sel = (f >= 1312.5) & (f <= 1687.5)
    vmax = max(vv[sel].max(), *np.interp([1312.5, 1687.5], f, vv))      # с краями полосы
    txt = ("%.3f" % (np.ceil(vmax * 200) / 200)) if tag == "f20_fill_fdx" else ("%.2f" % vmax)
    ax.plot(f, vv, label="%s, в полосе ≤ %s" % (lab, txt.replace(".", ",")), **sty)
ax.set_xlim(1100, 1900)
ax.set_ylim(1, 3)
ax.set_xlabel("f, МГц")
ax.set_ylabel(r"$K_{\mathrm{стU}}$")
ax.xaxis.set_major_formatter(COMMA)
ax.yaxis.set_major_formatter(COMMA)
ax.grid(True, color="0.85")
ax.legend(loc="upper right", fontsize=8.5)
ax.set_title(r"Антенна Вивальди L-диапазона (вариант 20): $K_{\mathrm{стU}}$ на входе")
fig.tight_layout()
fig.savefig(D4 / "K_стU.png")
plt.close(fig)

# Модель_3D.png: два ракурса (сверху и снизу), порядок слоёв задан вручную
fig = plt.figure(figsize=(12, 6.6), dpi=130)
B2, L_, h = g.B / 2, g.LB, g.H
zt, zb = h + g.TCU, -g.TCU
top = [(x, y, zt) for x, y in g.top_poly()]
bot = [(x, y, zb) for x, y in g.bot_poly()]
VIEWS = ((32, -60, "вид сверху: медь с экспоненциальным раскрывом,\nщелью и круглым резонатором"),
         (-32, -60, "вид снизу: полосковая линия 50 Ом, двухсекционная\nсогласующая цепь, поворот 45° и радиальный шлейф"))
for n, (elev, azim, ttl) in enumerate(VIEWS):
    ax = fig.add_subplot(1, 2, n + 1, projection="3d", computed_zorder=False)
    sub = [[(-B2, 0, zz), (B2, 0, zz), (B2, L_, zz), (-B2, L_, zz)] for zz in (0, h)]
    sides = [[(-B2, 0, 0), (B2, 0, 0), (B2, 0, h), (-B2, 0, h)], [(B2, 0, 0), (B2, L_, 0), (B2, L_, h), (B2, 0, h)],
             [(-B2, 0, 0), (-B2, L_, 0), (-B2, L_, h), (-B2, 0, h)], [(-B2, L_, 0), (B2, L_, 0), (B2, L_, h), (-B2, L_, h)]]
    cs = Poly3DCollection(sub + sides, fc="#b5d68c", ec="#5c7a30", lw=0.4, alpha=0.9)
    ct = Poly3DCollection([top], fc="#c8792e", ec="#7a4512", lw=0.5)
    cb = Poly3DCollection([bot], fc="#c8792e", ec="#7a4512", lw=0.6)
    order = (cb, cs, ct) if elev > 0 else (ct, cs, cb)
    for z, col in enumerate(order):
        col.set_zorder(z + 1)
        ax.add_collection3d(col)
    ax.set_xlim(-B2, B2)
    ax.set_ylim(0, L_)
    ax.set_zlim(-20, 20)
    ax.set_box_aspect((g.B, L_, 40))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(ttl, fontsize=10)
fig.suptitle("Модель антенны Вивальди L (вариант 20): FR4 160 × 223,105 × 1,5 мм "
             "(рисунок по геометрии модели CST)", fontsize=11)
fig.subplots_adjust(left=0.01, right=0.99, bottom=0.02, top=0.86, wspace=0.02)
fig.savefig(D4 / "Модель_3D.png")
plt.close(fig)
print("ok", sorted(p.name for p in D4.iterdir()))
