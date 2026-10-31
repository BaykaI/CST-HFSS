# -*- coding: utf-8 -*-
"""Постобработка фазовращателя Фарадея Ka: results_faraday_ka/m_*.json → круговая поляризация.

Модовая S-матрица 4×4 (порт:мода, мода 1 — E∥x, мода 2 — E∥y). Волна круговой поляризации на входе
e_R = (1, −j)/√2, e_L = (1, +j)/√2. Пропускание T_RR = e_R^H·S21·e_R и т.п. (S21 — блок 2×2 порт1→порт2).
Фазовый сдвиг = arg T(m) − arg T(m=+1). Поворот Фарадея линейной волны = (arg T_RR − arg T_LL)/2.
Выход: results_faraday_ka/summary.json, таблица control.txt и PNG-графики."""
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

OUT = r"C:\Users\koste\HFSS\results_faraday_ka"
P = json.load(open(os.path.join(OUT, "params.json")))
F1, F2, F0 = P["f1"], P["f2"], P["f0"]
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.formatter.use_locale": False})


def ru(x, nd=2):
    return ("%.*f" % (nd, x)).replace(".", ",")


def load():
    st = {}
    for fn in glob.glob(os.path.join(OUT, "m[pn][01].[0-9][0-9].json")):
        d = json.load(open(fn))
        if "m" not in d:
            continue
        f = np.array(d["f"])
        S = np.zeros((len(f), 4, 4), complex)       # индексы: 0=P1:1, 1=P1:2, 2=P2:1, 3=P2:2
        for a in (1, 2):
            for i in (1, 2):
                for b in (1, 2):
                    for j in (1, 2):
                        v = np.array(d["S(P%d:%d,P%d:%d)" % (a, i, b, j)])
                        S[:, (a - 1) * 2 + i - 1, (b - 1) * 2 + j - 1] = v[:, 0] + 1j * v[:, 1]
        st[d["m"]] = (f, S)
    return dict(sorted(st.items()))


eR = np.array([1, -1j]) / np.sqrt(2)
eL = np.array([1, 1j]) / np.sqrt(2)


def cp(S):
    """Блоки S21, S11 в базисе круговых волн: dict (T_RR, T_LL, T_LR, G_RR, G_LL, T_RR_rev)."""
    S21 = S[:, 2:, :2]
    S12 = S[:, :2, 2:]
    S11 = S[:, :2, :2]
    q = lambda B, a, b: np.einsum("i,kij,j->k", a.conj(), B, b)
    return dict(T_RR=q(S21, eR, eR), T_LL=q(S21, eL, eL), T_LR=q(S21, eL, eR), T_RL=q(S21, eR, eL),
                G_RR=q(S11, eR, eR), G_LL=q(S11, eL, eL), G_LR=q(S11, eL, eR),
                T_RR_rev=q(S12, eR, eR), T_LL_rev=q(S12, eL, eL))


def main():
    st = load()
    if not st:
        print("нет результатов")
        return
    ms = list(st)
    f = st[ms[0]][0]
    C = {m: cp(S) for m, (_, S) in st.items()}
    ref = C[max(ms)]                      # m = +1 — опорное состояние
    unwrap = lambda z: np.degrees(np.unwrap(np.angle(z)))
    rows, summary = [], {"f": f.tolist(), "states": {}}
    i0 = int(np.argmin(abs(f - F0)))
    band = (f >= F1) & (f <= F2)
    prev = 0.0                            # развёртка вдоль m: от m = +1 вниз, без скачков на 360°
    for m in sorted(ms, reverse=True):
        c = C[m]
        dphi = unwrap(c["T_RR"]) - unwrap(ref["T_RR"])
        dphi -= np.round((dphi[i0] - prev) / 360) * 360
        prev = dphi[i0]
        il = -20 * np.log10(abs(c["T_RR"]))
        rl = 20 * np.log10(np.maximum(abs(c["G_RR"]), 1e-9))
        xp = 20 * np.log10(np.maximum(abs(c["T_LR"]), 1e-9))
        rot = (unwrap(c["T_RR"]) - unwrap(c["T_LL"])) / 2
        summary["states"][str(m)] = dict(dphi=dphi.tolist(), il=il.tolist(), rl=rl.tolist(), xpol=xp.tolist(),
                                         rot=rot.tolist(), phase_RR=unwrap(c["T_RR"]).tolist(),
                                         phase_LL=unwrap(c["T_LL"]).tolist())
        rows.append((m, dphi[band].min(), dphi[i0], dphi[band].max(), il[band].max(), rl[band].max(),
                     xp[band].max(), rot[i0]))
    hdr = ("  m   | Δφ(RR) мин | Δφ @%s | Δφ макс | потери макс, дБ | |Γ| макс, дБ | кросс-пол макс, дБ |"
           " поворот лин. волны @%s (mod 180)" % (ru(F0, 1), ru(F0, 1)))
    lines = ["Фазовращатель Фарадея Ka: стержень %s×%s мм, Lf = %s мм, ε %s, 4πMr %s Гс; полоса %s–%s ГГц" %
             (ru(P["s"]), ru(P["s"]), ru(P["Lf"], 1), ru(P["eps_f"], 0), ru(P["M4pi"], 0), ru(F1, 0), ru(F2, 0)),
             "Фаза — пропускание волны правой круговой поляризации относительно m = +1, градусы", hdr]
    for r in sorted(rows):
        lines.append("%+5.2f | %10s | %8s | %7s | %15s | %12s | %18s | %11s" %
                     (r[0], ru(r[1], 1), ru(r[2], 1), ru(r[3], 1), ru(r[4]), ru(r[5], 1), ru(r[6], 1), ru(r[7], 1)))
    open(os.path.join(OUT, "control.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"))
    print("\n".join(lines))

    # --- графики ---
    fig, ax = plt.subplots(2, 2, figsize=(12, 8))
    for m in ms:
        s = summary["states"][str(m)]
        lab = "m = %s" % ru(m, 2)
        ax[0, 0].plot(f, s["dphi"], label=lab)
        ax[0, 1].plot(f, s["il"], label=lab)
        ax[1, 0].plot(f, s["rl"], label=lab)
        ax[1, 1].plot(f, s["xpol"], label=lab)
    for a, t, yl in ((ax[0, 0], "Фазовый сдвиг относительно m = +1", "Δφ, град"),
                     (ax[0, 1], "Вносимые потери (RR)", "дБ"),
                     (ax[1, 0], "Отражение |Γ| круговой волны", "дБ"),
                     (ax[1, 1], "Кросс-поляризация R→L", "дБ")):
        a.set_title(t); a.set_ylabel(yl); a.set_xlabel("f, ГГц"); a.grid(True, alpha=.4)
        a.axvspan(F1, F2, color="g", alpha=.08)
        a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    ax[0, 0].legend(fontsize=8, ncol=2)
    fig.suptitle("Фазовращатель Фарадея Ka, стержень %s мм, Lf %s мм" % (ru(P["s"]), ru(P["Lf"], 1)))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "FIG1_s_params.png"), dpi=150)

    fig, a = plt.subplots(figsize=(7, 5))
    for fx in (F1, F0, F2):
        k = int(np.argmin(abs(f - fx)))
        a.plot(ms, [summary["states"][str(m)]["dphi"][k] for m in ms], "o-", label="%s ГГц" % ru(fx, 1))
    a.set_xlabel("m = M/Mr"); a.set_ylabel("Δφ, град"); a.grid(True, alpha=.4); a.legend()
    a.set_title("Управляющая характеристика")
    a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "FIG2_control.png"), dpi=150)
    print("графики:", OUT)


if __name__ == "__main__":
    main()
