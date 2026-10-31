# -*- coding: utf-8 -*-
"""Эскиз элемента в сборе с ОБОИМИ излучателями (приёмный ВДИ → ФВ → КФПП → апертурный ВДИ),
продольное сечение x–z по параметрам модели ячейки → FIG6_assembly.png."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

ROOT = r"C:\Users\koste\HFSS\results_faraday_ka"
P = json.load(open(os.path.join(ROOT, "params.json")))
pc = os.path.join(ROOT, "cell", "params_final.json")
if not os.path.exists(pc):
    pc = os.path.join(ROOT, "cell", "params_cell.json")
E = json.load(open(pc if os.path.exists(pc) else os.path.join(ROOT, "element", "params_Element_Ka34.json")))
ru = lambda x: ("%g" % x).replace(".", ",")
s, Lb = P["s"], P["Lb"]
rD, Lc, Lk, Dt, Dr, Dh = E["rod_D"], E["L_cyl"], E["L_cone"], E["D_tip"], E["D_r"], E.get("D_h", 4.8)
G = dict(gap=0.05, t_coil=0.3, t_yoke=0.6, c_yoke=0.3)
C = dict(buf="#9ecae1", fer="#c47a4a", pol="#e3a24c", cer="#bcbddc", pec="#bbb", coil="#f4c542", yoke="#8c6d4f")

fig, ax = plt.subplots(figsize=(17, 8.5))
POS = []


def pos(label, x, y_=0.0):
    POS.append(label)
    ax.annotate(str(len(POS)), (x, y_), ha="center", va="center", fontsize=9, fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.2", fc="w", ec="k", lw=0.8))


def rect(z0, L, h, c, label=None, y0=None):
    ax.add_patch(Rectangle((z0, -h / 2 if y0 is None else y0), L, h, facecolor=c, edgecolor="k", lw=0.8))
    if label:
        pos(label, z0 + L / 2)
    return z0 + L


def rod(z0, direction, label):
    """Стержень ε10: воротник + конус; direction=+1 — остриём вправо, −1 — влево. Возвращает z дальнего конца."""
    if direction > 0:
        rect(z0, Lc, rD, C["cer"])
        ax.add_patch(Polygon([(z0 + Lc, -rD / 2), (z0 + Lc, rD / 2), (z0 + Lc + Lk, Dt / 2), (z0 + Lc + Lk, -Dt / 2)],
                             facecolor=C["cer"], edgecolor="k", lw=0.8))
        pos(label, z0 + Lc + Lk / 2)
        return z0 + Lc + Lk
    ax.add_patch(Polygon([(z0 - Lc, -rD / 2), (z0 - Lc, rD / 2), (z0 - Lc - Lk, Dt / 2), (z0 - Lc - Lk, -Dt / 2)],
                         facecolor=C["cer"], edgecolor="k", lw=0.8))
    rect(z0 - Lc, Lc, rD, C["cer"])
    pos(label, z0 - Lc - Lk / 2)
    return z0 - Lc - Lk


# --- координаты: фланец приёмной стороны в z = 0, тракт вправо
z = 0.0
rect(z - 3, 3, Dh / 2 - Dr / 2, C["pec"], y0=Dr / 2); rect(z - 3, 3, Dh / 2 - Dr / 2, C["pec"], y0=-Dh / 2)
z_tip_rx = rod(0.0, -1, "приёмный ВДИ ε10: конус %s → %s мм длиной %s мм, воротник Ø%s × %s мм" % (ru(Dt), ru(rD), ru(Lk), ru(rD), ru(Lc)))
flD, flL = E.get("fl_D", 0.0), E.get("fl_L", 0.0)
if flL > 0:
    z = rect(z, flL, flD, C["cer"], "λ/4-ступень у фланца ε10 Ø%s" % ru(flD))
z = rect(z, E["L_wg"] - flL, Dr, C["cer"], "круглый волновод ε10 Ø%s" % ru(Dr))
z = rect(z, E["L_st"], E["D_st"], C["cer"], "λ/4-ступень ε10 Ø%s" % ru(E["D_st"]))
z = rect(z, E["L_nk"], E["D_nk"], C["buf"], "шейка ε15 Ø%s (согласование формы моды)" % ru(E["D_nk"]))
z_sq0 = z
z = rect(z, Lb, s, C["buf"], "буферы ε15 (ненамагниченный феррит)")
z_fv = z
z = rect(z, P["Lf"], s, C["fer"], "фазовращатель Фарадея: феррит %s×%s мм, l = %s мм, M ∥ ±z" % (ru(s), ru(s), ru(P["Lf"])))
z = rect(z, E["gap"], s, C["buf"])
z = rect(z, E["Lp"], s, C["pol"], "КФПП: феррит l = %s мм, H ∥ x (2 кЭ, магниты NdFeB)" % ru(round(E["Lp"], 2)))
z = rect(z, E["Lb2"], s, C["buf"])
z_sq1 = z
z = rect(z, E["L_nk"], E["D_nk"], C["buf"])
z = rect(z, E["L_st"], E["D_st"], C["cer"])
z_wg = z
z = rect(z, E["L_wg"] - flL, Dr, C["cer"])
if flL > 0:
    z = rect(z, flL, flD, C["cer"])
z_f = z
# металлизация стержня
ax.plot([z_sq0, z_sq1], [s / 2, s / 2], "k", lw=2.5); ax.plot([z_sq0, z_sq1], [-s / 2, -s / 2], "k", lw=2.5)
pos("токопроводящее покрытие стержня (медь 3 мкм)", z_sq1 - 3, s / 2 + 0.55)
# обмотка и скобы
a_in = s / 2 + G["gap"]; a_out = a_in + G["t_coil"]; x1 = a_out + G["gap"]; x2 = x1 + G["t_yoke"]
for sg in (1, -1):
    rect(z_fv, P["Lf"], G["t_coil"], C["coil"], y0=a_in if sg > 0 else -a_out)
    rect(z_fv - Lb + G["c_yoke"], 2 * Lb + P["Lf"] - 2 * G["c_yoke"], G["t_yoke"], C["yoke"], y0=x1 if sg > 0 else -x2)
    for zz in (z_fv - Lb + G["c_yoke"], z_fv + P["Lf"] + G["c_yoke"]):
        rect(zz, Lb - 2 * G["c_yoke"], x1 - s / 2, C["yoke"], y0=s / 2 if sg > 0 else -x1)
pos("обмотка продольного намагничивания (соленоид)", z_fv + 6, a_in + G["t_coil"] / 2)
pos("ферритовые скобы магнитопровода (2 шт.)", z_fv + 12, -(x1 + x2) / 2)
# поглощающая пластина
z1 = z_wg + (E["L_wg"] - flL - E["L_abs"]) / 2
ax.plot([z1, z1 + E["L_abs"]], [0, 0], color="#444", lw=2, ls="--")
pos("поглощающая пластина (хром на кварце, ⊥ E) — поляризационная развязка", z1 + E["L_abs"] / 2, -0.55)
# корпус выходной стороны, апертурный стержень
rect(z_f - 3, 3, Dh / 2 - Dr / 2, C["pec"], y0=Dr / 2); rect(z_f - 3, 3, Dh / 2 - Dr / 2, C["pec"], y0=-Dh / 2)
pos("корпус (металл) Ø%s мм, фланцы" % ru(Dh), z_f - 1.5, (Dh / 2 + Dr / 2) / 2)
z_tip = rod(z_f, +1, "апертурный ВДИ ε10: воротник Ø%s × %s мм, конус %s → %s мм длиной %s мм" % (ru(rD), ru(Lc), ru(rD), ru(Dt), ru(Lk)))
ax.annotate("от облучателя:\nкруговая поляризация", (z_tip_rx - 0.5, 0), ha="right", va="center", fontsize=9)
ax.annotate("в пространство:\nлинейная поляризация", (z_tip + 0.5, 0), ha="left", va="center", fontsize=9)
ax.text(z_tip_rx, -3.6, "\n".join("%d — %s" % (i + 1, t) for i, t in enumerate(POS)), fontsize=9, va="top",
        ha="left", linespacing=1.5)
ax.set_xlim(z_tip_rx - 9, z_tip + 9); ax.set_ylim(-19, 3.2); ax.set_aspect("equal")
ax.set_xlabel("z, мм"); ax.set_ylabel("x, мм")
ax.set_title("Элемент проходной ФАР Ka в сборе: общая длина %s мм (корпус %s мм), диаметр %s мм (≤ 0,55 λ0 = 4,85 мм)" %
             (ru(round(z_tip - z_tip_rx, 1)), ru(round(z_f, 1)), ru(Dh)))
ax.grid(True, alpha=.3)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "FIG6_assembly.png"), dpi=160)
print("FIG6 готов: длина %.1f мм" % (z_tip - z_tip_rx))
