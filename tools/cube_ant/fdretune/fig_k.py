# -*- coding: utf-8 -*-
"""K_стU(f) финалиста по частотному решателю с разбросом по допускам и прежний номинал гекса-сетки.
  python -B fig_k.py [модель подтрава lin|cj|q] -> K_FD_допуски.png"""
import os
import sys
from pathlib import Path

os.environ["MC_WIDE"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mc  # noqa: E402

ROOT = Path(r"C:\WORK\cube_ant")
OUT = ROOT / "fdretune"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
MODEL = sys.argv[1] if len(sys.argv) > 1 else ("q" if mc.QA is not None else "cj")


def kf(name):
    p = ROOT / "fdcheck" / name / "res.npz"
    if p.exists():
        z = np.load(p)
        return np.asarray(z["f"]), np.asarray(z["K"])
    z = np.load(ROOT / "runs" / name / "s11.npz")
    return np.asarray(z["f"]), np.asarray(z["K"])


def comma(x, pos=None):
    return ("%g" % x).replace(".", ",")


def main():
    N = 20000
    out = {}
    for se in (0.0125, 0.025):
        d = mc.draw(N, se, seed=21)
        K = mc.kv(mc.zsample(d, MODEL))
        out[se] = np.percentile(K, [5, 25, 50, 75, 95], axis=0)
    f = mc.FB
    tol = ["F1_tc_et_fd", "F1_tc_e43_fd", "F1_tc_e47_fd", "F1_tc_t69_fd", "F1_tc_t84_fd", "F1_tc_g1p_fd",
           "F1_tc_g1m_fd", "F1_tc_g2p_fd", "F1_tc_g2m_fd", "F1_tc_jm_fd", "F1_tc_jp_fd"]
    fig, axs = plt.subplots(1, 2, figsize=(13.5, 6.4), gridspec_kw=dict(width_ratios=[1, 1.35]))
    for ax, (a, b), (lo, hi) in zip(axs, ((0.880, 0.960), (1.710, 1.880)), ((0.82, 1.03), (1.62, 1.96))):
        s = (f >= lo) & (f <= hi)
        p = out[0.0125]
        ax.fill_between(f[s], p[0][s], p[4][s], color="#9ecae1", alpha=0.55, lw=0,
                        label="5...95 % образцов, σ подтрава 0,0125")
        ax.fill_between(f[s], p[1][s], p[3][s], color="#4292c6", alpha=0.45, lw=0, label="25...75 %, σ 0,0125")
        p = out[0.025]
        ax.plot(f[s], p[0][s], color="tab:orange", lw=1.1, ls="-",
                label="границы 5 и 95 % образцов, σ подтрава 0,025")
        ax.plot(f[s], p[4][s], color="tab:orange", lw=1.1, ls="-")
        first = True
        for nm in tol:
            ff, kk = kf(nm)
            t = (ff >= lo) & (ff <= hi)
            ax.plot(ff[t], kk[t], color="0.55", lw=0.6, label="одиночные отклонения (расчёты FD)" if first else None)
            first = False
        ff, kk = kf("S1_e2")
        t = (ff >= lo) & (ff <= hi)
        ax.plot(ff[t], kk[t], color="tab:red", lw=1.4, ls="--", label="прежний номинал, временная область (гекса)")
        ff, kk = kf("S1_e2_fd")
        t = (ff >= lo) & (ff <= hi)
        ax.plot(ff[t], kk[t], color="tab:red", lw=1.0, ls=":", label="прежние размеры в частотном решателе")
        ff, kk = kf("F1_c2_fd_full")
        t = (ff >= lo) & (ff <= hi)
        ax.plot(ff[t], kk[t], color="k", lw=1.0, ls="--", label="новые размеры, полная модель")
        ff, kk = kf("F1_c2_fd")
        t = (ff >= lo) & (ff <= hi)
        ax.plot(ff[t], kk[t], color="k", lw=1.8, label="новые размеры, четверть модели")
        for v in (a, b):
            ax.axvline(v, color="0.35", lw=1.0, ls=":")
        ax.axhline(1.5, color="k", lw=0.8, ls="-.")
        ax.set_xlim(lo, hi)
        ax.set_ylim(1.0, 3.0)
        ax.grid(alpha=0.3)
        ax.set_xlabel("частота, ГГц")
        ax.set_ylabel("K_стU")
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(comma))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(comma))
    axs[0].set_title("880-960 МГц")
    axs[1].set_title("1710-1880 МГц")
    h, l = axs[1].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8, loc="lower center", ncol=4, frameon=False)
    fig.suptitle("K_стU по частотному решателю, новые размеры, и разброс по допускам изготовления\n(суперпозиция "
                 "расчётов допусков: ε σ 0,1, толщина плат σ 0,025, зазоры σ 0,06, подтрав только в минус |N(0, σ)|; "
                 "точечные линии: края полос)", fontsize=10)
    fig.tight_layout(rect=[0, 0.1, 1, 0.93])
    fig.savefig(OUT / "K_FD_допуски.png", dpi=120)
    print("модель подтрава", MODEL)


if __name__ == "__main__":
    main()
