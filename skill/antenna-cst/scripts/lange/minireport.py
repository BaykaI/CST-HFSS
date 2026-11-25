# -*- coding: utf-8 -*-
"""Сводка и графики сравнения миниатюрных вариантов с опорным мостом.

  python minireport.py
Берёт params_ref.json, params_fold.json, params_cap.json (каких нет, пропускает), results/minifinal_<имя>_*.json и s4p,
пишет fig/mini_*.png, results/mini_compare.json и results/mini_compare.csv.
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import langelib as ll
import langemetrics as lm
import langemini as mi
import langeplot as lp

RES, FIG = ll.RES, ll.ROOT / "fig"
REQ = lm.REQ
COL = {"ref": "#222222", "fold": "#d62728", "short": "#1f77b4", "mask": "#2ca02c"}
ORDER = ("ref", "short", "mask", "fold")
NAMES = {"ref": "опорный прямой мост", "fold": "мост подковой", "short": "укороченный мост с нагруженными концами",
         "mask": "прямой мост под маской"}
MAKE = {"ref": "один слой меди, 2 проволочные перемычки (4 точки пайки), зазор и палец на норме 0,100 мм",
        "short": "как у опорного: один слой меди, 2 проволочные перемычки, зазор на норме 0,100 мм",
        "mask": "как у опорного плюс паяльная маска над областью связи (окна только на концевых узлах), зазор 0,100 мм",
        "fold": "один слой меди, 4 проволочные перемычки (2 на концах, 2 косые в середине изгиба), дуги пальцев, зазор 0,100 мм"}


def ru(x, nd=2, sign=False):
    return (("%+.*f" if sign else "%.*f") % (nd, x)).replace(".", ",")


def refresh(d):
    """Сводки проверок пересчитываются по записанным S-параметрам с фильтром одиночных выбросов."""
    for k, q in list((d or {}).items()):
        if not q or "snp" not in q:
            continue
        try:
            f, S = lm.read_snp(q["snp"])
            f, S, bad = mi.despike(f, S)
            m = lm.metrics(f, S)
            q.update(imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]], vswr=m["vswr_max"],
                     vswr_ports=m["vswr_ports"], iso=m["iso_min"], loss_max=m["loss_max"], loss_f0=m["loss_f0"],
                     s21_f0=m["s21_f0"], s31_f0=m["s31_f0"], band_quad=m["band_quad"], band_all=m["band_all"], goal=m["goal"],
                     despiked=bad)
        except Exception as e:
            q["refresh_error"] = repr(e)[:100]
    return d


def load(name, stage):
    p = RES / ("minifinal_%s_%s.json" % (name, stage))
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    return refresh({"x": d})["x"] if "snp" in d else refresh(d)


def band(f, c, imb):
    ok = (np.abs(c["imb"]) <= imb) & (np.abs(c["dph"]) <= REQ["dph"]) & (c["vmax"] <= REQ["vswr"]) & (c["iso"] >= REQ["iso"])
    return lm._interval(f, ok, REQ["f0"])


def variant(name):
    pf = ll.ROOT / ("params_%s.json" % name)
    if not pf.exists():
        return None
    P = mi.prep(json.loads(pf.read_text(encoding="utf-8")))
    if name == "ref":
        snp = RES / "ref_fd.s4p"
        conv = refresh(json.loads((RES / "final_ref_conv.json").read_text(encoding="utf-8"))) if (RES / "final_ref_conv.json").exists() else None
        sens = refresh(json.loads((RES / "final_ref_sens.json").read_text(encoding="utf-8"))) if (RES / "final_ref_sens.json").exists() else None
    else:
        base = load(name, "base") or (load(name, "conv") or {}).get("fd")
        if not base:
            return None
        snp = Path(base["snp"])
        conv, sens = load(name, "conv"), load(name, "sens")
    f, S = lm.read_snp(snp)
    f, S, _ = mi.despike(f, S)
    m = lm.metrics(f, S)
    c = lm.curves(f, S)
    a0 = float(np.real(mi.line_gamma(12.6)) * 8.685889638)
    v = dict(name=name, title=NAMES[name], params=P, sizes=mi.sizes(P), snp=str(snp), f=f, S=S, c=c, m=m, conv=conv, sens=sens,
             band_05=band(f, c, 0.5), band_10=band(f, c, 1.0),
             loss_node_f0=m["loss_f0"] - a0 * 2 * mi.LF_REF,
             loss_node_max=float((c["loss"] - np.real(mi.line_gamma(f)) * 8.685889638 * 2 * mi.LF_REF)[(f >= 10.7) & (f <= 14.5)].max()))
    return v


def fig_layouts(V):
    n = len(V)
    fig, axs = plt.subplots(1, n, figsize=(6.2 * n, 7.2))
    axs = np.atleast_1d(axs)
    for ax, v in zip(axs, V):
        P = v["params"]
        ns = ll.evaluate(P)
        if P["topo"] == "fold":
            x0 = -ns["rc"] - ns["Wc"] / 2
            zoom = (x0 - 0.9, x0 + 6.1, -3.5, 3.5)
        else:
            zoom = (-3.5, 3.5, -3.5, 3.5)
        mi.draw(P, ax, zoom=zoom)
        s = v["sizes"]
        ax.set_title("%s\nгребёнка с концами %s × %s мм, узел с переходами %s × %s мм"
                     % (v["title"][0].upper() + v["title"][1:], ru(s["ends"]["a"]), ru(s["ends"]["b"]), ru(s["node"]["a"], 1),
                        ru(s["node"]["b"], 1)), fontsize=10.5)
    fig.suptitle("Топологии в одном масштабе (поле 7 × 7 мм). Оранжевый: проводник входа и прямого выхода, синий: проводник "
                 "связанного и развязанного выходов, серый: перемычки, зелёная заливка: паяльная маска", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(FIG / "mini_layouts.png", dpi=150)
    plt.close(fig)


def overlay(path, items, title, note=None, ylims=None):
    """items: [(подпись, f, S, стиль)]. Четыре панели: разбаланс, разность фаз, K_стU худшего входа, развязка."""
    yl = dict(imb=(-2.5, 2.5), dph=(78, 102), v=(1.0, 2.2), iso=(5, 40))
    yl.update(ylims or {})
    fig, axs = plt.subplots(2, 2, figsize=(12.5, 9.2))
    for ax in axs.flat:
        ax.axvspan(REQ["f1"], REQ["f2"], color="#fff1b8", alpha=0.75, zorder=0, lw=0)
        ax.grid(True, color="#cccccc", lw=0.5)
        ax.set_xlabel("Частота, ГГц")
    for lab, f, S, st in items:
        c = lm.curves(f, S)
        kw = dict(lw=1.7)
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
    ax.set_ylim(*yl["imb"])
    ax.set_ylabel("|S₃₁| - |S₂₁|, дБ")
    ax.set_title("Разбаланс амплитуд, предел ±0,5 дБ", fontsize=10.5)
    ax = axs[0, 1]
    for v in (90 - REQ["dph"], 90 + REQ["dph"]):
        ax.axhline(v, color="r", ls="--", lw=1.0)
    ax.set_ylim(*yl["dph"])
    ax.set_ylabel("arg S₃₁ - arg S₂₁, градусы")
    ax.set_title("Разность фаз выходов, предел 90 ± 5°", fontsize=10.5)
    ax = axs[1, 0]
    ax.axhline(REQ["vswr"], color="r", ls="--", lw=1.0)
    ax.set_ylim(*yl["v"])
    ax.set_ylabel("K_стU худшего из четырёх входов")
    ax.set_title("Согласование, предел K_стU 1,3", fontsize=10.5)
    ax = axs[1, 1]
    ax.axhline(REQ["iso"], color="r", ls="--", lw=1.0)
    ax.axhline(REQ["iso_goal"], color="r", ls=":", lw=1.0)
    ax.set_ylim(*yl["iso"])
    ax.set_ylabel("Развязка, дБ")
    ax.set_title("Развязка (худшая из S₄₁ и S₃₂), требование 17 дБ, цель 20 дБ", fontsize=10.5)
    for ax in axs.flat:
        lp._comma(ax)
    h, l = axs[0, 0].get_legend_handles_labels()
    ncol = 3 if max(len(q) for q in l) < 46 else 2
    ncol = min(len(l), ncol)
    fig.legend(h, l, loc="lower center", ncol=ncol, fontsize=9.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle(title, fontsize=12)
    nrow = (len(l) + ncol - 1) // ncol
    fig.tight_layout(rect=(0, 0.03 + 0.03 * nrow, 1, 0.96))
    if note:
        fig.text(0.5, 0.012 + 0.03 * nrow + 0.005, note, ha="center", fontsize=9)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_loss(V):
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.8))
    for v in V:
        f, c = v["f"], v["c"]
        axs[0].plot(f, c["loss"], color=COL[v["name"]], lw=1.8, label=v["title"])
        axs[1].plot(f, c["s21"], color=COL[v["name"]], lw=1.8, label=v["title"] + ", прямой выход")
        axs[1].plot(f, c["s31"], color=COL[v["name"]], lw=1.8, ls="--", label=v["title"] + ", связанный выход")
    for ax in axs:
        ax.axvspan(REQ["f1"], REQ["f2"], color="#fff1b8", alpha=0.75, zorder=0, lw=0)
        ax.grid(True, color="#cccccc", lw=0.5)
        ax.set_xlabel("Частота, ГГц")
        ax.set_xlim(V[0]["f"][0], V[0]["f"][-1])
        lp._comma(ax)
    axs[0].set_ylim(0, 1.6)
    axs[0].set_ylabel("Потери, дБ")
    axs[0].set_title("Потери (тепло и излучение) вместе с подводами опорной длины", fontsize=10.5)
    axs[0].legend(fontsize=9, loc="upper left")
    axs[1].axhline(-3.01, color="k", ls=":", lw=0.9)
    axs[1].set_ylim(-6.5, -2.0)
    axs[1].set_ylabel("дБ")
    axs[1].set_title("Уровни на выходах, идеал -3,01 дБ", fontsize=10.5)
    axs[1].legend(fontsize=8, loc="lower center", ncol=1)
    fig.tight_layout()
    fig.savefig(FIG / "mini_loss.png", dpi=150)
    plt.close(fig)


def fig_tradeoff(V):
    fig, axs = plt.subplots(1, 4, figsize=(15.5, 4.6))
    names = [v["title"].replace(" с нагруженными концами", "\nс нагруженными\nконцами").replace(" прямой", "\nпрямой").replace(" под маской", "\nпод маской").replace(" подковой", "\nподковой")
             for v in V]
    cols = [COL[v["name"]] for v in V]
    x = np.arange(len(V))
    data = [("Наибольший размер гребёнки с концами, мм", [v["sizes"]["ends"]["a"] for v in V], 2),
            ("Площадь гребёнки с концами, мм²", [v["sizes"]["ends"]["area"] for v in V], 1),
            ("Полоса, где выполнено всё при разбалансе ±1 дБ, ГГц", [(v["band_10"] or {}).get("bw", 0.0) for v in V], 2),
            ("Потери на 12,6 ГГц с подводами, дБ", [v["m"]["loss_f0"] for v in V], 2)]
    for ax, (ttl, vals, nd) in zip(axs, data):
        ax.bar(x, vals, color=cols, width=0.6)
        for xi, val in zip(x, vals):
            ax.text(xi, val, ru(val, nd), ha="center", va="bottom", fontsize=10)
        ax.set_title(ttl, fontsize=9.5)
        ax.set_ylim(0, max(vals) * 1.18 if max(vals) > 0 else 1)
        ax.grid(True, axis="y", color="#cccccc", lw=0.5)
        ax.set_axisbelow(True)
        lp._comma(ax)
        ax.set_xticks(x)
        ax.set_xticklabels(names, fontsize=7.5)
    fig.suptitle("Размен размера на полосу и потери", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "mini_tradeoff.png", dpi=150)
    plt.close(fig)


def trials():
    """Разведочные расчёты на грубой сетке (results/miniq.jsonl и журналы подбора): что пробовалось и что вышло."""
    rows = []
    pj = RES / "miniq.jsonl"
    if pj.exists():
        for ln in pj.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                rows.append(json.loads(ln))
    for ser in ("ms", "msm", "mm", "mf"):
        pj = RES / ("opt_%s.json" % ser)
        if pj.exists():
            for h in json.loads(pj.read_text(encoding="utf-8")):
                rows.append(dict(tag="opt_" + h["tag"], mesh="fd1", imb=h["imb"], dph=h["dph"], vswr=h["vswr"], iso=h["iso"],
                                 loss_max=h["loss"], goal=h["goal"], t_min=h["t_min"],
                                 params={k: v for k, v in h["params"].items() if ll.DEFAULT.get(k) != v}))
    # метрики пересчитываются по записанным S-параметрам с фильтром одиночных выбросов (если файл тот же расчёт)
    for r in rows:
        tag = r["tag"].replace("opt_", "")
        pj = RES / (tag + ".json")
        try:
            mj = json.loads(pj.read_text(encoding="utf-8"))
            same = all(abs(float(mj["params"].get(k, 0)) - float(v)) < 1e-9 for k, v in r["params"].items() if not isinstance(v, str))
            if not same:
                continue
            f, S = lm.read_snp(mj.get("snp_raw") or mj["snp"])
            f, S, bad = mi.despike(f, S)
            S = mi.deembed(f, S, mi.port_shift(mi.prep(mj["params"])))
            m = lm.metrics(f, S)
            r.update(imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]], vswr=m["vswr_max"], iso=m["iso_min"],
                     loss_max=m["loss_max"], goal=m["goal"], despiked=bad)
        except Exception:
            pass
    return rows


def fig_length(T, V):
    """Разбаланс в полосе в зависимости от длины гребёнки (зазор 0,100 мм): без маски на грубой и рабочей сетке,
    мост под маской на рабочей сетке."""
    pts = {}
    conv = RES / "final_ref_conv.json"
    if conv.exists():
        c = refresh(json.loads(conv.read_text(encoding="utf-8"))).get("fd1")
        if c:
            pts[3.012] = c["imb"]
    for r in T:
        p = r.get("params") or {}
        if (p.get("topo", "line") != "line" or p.get("cm", 0) or p.get("mask", 0) or abs(p.get("s", 0.1) - 0.1) > 1e-6
                or "L" not in p or r.get("mesh", "fd1") != "fd1"):
            continue
        Lc = round(p["L"], 2)
        if Lc not in pts or abs(sum(r["imb"])) < abs(sum(pts[Lc])):
            pts[Lc] = r["imb"]
    if len(pts) < 2:
        return
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    Ls = sorted(pts)
    lo, hi = [pts[q][0] for q in Ls], [pts[q][1] for q in Ls]
    ax.fill_between(Ls, lo, hi, color="#1f77b4", alpha=0.22)
    ax.plot(Ls, lo, "o-", color="#1f77b4", lw=1.6, label="маска вскрыта, грубая сетка (завышает связь на 0,3-0,4 дБ)")
    ax.plot(Ls, hi, "o-", color="#1f77b4", lw=1.6)
    for v in V:
        if v["name"] in ("ref", "short", "mask"):
            m = v["m"]
            col = COL[v["name"]]
            ax.plot([v["params"]["L"]] * 2, [m["imb_min"], m["imb_max"]], "s-", color=col, lw=3.0, ms=7,
                    label=v["title"] + ", рабочая сетка")
    for v in (-0.5, 0.5):
        ax.axhline(v, color="r", ls="--", lw=1.0)
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xlabel("Длина области связи гребёнки, мм")
    ax.set_ylabel("|S₃₁| - |S₂₁| в полосе 10,7-14,5 ГГц, дБ")
    ax.set_title("Чем короче гребёнка, тем слабее связь (зазор 0,100 мм, предел ±0,5 дБ)", fontsize=10.5)
    ax.grid(True, color="#cccccc", lw=0.5)
    ax.legend(fontsize=8.5, loc="lower left")
    ax.invert_xaxis()
    lp._comma(ax)
    fig.tight_layout()
    fig.savefig(FIG / "mini_length_trade.png", dpi=150)
    plt.close(fig)



def main():
    FIG.mkdir(exist_ok=True)
    V = [v for v in (variant(n) for n in ORDER) if v]
    T = trials()
    (RES / "mini_trials.json").write_text(json.dumps(T, indent=1, ensure_ascii=False), encoding="utf-8")
    fig_length(T, V)
    fig_layouts(V)
    overlay(FIG / "mini_compare.png", [(v["title"], v["f"], v["S"], dict(color=COL[v["name"]], lw=2.0)) for v in V],
            "Сравнение вариантов моста Ланге на FR4 0,51 мм, частотный решатель CST, рабочая сетка, подводы опорной длины",
            ylims=dict(imb=(-7, 2), v=(1.0, 2.0)))
    fig_loss(V)
    fig_tradeoff(V)
    for v in V:
        if v["name"] == "ref":
            continue
        lp.plot_sparams(v["f"], v["S"], FIG / ("mini_%s_sparams.png" % v["name"]),
                        title="%s, FR4 0,51 мм, частотный решатель CST, порты 50 Ом" % (v["title"][0].upper() + v["title"][1:]))
        conv = v["conv"]
        if conv:
            names = dict(fd1="грубая сетка", fd="рабочая сетка", fdx="мелкая сетка")
            items = []
            for k in ("fd1", "fd", "fdx"):
                if conv.get(k):
                    f, S = lm.read_snp(conv[k]["snp"])
                    f, S, _ = mi.despike(f, S)
                    ms = conv[k].get("mesh_stats") or {}
                    items.append(("%s (%s тыс. тетраэдров)" % (names[k], ru((ms.get("cells") or 0) / 1000.0, 0)), f, S,
                                  dict(lw=2.2 if k == "fd" else 1.3)))
            overlay(FIG / ("mini_%s_convergence.png" % v["name"]), items,
                    "%s: сходимость по сетке частотного решателя" % (v["title"][0].upper() + v["title"][1:]))
        sens = v["sens"]
        if sens:
            lst = [("nominal", "номинал"), ("gap_plus20", "зазор +20 мкм"), ("gap_minus20", "зазор -20 мкм"),
                   ("eps_plus02", "ε +0,2"), ("eps_minus02", "ε -0,2"), ("mask_eps_plus", "ε маски +0,3"),
                   ("mask_eps_minus", "ε маски -0,3"), ("mask_thin", "маска над медью 10 мкм"), ("cap_plus", "ёмкость +0,02 пФ"),
                   ("cap_minus", "ёмкость -0,02 пФ")]
            items = []
            for k, lab in lst:
                if sens.get(k):
                    f, S = lm.read_snp(sens[k]["snp"])
                    f, S, _ = mi.despike(f, S)
                    st = dict(lw=2.2, color="k") if k == "nominal" else dict(lw=1.4)
                    if k.startswith("eps"):
                        st["ls"] = "--"
                    if k.startswith("cap") or k.startswith("mask"):
                        st["ls"] = ":"
                    items.append((lab, f, S, st))
            mesh_nm = dict(fd1="грубая сетка, сдвиги относительно номинала", fd="рабочая сетка").get(
                (sens.get("nominal") or {}).get("mesh", "fd1"), "")
            overlay(FIG / ("mini_%s_sens.png" % v["name"]), items,
                    "%s: чувствительность к допускам (%s)" % (v["title"][0].upper() + v["title"][1:], mesh_nm))
    # таблица
    rows = []
    for v in V:
        m, s = v["m"], v["sizes"]
        b05, b10 = v["band_05"], v["band_10"]
        row = {
            "вариант": v["title"],
            "гребёнка, мм": "%s × %s" % (ru(s["comb"]["a"]), ru(s["comb"]["b"])),
            "гребёнка с концами, мм": "%s × %s" % (ru(s["ends"]["a"]), ru(s["ends"]["b"])),
            "то же в долях длины волны в линии": "%s × %s" % (ru(s["ends"]["a_lam"], 3), ru(s["ends"]["b_lam"], 3)),
            "наибольший размер к опорному": ru(s["ends"]["a"] / V[0]["sizes"]["ends"]["a"], 2),
            "площадь гребёнки с концами, мм²": ru(s["ends"]["area"], 2),
            "узел с переходами к 50 Ом, мм": "%s × %s" % (ru(s["node"]["a"]), ru(s["node"]["b"])),
            "площадь узла, мм²": ru(s["node"]["area"], 1),
            "разбаланс в 10,7-14,5 ГГц, дБ (предел ±0,5)": "%s / %s" % (ru(m["imb_min"], 2, True), ru(m["imb_max"], 2, True)),
            "разность фаз минус 90°, град (предел ±5)": "%s / %s" % (ru(m["dph_min"], 1, True), ru(m["dph_max"], 1, True)),
            "K_стU входов 1 / 2 / 3 / 4 (предел 1,3)": " / ".join(ru(x) for x in m["vswr_ports"]),
            "развязка, дБ (требование 17-20)": ru(m["iso_min"], 1),
            "потери с подводами, дБ: на 12,6 ГГц / наибольшие": "%s / %s" % (ru(m["loss_f0"]), ru(m["loss_max"])),
            "потери узла без прямых участков линий, дБ: на 12,6 ГГц / наибольшие": "%s / %s" % (ru(v["loss_node_f0"]), ru(v["loss_node_max"])),
            "прямой / связанный выход на 12,6 ГГц, дБ": "%s / %s" % (ru(m["s21_f0"]), ru(m["s31_f0"])),
            "полоса, где выполнено всё (разбаланс ±0,5), ГГц": ("%s-%s" % (ru(b05["f1"]), ru(b05["f2"]))) if b05 else "нет",
            "полоса, где выполнено всё при разбалансе ±1,0, ГГц": ("%s-%s" % (ru(b10["f1"]), ru(b10["f2"]))) if b10 else "нет",
            "минимум K_стU входа, ГГц (должен быть в полосе)": ru(m["vswr1_global_min_f"], 1),
            "наименьший зазор / проводник, мм": "%s / %s" % (ru(s["min_gap"], 3), ru(s["min_width"], 3)),
            "изготовление": MAKE[v["name"]],
        }
        rows.append(row)
    keys = list(rows[0])
    with open(RES / "mini_compare.csv", "w", encoding="utf-8-sig") as fh:
        fh.write(";".join(["показатель"] + [r["вариант"] for r in rows]) + "\n")
        for k in keys[1:]:
            fh.write(";".join([k] + [r[k] for r in rows]) + "\n")
    out = dict(rows=rows, variants={})
    for v in V:
        out["variants"][v["name"]] = dict(title=v["title"], params=v["params"], sizes=v["sizes"], snp=v["snp"],
                                          metrics={k: v["m"][k] for k in v["m"] if k not in ("roles",)}, roles=v["m"]["roles"],
                                          band_05=v["band_05"], band_10=v["band_10"], loss_node_f0=v["loss_node_f0"],
                                          loss_node_max=v["loss_node_max"], conv=v["conv"], sens=v["sens"])
    (RES / "mini_compare.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for k in keys:
        print("%-70s | %s" % (k, " | ".join(r[k] for r in rows)))


if __name__ == "__main__":
    main()
