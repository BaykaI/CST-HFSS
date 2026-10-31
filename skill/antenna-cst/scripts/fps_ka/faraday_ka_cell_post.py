# -*- coding: utf-8 -*-
"""Постобработка ячейки Флоке: results_faraday_ka/cell/m*.json → cell.txt, cell_summary.json, FIG8_cell.png.
Моды Флоке при нормальном падении: две ортогональные линейные поляризации (мода 1 и 2). Вход F1 — круговая волна
(обе моды, фазы 0 и ∓90°; из двух направлений вращения берётся то, которое КФПП преобразует в линейную);
выход F2 — линейная поляризация по диагонали (d1 или d2 в базисе мод). Величины: пропускание в основную линейную
составляющую (потери элемента в решётке), ортогональная составляющая (развязка), фаза относительно m = +1,
отражение к облучателю (|S11| для круговой волны), обратное пропускание (приём)."""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
ROOT = r"C:\Users\koste\HFSS\results_faraday_ka"
OUT = os.path.join(ROOT, "cell")
P = json.load(open(os.path.join(ROOT, "params.json")))
F0, F1, F2 = P["f0"], P["f1"], P["f2"]
ru = lambda x, nd=1: ("%.*f" % (nd, x)).replace(".", ",")
d1, d2 = np.array([1, 1]) / np.sqrt(2), np.array([1, -1]) / np.sqrt(2)


def load():
    st = {}
    for fn in glob.glob(os.path.join(OUT, "m[pn]*.json")):
        d = json.load(open(fn)); f = np.array(d["f"]); S = np.zeros((len(f), 4, 4), complex)
        for a in (1, 2):
            for i in (1, 2):
                for b in (1, 2):
                    for j in (1, 2):
                        v = np.array(d["S(F%d:%d,F%d:%d)" % (a, i, b, j)])
                        S[:, (a - 1) * 2 + i - 1, (b - 1) * 2 + j - 1] = v[:, 0] + 1j * v[:, 1]
        st[d["m"]] = (f, S)
    return dict(sorted(st.items()))


def analyse(f, S, sense):
    e = np.array([1, -1j * sense]) / np.sqrt(2)
    T = np.einsum("kij,j->ki", S[:, 2:, :2], e)        # выход F2 при круговой волне на F1
    G = np.einsum("kij,j->ki", S[:, :2, :2], e)        # отражение на F1
    a1, a2 = T @ d1, T @ d2
    i0 = int(np.argmin(abs(f - F0)))
    main_, cross = (a1, a2) if abs(a1[i0]) >= abs(a2[i0]) else (a2, a1)
    return dict(il=-20 * np.log10(abs(main_) + 1e-12), xp=20 * np.log10(abs(cross) / (abs(main_) + 1e-12) + 1e-12),
                rl=20 * np.log10(np.linalg.norm(G, axis=1) + 1e-12), ph=np.degrees(np.unwrap(np.angle(main_))),
                axis="d1" if abs(a1[i0]) >= abs(a2[i0]) else "d2", amp=abs(main_[i0]))


def main():
    st = load()
    if not st:
        print("нет результатов"); return
    ms = list(st); f = st[ms[0]][0]
    band = (f >= F1) & (f <= F2); i0 = int(np.argmin(abs(f - F0))); i1 = 0; i2 = len(f) - 1
    # направление вращения: то, при котором пропускание в основную линейную составляющую больше
    ref_f, ref_S = st[max(ms)]
    sense = max((+1, -1), key=lambda sg: analyse(ref_f, ref_S, sg)["amp"])
    R = {m: analyse(*st[m], sense) for m in ms}
    ref = R[max(ms)]["ph"]
    prev = 0.0
    for m in sorted(ms, reverse=True):
        dp = R[m]["ph"] - ref; dp -= np.round((dp[i0] - prev) / 360) * 360; prev = dp[i0]; R[m]["dphi"] = dp
    lines = ["Элемент проходной ФАР Ka в бесконечной решётке (ячейка %s мм, порты Флоке): круговая волна (вращение %s) "
             "от облучателя → линейная (%s) в пространство" % ("4,85", "+" if sense > 0 else "−", R[max(ms)]["axis"]),
             "  m   | потери 32/34/36, дБ | макс в полосе | ортог. сост. макс, дБ | |Γ| к облучателю макс, дБ | Δφ 32/34/36, °"]
    summ = {"f": f.tolist(), "sense": sense}
    for m in ms:
        r = R[m]
        lines.append("%+5.2f | %18s | %13s | %21s | %24s | %s" % (
            m, " / ".join(ru(r["il"][i]) for i in (i1, i0, i2)), ru(r["il"][band].max()), ru(r["xp"][band].max()),
            ru(r["rl"][band].max()), " / ".join(ru(r["dphi"][i]) for i in (i1, i0, i2))))
        summ[str(m)] = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in r.items()}
    open(os.path.join(OUT, "cell.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, "cell_summary.json"), "w"))
    print("\n".join(lines))
    fig, ax = plt.subplots(2, 2, figsize=(12, 8))
    for m in ms:
        r = R[m]; lab = "m = %s" % ru(m, 2)
        ax[0, 0].plot(f, r["il"], label=lab); ax[0, 1].plot(f, r["rl"], label=lab)
        ax[1, 0].plot(f, r["xp"], label=lab)
    for fx in (F1, F0, F2):
        k = int(np.argmin(abs(f - fx)))
        ax[1, 1].plot(ms, [R[m]["dphi"][k] for m in ms], "o-", label="%s ГГц" % ru(fx))
    for a, t, yl, xl in ((ax[0, 0], "Потери: круговая → основная линейная", "дБ", "f, ГГц"),
                         (ax[0, 1], "Отражение к облучателю (круговая волна)", "дБ", "f, ГГц"),
                         (ax[1, 0], "Ортогональная линейная составляющая на выходе", "дБ", "f, ГГц"),
                         (ax[1, 1], "Фаза излучённой волны относительно m = +1", "Δφ, град", "m = M/Mr")):
        a.set_title(t); a.set_ylabel(yl); a.set_xlabel(xl); a.grid(True, alpha=.4)
        a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT); a.legend(fontsize=8)
    fig.suptitle("Элемент проходной ФАР Ka в решётке (ячейка Флоке 4,85 мм): оба ВДИ, ФВ, КФПП, развязка")
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "FIG8_cell.png"), dpi=150)
    print("FIG8 готов")


if __name__ == "__main__":
    main()
