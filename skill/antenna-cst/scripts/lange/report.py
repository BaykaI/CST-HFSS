# -*- coding: utf-8 -*-
"""Графики и сводные таблицы по опорному мосту Ланге: python report.py <имя набора параметров>
Берёт results/final_<имя>_*.json и s4p, пишет fig/ref_*.png и results/ref_summary_<имя>.json."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import langelib as ll
import langemetrics as lm
import langeplot as lp

NAME = sys.argv[1] if len(sys.argv) > 1 else "ref"
RES, FIG = ll.RES, ll.ROOT / "fig"
FIG.mkdir(exist_ok=True)
REQ = lm.REQ
COL = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf", "#8c564b", "#7f7f7f"]


def load(stage):
    p = RES / ("final_%s_%s.json" % (NAME, stage))
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def ru(x, nd=2, sign=False):
    return (("%+.*f" if sign else "%.*f") % (nd, x)).replace(".", ",")


def overlay(path, items, title, note=None):
    """items: [(подпись, путь s4p, стиль)]. Четыре панели: разбаланс, разность фаз, K_стU худшего входа, развязка."""
    fig, axs = plt.subplots(2, 2, figsize=(12.5, 9.2))
    for ax in axs.flat:
        ax.axvspan(REQ["f1"], REQ["f2"], color="#fff1b8", alpha=0.75, zorder=0, lw=0)
        ax.grid(True, color="#cccccc", lw=0.5)
        ax.set_xlabel("Частота, ГГц")
    for i, (lab, snp, st) in enumerate(items):
        f, S = lm.read_snp(snp)
        c = lm.curves(f, S)
        kw = dict(color=COL[i % len(COL)], lw=1.7)
        kw.update(st or {})
        axs[0, 0].plot(f, c["imb"], label=lab, **kw)
        axs[0, 1].plot(f, c["dph"] + 90, **kw)
        axs[1, 0].plot(f, c["vmax"], **kw)
        axs[1, 1].plot(f, c["iso"], **kw)
        for ax in axs.flat:
            ax.set_xlim(f[0], f[-1])
    ax = axs[0, 0]
    for v in (-REQ["imb"], REQ["imb"]):
        ax.axhline(v, color="r", ls="--", lw=1.0)
    ax.set_ylim(-2.5, 2.5)
    ax.set_ylabel("|S₃₁| - |S₂₁|, дБ")
    ax.set_title("Разбаланс амплитуд, предел ±0,5 дБ", fontsize=10.5)
    ax = axs[0, 1]
    for v in (90 - REQ["dph"], 90 + REQ["dph"]):
        ax.axhline(v, color="r", ls="--", lw=1.0)
    ax.set_ylim(78, 102)
    ax.set_ylabel("arg S₃₁ - arg S₂₁, градусы")
    ax.set_title("Разность фаз выходов, предел 90 ± 5°", fontsize=10.5)
    ax = axs[1, 0]
    ax.axhline(REQ["vswr"], color="r", ls="--", lw=1.0)
    ax.set_ylim(1.0, 2.2)
    ax.set_ylabel("K_стU худшего из четырёх входов")
    ax.set_title("Согласование, предел K_стU 1,3", fontsize=10.5)
    ax = axs[1, 1]
    ax.axhline(REQ["iso"], color="r", ls="--", lw=1.0)
    ax.axhline(REQ["iso_goal"], color="r", ls=":", lw=1.0)
    ax.set_ylim(5, 40)
    ax.set_ylabel("Развязка, дБ")
    ax.set_title("Развязка (худшая из S₄₁ и S₃₂), требование 17 дБ, цель 20 дБ", fontsize=10.5)
    for ax in axs.flat:
        lp._comma(ax)
    h, l = axs[0, 0].get_legend_handles_labels()
    ncol = 3 if max(len(q) for q in l) < 46 else 2
    fig.legend(h, l, loc="lower center", ncol=min(len(l), ncol), fontsize=9.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle(title, fontsize=12)
    nrow = (len(l) + ncol - 1) // ncol
    fig.tight_layout(rect=(0, 0.03 + 0.03 * nrow, 1, 0.96))
    if note:
        fig.text(0.5, 0.012 + 0.03 * nrow + 0.005, note, ha="center", fontsize=9)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    P0 = json.loads((ll.ROOT / ("params_%s.json" % NAME)).read_text(encoding="utf-8"))
    P = dict(P0)
    if P.get("feed") == "perp" and "fdx" not in P0:    # разведение подводов берётся из файла параметров, если оно там задано
        P["fdx"] = ll.auto_fdx(P)
    out = dict(name=NAME, params=ll.full_params(P), derived=ll.evaluate(ll.full_params(P)))
    e, w, info = ll.check_geometry(ll.full_params(P))
    out["geometry"] = info
    out["geometry_warnings"] = w
    # топология
    fig, axs = plt.subplots(1, 2, figsize=(14.5, 6.0), gridspec_kw=dict(width_ratios=[1.45, 1]))
    ns = out["derived"]
    lp.draw_layout(P, ax=axs[0])
    axs[0].set_title("Мост с подводящими линиями 50 Ом", fontsize=11)
    lp.draw_layout(P, ax=axs[1], zoom=(-ns["x_bo"] - 0.35, -ns["L"] / 2 + 0.75, -ns["y_1e"] - 0.75, ns["y_1e"] + 0.75))
    axs[1].set_title("Левый конец гребёнки: шина, площадка и перемычка", fontsize=11)
    fig.suptitle("Опорный мост Ланге на FR4 %s мм: 4 пальца %s мм, зазор %s мм, длина области связи %s мм"
                 % (ru(P["h"]), ru(P["w"], 3), ru(P["s"], 3), ru(P["L"])), fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(FIG / ("ref_%s_layout.png" % NAME), dpi=160)
    plt.close(fig)
    base = load("base")
    if base:
        f, S = lm.read_snp(base["snp"])
        m = lp.plot_sparams(f, S, FIG / ("ref_%s_sparams.png" % NAME),
                            title="Опорный мост Ланге на FR4 %s мм, частотный решатель CST, порты 50 Ом" % ru(P["h"]))
        out["base"] = base
        out["base_metrics_summary"] = lm.summary(m)
        # потери отдельно
        c = lm.curves(f, S)
        line = load("line")
        fig, ax = plt.subplots(figsize=(8.2, 4.8))
        ax.axvspan(REQ["f1"], REQ["f2"], color="#fff1b8", alpha=0.75, zorder=0, lw=0)
        ax.plot(f, c["loss"], color="#d62728", lw=1.8, label="мост с подводами (тепло и излучение)")
        if line:
            a = np.polyval(np.polyfit([10.7, 12.6, 14.5], [line["alpha_dB_mm"][k] for k in ("10.7", "12.6", "14.5")], 1), f)
            lf = 2 * (ns["lt"] + ns["lf"])
            ax.plot(f, a * lf, color="#1f77b4", lw=1.4, ls="--", label="две подводящие линии 50 Ом, всего %s мм" % ru(lf, 1))
            ax.plot(f, c["loss"] - a * lf, color="#2ca02c", lw=1.6, label="собственно мост (разность)")
            out["line"] = line
            out["loss_split"] = {"feeds_dB_f0": float(np.interp(12.6, f, a * lf)),
                                 "total_dB_f0": float(np.interp(12.6, f, c["loss"])),
                                 "bridge_only_dB_f0": float(np.interp(12.6, f, c["loss"] - a * lf)),
                                 "bridge_only_dB_band_max": float((c["loss"] - a * lf)[(f >= 10.7) & (f <= 14.5)].max())}
        ax.set_xlim(f[0], f[-1])
        ax.set_ylim(0, max(1.2, float(c["loss"].max()) * 1.1))
        ax.grid(True, color="#cccccc", lw=0.5)
        ax.set_xlabel("Частота, ГГц")
        ax.set_ylabel("Потери, дБ")
        ax.set_title("Потери: -10 lg(|S₁₁|² + |S₂₁|² + |S₃₁|² + |S₄₁|²)", fontsize=10.5)
        ax.legend(fontsize=9, loc="upper left")
        lp._comma(ax)
        fig.tight_layout()
        fig.savefig(FIG / ("ref_%s_loss.png" % NAME), dpi=150)
        plt.close(fig)
    conv, td = load("conv"), load("td")
    items = []
    if conv:
        names = dict(fd1="частотный, грубая сетка", fd="частотный, рабочая сетка", fdx="частотный, мелкая сетка",
                     fdxx="частотный, самая мелкая сетка")
        for k in ("fd1", "fd", "fdx", "fdxx"):
            if conv.get(k):
                ms = conv[k].get("mesh_stats") or {}
                items.append(("%s (%s тыс. тетраэдров)" % (names[k], ru(ms.get("cells", 0) / 1000.0, 0)), conv[k]["snp"],
                              dict(lw=2.2 if k == "fd" else 1.3)))
        out["conv"] = conv
    if td:
        for k, nm in (("td", "временной решатель, 20 шагов на длину волны (возбуждён порт 1)"),
                      ("tdx", "временной решатель, 30 шагов на длину волны")):
            if td.get(k):
                items.append((nm, td[k]["snp"], dict(ls="--", lw=1.5)))
        out["td"] = td
    if items:
        overlay(FIG / ("ref_%s_convergence.png" % NAME), items, "Сходимость по сетке и сравнение двух решателей CST")
    jump = load("jump")
    if jump:
        names = dict(wire="проволочка 0,15 мм сверху, пальцы прямые", wire_fan="проволочка сверху, пальцы веером",
                     chip0402="чип-перемычка 0402 сверху, пальцы веером", via="два отверстия 0,2 мм и полоска снизу в окне земли")
        items = [(names[k], jump[k]["snp"], dict(lw=2.2 if k == "wire" else 1.5)) for k in ("wire", "wire_fan", "chip0402", "via")
                 if jump.get(k)]
        overlay(FIG / ("ref_%s_jumpers.png" % NAME), items, "Способы перемычек на одной и той же гребёнке без повторного подбора (грубая сетка)")
        out["jump"] = jump
        for k in ("chip0402", "via"):
            if jump.get(k):
                Pj = dict(P0, **jump[k]["jumper"])
                if Pj.get("feed") == "perp":
                    Pj["fdx"] = ll.auto_fdx(Pj)
                nj = ll.evaluate(ll.full_params(Pj))
                lp.draw_layout(Pj, FIG / ("ref_%s_layout_%s.png" % (NAME, k)), title=names[k],
                               zoom=(-nj["x_bo"] - 0.5, -nj["L"] / 2 + 0.9, -nj["y_1e"] - 1.0, nj["y_1e"] + 1.0))
    sens = load("sens")
    if sens:
        pj = RES / ("%s_s_h_plus10_fd1.json" % NAME)
        if not sens.get("h_plus10") and pj.exists():      # пересчитан отдельно: порт той же ширины в мм, что у номинала
            mj = json.loads(pj.read_text(encoding="utf-8"))
            sens["h_plus10"] = dict(tag=mj["tag"], mesh=mj["mesh"], imb=[mj["imb_min"], mj["imb_max"]], dph=[mj["dph_min"], mj["dph_max"]],
                                    vswr=mj["vswr_max"], iso=mj["iso_min"], loss_max=mj["loss_max"], snp=mj["snp"], change=dict(h=mj["params"]["h"]))
        out["sens"] = sens
        groups = [("gap", "Уход зазора при травлении", [("nominal", "номинал"), ("gap_plus12", "зазор +12 мкм"), ("gap_minus12", "зазор -12 мкм"),
                                                       ("gap_plus20", "зазор +20 мкм"), ("gap_minus20", "зазор -20 мкм")]),
                  ("mat", "Проницаемость и толщина подложки", [("nominal", "номинал"), ("eps_plus02", "ε +0,2"), ("eps_minus02", "ε -0,2"),
                                                               ("h_plus10", "толщина +10 %"), ("h_minus10", "толщина -10 %")])]
        for key, ttl, lst in groups:
            items = [(lab, sens[k]["snp"], dict(lw=2.2 if k == "nominal" else 1.4, color="k" if k == "nominal" else None))
                     for k, lab in lst if sens.get(k)]
            items = [(a, b, {q: v for q, v in c.items() if v is not None}) for a, b, c in items]
            if items:
                overlay(FIG / ("ref_%s_sens_%s.png" % (NAME, key)), items, "Чувствительность опорного моста (грубая сетка, сдвиги относительно номинала). " + ttl)
    # сравнение толщин ядра (грубая сетка, между собой) и зазоров (рабочая сетка)
    alts = {}

    def group(path, title, lst):
        items = []
        for lab, tag in lst:
            if tag is None:
                continue
            if isinstance(tag, dict):
                items.append((lab, tag["snp"], dict(lw=2.4, color="k")))
                continue
            pj = RES / (tag + ".json")
            if pj.exists():
                mj = json.loads(pj.read_text(encoding="utf-8"))
                items.append((lab, mj["snp"], dict(lw=1.5)))
                alts[tag] = dict(label=lab, mesh=mj["mesh"], imb=[mj["imb_min"], mj["imb_max"]], dph=[mj["dph_min"], mj["dph_max"]],
                                 vswr=mj["vswr_max"], iso=mj["iso_min"], loss_max=mj["loss_max"], snp=mj["snp"],
                                 params={k: mj["params"][k] for k in ("h", "w", "s", "L", "w50", "lt", "hov", "wb")})
        if len(items) > 1:
            overlay(path, items, title)

    group(FIG / ("ref_%s_thickness.png" % NAME), "Толщина ядра FR4 при зазоре 0,100 мм (одинаковая грубая сетка, сравнение между собой)",
          [("ядро 0,51 мм (опорный мост)", (conv or {}).get("fd1")), ("ядро 0,71 мм", "s_h071"), ("ядро 0,964 мм", "s_h096")])
    group(FIG / ("ref_%s_gap.png" % NAME), "Зазор гребёнки и толщина ядра (рабочая сетка)",
          [("ядро 0,51 мм, зазор 0,100 мм (опорный мост)", base), ("ядро 0,51 мм, зазор 0,085 мм", "alt_s085_fd"),
           ("ядро 0,51 мм, зазор 0,075 мм", "alt_s075_fd"), ("ядро 0,71 мм, зазор 0,100 мм", "alt_h071_fd")])
    for tag in ("alt_s090", "alt_s085"):
        pj = RES / (tag + ".json")
        if pj.exists():
            mj = json.loads(pj.read_text(encoding="utf-8"))
            alts[tag] = dict(mesh=mj["mesh"], imb=[mj["imb_min"], mj["imb_max"]], vswr=mj["vswr_max"], iso=mj["iso_min"])
    out["alternatives"] = alts
    (RES / ("ref_summary_%s.json" % NAME)).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("готово", NAME)


if __name__ == "__main__":
    main()
