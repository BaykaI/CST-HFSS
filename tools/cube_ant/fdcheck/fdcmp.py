# -*- coding: utf-8 -*-
"""Сравнение K_стU(f): частотный решатель на тетраэдрах против временной области на гекса-сетке.

  python -B fdcmp.py            таблица cmp.json, cmp_table.md и рисунок K_FD_против_TD.png

Источники: runs/<тег>/s11.npz (поля f, K) расчётов временной области и fdcheck/<имя>/res.npz частотного решателя.
Метрики считаются одной функцией fdcheck.metrics в полосе 0,8...2,0 ГГц для всех кривых.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fdcheck as fc  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

FD = fc.FD
RUNS = fc.RUNS
F1, F2 = 0.8, 2.0

# цвета: категориальная палитра (справочная, проверенная для линий), закреплены за кривой, а не за порядком
C = dict(fd="#2a78d6", td="#eb6834", td45="#1baf7a", tdcab="#eda100", fdvac="#e87ba4", tdvac="#008300",
         fdfull="#6250d6")
INK, INK2, MUTED, GRID, AXIS, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"

CURVES = [
    # ключ, источник, подпись для людей (без кодов вариантов)
    ("fd", FD / "S1_e2_fd" / "res.npz", "FD, тетраэдры с адаптацией"),
    ("td", RUNS / "S1_e2" / "s11.npz", "TD, гекса-сетка 20/20/30"),
    ("td45", RUNS / "S1_f4" / "s11.npz", "TD, гекса-сетка 45/45/50"),
    ("tdcab", RUNS / "S1_f2" / "s11.npz", "TD, гекса-сетка 32/32/40, кабель и плата управления"),
    ("fdvac", FD / "S1_f3_fd" / "res.npz", "FD, тетраэдры, с цилиндрами из вакуума"),
    ("tdvac", RUNS / "S1_f3" / "s11.npz", "TD, гекса-сетка 20/20/30, с цилиндрами из вакуума"),
    ("fdfull", FD / "S1_e2_fd_full" / "res.npz", "FD, тетраэдры, полная модель без симметрии"),
    # только в таблицу
    ("fdx", FD / "S1_e2_fd_x" / "res.npz", "FD, тетраэдры, критерий dS 0,003 трижды, 10 ячеек на волну"),
    ("fdpml", FD / "S1_e2_fd_pml" / "res.npz", "FD, тетраэдры, открытая граница PML"),
]
THIN = ("fdfull", "fdvac")     # проверочные кривые FD: тонкие, поверх основной


def load(p):
    z = np.load(p)
    f = np.asarray(z["f"], float)
    k = np.asarray(z["K"], float) if "K" in z.files else fc.kvswr(z["s11"])
    sel = (f >= F1 - 1e-9) & (f <= F2 + 1e-9)
    return f[sel], k[sel]


def comma(v, nd=2):
    return ("%.*f" % (nd, v)).replace(".", ",")


def fmt_band(b):
    return "%d...%d (%d)" % (round(b[0] * 1000), round(b[1] * 1000), round((b[1] - b[0]) * 1000)) if b else "нет"


def main():
    data, table = {}, {}
    for key, p, lab in CURVES:
        if not Path(p).exists():
            continue
        f, k = load(p)
        data[key] = (f, k, lab)
        table[key] = dict(label=lab, source=str(p), metrics=fc.metrics(f, k))
    ref = table.get("td", {}).get("metrics")
    fd = table.get("fd", {}).get("metrics")
    for key, t in table.items():
        m = t["metrics"]
        for nm, base in (("vs_td", ref), ("vs_fd", fd)):
            if base is None:
                continue
            d = {}
            for b in ("B8", "B3"):
                x, y = m[b]["band15"], base[b]["band15"]
                d[b] = dict(dK=round(m[b]["kmax"] - base[b]["kmax"], 3),
                            d_lo=round((x[0] - y[0]) * 1000, 1) if x and y else None,
                            d_hi=round((x[1] - y[1]) * 1000, 1) if x and y else None)
            t[nm] = d
    (FD / "cmp.json").write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding="utf-8")

    # таблица для заметок
    rows = ["| Расчёт | K_стU B8 наиб. | K_стU B3 наиб. | Минимумы B8, МГц | Минимумы B3, МГц | "
            "K_стU <= 1,5 B8, МГц (ширина) | K_стU <= 1,5 B3, МГц (ширина) |", "|---|---|---|---|---|---|---|"]
    for key, t in table.items():
        m = t["metrics"]
        mins = {b: ", ".join("%d (%s)" % (round(x * 1000), comma(v)) for x, v in m[b]["mins"]) or "нет"
                for b in ("B8", "B3")}
        rows.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            t["label"], comma(m["B8"]["kmax"]), comma(m["B3"]["kmax"]), mins["B8"], mins["B3"],
            fmt_band(m["B8"]["band15"]), fmt_band(m["B3"]["band15"])))
    (FD / "cmp_table.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("\n".join(rows))

    # рисунок: строка 1 - номинал, строка 2 (если есть) - цилиндры из вакуума; столбцы B8 и B3;
    # ось K_стU логарифмическая: кривые частотного решателя в B3 доходят до 10...25
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": AXIS,
                         "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                         "axes.facecolor": SURF, "figure.facecolor": "white"})
    rows_ = [("Номинальная модель", ["fd", "fdfull", "td", "td45", "tdcab"])]
    if "fdvac" in data or "tdvac" in data:
        rows_.append(("С цилиндрами из вакуума у паек", ["fd", "td", "fdvac", "tdvac"]))
    nr = len(rows_)
    fig, axs = plt.subplots(nr, 2, figsize=(12.5, 4.3 * nr + 1.3), squeeze=False,
                            gridspec_kw=dict(width_ratios=[1, 1.3]))
    win = {"B8": (800, 1060), "B3": (1600, 1960)}
    y0, y1 = 1.0, 30.0
    yt = [1, 1.25, 1.5, 2, 3, 5, 10, 20, 30]
    for r, (title, keys) in enumerate(rows_):
        for c, b in enumerate(("B8", "B3")):
            ax = axs[r][c]
            a_, b_ = fc.BANDS[b]
            ax.axvspan(a_ * 1000, b_ * 1000, color=GRID, alpha=0.6, lw=0, zorder=0)
            ax.text((a_ + b_) * 500, 26.0, "%s: %d...%d МГц" % (b, a_ * 1000, b_ * 1000), ha="center",
                    va="top", color=INK2, fontsize=9)
            ax.axhline(1.5, color=INK2, lw=1.0, zorder=1)
            ax.text(win[b][1] - 3, 1.52, "1,5", color=INK2, fontsize=9, va="bottom", ha="right")
            for key in keys:
                if key not in data:
                    continue
                f, k, lab = data[key]
                sel = (f * 1000 >= win[b][0] - 5) & (f * 1000 <= win[b][1] + 5)
                lw = 1.3 if key in THIN else (2.8 if key == "fd" else 1.6)
                ax.plot(f[sel] * 1000, np.clip(k[sel], y0, y1), color=C[key], lw=lw, label=lab,
                        zorder=5 if key in THIN else (4 if key == "fd" else 3), solid_capstyle="round")
            ax.set_yscale("log")
            ax.set_xlim(*win[b])
            ax.set_ylim(y0, y1)
            ax.set_yticks(yt)
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: comma(v, 2).rstrip("0").rstrip(",")))
            ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, p: ""))
            ax.tick_params(axis="y", which="minor", length=0)
            ax.xaxis.set_major_locator(MultipleLocator(40 if b == "B8" else 50))
            ax.grid(True, which="major", color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.set_xlabel("Частота, МГц")
            if c == 0:
                ax.set_ylabel(r"$K_{\mathrm{стU}}$")
            ax.set_title("%s, %s" % (title, b), loc="left", color=INK, fontsize=11)
    seen, hh, ll = set(), [], []
    for r in range(nr):
        for c in range(2):
            for h, l_ in zip(*axs[r][c].get_legend_handles_labels()):
                if l_ not in seen:
                    seen.add(l_)
                    hh.append(h)
                    ll.append(l_)
    fig.legend(hh, ll, loc="lower left", bbox_to_anchor=(0.01, 0.0), ncol=2, frameon=False, fontsize=9.5)
    fig.suptitle("Антенна B8 + B3 на кубе 300 мм: частотный решатель на тетраэдрах и временная область на гекса-сетке",
                 x=0.01, ha="left", color=INK, fontsize=12)
    fig.tight_layout(rect=(0, 0.075 + 0.02 * (len(ll) > 4), 1, 0.97))
    out = FD / "K_FD_против_TD.png"
    fig.savefig(out, dpi=150)
    print("рисунок:", out)


if __name__ == "__main__":
    main()
