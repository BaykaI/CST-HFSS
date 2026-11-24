# -*- coding: utf-8 -*-
"""Реактивная и излучательная части действия МП по каждой моде (из fit_all.json).
delta_n = (f_n0 - f_n)/f_n0 (сдвиг вниз > 0); при чисто реактивной ёмкостной нагрузке Q_n -> Q_n0 (1 + c*delta_n),
c ~ 2 (запасённая энергия растёт, частота падает). Излучательная добавка МП: R_n = (Q_n0/Q_n)(1 + c delta_n) - 1
(доля добавочной мощности излучения при той же энергии моды). Эффективность E_n = R_n / delta_n.
Печать: kappa0 = C / sqrt(Qv/Qu) (баланс возбуждения), R_u, R_v, E_u, E_v, по высоте gm."""
import json
import numpy as np

F = json.load(open(r"C:\WORK\patch24\meta\panel\M1\fit_all.json", encoding="utf-8"))
b = F["b0"]
fu0, fv0, qu0, qv0 = b["fu"], b["fv"], b["qu"], b["qv"]
c = 2.0
rows = []
print("%-18s %4s %5s %5s | %6s %6s | %5s %5s | %5s %5s | %5s %5s | %5s | нев" % (
    "тег", "Nm", "gm", "tm", "du,%", "dv,%", "Qu", "Qv", "R_u", "R_v", "E_u", "E_v", "kap0"))
for t, o in sorted(F.items(), key=lambda kv: (kv[1]["P"].get("gm") or 0)):
    if t == "b0" or o["res"] > 0.06 or o["qu"] > 60 or o["qv"] > 60:
        continue
    P = o["P"]
    du = (fu0 - o["fu"]) / fu0
    dv = (fv0 - o["fv"]) / fv0
    Ru = qu0 / o["qu"] * (1 + c * du) - 1
    Rv = qv0 / o["qv"] * (1 + c * dv) - 1
    kap = o["C"] / np.sqrt(o["qv"] / o["qu"])
    Eu = Ru / du if du > 0.005 else float("nan")
    Ev = Rv / dv if dv > 0.005 else float("nan")
    rows.append((t, P, du, dv, Ru, Rv, kap))
    print("%-18s %4s %5.1f %5.2f | %6.2f %6.2f | %5.1f %5.1f | %+5.2f %+5.2f | %5.1f %5.1f | %5.2f | %.3f" % (
        t, P.get("Nm"), P.get("gm") or 0, P.get("tm") or 0, 100 * du, 100 * dv, o["qu"], o["qv"], Ru, Rv, Eu, Ev, kap,
        o["res"]))
# сводка по высоте для семейств без больших колец (am <= 13.5, cscale <= 1)
print("\nСредняя излучательная добавка R по высоте (кольца <= 13,5 мм, без больших угловых):")
for g in sorted(set((r[1].get("gm") or 0) for r in rows)):
    sel = [r for r in rows if (r[1].get("gm") or 0) == g and (r[1].get("am") or 0) <= 13.6
           and (r[1].get("cscale") or 0) <= 1.0 and (r[1].get("gm") or 0) > 0]
    if not sel:
        continue
    Ru = np.array([r[4] for r in sel])
    Rv = np.array([r[5] for r in sel])
    du = np.array([r[2] for r in sel])
    dv = np.array([r[3] for r in sel])
    print("  gm %5.2f: n %2d  R_u %.2f (%.2f..%.2f)  R_v %.2f (%.2f..%.2f) | du %.1f%% dv %.1f%% | R/delta_ср %.1f" % (
        g, len(sel), Ru.mean(), Ru.min(), Ru.max(), Rv.mean(), Rv.min(), Rv.max(), 100 * du.mean(), 100 * dv.mean(),
        (Ru.mean() + Rv.mean()) / (du.mean() + dv.mean())))
kp = np.array([r[6] for r in rows])
print("\nkappa0 = C/sqrt(Qv/Qu): среднее %.3f, разброс %.3f..%.3f (n %d)" % (kp.mean(), kp.min(), kp.max(), len(kp)))
