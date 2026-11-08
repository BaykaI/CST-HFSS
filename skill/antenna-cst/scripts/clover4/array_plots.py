"""Обработка решётки (python3.12): КСВН в решётке vs одиночно, развязки, встроенные ДН. -> out_plots/Решётка_*.png"""
import json, os, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
OUT = os.path.join(R, "out_plots")
BANDS = {1: (1.15, 1.30), 2: (1.55, 1.61), 3: (2.30, 2.50), 4: (5.00, 5.20)}
F0 = {1: 1.225, 2: 1.58, 3: 2.4, 4: 5.1}
SINGLE = {1: "pfinA1", 2: "pfinA2", 3: "pfinA3", 4: "pfinA4"}
NAMES = {1: "А1 1150–1300", 2: "А2 1550–1610", 3: "А3 2300–2500", 4: "А4 5000–5200"}


def comma(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


def sp(d, i, j):
    x, y = d["S"][f"{i}{j}"]
    return np.array(x), np.array([complex(*v) for v in y])


def main():
    d = json.load(open(os.path.join(R, "final", "array4.json")))
    summary = {}
    # 1. КСВН каждой антенны в решётке и одиночно
    fig, axs = plt.subplots(2, 2, figsize=(13, 8))
    for k, ax in zip((1, 2, 3, 4), axs.flat):
        f1, f2 = BANDS[k]
        f, s = sp(d, k, k)
        v = (1 + abs(s)) / (1 - abs(s))
        lo, hi = f1 - 1.5 * (f2 - f1) - 0.05, f2 + 1.5 * (f2 - f1) + 0.05
        sel = (f >= lo) & (f <= hi)
        ax.axvspan(f1 * 1000, f2 * 1000, color="#cde4ff")
        ax.plot(f[sel] * 1000, v[sel], "C0", lw=2, label="в решётке")
        st = json.load(open(os.path.join(R, "final", "single_trial.json")))   # те же антенны поодиночке
        ff = np.array(st[str(k)][0]); ss = np.array([complex(*z) for z in st[str(k)][1]]); vs = (1 + abs(ss)) / (1 - abs(ss))
        sel2 = (ff >= lo) & (ff <= hi)
        ax.plot(ff[sel2] * 1000, vs[sel2], "C1", lw=1.5, ls="--", label="та же антенна одиночно")
        summary.setdefault(k, {})["vswr_single"] = float(vs[(ff >= f1) & (ff <= f2)].max())
        ax.axhline(1.5, color="r", ls=":", lw=1)
        inb = (f >= f1) & (f <= f2)
        summary[k]["vswr_arr"] = float(v[inb].max())
        ax.set_title(f"{NAMES[k]} МГц: КСВН в решётке ≤ {comma(v[inb].max())}", fontsize=10)
        ax.set_ylim(1, 2.6); ax.grid(alpha=0.3); ax.set_xlabel("Частота, МГц"); ax.set_ylabel("КСВН")
        ax.legend(fontsize=9, loc="upper right")
    fig.suptitle("КСВН антенн в решётке 200×200 (остальные нагружены на 50 Ом) и одиночно")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "Решётка_КСВН.png"), dpi=120); plt.close(fig)
    # 2. развязки: |Sij| во всём диапазоне + таблица худших значений в полосах
    fig, ax = plt.subplots(figsize=(11, 5.5))
    for k in (1, 2, 3, 4):
        ax.axvspan(BANDS[k][0] * 1000, BANDS[k][1] * 1000, color="#cde4ff")
    tab = {}
    for i in range(1, 5):
        for j in range(i + 1, 5):
            f, s = sp(d, i, j)
            ax.plot(f * 1000, 20 * np.log10(abs(s) + 1e-12), lw=1.5, label=f"А{i}–А{j}")
            for k in (1, 2, 3, 4):
                inb = (f >= BANDS[k][0]) & (f <= BANDS[k][1])
                tab[(i, j, k)] = float(20 * np.log10(abs(s[inb]).max()))
    ax.set_xscale("log"); ax.set_xticks([1000, 1250, 1600, 2000, 2400, 3000, 4000, 5100])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_ylim(-70, -5); ax.grid(alpha=0.3, which="both"); ax.set_xlabel("Частота, МГц"); ax.set_ylabel("|S_ij|, дБ")
    ax.set_title("Взаимная связь антенн в решётке (полосы закрашены)")
    ax.legend(fontsize=9, ncol=3, loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "Решётка_развязки.png"), dpi=120); plt.close(fig)
    # 3. встроенные ДН (нормированные) vs одиночные
    th = np.arange(-180, 181, 2)
    fig, axs = plt.subplots(2, 2, figsize=(14, 9), sharey=True)
    for k, ax in zip((1, 2, 3, 4), axs.flat):
        for phi, col in ((0, "C0"), (90, "C1")):
            key = f"{k}_{phi}"
            if key not in d["cuts"]:
                continue
            v = np.array(d["cuts"][key]); mx = v[:, 0].max()
            ax.plot(th, v[:, 0] - mx, col, lw=2, label=f"RHCP в решётке, φ={phi}°")
            ax.plot(th, v[:, 1] - mx, col, lw=1, ls="--", label=f"LHCP в решётке, φ={phi}°")
            summary[k][f"g_arr_{phi}"] = float(v[len(v) // 2, 0])
            summary[k][f"gmax_arr_{phi}"] = float(mx)
        fs = os.path.join(R, "final", SINGLE[k] + ".json")
        if os.path.exists(fs):
            ds = json.load(open(fs))
            key = [q for q in ds["cuts"] if abs(float(q.split("_")[0]) - F0[k]) < 1e-6 and q.endswith("_0")]
            if key:
                v = np.array(ds["cuts"][key[0]]); ax.plot(th, v[:, 0] - v[:, 0].max(), "k:", lw=1.2, label="RHCP одиночно, φ=0°")
                summary[k]["g_single"] = float(v[len(v) // 2, 0])
        ax.axhline(-3, color="k", lw=0.8, ls=":")
        ax.set_xlim(-180, 180); ax.set_ylim(-40, 2); ax.set_xticks(range(-180, 181, 45)); ax.grid(alpha=0.3)
        g = summary[k].get("g_arr_0", float("nan"))
        ax.set_title(f"{NAMES[k]} МГц, {F0[k] * 1000:.0f} МГц: RHCP в зенит {comma(g, 1)} дБи", fontsize=10)
        ax.set_xlabel("θ, град")
    axs[0, 0].set_ylabel("Нормированная ДН, дБ"); axs[1, 0].set_ylabel("Нормированная ДН, дБ")
    hh, ll = axs[0, 0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="lower center", ncol=5, fontsize=9)
    fig.suptitle("Встроенные ДН антенн в решётке (нормированы к своему максимуму RHCP)")
    fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(os.path.join(OUT, "Решётка_ДН.png"), dpi=120); plt.close(fig)
    json.dump({"summary": summary, "coupling": {f"{i}{j}_{k}": v for (i, j, k), v in tab.items()}},
              open(os.path.join(OUT, "Решётка_сводка.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))
    for k in (1, 2, 3, 4):
        print(f"полоса А{k}: " + ", ".join(f"А{i}–А{j} {comma(tab[(i, j, k)], 1)}" for i in range(1, 5) for j in range(i + 1, 5)))


if __name__ == "__main__":
    main()
