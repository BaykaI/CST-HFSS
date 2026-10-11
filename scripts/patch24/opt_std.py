# -*- coding: utf-8 -*-
"""Доводка ветки thick_fr4 при СТАНДАРТНЫХ толщинах (требование пользователя 28.09):
пакет h = n x 1,6 мм (FR4 1,6), верхняя плата td = 1,6 мм; оптимизируются только размеры в плоскости:
сторона патча L (Lx = Ly), катет среза c, смещение штыря xf, радиус диска rd.
Цель: КСВН <= 1,35 в 2400-2500 МГц и эллиптичность >= 0,70 в конусе 45° на всех частотах проверки.
  opt_std.py h=8.0 [G=50] [L=25.3 c=8.75 xf=9.5 rd=3.1] [maxfev=40]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

A = {k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[1:])}
H = A.get("h", 8.0)
G = A.get("G", 50.0)
FIX = dict(h=H, td=A.get("td", 1.6), G=G, S=A.get("S", G))
MATCH = A.get("match", 0) > 0          # режим согласования: минимум КСВН при эллиптичности >= ell
ELL = A.get("ell", 0.69)
for k in ("hw", "tw", "wdir", "Lcx", "fl", "ga", "hb", "eps", "tand", "rsh", "circ"):
    if k in A:
        FIX[k] = A[k]
X = ["L", "c", "xf", "rd"]  # в режиме stk=1: rd -> Ld (нижний патч), cd = фикс. или ce
x0 = np.array([A.get("L", 25.3), A.get("c", 8.75), A.get("xf", 9.5), A.get("rd", 3.1)])
LO = np.array([20.0, 3.0, 3.0, 1.0])
HI = np.array([60.0, 20.0, 22.0, 6.0])
TAG = "std_h%.1f_G%.0f" % (H, G) + ("_S%.0f" % FIX["S"] if FIX["S"] != G else "") + (
    "_sk%.0f" % FIX["hw"] if FIX.get("hw") else "") + ("_td%.1f" % FIX["td"] if FIX["td"] != 1.6 else "") + (
    "_match" if MATCH else "") + ("_ga%.0f" % FIX["ga"] if FIX.get("ga") else "") + ("_circ" if FIX.get("circ") else "")
LOG = pl.ROOT / ("%s.log" % TAG)
hist = []


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


de = pl.start_de()
log("CST pid", de.pid(), "фикс.", FIX)


def evaluate(v):
    global de
    v = np.clip(v, LO, HI)
    L, c, xf, rd = v
    if xf > L / 2 - 0.5:               # штырь под патчем (диск может выходить за край - он на внутреннем слое)
        return 20.0
    P = dict(FIX, Lx=L, Ly=L, c=c, xf=xf, rd=rd)
    if FIX.get("circ"):
        P["ce"] = c / 100.0          # для круглого патча "c" - сплющивание эллипса, %
    tag = "%s_%03d" % (TAG, len(hist) + 1)
    try:
        m = pl.run_design(de, P, tag, keep=False, log=lambda *a: None)
    except Exception as e:
        log("ОТКАЗ", tag, repr(e)[:200])
        if not de.is_connected():
            de = pl.start_de()
        return 20.0
    cost = 10 * max(0.0, m["vswr_max"] - 1.35) + 5 * max(0.0, 0.70 - m["ell_min"])
    cost -= 0.5 * min(m["ell_min"] - 0.70, 0.1) if m["vswr_max"] <= 1.35 and m["ell_min"] >= 0.70 else 0
    if MATCH:
        cost = m["vswr_max"] + 10 * max(0.0, ELL - m["ell_min"])
    hist.append(dict(P=P, vswr=m["vswr_max"], fmin=m["f_vswr_min"], ell=m["ell_min"],
                     cone=m["ell_min_cone"], bs=m["ell_broadside"], hpbw=m["hpbw"].get("2.450"), cost=cost))
    log("%3d L=%.2f c=%.2f xf=%.2f rd=%.2f -> КСВН %.3f (мин. на %.3f) эллипт. %.3f [%s] ДН %s цель %.3f" % (
        len(hist), L, c, xf, rd, m["vswr_max"], m["f_vswr_min"], m["ell_min"],
        " ".join("%.2f" % m["ell_min_cone"][k] for k in sorted(m["ell_min_cone"])),
        m["hpbw"].get("2.450"), cost))
    return cost


minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=int(A.get("maxfev", 40)), xatol=0.05, fatol=0.01,
                      initial_simplex=np.vstack([x0] + [x0 + np.eye(4)[i] * d for i, d in enumerate([0.3, 0.4, 0.6, 0.3] if MATCH else [0.8, 1.0, 1.0, 0.4])])))
best = min(hist, key=lambda h: h["cost"])
(pl.ROOT / ("%s_best.json" % TAG)).write_text(json.dumps(dict(best=best, hist=hist), ensure_ascii=False, indent=1),
                                               encoding="utf-8")
log("ЛУЧШЕЕ", json.dumps(best, ensure_ascii=False))
log("DONE")
