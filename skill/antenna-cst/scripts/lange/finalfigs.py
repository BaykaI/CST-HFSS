# -*- coding: utf-8 -*-
"""Графики для итогового отчёта (после замечаний проверяющего): решатели, сходимость, допуски.

  python finalfigs.py     пишет fig/final_*.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import fixreport as fr
import langelib as ll
import langemetrics as lm
import langeplot as lp
import minireport as mr

FIG = ll.ROOT / "fig"
REQ = lm.REQ
ru = fr.ru


def items(lst):
    out = []
    for lab, tag, st in lst:
        q = fr.load(tag)
        if q is None:
            continue
        f, S, mj, bad = q
        cells = (mj.get("mesh_stats") or {}).get("cells")
        out.append((lab % dict(c=ru((cells or 0) / 1000.0, 0)), f, S, st))
    return out


def solvers():
    """Опорный мост: частотный и временной решатели на разных сетках (только величины, не требующие полной матрицы)."""
    lst = [("частотный решатель, %(c)s тыс. тетраэдров", "c_006", dict(color="#9ecae1", lw=1.3)),
           ("частотный решатель, %(c)s тыс. тетраэдров", "ref_fd", dict(color="#1f77b4", lw=2.2)),
           ("частотный решатель, %(c)s тыс. тетраэдров", "ref_fdx", dict(color="#08306b", lw=1.3, ls="--")),
           ("временной решатель, 20 шагов на длину волны", "ref_td", dict(color="#fdae6b", lw=1.6)),
           ("временной решатель, 30 шагов на длину волны", "ref_tdx", dict(color="#d94801", lw=2.0))]
    it = items(lst)
    fig, axs = plt.subplots(1, 3, figsize=(17, 5.4))
    for lab, f, S, st in it:
        c = lm.curves(f, S)
        axs[0].plot(f, c["imb"], label=lab, **st)
        axs[1].plot(f, c["s31"], **st)
        axs[2].plot(f, c["vswr"][:, 0], **st)
    for ax in axs:
        ax.axvspan(REQ["f1"], REQ["f2"], color="#fff1b8", alpha=0.75, zorder=0, lw=0)
        ax.grid(True, color="#cccccc", lw=0.5)
        ax.set_xlabel("Частота, ГГц")
        ax.set_xlim(9, 16)
        lp._comma(ax)
    for v in (-0.5, 0.5):
        axs[0].axhline(v, color="r", ls="--", lw=1.0)
    axs[0].set_ylim(-2.5, 1.0)
    axs[0].set_ylabel("|S₃₁| - |S₂₁|, дБ")
    axs[0].set_title("Разбаланс амплитуд, предел ±0,5 дБ", fontsize=10.5)
    axs[1].axhline(-3.01, color="k", ls=":", lw=0.9)
    axs[1].set_ylim(-5.0, -3.0)
    axs[1].set_ylabel("|S₃₁|, дБ")
    axs[1].set_title("Связанный выход (с потерями подводов)", fontsize=10.5)
    axs[2].axhline(1.3, color="r", ls="--", lw=1.0)
    axs[2].set_ylim(1.0, 1.5)
    axs[2].set_ylabel("K_стU входа (порт 1)")
    axs[2].set_title("Согласование входа, предел 1,3", fontsize=10.5)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=9.5, frameon=False)
    fig.suptitle("Опорный мост (зазор 0,100 мм): два решателя CST на разных сетках. При сгущении сетки оба идут к более слабой связи",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0.11, 1, 0.94))
    fig.savefig(FIG / "final_solvers.png", dpi=150)
    plt.close(fig)


def main():
    solvers()
    it = items([("рабочая сетка, %(c)s тыс. тетраэдров", "mini_mask_fd", dict(color="#2ca02c", lw=2.2)),
                ("мелкая сетка, %(c)s тыс.", "mini_mask_fdx", dict(color="#1f77b4", lw=1.4)),
                ("самая мелкая сетка, %(c)s тыс.", "mini_mask_fdxx", dict(color="k", lw=1.4, ls="--"))])
    mr.overlay(FIG / "final_mask_convergence.png", it, "Прямой мост под маской: сходимость по сетке частотного решателя",
               ylims=dict(imb=(-2.0, 1.0), v=(1.0, 1.6), iso=(10, 30), dph=(84, 96)))
    it = items([("грубая сетка, %(c)s тыс. тетраэдров", "mini_short_s_nominal_fd1", dict(color="#9ecae1", lw=1.4)),
                ("рабочая сетка, %(c)s тыс.", "mini_short_fd", dict(color="#1f77b4", lw=2.2)),
                ("мелкая сетка, %(c)s тыс.", "mini_short_fdx", dict(color="k", lw=1.4, ls="--"))])
    mr.overlay(FIG / "final_short_convergence.png", it, "Укороченный мост: сходимость по сетке частотного решателя",
               ylims=dict(imb=(-3.5, 0.5), v=(1.0, 1.6), iso=(10, 30), dph=(84, 96)))
    it = items([("номинал", "mini_mask_fd", dict(color="k", lw=2.4)),
                ("зазор +20 мкм", "mini_mask_s_gap_plus20_fd", dict(color="#fdae6b", lw=1.4)),
                ("зазор -20 мкм", "mini_mask_s_gap_minus20_fd", dict(color="#9ecae1", lw=1.4)),
                ("зазор +30 мкм", "fx_mask_gap_plus30", dict(color="#d94801", lw=1.8)),
                ("зазор -30 мкм", "fx_mask_gap_minus30", dict(color="#08519c", lw=1.8)),
                ("ядро тоньше на 10 %%", "fx_mask_h_minus10", dict(color="#d62728", lw=1.6, ls="--")),
                ("ядро толще на 10 %%", "fx_mask_h_plus10", dict(color="#1f77b4", lw=1.6, ls="--"))])
    mr.overlay(FIG / "final_mask_tol_geometry.png", it,
               "Прямой мост под маской: уход зазора (ширина пальца меняется с обратным знаком) и толщины ядра, рабочая сетка",
               ylims=dict(imb=(-2.5, 2.0), v=(1.0, 1.7), iso=(10, 30), dph=(84, 96)))
    it = items([("номинал", "mini_mask_fd", dict(color="k", lw=2.4)),
                ("ε ядра +0,2", "mini_mask_s_eps_plus02_fd", dict(color="#d94801", lw=1.4)),
                ("ε ядра -0,2", "mini_mask_s_eps_minus02_fd", dict(color="#08519c", lw=1.4)),
                ("ε в плоскости платы больше на 0,4", "fx_mask_aniso", dict(color="#9467bd", lw=1.8)),
                ("ε маски +0,3", "mini_mask_s_mask_eps_plus_fd", dict(color="#2ca02c", lw=1.3, ls=":")),
                ("ε маски -0,3", "mini_mask_s_mask_eps_minus_fd", dict(color="#8c564b", lw=1.3, ls=":")),
                ("перемычка на высоте 0,30 мм", "fx_mask_jh30", dict(color="#e377c2", lw=1.8, ls="--"))])
    mr.overlay(FIG / "final_mask_tol_materials.png", it,
               "Прямой мост под маской: материалы, маска и высота перемычки, рабочая сетка",
               ylims=dict(imb=(-2.0, 1.5), v=(1.0, 1.7), iso=(10, 30), dph=(84, 96)))
    print("ok")


if __name__ == "__main__":
    main()
