# -*- coding: utf-8 -*-
"""Допуски итога на покупных стойках: таблица по файлам fdcheck\\<имя>\\res.npz и metrics.json (K_стU, края, минимумы,
полосы K_стU <= 1,5, КПД излучения по runs\\<тег>\\metrics.json, решатель, сетка) и рисунок K_стU малыми кратными:
по столбцу на вид отклонения, B8 сверху, B3 снизу, в каждом номинал и посчитанные отклонения.
  python -B fs_tol_table.py     -> печать таблицы, fs_tol_table.json, FS_допуски_K.png"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import fdlib as F  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\fdretune")
FDD = Path(r"C:\WORK\cube_ant\fdcheck")
RUNS = Path(r"C:\WORK\cube_ant\runs")
NOM = ("FS_c3_fd", "номинал", "FS_c3_fd")
ROWS = [  # (имя FD, что для людей, тег runs), группы рисунка по видам отклонений
    ("подтрав меди", [("FS_c3_et20_fd", "подтрав 0,02 мм", "FS_c3_fd_et20"),
                      ("FS_c3_et_fd", "подтрав 0,05 мм", "FS_c3_fd_et")]),
    ("ε FR4", [("FS_c3_e43_fd", "ε FR4 4,3", "FS_c3_fd_e43"), ("FS_c3_e47_fd", "ε FR4 4,7", "FS_c3_fd_e47")]),
    ("толщина плат шляпы и диска", [("FS_c3_t69_fd", "платы 0,69 мм", "FS_c3_fd_t69"),
                                    ("FS_c3_t84_fd", "платы 0,84 мм", "FS_c3_fd_t84")]),
    ("длина стоек", [("FS_c3_s1p_fd", "стойки шляпы +0,15 мм", "FS_c3_fd_s1p"),
                     ("FS_c3_s2p_fd", "стойки диска +0,15 мм", "FS_c3_fd_s2p")]),
    ("воздух под нижней платой", [("FS_c3_ga05_fd", "воздух 0,05 мм", "FS_c3_fd_ga05")]),
    ("плата шляпы под подрезку", [("FS_c3_tr_fd", "кольцо +0,1, до подрезки", "FS_c3_trim"),
                                  ("FS_c3_trn_fd", "после трёх выемок 1 x 0,2", "FS_c3_trim_cut")]),
]
C_NOM, C1, C2 = "#52514e", "#2a78d6", "#eb6834"     # номинал нейтральный, отклонения слоты 1 и 2 палитры dataviz


def nf(v, n=2):
    return ("%.*f" % (n, v)).replace(".", ",")


def eff_runs(tag):
    p = RUNS / tag / "metrics.json"
    if not p.exists():
        return None
    e = json.load(open(p, encoding="utf-8")).get("eff") or {}
    return {k: [float(v[0]), float(v[1])] for k, v in e.items()}


def row(name, desc, tag):
    p = FDD / name / "res.npz"
    if not p.exists():
        return None
    Z = F.zg(name)
    b = F.bands(Z)
    m = json.load(open(FDD / name / "metrics.json", encoding="utf-8"))
    ok = str(m.get("solver", "")).startswith("ok=1")
    lg = m.get("log", {})
    ps = lg.get("passes", [])
    conv = any("All broadband sweep convergence" in s for s in lg.get("summary", {}).get("conv_lines", []))
    mm = m.get("metrics", {})
    return dict(name=name, desc=desc, tag=tag, ok=ok, conv=conv,
                k8=b["B8"]["kmax"], e8=[b["B8"]["e1"], b["B8"]["e2"]], m8=b["B8"]["mins"],
                k3=b["B3"]["kmax"], e3=[b["B3"]["e1"], b["B3"]["e2"]], m3=b["B3"]["mins"],
                b15_8=(mm.get("B8") or {}).get("band15"), b15_3=(mm.get("B3") or {}).get("band15"),
                kmax8_fd=(mm.get("B8") or {}).get("kmax"), kmax3_fd=(mm.get("B3") or {}).get("kmax"),
                eff=eff_runs(tag), t=m.get("t_solve_min"), cells=ps[-1].get("cells") if ps else None,
                npass=len(ps), mem=lg.get("summary", {}).get("peak_mem_gb"), runs=(RUNS / tag / "metrics.json").exists())


def txt(R):
    def mins(ms, a, b):
        return "; ".join("%s на %d" % (nf(v), round(1000 * f)) for f, v in ms if a - 0.12 < f < b + 0.12) or "нет"
    b8 = "%d...%d" % tuple(round(1000 * x) for x in R["b15_8"]) if R["b15_8"] else "нет"
    b3 = "%d...%d" % tuple(round(1000 * x) for x in R["b15_3"]) if R["b15_3"] else "нет"
    e = R["eff"] or {}
    ef = " / ".join("%d" % round(100 * e[k][0]) for k in ("1.710", "1.795", "1.880") if k in e) or "-"
    return "| %s | %s (%s / %s) | %s | %s (%s / %s) | %s | %s / %s | %s | %s | %s |" % (
        R["desc"], nf(R["k8"], 3), nf(R["e8"][0], 3), nf(R["e8"][1], 3), mins(R["m8"], *F.B8), nf(R["k3"], 3),
        nf(R["e3"][0], 3), nf(R["e3"][1], 3), mins(R["m3"], *F.B3), b8, b3, ef,
        nf(R["t"] or 0, 1), "{:,}".format(R["cells"]).replace(",", " ") if R["cells"] else "-")


def main():
    rows = [row(*NOM)]
    groups = []
    for g, items in ROWS:
        gr = []
        for it in items:
            R = row(*it)
            if R is not None:
                rows.append(R)
                gr.append(R)
        groups.append((g, gr))
    head = ("| Что | K_стU B8 (края) | Минимумы B8 | K_стU B3 (края) | Минимумы B3 | K_стU ≤ 1,5, МГц | КПД изл. 1710 / "
            "1795 / 1880, % | Решатель, мин | Тетраэдров |\n|---|---|---|---|---|---|---|---|---|")
    print(head)
    for R in rows:
        print(txt(R) + ("" if R["ok"] and R["conv"] else " СБОЙ ИЛИ НЕ СОШЛОСЬ"))
    (OUT / "fs_tol_table.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    fig_k(rows[0], groups)


def fig_k(nom, groups):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
    com = FuncFormatter(lambda x, pos=None: ("%g" % x).replace(".", ","))
    groups = [(g, gr) for g, gr in groups if gr]
    n = len(groups)
    fig, axs = plt.subplots(2, n, figsize=(3.1 * n + 0.8, 7.6), squeeze=False)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.885, bottom=0.11, wspace=0.28, hspace=0.42)
    fig.suptitle("$K_{\\mathrm{стU}}$ антенны на покупных стойках при отклонениях изготовления по одному "
                 "(частотный решатель, четверть модели)", fontsize=12, y=0.985)
    z0 = F.zg(nom["name"])
    k0 = F.kv(z0)
    kmax_all = max([nom["k8"], nom["k3"]] + [max(R["k8"], R["k3"]) for _, gr in groups for R in gr])
    ytop = min(3.0, max(1.75, np.ceil((kmax_all + 0.05) * 10) / 10))
    for j, (g, gr) in enumerate(groups):
        for i, (bn, (a, b)) in enumerate((("B8", F.B8), ("B3", F.B3))):
            ax = axs[i, j]
            ax.axvspan(1000 * a, 1000 * b, color="0.93", lw=0)
            ax.axhline(1.5, color="0.35", lw=0.9, ls="--")
            ax.plot(1000 * F.FG, k0, color=C_NOM, lw=2.0, label="номинал")
            for R, c in zip(gr, (C1, C2)):
                ax.plot(1000 * F.FG, F.kv(F.zg(R["name"])), color=c, lw=1.6, label=R["desc"])
            ax.set_xlim(1000 * a - 50, 1000 * b + 50)
            ax.set_ylim(1.0, 2.0 if bn == "B8" else ytop)
            ax.xaxis.set_major_formatter(com)
            ax.yaxis.set_major_formatter(com)
            ax.grid(True, lw=0.4, alpha=0.35)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.set_xlabel("f, МГц", fontsize=8.5)
            if j == 0:
                ax.set_ylabel("%s, $K_{\\mathrm{стU}}$" % bn)
            ax.tick_params(labelsize=8)
            if i == 0:
                ax.set_title(g, fontsize=9.5, loc="left")
                ax.legend(fontsize=7.8, loc="upper center", frameon=True, framealpha=0.9, edgecolor="none", ncol=1,
                          handlelength=1.6)
            else:
                ax.set_title("%s" % bn, fontsize=9, loc="left", color="#52514e")
    fig.text(0.05, 0.012, "Закрашены рабочие полосы 880-960 и 1710-1880 МГц, штрих: $K_{\\mathrm{стU}}$ = 1,5. "
             "Меняется один фактор, остальное как в номинале.", fontsize=8.5, color="#52514e")
    fig.savefig(OUT / "FS_допуски_K.png", dpi=120)
    plt.close(fig)
    print("рисунок:", OUT / "FS_допуски_K.png")


if __name__ == "__main__":
    main()
