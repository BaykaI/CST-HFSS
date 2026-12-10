# -*- coding: utf-8 -*-
"""Доля годных (K_стU <= 1,5 в обеих полосах) от разброса подтрава для способов борьбы с допусками.
  python -B fig_yield.py -> доля_годных.png, yield_curves.json"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import mc  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\fdretune")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
MODEL = "q" if mc.QA is not None else "cj"
N = 20000
SE = [0.005, 0.0075, 0.01, 0.0125, 0.0175, 0.025]


def comma(x, pos=None):
    return ("%g" % x).replace(".", ",")


def main():
    zu1 = mc.zb("F1_u1_fd")
    zd1 = mc.zb("F1_d1_fd")
    cur = {k: [] for k in ("as_is", "tight", "shift", "trim", "trim_tight", "sort")}
    for se in SE:
        d = mc.draw(N, se, seed=31)
        dt = mc.draw(N, se, seed=31, sig=dict(eps=0.05, t=0.0125))
        cur["as_is"].append(mc.yield_of(mc.zsample(d, MODEL)))
        cur["tight"].append(mc.yield_of(mc.zsample(dt, MODEL)))
        cur["shift"].append(mc.yield_of(mc.zsample(d, MODEL, znom=zd1)))
        cur["trim"].append(mc.trim_yield(d, MODEL, zu1, 0.0))
        cur["trim_tight"].append(mc.trim_yield(dt, MODEL, zu1, 0.0))
        s = mc.cj_sort(d, MODEL, [(-0.02, 0.0)], meas_sd=0.01)[0]
        cur["sort"].append([s[2], s[3]])
        print(se, {k: v[-1] for k, v in cur.items()}, flush=True)
    (OUT / "yield_curves.json").write_text(json.dumps(dict(se=SE, model=MODEL, n=N, curves=cur), ensure_ascii=False,
                                                     indent=1), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    x = np.array(SE) * 1000
    ax.plot(x, 100 * np.array(cur["as_is"]), "k-o", lw=1.8, label="без подстройки, ε σ 0,1, толщина σ 0,025")
    ax.plot(x, 100 * np.array(cur["shift"]), "-s", color="tab:blue", lw=1.3,
            label="номинал сдвинут под подтрав (посчитан FD), без подстройки")
    ax.plot(x, 100 * np.array(cur["tight"]), "--o", color="tab:green", lw=1.3,
            label="без подстройки, ε σ 0,05, толщина σ 0,0125")
    ax.plot(x, 100 * np.array([v[1] for v in cur["sort"]]), ":D", color="tab:purple", lw=1.3,
            label="входной контроль ёмкости перемычки −2...0 % (годных среди принятых)")
    ax.plot(x, 100 * np.array(cur["trim"]), "-^", color="tab:red", lw=1.8,
            label="кольцо больше на 0,1 и подрезка по K_стU B3")
    ax.plot(x, 100 * np.array(cur["trim_tight"]), "--^", color="tab:red", lw=1.3,
            label="подрезка, ε σ 0,05, толщина σ 0,0125")
    ax.set_xlabel("разброс подтрава по кромке σ, мкм (подтрав только в минус, |N(0, σ)|)")
    ax.set_ylabel("годных, % (K_стU ≤ 1,5 в обеих полосах)")
    ax.set_ylim(0, 100)
    ax.set_xlim(4, 26)
    ax.grid(alpha=0.3)
    ax.axhline(90, color="0.5", lw=0.8, ls=":")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(comma))
    ax.legend(fontsize=8, loc="lower left")
    ax.set_title("Доля годных по суперпозиции расчётов допусков FD (зазоры σ 0,06, %d образцов)" % N, fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "доля_годных.png", dpi=120)


if __name__ == "__main__":
    main()
