# -*- coding: utf-8 -*-
"""Сводный лист: топологии вариантов в одном масштабе с размерами и главные графики рядом.

  python sheet.py        пишет fig/Сводный_лист_мост_Ланге.png и fig/final_*.png (графики для отчёта)
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

import fixreport as fr
import langelib as ll
import langemetrics as lm
import langemini as mi
import langeplot as lp

FIG = ll.ROOT / "fig"
REQ = lm.REQ
ru = fr.ru

# имя для людей, файл параметров, расчёт на рабочей сетке, цвет
VAR = [
    ("Опорный прямой мост", "params_ref.json", "ref_fd", "#222222"),
    ("Прямой мост под маской", "params_mask.json", "mini_mask_fd", "#2ca02c"),
    ("Укороченный мост", "params_short.json", "mini_short_fd", "#1f77b4"),
    ("Мост подковой", "params_fold.json", "mini_fold_fd", "#d62728"),
]
GAP085 = ("Опорный с зазором 0,085 мм", "params_gap085.json", "alt_s085_fd", "#8c564b")


def band_axes(ax):
    ax.axvspan(REQ["f1"], REQ["f2"], color="#fff1b8", alpha=0.75, zorder=0, lw=0)
    ax.grid(True, color="#cccccc", lw=0.5)
    ax.set_xlabel("Частота, ГГц")
    ax.set_xlim(9.0, 16.0)
    lp._comma(ax)


def dim(ax, p0, p1, text, off=(0, 0), fs=8.5):
    ax.annotate("", xy=p0, xytext=p1, arrowprops=dict(arrowstyle="<->", color="k", lw=1.0, shrinkA=0, shrinkB=0), zorder=20)
    xm, ym = (p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1]
    ax.text(xm, ym, text, ha="center", va="center", fontsize=fs, zorder=21,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#666666", lw=0.5, alpha=0.95))


def layout_panel(ax, title, P, col):
    ns = ll.evaluate(P)
    s = mi.sizes(P)
    fold = P.get("topo", "line") == "fold"
    if fold:
        x0 = -ns["rc"] - ns["Wc"] / 2
        zoom = (x0 - 1.4, x0 + 5.6, -3.5, 3.5)
    else:
        zoom = (-3.5, 3.5, -3.5, 3.5)
    mi.draw(P, ax, zoom=zoom, labels=False)
    for e in ("top", "right", "left", "bottom"):
        ax.spines[e].set_color(col)
        ax.spines[e].set_linewidth(2.0)
    a, b = s["ends"]["a"], s["ends"]["b"]
    if fold:
        _, _, info = ll.check_geometry(P)
        xl = -(ns["rc"] + (ns["Wc"] - (ns["w"] - ns["w_e"])) / 2)
        xr = xl + info["node_x"]
        hy = info["node_y"] / 2
        dim(ax, (xl, -hy - 0.55), (xr, -hy - 0.55), "%s мм" % ru(info["node_x"]), fs=8.5)
        dim(ax, (xl - 0.45, -hy), (xl - 0.45, hy), "%s мм" % ru(info["node_y"]), off=(-0.45, 0), fs=8.5)
        ax.plot([xl, xl, xr, xr, xl], [-hy, hy, hy, -hy, -hy], color="k", lw=0.7, ls=":", zorder=19)
        ax.text(zoom[0] + 0.15, zoom[3] - 0.2, "область связи по средней линии %s мм\nвнутренний диаметр изгиба %s мм\n"
                "4 перемычки" % (ru(ns["L"]), ru(ns["gi"])), ha="left", va="top", fontsize=8.5,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#666666", lw=0.5, alpha=0.95), zorder=22)
    else:
        xb = ns["x_bo"]
        hy = b / 2
        dim(ax, (-ns["L"] / 2, 1.05), (ns["L"] / 2, 1.05), "область связи %s мм" % ru(ns["L"]))
        ax.plot([-ns["L"] / 2] * 2, [hy, 1.15], color="k", lw=0.6, zorder=19)
        ax.plot([ns["L"] / 2] * 2, [hy, 1.15], color="k", lw=0.6, zorder=19)
        dim(ax, (-xb, -1.05), (xb, -1.05), "гребёнка с концами %s мм" % ru(a))
        ax.plot([-xb] * 2, [-hy, -1.15], color="k", lw=0.6, zorder=19)
        ax.plot([xb] * 2, [-hy, -1.15], color="k", lw=0.6, zorder=19)
        dim(ax, (xb + 0.45, -hy), (xb + 0.45, hy), "%s мм" % ru(b), off=(0.42, 0.55))
        ax.plot([xb, xb + 0.55], [hy, hy], color="k", lw=0.6, zorder=19)
        ax.plot([xb, xb + 0.55], [-hy, -hy], color="k", lw=0.6, zorder=19)
        ax.text(zoom[0] + 0.15, zoom[3] - 0.2, "2 перемычки" + (", маска над областью связи" if int(P.get("mask", 0)) else ""),
                ha="left", va="top", fontsize=8.5,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#666666", lw=0.5, alpha=0.95), zorder=22)
    kwp = dict(fontsize=8.5, zorder=23, ha="center", va="center",
               bbox=dict(boxstyle="round,pad=0.2", fc="#fffbe0", ec="#666666", lw=0.5, alpha=0.95))
    if fold:
        xp = ns["c0"] + ns["x_fc"]
        kwl = dict(kwp, ha="left")
        ax.text(xp + 0.62, 2.2, "1 вход", **kwl)
        ax.text(xp + 0.62, -3.1, "4 развязанный", **kwl)
        ax.text(zoom[1] - 1.0, ns["yb"], "3 связанный", **kwp)
        ax.text(zoom[1] - 1.0, -ns["yb"], "2 прямой", **kwp)
    else:
        for n, t, sx, sy in ((1, "вход", -1, 1), (2, "прямой", 1, 1), (3, "связанный", -1, -1), (4, "развязанный", 1, -1)):
            ax.text(sx * ns["x_fc"], sy * 2.75, "%d %s" % (n, t), **kwp)
    ax.set_title("%s\nпалец %s мм, зазор %s мм, узел с переходами %s × %s мм"
                 % (title, ru(ns["w"], 3), ru(ns["s"], 3), ru(s["node"]["a"]), ru(s["node"]["b"])), fontsize=10.5, color=col)
    ax.set_xlabel("мм")
    ax.set_ylabel("мм")


def cell_color(ok):
    return "#d9f2d9" if ok else "#f8d0d0"


def main():
    FIG.mkdir(exist_ok=True)
    data = []
    for title, pf, tag, col in VAR + [GAP085]:
        P = mi.prep(json.loads((ll.ROOT / pf).read_text(encoding="utf-8")))
        f, S, mj, bad = fr.load(tag)
        data.append(dict(title=title, P=P, f=f, S=S, c=lm.curves(f, S), m=lm.metrics(f, S), col=col, tag=tag,
                         sizes=mi.sizes(P)))
    N = json.loads((ll.RES / "final_numbers.json").read_text(encoding="utf-8"))

    fig = plt.figure(figsize=(23, 17.2))
    gs = GridSpec(3, 4, figure=fig, height_ratios=[1.28, 1.0, 1.0], hspace=0.30, wspace=0.22,
                  left=0.04, right=0.985, top=0.925, bottom=0.045)
    for i, d in enumerate(data[:4]):
        layout_panel(fig.add_subplot(gs[0, i]), d["title"], d["P"], d["col"])

    # графики
    axs = [fig.add_subplot(gs[1, i]) for i in range(4)]
    for d in data:
        kw = dict(color=d["col"], lw=2.0 if d is not data[4] else 1.5, ls="-" if d is not data[4] else "--", label=d["title"])
        axs[0].plot(d["f"], d["c"]["imb"], **kw)
        axs[1].plot(d["f"], d["c"]["dph"] + 90, **kw)
        axs[2].plot(d["f"], d["c"]["vmax"], **kw)
        axs[3].plot(d["f"], d["c"]["iso"], **kw)
    for ax in axs:
        band_axes(ax)
    for v in (-0.5, 0.5):
        axs[0].axhline(v, color="r", ls="--", lw=1.0)
    axs[0].set_ylim(-7, 3.6)
    axs[0].set_ylabel("|S₃₁| - |S₂₁|, дБ")
    axs[0].set_title("Разбаланс амплитуд, предел ±0,5 дБ", fontsize=11)
    axs[0].legend(fontsize=8.2, loc="upper left", ncol=2)
    for v in (85, 95):
        axs[1].axhline(v, color="r", ls="--", lw=1.0)
    axs[1].set_ylim(80, 100)
    axs[1].set_ylabel("arg S₃₁ - arg S₂₁, градусы")
    axs[1].set_title("Разность фаз выходов, предел 90 ± 5°", fontsize=11)
    axs[2].axhline(1.3, color="r", ls="--", lw=1.0)
    axs[2].set_ylim(1.0, 2.0)
    axs[2].set_ylabel("K_стU худшего из четырёх входов")
    axs[2].set_title("Согласование, предел K_стU 1,3", fontsize=11)
    axs[3].axhline(17, color="r", ls="--", lw=1.0)
    axs[3].axhline(20, color="r", ls=":", lw=1.0)
    axs[3].set_ylim(5, 40)
    axs[3].set_ylabel("Развязка, дБ")
    axs[3].set_title("Развязка, требование 17 дБ, цель 20 дБ", fontsize=11)

    # потери
    ax = fig.add_subplot(gs[2, 0])
    for d in data:
        ax.plot(d["f"], d["c"]["loss_all"], color=d["col"], lw=2.0 if d is not data[4] else 1.5,
                ls="-" if d is not data[4] else "--", label=d["title"])
    band_axes(ax)
    ax.set_ylim(0, 1.4)
    ax.set_ylabel("Потери, дБ")
    ax.set_title("Потери с двумя подводами по 2,76 мм (худший из входов)", fontsize=11)
    ax.legend(fontsize=8.5, loc="upper left")

    # допуски моста под маской
    ax = fig.add_subplot(gs[2, 1])
    rows = [("номинал", "mask_fd"), ("мелкая сетка", "mask_fdx"), ("третья сетка", "mask_fdxx"),
            ("зазор +20 мкм", "mask_gap_p20"), ("зазор -20 мкм", "mask_gap_m20"),
            ("зазор +30 мкм", "mask_gap_p30"), ("зазор -30 мкм", "mask_gap_m30"),
            ("ядро -10 %", "mask_h_m10"), ("ядро +10 %", "mask_h_p10"),
            ("ε ядра +0,2", "mask_eps_p"), ("ε ядра -0,2", "mask_eps_m"),
            ("ε вдоль платы +0,4", "mask_aniso"),
            ("ε маски +0,3", "mask_me_p"), ("ε маски -0,3", "mask_me_m"),
            ("перемычка выше", "mask_jh30")]
    rows = [(lab, N[k]) for lab, k in rows if k in N]
    y = np.arange(len(rows))[::-1]
    for yi, (lab, r) in zip(y, rows):
        ok = abs(r["imb"][0]) <= 0.5 and abs(r["imb"][1]) <= 0.5
        ax.barh(yi, r["imb"][1] - r["imb"][0], left=r["imb"][0], height=0.62, color="#2ca02c" if ok else "#d98c8c",
                ec="k", lw=0.5)
        ax.text(1.62, yi, "K_стU %s, развязка %s дБ" % (ru(r["vswr"]), ru(r["iso"], 1)), va="center", ha="left", fontsize=7.6)
    for v in (-0.5, 0.5):
        ax.axvline(v, color="r", ls="--", lw=1.0)
    ax.axvline(0, color="k", lw=0.6)
    ax.set_xlim(-1.8, 4.05)
    ax.set_xticks([-1.5, -1.0, -0.5, 0, 0.5, 1.0, 1.5])
    ax.grid(True, axis="x", color="#cccccc", lw=0.5)
    ax.set_axisbelow(True)
    lp._comma(ax)
    ax.set_yticks(y)
    ax.set_yticklabels([lab for lab, _ in rows], fontsize=8.0)
    ax.set_xlabel("Разбаланс в полосе 10,7-14,5 ГГц, дБ (предел ±0,5)")
    ax.set_title("Прямой мост под маской: сетка и допуски", fontsize=11)
    pos = ax.get_position()
    ax.set_position([pos.x0 + 0.018, pos.y0, pos.width - 0.018, pos.height])

    # таблица
    ax = fig.add_subplot(gs[2, 2:])
    ax.axis("off")
    cols = ["Показатель (требование)"] + [d["title"].replace("Прямой мост ", "Мост ").replace("Опорный с зазором", "Зазор") for d in data]
    order = [0, 1, 2, 3, 4]
    tab, colors = [], []

    def add(name, vals, oks):
        tab.append([name] + vals)
        colors.append(["#f0f0f0"] + [("white" if o is None else cell_color(o)) for o in oks])
    D = [data[i] for i in order]
    add("Гребёнка с концами, мм", ["%s × %s" % (ru(d["sizes"]["ends"]["a"]), ru(d["sizes"]["ends"]["b"])) for d in D], [None] * 5)
    add("Площадь гребёнки с концами, мм²", [ru(d["sizes"]["ends"]["area"]) for d in D], [None] * 5)
    add("Наибольший размер к опорному", [ru(d["sizes"]["ends"]["a"] / D[0]["sizes"]["ends"]["a"]) for d in D], [None] * 5)
    add("Разбаланс, дБ (±0,5)", ["%s / %s" % (ru(d["m"]["imb_min"], 2, True), ru(d["m"]["imb_max"], 2, True)) for d in D],
        [d["m"]["imb_abs"] <= 0.5 for d in D])
    fine = {"ref_fd": "ref_fdx", "mini_mask_fd": "mask_fdxx", "mini_short_fd": "short_fdx", "mini_fold_fd": "fold_fd"}
    fv, fo = [], []
    for d in D:
        r = N.get(fine.get(d["tag"], ""))
        fv.append(("%s / %s" % (ru(r["imb"][0], 2, True), ru(r["imb"][1], 2, True))) if r else "одна сетка")
        fo.append((max(abs(r["imb"][0]), abs(r["imb"][1])) <= 0.5) if r else None)
    add("То же, самая мелкая сетка, дБ", fv, fo)
    add("Фаза минус 90°, град. (±5)", ["%s / %s" % (ru(d["m"]["dph_min"], 1, True), ru(d["m"]["dph_max"], 1, True)) for d in D],
        [d["m"]["dph_abs"] <= 5 for d in D])
    add("K_стU худшего входа (не больше 1,3)", [ru(d["m"]["vswr_max"]) for d in D], [d["m"]["vswr_max"] <= 1.3 for d in D])
    add("Развязка, дБ (не хуже 17)", [ru(d["m"]["iso_min"], 1) for d in D], [d["m"]["iso_min"] >= 17 for d in D])
    add("Потери, дБ: на 12,6 ГГц / наибольшие", ["%s / %s" % (ru(d["m"]["loss_f0"]), ru(d["m"]["loss_all_max"])) for d in D],
        [None] * 5)
    add("Прямой / связанный на 12,6 ГГц, дБ", ["%s / %s" % (ru(d["m"]["s21_f0"]), ru(d["m"]["s31_f0"])) for d in D], [None] * 5)
    bands = []
    for d in D:
        b = fr.band(d["f"], d["c"], 0.5)
        bands.append(("%s-%s" % (ru(b["f1"]), ru(b["f2"]))) if b else "нет")
    add("Полоса, где выполнено всё, ГГц", bands, [None] * 5)
    add("Наименьший зазор, мм (норма 0,100)", [ru(d["P"]["s"], 3) for d in D], [d["P"]["s"] >= 0.0999 for d in D])
    t = ax.table(cellText=tab, colLabels=cols, cellColours=colors, colColours=["#dddddd"] * 6, cellLoc="center",
                 colWidths=[0.27, 0.146, 0.146, 0.146, 0.146, 0.146], bbox=[0.0, 0.0, 1.0, 0.94])
    t.auto_set_font_size(False)
    t.set_fontsize(8.8)
    for (r, c), cell in t.get_celld().items():
        cell.set_linewidth(0.5)
        if c == 0:
            cell.set_text_props(ha="left")
            cell._loc = "left"
        if r == 0:
            cell.set_text_props(fontweight="bold", fontsize=8.3)
    ax.set_title("Сравнение, частотный решатель, рабочая сетка (зелёное: требование выполнено, красное: нет)", fontsize=11)

    fig.suptitle("Мост Ланге 3 дБ на FR4 «Резонит», ядро 0,51 мм, медь 45 мкм, 10,7-14,5 ГГц. Топологии в одном масштабе "
                 "(поле 7 × 7 мм) и главные характеристики\n"
                 "Оранжевый: проводник входа и прямого выхода, синий: проводник связанного и развязанного выходов, серый: "
                 "проволочные перемычки над платой, зелёная заливка: паяльная маска. Расчёт CST, порты 50 Ом", fontsize=12.5)
    out = FIG / "Сводный_лист_мост_Ланге.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(out)


if __name__ == "__main__":
    main()
