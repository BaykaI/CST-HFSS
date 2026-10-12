# -*- coding: utf-8 -*-
"""Графики быстрых расчётов CST спиралей C/S/L (cst_helix/runs/<band>_<variant>): КСВН, эллиптичность (AR) в зените,
КУ правой круговой в зените. Выход: elem_cst.png + dump/cst_summary.json. Запуск: python -I elem_cst_plot.py"""
import os
import sys
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "cst_helix", "runs")
FREQ = json.load(open(os.path.join(HERE, "dump", "freq.json"), encoding="utf-8"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
STY = {"glass27": ("#1f5fa8", "-", "glass, ε=2,7"), "glass21": ("#5aa0e0", "--", "glass, ε=2,1"),
       "glass30": ("#0b3366", ":", "glass, ε=3,0"), "boob27": ("#c0392b", "-", "boob (сплошной), ε=2,7"),
       "air": ("#7f7f7f", "-.", "без каркаса (воздух)")}
CAND = {"C": (4.40, 4.94), "S": (2.20, 2.395), "L": (1.435, 1.535)}


def bands(f, mask):
    out, i = [], 0
    while i < len(f):
        if mask[i]:
            j = i
            while j + 1 < len(f) and mask[j + 1]:
                j += 1
            out.append([round(float(f[i]), 3), round(float(f[j]), 3)])
            i = j + 1
        else:
            i += 1
    return out


def main():
    fig, axs = plt.subplots(3, 3, figsize=(15, 10.5), sharex="col")
    summ = {}
    for j, band in enumerate(("C", "S", "L")):
        f1 = FREQ[band]["f_C_eq_lambda_GHz"]
        for name in ("air", "glass21", "glass27", "glass30", "boob27"):
            d = os.path.join(RUNS, "%s_%s" % (band, name))
            if not os.path.exists(os.path.join(d, "metrics.json")):
                continue
            z = np.load(os.path.join(d, "data.npz"))
            m = json.load(open(os.path.join(d, "metrics.json"), encoding="utf-8"))
            col, ls, lab = STY[name]
            f = z["f"]
            g = np.minimum(np.abs(z["s11"]), 0.999)
            vs = (1 + g) / (1 - g)
            axs[0, j].plot(f, vs, color=col, ls=ls, lw=1.3, label=lab)
            s = {"vswr_le2": bands(f, vs <= 2.0), "vswr_le2.5": bands(f, vs <= 2.5)}
            if "pf" in z:
                pf, par = z["pf"], z["par"]
                axs[1, j].plot(pf, par, color=col, ls=ls, lw=1.3, label=lab)
                s["ar_le3"] = bands(pf, par <= 3.0)
                # совместная полоса КСВН<=2 и AR<=3
                vi = np.interp(pf, f, vs)
                s["vswr2_and_ar3"] = bands(pf, (par <= 3.0) & (vi <= 2.0))
                s["vswr2.5_and_ar3"] = bands(pf, (par <= 3.0) & (vi <= 2.5))
            fk = sorted(m["ff"].keys(), key=float)
            ff = np.array([float(k) for k in fk])
            gr = np.array([m["ff"][k]["GR0_dBi"] for k in fk])
            axs[2, j].plot(ff, gr, color=col, ls=ls, lw=1.3, marker="o", ms=3, label=lab)
            s["ff"] = {k: {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in m["ff"][k].items()
                           if kk in ("GR0_dBi", "AR0_dB", "sense", "hpbw_phi0", "hpbw_phi90", "FB_dB", "tot_eff")}
                       for k in fk}
            s["geom"] = m["geom"]
            s["solver"] = m["solver"]
            summ["%s_%s" % (band, name)] = s
        a0, a1, a2 = axs[0, j], axs[1, j], axs[2, j]
        for a in (a0, a1, a2):
            a.axvspan(*CAND[band], color="#f2c14e", alpha=0.25, lw=0)
            a.axvline(f1, color="k", lw=0.6, ls=":")
            a.grid(alpha=0.3)
        a0.set_ylim(1, 4)
        a0.axhline(2, color="k", lw=0.5)
        a1.set_ylim(0, 10)
        a1.axhline(3, color="k", lw=0.5)
        a2.set_ylim(-5, 13)
        a0.set_title("%s: Ø%s, N=2, шаг %s; f(C=λ)=%s ГГц (пунктир)" % (
            band, ("%g" % FREQ[band]["D_axis_mm"]).replace(".", ","), ("%.2f" % FREQ[band]["pitch_mm"]).replace(".", ","),
            ("%.2f" % f1).replace(".", ",")), fontsize=9)
        a0.set_ylabel("КСВН")
        a1.set_ylabel("Эллиптичность AR в зените, дБ")
        a2.set_ylabel("КУ RHCP в зените, дБи")
        a2.set_xlabel("Частота, ГГц")
        lo, hi = 0.6 * f1, 1.6 * f1
        a2.set_xlim(lo, hi)
    axs[0, 0].legend(fontsize=7, loc="upper right")
    fig.suptitle("Быстрая проверка в CST (допущения: провод PEC в пазу, земля-диск Ø≈1,24λ, коаксиал 50 Ом под началом витка, "
                 "материал каркаса — предположение). Жёлтая полоса — гипотеза: телеметрия L/S/C", fontsize=9.5)
    fig.tight_layout()
    out = os.path.join(HERE, "elem_cst.png")
    fig.savefig(out, dpi=140)
    json.dump(summ, open(os.path.join(HERE, "dump", "cst_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in summ.items():
        print(k, "КСВН<=2:", v["vswr_le2"], "| AR<=3:", v.get("ar_le3"), "| оба:", v.get("vswr2_and_ar3"),
              "| КСВН<=2,5&AR<=3:", v.get("vswr2.5_and_ar3"))
    print("->", out)


if __name__ == "__main__":
    main()
