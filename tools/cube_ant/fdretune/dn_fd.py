# -*- coding: utf-8 -*-
"""ДН финалиста по частотному решателю против прежней ДН (прежние размеры, временная область на гекса-сетке).
Декартовы оси, нормировка к максимуму основной поляризации (E_θ, вертикальная) по всей сфере на каждой частоте,
линия -3 дБ и ширина главного лепестка по углу места, кросс-поляризация (E_φ) в той же нормировке. КУ и КПД отдельно.
  python -B dn_fd.py [папка FD с ff.npz] [тег прежней ДН в runs]
Рисунки: ДН_B8.png, ДН_B3.png, КУ_КПД.png в C:\\WORK\\cube_ant\\fdretune, таблица dn_table.json."""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(r"C:\WORK\cube_ant")
OUT = ROOT / "fdretune"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
NEW = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "fdcheck" / "F1_c2_fd_ff")
OLD = sys.argv[2] if len(sys.argv) > 2 else "S1_e2"


def cm(v, nd=1):
    return ("%.*f" % (nd, v)).replace(".", ",")


def load(p):
    z = np.load(p)
    return {k: z[k] for k in z.files}


def comps(F, i):
    Et, Ep, G = F["Et"][i], F["Ep"][i], F["G"][i]
    e2 = np.abs(Et) ** 2 + np.abs(Ep) ** 2
    gco = G * np.abs(Et) ** 2 / np.maximum(e2, 1e-30)        # реализованный КУ основной поляризации
    gx = G * np.abs(Ep) ** 2 / np.maximum(e2, 1e-30)
    return gco, gx, G


def elev_cut(F, A, p0):
    """θ от -180 до 180: θ >= 0 в плоскости φ = p0, θ < 0 в плоскости φ = p0 + 180."""
    th, ph = F["th"], F["ph"]
    j0 = int(np.argmin(np.abs(ph - p0)))
    j1 = int(np.argmin(np.abs(ph - (p0 + 180) % 360)))
    x = np.concatenate([-th[::-1][:-1], th])
    y = np.concatenate([A[::-1, j1][:-1], A[:, j0]])
    return x, y


def az_cut(F, A, t0):
    th, ph = F["th"], F["ph"]
    i = int(np.argmin(np.abs(th - t0)))
    x = np.where(ph > 180, ph - 360, ph)
    o = np.argsort(x)
    x, y = x[o], A[i][o]
    return np.append(x, 180.0), np.append(y, y[0])


def db(a, ref):
    return 10 * np.log10(np.maximum(a / ref, 1e-6))


def lobe_bw(x, d):
    """Ширина главного лепестка по уровню -3 дБ на половине θ >= 0 (угол места)."""
    s = x >= 0
    xs, ds = x[s], d[s]
    im = int(np.argmax(ds))
    lv = ds[im] - 3.0
    i = im
    while i > 0 and ds[i - 1] >= lv:
        i -= 1
    a = np.interp(lv, [ds[i - 1], ds[i]], [xs[i - 1], xs[i]]) if i > 0 else xs[0]
    j = im
    while j < len(ds) - 1 and ds[j + 1] >= lv:
        j += 1
    b = np.interp(lv, [ds[j + 1], ds[j]], [xs[j + 1], xs[j]]) if j < len(ds) - 1 else xs[-1]
    return float(a), float(b), float(xs[im])


def gain_row(F, i):
    th, ph = F["th"], F["ph"]
    gco, gx, G = comps(F, i)
    ih = int(np.argmin(np.abs(th - 90)))
    belt = (th >= 60 - 1e-9) & (th <= 90 + 1e-9)
    w = np.sin(np.radians(th[belt]))[:, None] * np.ones((1, len(ph)))
    imax = np.unravel_index(int(np.argmax(G)), G.shape)
    up = th <= 90
    return dict(f=float(F["freqs"][i]), gmax=10 * np.log10(G.max()), th_max=float(th[imax[0]]), ph_max=float(ph[imax[1]]),
                g_hor_mean=10 * np.log10(G[ih].mean()), g_hor_min=10 * np.log10(G[ih].min()),
                g_hor_max=10 * np.log10(G[ih].max()), belt=10 * np.log10((G[belt] * w).sum() / w.sum()),
                ripple_hor=10 * np.log10(G[ih].max() / G[ih].min()),
                xpol_max_db=10 * np.log10(gx.max() / gco.max()), rad=float(F["rad"][i]), tot=float(F["tot"][i]),
                up_share=float(np.sum((G * np.sin(np.radians(th))[:, None])[up]) /
                               np.sum(G * np.sin(np.radians(th))[:, None])))


def main():
    Fn = load(Path(NEW) / "ff.npz")
    Fo = load(ROOT / "runs" / OLD / "ff.npz")
    table = {"new": [gain_row(Fn, i) for i in range(len(Fn["freqs"]))],
             "old": [gain_row(Fo, i) for i in range(len(Fo["freqs"]))]}
    bws = {}
    for band, idx in (("B8", [0, 1, 2]), ("B3", [3, 4, 5])):
        fig, axs = plt.subplots(3, 2, figsize=(13.5, 10.2), gridspec_kw=dict(width_ratios=[1.25, 1]))
        for r, i in enumerate(idx):
            f = float(Fn["freqs"][i])
            io = int(np.argmin(np.abs(Fo["freqs"] - f)))
            gco, gx, _ = comps(Fn, i)
            oco, ox, _ = comps(Fo, io)
            ref, oref = gco.max(), oco.max()
            ax = axs[r, 0]
            for p0, ls, lw, lab in ((0, "-", 1.7, "φ = 0° / 180°"), (90, "-", 0.9, "φ = 90° / 270°")):
                x, y = elev_cut(Fn, gco, p0)
                ax.plot(x, db(y, ref), color="k", ls=ls, lw=lw, label="основная, " + lab)
                if p0 == 0:
                    a, b, tm = lobe_bw(x, db(y, ref))
                    bws["%.3f" % f] = dict(lo=a, hi=b, th_max=tm, width=b - a)
                    ax.annotate("", (a, -3), (b, -3), arrowprops=dict(arrowstyle="<->", color="0.15", lw=1.0))
                    ax.text(0.5 * (a + b), -2.3, "%s°" % cm(b - a, 0), ha="center", fontsize=9)
            # кросс в плоскостях симметрии равна нулю, поэтому показана наибольшая по азимуту при каждом θ
            x, y = elev_cut(Fn, np.repeat(gx.max(axis=1, keepdims=True), gx.shape[1], axis=1), 0)
            ax.plot(x, db(y, ref), color="k", ls="--", lw=1.0, label="кросс, наибольшая по азимуту")
            x, y = elev_cut(Fo, oco, 0)
            ax.plot(x, db(y, oref), color="tab:red", ls="-", lw=1.0, alpha=0.8, label="прежняя, основная, φ = 0° / 180°")
            x, y = elev_cut(Fo, np.repeat(ox.max(axis=1, keepdims=True), ox.shape[1], axis=1), 0)
            ax.plot(x, db(y, oref), color="tab:red", ls="--", lw=0.8, alpha=0.7, label="прежняя, кросс, наибольшая")
            ax.axhline(-3, color="0.45", ls=":", lw=1.2)
            for v in (-90, 90):
                ax.axvline(v, color="0.75", lw=0.8)
            ax.set_xlim(-180, 180)
            ax.set_xticks(range(-180, 181, 30))
            ax.set_ylim(-40, 1)
            ax.set_yticks(range(-40, 1, 5))
            ax.grid(alpha=0.3)
            ax.set_xlabel("θ от зенита, град (±90° горизонт)")
            ax.set_ylabel("уровень, дБ")
            ax.set_title("%s ГГц, сечение по углу места" % cm(f, 3 if abs(f * 100 - round(f * 100)) > 1e-6 else 2))
            if r == 0:
                ax.legend(fontsize=7.5, loc="lower center", ncol=2)
            ax = axs[r, 1]
            for t0, ls, lab in ((90, "-", "горизонт (θ = 90°)"), (60, "-.", "угол места 30° (θ = 60°)")):
                x, y = az_cut(Fn, gco, t0)
                ax.plot(x, db(y, ref), color="k", ls=ls, lw=1.5, label="основная, " + lab)
                x, y = az_cut(Fo, oco, t0)
                ax.plot(x, db(y, oref), color="tab:red", ls=ls, lw=0.9, alpha=0.8, label="прежняя, " + lab)
            x, y = az_cut(Fn, gx, 90)
            ax.plot(x, db(y, ref), color="k", ls="--", lw=0.9, label="кросс, горизонт")
            ax.axhline(-3, color="0.45", ls=":", lw=1.2)
            ax.set_xlim(-180, 180)
            ax.set_xticks(range(-180, 181, 45))
            ax.set_ylim(-40, 1)
            ax.set_yticks(range(-40, 1, 5))
            ax.grid(alpha=0.3)
            ax.set_xlabel("азимут φ, град")
            ax.set_ylabel("уровень, дБ")
            ax.set_title("%s ГГц, сечения по азимуту" % cm(f, 3 if abs(f * 100 - round(f * 100)) > 1e-6 else 2))
            if r == 0:
                ax.legend(fontsize=7.5, loc="lower center", ncol=2)
        fig.suptitle("ДН на кубе 300 мм, %s. Чёрные: новые размеры, частотный решатель. Красные: прежняя ДН "
                     "(прежние размеры, временная область).\nНормировка к максимуму основной (вертикальной) "
                     "поляризации по всей сфере, кросс-поляризация в той же нормировке" % (
                         "880-960 МГц" if band == "B8" else "1710-1880 МГц"), fontsize=10)
        fig.tight_layout(rect=[0, 0, 1, 0.955])
        fig.savefig(OUT / ("ДН_%s.png" % band), dpi=115)
        plt.close(fig)
    # КУ и КПД отдельно
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.2))
    XP = [0, 1, 2, 3.6, 4.6, 5.6]
    for key, col in (("new", "k"), ("old", "tab:red")):
        T = table[key]
        lab = key == "new"
        for band in ((0, 1, 2), (3, 4, 5)):
            fr = [XP[i] for i in band]
            first = lab and band[0] == 0
            axs[0].plot(fr, [T[i]["gmax"] for i in band], color=col, marker="o", lw=1.4,
                        label="наибольший" if first else None)
            axs[0].plot(fr, [T[i]["belt"] for i in band], color=col, marker="^", ls=":", lw=1.2,
                        label="угол места 0...30°, среднее" if first else None)
            axs[0].plot(fr, [T[i]["g_hor_mean"] for i in band], color=col, marker="s", ls="--", lw=1.2,
                        label="у горизонта, среднее по азимуту" if first else None)
            axs[1].plot(fr, [100 * T[i]["rad"] for i in band], color=col, marker="o", lw=1.4,
                        label="КПД излучения" if first else None)
            axs[1].plot(fr, [100 * T[i]["tot"] for i in band], color=col, marker="s", ls="--", lw=1.2,
                        label="КПД полный (с K_стU)" if first else None)
    axs[0].set_ylabel("реализованный КУ, дБи")
    axs[0].set_ylim(-4, 7)
    axs[1].set_ylabel("КПД, %")
    axs[1].set_ylim(60, 100)
    for ax in axs:
        ax.set_xlabel("частота, МГц (слева 880-960, справа 1710-1880)")
        ax.grid(alpha=0.3)
        ax.axvline(2.8, color="0.5", lw=1.0)
        ax.set_xticks(XP)
        ax.set_xticklabels(["880", "920", "960", "1710", "1795", "1880"])
        ax.set_xlim(-0.4, 6.0)
    axs[0].legend(fontsize=8, loc="upper left", ncol=1)
    axs[1].legend(fontsize=8, loc="lower left")
    axs[0].set_title("Реализованный КУ, дБи")
    axs[1].set_title("КПД (потери в FR4, меди и алюминии)")
    fig.suptitle("Чёрные: новые размеры, частотный решатель. Красные: прежние размеры, временная область", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(OUT / "КУ_КПД.png", dpi=115)
    plt.close(fig)
    (OUT / "dn_table.json").write_text(json.dumps(dict(table=table, bw=bws), ensure_ascii=False, indent=1),
                                       encoding="utf-8")
    for key in ("new", "old"):
        for r in table[key]:
            print(key, "%.3f: Gmax %.2f дБи (θ %.0f, φ %.0f), горизонт ср %.2f мин %.2f макс %.2f (нер %.2f), "
                       "0-30° %.2f, кросс %.1f дБ, вверх %.0f %%, КПД %.1f/%.1f %%" % (
                           r["f"], r["gmax"], r["th_max"], r["ph_max"], r["g_hor_mean"], r["g_hor_min"], r["g_hor_max"],
                           r["ripple_hor"], r["belt"], r["xpol_max_db"], 100 * r["up_share"], 100 * r["rad"],
                           100 * r["tot"]))
    print(json.dumps(bws))


if __name__ == "__main__":
    main()
