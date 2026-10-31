# -*- coding: utf-8 -*-
"""Постобработка элемента: results_faraday_ka/element/{m*_s,m*_ff,rx_s,rx_ff}.json →
element_summary.json, element.txt, FIG4_element.png (|Γ|, фаза выхода и КУ от m), FIG5_patterns.png (ДН).
Вход — круговая волна (моды 1, 2 с фазами 0, −90°). Выход — линейная по диагонали d1 = (x+y)/√2 или d2 = (x−y)/√2."""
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
OUT = os.path.join(ROOT, "element")
P = json.load(open(os.path.join(ROOT, "params.json")))
F0, F1, F2 = P["f0"], P["f1"], P["f2"]
eR = np.array([1, -1j]) / np.sqrt(2)
ru = lambda x, nd=1: ("%.*f" % (nd, x)).replace(".", ",")


def s_cp(d):
    f = np.array(d["f"]); S = np.zeros((len(f), 2, 2), complex)
    for i in (1, 2):
        for j in (1, 2):
            v = np.array(d["S(P1:%d,P1:%d)" % (i, j)]); S[:, i - 1, j - 1] = v[:, 0] + 1j * v[:, 1]
    g = np.einsum("kij,j->ki", S, eR)
    return f, 20 * np.log10(np.linalg.norm(g, axis=1) + 1e-12)


def bore(ff, fr):
    """Комплексные E_x, E_y и КУ на оси (θ = 0) на частоте fr."""
    r = ff["%g_0" % fr]; th = np.array(r["theta"]); i = int(np.argmin(abs(th)))
    ex = complex(*r["rEX"][i]); ey = complex(*r["rEY"][i])
    return ex, ey, r["GainTotal"][i]


def main():
    states = {}
    for fn in sorted(glob.glob(os.path.join(OUT, "m[pn]*_s.json"))):
        d = json.load(open(fn)); tag = os.path.basename(fn)[:-7]
        ff = json.load(open(os.path.join(OUT, tag + "_ff.json")))
        states[d["m"]] = (d, ff)
    ms = sorted(states)
    lines = ["Элемент проходной ФАР Ka (вход ФВ → апертура), круговая волна на входе; выход — линейная поляризация"]
    summ = {"m": ms}
    phase0 = None
    rows = []
    for m in ms:
        d, ff = states[m]
        f, rl = s_cp(d); band = (f >= F1) & (f <= F2)
        rec = {"rl_max": float(rl[band].max()), "f": f.tolist(), "rl": rl.tolist()}
        for fr in (F1, F0, F2):
            ex, ey, g = bore(ff, fr)
            a1, a2 = (ex + ey) / np.sqrt(2), (ex - ey) / np.sqrt(2)
            main_, cross = (a1, a2) if abs(a1) >= abs(a2) else (a2, a1)
            rec["%g" % fr] = dict(gain=g, xpol=20 * np.log10(abs(cross) / abs(main_) + 1e-12),
                                 phase=np.degrees(np.angle(main_)), axis="d1" if abs(a1) >= abs(a2) else "d2")
        summ[str(m)] = rec
        rows.append((m, rec))
    # фаза относительно m = +1 с развёрткой вдоль m
    for fr in (F1, F0, F2):
        prev = 0.0; ref = summ[str(max(ms))]["%g" % fr]["phase"]
        for m in sorted(ms, reverse=True):
            r = summ[str(m)]["%g" % fr]
            dp = r["phase"] - ref; dp -= np.round((dp - prev) / 360) * 360; prev = dp
            r["dphi"] = float(dp)
    hdr = ("  m   | |Γ| макс, дБ | Δφ выхода 32/34/36 ГГц, ° | КУ 32/34/36, дБи | кросс-пол 32/34/36, дБ | ось")
    lines.append(hdr)
    for m, rec in rows:
        g = lambda k: " / ".join(ru(rec["%g" % fr][k]) for fr in (F1, F0, F2))
        lines.append("%+5.2f | %11s | %26s | %16s | %22s | %s" % (m, ru(rec["rl_max"]), g("dphi"), g("gain"), g("xpol"),
                                                                  rec["%g" % F0]["axis"]))
    # приёмный ВДИ
    rx = None
    if os.path.exists(os.path.join(OUT, "rx_s.json")):
        d = json.load(open(os.path.join(OUT, "rx_s.json"))); ff = json.load(open(os.path.join(OUT, "rx_ff.json")))
        f, rl = s_cp(d); band = (f >= F1) & (f <= F2)
        rx = {"rl_max": float(rl[band].max()), "f": f.tolist(), "rl": rl.tolist()}
        for fr in (F1, F0, F2):
            ex, ey, g = bore(ff, fr)
            eRc, eLc = (ex - 1j * ey) / np.sqrt(2), (ex + 1j * ey) / np.sqrt(2)     # круговые составляющие
            ar = (abs(eRc) + abs(eLc)) / (abs(abs(eRc) - abs(eLc)) + 1e-12)
            rx["%g" % fr] = dict(gain=g, ar=20 * np.log10(ar), xpol=20 * np.log10(min(abs(eRc), abs(eLc)) /
                                                                               max(abs(eRc), abs(eLc))))
        lines.append("Приёмный ВДИ (круговая волна): |Γ| макс %s дБ; КУ 32/34/36: %s дБи; коэффициент эллиптичности: %s дБ" % (
            ru(rx["rl_max"]), " / ".join(ru(rx["%g" % fr]["gain"]) for fr in (F1, F0, F2)),
            " / ".join(ru(rx["%g" % fr]["ar"]) for fr in (F1, F0, F2))))
        summ["rx"] = rx
    open(os.path.join(OUT, "element.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(summ, open(os.path.join(OUT, "element_summary.json"), "w"))
    print("\n".join(lines))

    # FIG4: |Γ|(f) по состояниям, Δφ(m), КУ(m)
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    for m in ms:
        ax[0].plot(summ[str(m)]["f"], summ[str(m)]["rl"], label="m = %s" % ru(m, 2))
    if rx:
        ax[0].plot(rx["f"], rx["rl"], "k--", label="приёмный ВДИ")
    ax[0].set_title("|Γ| по круговой волне на входе"); ax[0].set_xlabel("f, ГГц"); ax[0].set_ylabel("дБ")
    ax[0].legend(fontsize=7, ncol=2)
    for fr in (F1, F0, F2):
        ax[1].plot(ms, [summ[str(m)]["%g" % fr]["dphi"] for m in ms], "o-", label="%s ГГц" % ru(fr))
        ax[2].plot(ms, [summ[str(m)]["%g" % fr]["gain"] for m in ms], "o-", label="%s ГГц" % ru(fr))
    ax[1].set_title("Фаза излучённой волны относительно m = +1"); ax[1].set_xlabel("m = M/Mr"); ax[1].set_ylabel("Δφ, град")
    ax[2].set_title("КУ элемента на оси"); ax[2].set_xlabel("m = M/Mr"); ax[2].set_ylabel("дБи")
    for a in ax:
        a.grid(True, alpha=.4); a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    ax[1].legend(); ax[2].legend()
    fig.suptitle("Элемент проходной ФАР Ka: фазовращатель + КФПП + переход + апертурный ВДИ")
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "FIG4_element.png"), dpi=150)

    # FIG5: ДН на 34 ГГц для m = +1 (срезы φ = 45° и 135° — плоскости диагоналей) и приёмного ВДИ
    fig, ax = plt.subplots(1, 2 if rx else 1, figsize=(12 if rx else 6.5, 4.8), squeeze=False)
    _, ff = states[max(ms)]
    for phi in (45, 135):
        r = ff["%g_%d" % (F0, phi)]
        ax[0, 0].plot(r["theta"], r["GainTotal"], label="φ = %d°" % phi)
    ax[0, 0].set_title("ДН апертурного ВДИ, %s ГГц, m = +1" % ru(F0))
    if rx:
        ffr = json.load(open(os.path.join(OUT, "rx_ff.json")))
        for phi in (0, 90):
            r = ffr["%g_%d" % (F0, phi)]
            ax[0, 1].plot(r["theta"], r["GainTotal"], label="φ = %d°" % phi)
        ax[0, 1].set_title("ДН приёмного ВДИ, %s ГГц" % ru(F0))
    for a in ax[0]:
        a.set_xlabel("θ, град"); a.set_ylabel("КУ, дБи"); a.grid(True, alpha=.4); a.legend()
        a.set_xlim(-180, 180); a.set_ylim(-25, None); a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "FIG5_patterns.png"), dpi=150)
    print("FIG4, FIG5 готовы")


if __name__ == "__main__":
    main()
