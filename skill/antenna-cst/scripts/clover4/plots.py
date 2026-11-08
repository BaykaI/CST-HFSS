"""Графики по final/<tag>.json (python3.12): КСВН (полоса закрашена, минимумы подписаны), КЭ и RHCP-усиление в зените,
нормированные ДН в декартовых осях с линией -3 дБ. usage: python plots.py <k> <tag> <outdir>"""
import sys, os, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ANT = {1: (1.150, 1.300), 2: (1.550, 1.610), 3: (2.300, 2.500), 4: (5.000, 5.200), 5: (1.150, 1.610)}
ETA = 376.730


def comma(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


def smooth(y, n=5):
    k = np.ones(n) / n
    return np.convolve(np.pad(y, n // 2, mode="edge"), k, mode="valid")


def load(tag):
    return json.load(open(os.path.join(__import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))), "final", tag + ".json")))


def zenith(d):
    fe = np.array(d["fe"])
    t = np.array([complex(*z) for z in d["eth"]]) * 10.0   # зонд на 10 м -> r*E при r=1 м
    p = np.array([complex(*z) for z in d["eph"]]) * 10.0
    R = (t + 1j * p) / math.sqrt(2); L = (t - 1j * p) / math.sqrt(2)
    gR = 10 * np.log10(4 * math.pi * abs(R) ** 2 / (2 * ETA * 0.5) + 1e-30)
    gL = 10 * np.log10(4 * math.pi * abs(L) ** 2 / (2 * ETA * 0.5) + 1e-30)
    ar = 20 * np.log10((abs(R) + abs(L)) / np.maximum(abs(abs(R) - abs(L)), 1e-30))
    return fe, gR, gL, ar


def vswr_plot(k, d, fn, title):
    f1, f2 = ANT[k]
    f = np.array(d["f"]); s = np.array([complex(*z) for z in d["s11"]])
    v = (1 + abs(s)) / (1 - abs(s))
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.axvspan(f1 * 1000, f2 * 1000, color="#cde4ff", label="рабочая полоса")
    ax.plot(f * 1000, v, "C0", lw=2, label="КСВН (CST)")
    ax.axhline(1.5, color="r", ls="--", lw=1, label="КСВН = 1,5 (ТЗ)")
    vs = smooth(v)
    mins = [i for i in range(1, len(vs) - 1) if vs[i] <= vs[i - 1] and vs[i] <= vs[i + 1] and vs[i] < 2.0]
    merged = []
    for i in mins:
        if merged and abs(f[i] - f[merged[-1]]) < 0.12 * (f2 - f1) / 0.15:
            if v[i] < v[merged[-1]]:
                merged[-1] = i
            continue
        merged.append(i)
    for i in merged:
        ax.plot(f[i] * 1000, v[i], "ko")
        ax.annotate(f"мин. {comma(v[i])}\n{f[i] * 1000:.0f} МГц", (f[i] * 1000, v[i]), textcoords="data",
                    xytext=(f[i] * 1000, max(v[i] + 0.3, 1.62)), ha="center", va="bottom", fontsize=9,
                    arrowprops=dict(arrowstyle="-", lw=0.5))
    inb = (f >= f1) & (f <= f2)
    ax.set_title(f"{title}: КСВН ≤ {comma(v[inb].max())} в {f1 * 1000:.0f}–{f2 * 1000:.0f} МГц")
    ax.set_xlabel("Частота, МГц"); ax.set_ylabel("КСВН"); ax.set_ylim(1, 3); ax.grid(alpha=0.3); ax.legend(loc="upper right")
    fig.tight_layout(); fig.savefig(fn, dpi=120); plt.close(fig)
    return v[inb].max(), [(f[i], v[i]) for i in merged]


def ar_plot(k, d, fn, title):
    f1, f2 = ANT[k]
    fe, gR, gL, ar = zenith(d)
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    ke = 10 ** (-ar / 20)
    inb = (fe >= f1) & (fe <= f2)
    for a in (ax, ax2):
        a.axvspan(f1 * 1000, f2 * 1000, color="#cde4ff")
        a.grid(alpha=0.3)
    ax.plot(fe * 1000, ke, "C3", lw=2, label="КЭ в зените (малая / большая ось)")
    ax.axhline(0.707, color="C3", ls=":", lw=1, label="КЭ = 0,71 (осевое отношение 3 дБ)")
    ax.set_ylim(0, 1); ax.set_ylabel("Коэффициент эллиптичности"); ax.legend(loc="lower center", fontsize=9)
    ax.set_title(f"{title}: КЭ ≥ {comma(ke[inb].min())} в полосе")
    ax2.plot(fe * 1000, gR, "C2", lw=2, label="RHCP (основная)")
    ax2.plot(fe * 1000, gL, "C2", lw=1, ls="--", label="LHCP (кросс)")
    ax2.set_ylabel("Реализованное усиление в зените, дБи"); ax2.set_ylim(-25, 18); ax2.legend(loc="upper center", fontsize=9, ncol=2)
    ax2.set_xlabel("Частота, МГц")
    ax2.set_title(f"Усиление RHCP в зените {comma(gR[inb].min(), 1)}…{comma(gR[inb].max(), 1)} дБи")
    fig.tight_layout(); fig.savefig(fn, dpi=120); plt.close(fig)
    return ke[inb].min(), gR[inb].min(), gR[inb].max()


def beamwidth(th, y):
    i0 = int(np.argmax(y)); m = y[i0]
    lo = i0
    while lo > 0 and y[lo] > m - 3:
        lo -= 1
    hi = i0
    while hi < len(y) - 1 and y[hi] > m - 3:
        hi += 1
    return th[hi] - th[lo]


def dn_plot(k, d, fn, title):
    f1, f2 = ANT[k]
    th = np.arange(-180, 181, 2)
    fs = [f"{f1:g}", f"{0.5 * (f1 + f2):g}", f"{f2:g}"]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.8), sharey=True)
    out = {}
    for ax, ff in zip(axs, fs):
        for phi, col in ((0, "C0"), (90, "C1")):
            v = np.array(d["cuts"][f"{ff}_{phi}"])
            mx = v[:, 0].max()
            ax.plot(th, v[:, 0] - mx, col, lw=2, label=f"RHCP, φ={phi}°")
            ax.plot(th, v[:, 1] - mx, col, lw=1, ls="--", label=f"LHCP, φ={phi}°")
            out[f"{ff}_{phi}"] = (mx, beamwidth(th, v[:, 0]))
        ax.axhline(-3, color="k", lw=1, ls=":")
        bw = [out[f"{ff}_{p}"][1] for p in (0, 90)]
        ax.set_title(f"{float(ff) * 1000:.0f} МГц: макс. RHCP {comma(out[ff + '_0'][0], 1)} дБи\nширина по −3 дБ {bw[0]}° (φ=0°) / {bw[1]}° (φ=90°)", fontsize=10)
        ax.set_xlim(-180, 180); ax.set_ylim(-40, 2); ax.set_xticks(range(-180, 181, 45)); ax.grid(alpha=0.3)
        ax.set_xlabel("θ, град")
    axs[0].set_ylabel("Нормированная ДН, дБ")
    hh, ll = axs[0].get_legend_handles_labels()
    fig.legend(hh + [plt.Line2D([], [], color="k", ls=":")], ll + ["уровень −3 дБ"], loc="lower center", ncol=5, fontsize=9)
    fig.suptitle(f"{title}: ДН (нормированы к максимуму RHCP)")
    fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(fn, dpi=120); plt.close(fig)
    return out


if __name__ == "__main__":
    k = int(sys.argv[1]); tag = sys.argv[2]; out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    d = load(tag)
    t = f"А{k}"
    r1 = vswr_plot(k, d, os.path.join(out, f"A{k}_КСВН.png"), t)
    r2 = ar_plot(k, d, os.path.join(out, f"A{k}_КЭ_усиление.png"), t)
    r3 = dn_plot(k, d, os.path.join(out, f"A{k}_ДН.png"), t)
    eff = {kk: (np.array(v[0]), np.array(v[1])) for kk, v in d["eff"].items()}
    f1, f2 = ANT[k]
    effs = {kk: (float(y[(x >= f1) & (x <= f2)].min()), float(y[(x >= f1) & (x <= f2)].max())) for kk, (x, y) in eff.items()}
    summ = {"vswr_max": r1[0], "minima": r1[1], "ke_min": r2[0], "gR_min": r2[1], "gR_max": r2[2],
            "cuts": r3, "eff": effs, "P": d["P"]}
    json.dump(summ, open(os.path.join(out, f"A{k}_сводка.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    print(json.dumps({x: y for x, y in summ.items() if x not in ("P", "cuts")}, ensure_ascii=False, default=float))
