# -*- coding: utf-8 -*-
"""Сканирование луча в ячейке Флоке: cell/scan_t*_p*_m*.json (+ нормаль m+1) → таблица и FIG10_scan.png.
При наклонном падении моды Флоке — TE/TM, поэтому берутся величины, не зависящие от базиса: полное пропускание
(сумма мощностей обеих выходных мод при круговой волне на входе), полное отражение к облучателю и «потери»
= −10·lg(полное пропускание). Направление вращения на входе — то, что даёт большее пропускание."""
import glob
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
ROOT = r"C:\Users\koste\HFSS\results_faraday_ka"
OUT = os.path.join(ROOT, "cell")
P = json.load(open(os.path.join(ROOT, "params.json")))
P_A = json.load(open(os.path.join(ROOT, "cell", "params_final.json")))["a"]
ru = lambda x, nd=1: ("%.*f" % (nd, x)).replace(".", ",")


def smat(d):
    f = np.array(d["f"]); S = np.zeros((len(f), 4, 4), complex)
    for a in (1, 2):
        for i in (1, 2):
            for b in (1, 2):
                for j in (1, 2):
                    v = np.array(d["S(F%d:%d,F%d:%d)" % (a, i, b, j)])
                    S[:, (a - 1) * 2 + i - 1, (b - 1) * 2 + j - 1] = v[:, 0] + 1j * v[:, 1]
    return f, S


def metrics(f, S):
    best = None
    for sg in (+1, -1):
        e = np.array([1, -1j * sg]) / np.sqrt(2)
        T = np.einsum("kij,j->ki", S[:, 2:, :2], e)
        G = np.einsum("kij,j->ki", S[:, :2, :2], e)
        t = np.sum(abs(T) ** 2, axis=1)
        if best is None or t.mean() > best[0].mean():
            best = (t, np.sum(abs(G) ** 2, axis=1))
    t, g = best
    return -10 * np.log10(t + 1e-12), 10 * np.log10(g + 1e-12)


def main():
    files = [(0.0, 0.0, os.path.join(OUT, "mp1.00.json"))]
    for fn in glob.glob(os.path.join(OUT, "scan_t*_p*_m1.json")):
        th, ph = map(float, re.findall(r"scan_t([\d.]+)_p([\d.]+)_m", os.path.basename(fn))[0])
        files.append((th, ph, fn))
    files.sort()
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    lines = ["Сканирование луча, элемент в решётке 4,85 мм, m = +1 (круговая волна от облучателя)",
             " θ, °  | φ, ° | потери 32/34/36, дБ | потери макс в полосе | |Γ| макс, дБ | |Γ| медиана, дБ"]
    res = []
    for th, ph, fn in files:
        f, S = smat(json.load(open(fn)))
        il, rl = metrics(f, S)
        i0 = int(np.argmin(abs(f - P["f0"])))
        lab = "θ = %g°, φ = %g°" % (th, ph)
        # дифракционный лепесток: sinθ ≥ λ/a − 1; при нём нужны порты с высшими модами Флоке — 2 мод мало
        f_gl = 299.792458 / (P_A * (1 + np.sin(np.radians(th)))) if th > 0 else 1e9
        valid = f_gl > f[-1]
        if valid:
            ax[0].plot(f, il, label=lab); ax[1].plot(f, rl, label=lab)
        lines.append("%5g  | %4g | %19s | %20s | %12s | %15s%s" % (th, ph, " / ".join(ru(il[i]) for i in (0, i0, -1)),
                     ru(il.max()), ru(rl.max()), ru(np.median(rl)),
                     "" if valid else "  (недостоверно: дифракционный лепесток выше %s ГГц)" % ru(f_gl)))
        res.append(dict(theta=th, phi=ph, il=il.tolist(), rl=rl.tolist()))
    for a, t, yl in ((ax[0], "Потери элемента при сканировании (полное пропускание)", "дБ"),
                     (ax[1], "Отражение к облучателю при сканировании", "дБ")):
        a.set_title(t); a.set_xlabel("f, ГГц"); a.set_ylabel(yl); a.grid(True, alpha=.4); a.legend(fontsize=8)
        a.axvspan(P["f1"], P["f2"], color="g", alpha=.06)
        a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    ax[0].set_ylim(0, 6)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "FIG10_scan.png"), dpi=150)
    open(os.path.join(OUT, "scan.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(dict(f=f.tolist(), res=res), open(os.path.join(OUT, "scan_summary.json"), "w"))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
