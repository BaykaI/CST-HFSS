# -*- coding: utf-8 -*-
"""Сводка по всем посчитанным вариантам в линзе связанных резонаторов (только чтение runs/*/data.npz).
  summary.py            -> таблица: моды u/v (подгонка E_v/E_u на оси), Q, Q*d/f, центр КП, сдвиги от b0,
                           оценка f_m и k (2x2), D_полн(2,45), КПД излучения
Правило чтения: Q*d/f ~ 0,9-1,1 - круговая сохраняется; ширина КЭ>=0,7 ~ 0,36*f0/Q;
центр = sqrt(f_u*f_v) должен быть ~2,44-2,45."""
import glob
import os
import sys
import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from modes import analyse  # noqa: E402
from invert import solve_sym  # noqa: E402

RUNS = r"C:\WORK\patch24\meta\runs"
tags = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RUNS, "*", "data.npz")))
if len(sys.argv) > 1:
    tags = sys.argv[1:]
b = analyse("b0", verbose=False)["rho"]
fpu, fpv = b["fu"], b["fv"]
print("%-18s %6s %6s %5s %5s %5s %6s %6s %6s %6s %6s %6s %6s" % (
    "вариант", "f_u", "f_v", "d,МГц", "Q", "Qd/f", "центр", "dfu", "dfv", "f_m", "k", "Dп2,45", "КПДи"))
for t in tags:
    try:
        o = analyse(t, verbose=False)
    except Exception as e:
        print("%-18s ошибка %s" % (t, repr(e)[:80]))
        continue
    r = o["rho"]
    i45 = int(np.argmin(np.abs(o["ff"] - 2.45)))
    if t == "b0":
        fm = k = float("nan")
    else:
        (fm, k), _ = solve_sym(fpu, fpv, r["fu"], r["fv"])
    print("%-18s %6.3f %6.3f %5.0f %5.1f %5.2f %6.3f %+6.0f %+6.0f %6.3f %6.3f %6.2f %6.2f" % (
        t, r["fu"], r["fv"], 1000 * r["split"], r["Q"], r["qs"], np.sqrt(r["fu"] * r["fv"]),
        1000 * (r["fu"] - fpu), 1000 * (r["fv"] - fpv), fm, k, o["D_tot"][i45], o["eta_rad"][i45]))
print("f_m, k - симметричная 2x2 оценка (для анизотропных МП это эффективные значения; см. invert.py)")
