# -*- coding: utf-8 -*-
"""Рисунки для моста Ланге: топология (вид сверху) и графики S-параметров с требованиями."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

import langelib as ll
import langemetrics as lm

FIG = ll.ROOT / "fig"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.formatter.use_locale": False})
CA, CB, CJ = "#c8762b", "#2b6fc8", "#444444"


def ru(x, nd=2):
    return ("%.*f" % (nd, x)).replace(".", ",")


def _comma(ax, xnd=1, ynd=None):
    from matplotlib.ticker import FuncFormatter
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: ("%g" % round(v, 6)).replace(".", ",")))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: ("%g" % round(v, 6)).replace(".", ",")))


def draw_layout(P, path=None, title=None, zoom=None, ax=None):
    """Вид сверху по тем же выражениям, из которых строится модель CST."""
    P = ll.full_params(P)
    ns = ll.evaluate(P)
    lay = ll.layout(P)
    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(11, 6.2))

    def put(sh, color, z=2, alpha=1.0, top=False):
        sh = ll.numeric(sh, ns)
        if sh[0] == "rect":
            _, x0, x1, y0, y1, z0, z1 = sh
            if z1 < 0 and color not in ("white",):          # обратная сторона: штриховкой
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=color, hatch="////", lw=0.8, zorder=6))
            elif z0 > ns["tcu"] * 0.9 and z1 > ns["tcu"] * 1.5 and color != "white" and top:
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=CJ, ec="k", lw=0.6, alpha=0.55, zorder=7))
            else:
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=color, ec="none", zorder=z, alpha=alpha))
        elif sh[0] == "poly":
            ax.add_patch(Polygon(sh[1], closed=True, fc=color, ec="none", zorder=z, alpha=alpha))
        else:
            _, xc, yc, r, z0, z1 = sh
            ax.add_patch(Circle((xc, yc), r, fc="white", ec="k", lw=0.7, zorder=8))

    ax.add_patch(Rectangle((-ns["X_b"], -ns["Y_b"]), 2 * ns["X_b"], 2 * ns["Y_b"], fc="#e9f1e6", ec="#7a9a70", lw=1.0, zorder=0))
    for sh in lay["gwin"]:
        s2 = ll.numeric(sh, ns)
        ax.add_patch(Rectangle((s2[1], s2[3]), s2[2] - s2[1], s2[4] - s2[3], fc="none", ec="#7a9a70", ls="--", lw=1.0, zorder=5))
    for sh in lay["A"]["tracks"]:
        put(sh, CA)
    for sh in lay["B"]["tracks"]:
        put(sh, CB)
    for sh in lay["A"]["keep"] + lay["B"]["keep"]:
        put(sh, "#e9f1e6", z=3)
    # вырез относится только к своему проводнику: участки пальцев другого проводника внутри выреза вернуть
    for own_c, oth, col in (("A", "B", CB), ("B", "A", CA)):
        for kp_ in lay[own_c]["keep"]:
            k2 = ll.numeric(kp_, ns)
            if zoom is not None and (k2[2] < zoom[0] or k2[1] > zoom[1] or k2[4] < zoom[2] or k2[3] > zoom[3]):
                continue
            if zoom is not None:
                k2 = (k2[0], max(k2[1], zoom[0]), min(k2[2], zoom[1]), max(k2[3], zoom[2]), min(k2[4], zoom[3]), k2[5], k2[6])
            for tr in lay[oth]["tracks"]:
                t2 = ll.numeric(tr, ns)
                clip = Rectangle((k2[1], k2[3]), k2[2] - k2[1], k2[4] - k2[3], transform=ax.transData)
                if t2[0] == "rect":
                    pt = Rectangle((t2[1], t2[3]), t2[2] - t2[1], t2[4] - t2[3], fc=col, ec="none", zorder=3.5)
                else:
                    pt = Polygon(t2[1], closed=True, fc=col, ec="none", zorder=3.5)
                ax.add_patch(pt)
                pt.set_clip_path(clip)
    for c, col in (("A", CA), ("B", CB)):
        for sh in lay[c]["add"]:
            s2 = ll.numeric(sh, ns)
            is_top = s2[0] == "rect" and s2[5] > ns["tcu"] * 0.4 and s2[6] > ns["tcu"] * 1.5
            put(sh, col, z=4, top=is_top)
    for sh in lay["body"]:
        s2 = ll.numeric(sh, ns)
        ax.add_patch(Rectangle((s2[1], s2[3]), s2[2] - s2[1], s2[4] - s2[3], fc="none", ec="k", lw=0.8, ls=":", zorder=9))
    if P["mask"]:
        mx, my = ns["L"] / 2 + ns["mxo"], ns["y_1"] + ns["w_e"] / 2 + ns["myo"]
        ax.add_patch(Rectangle((-mx, -my), 2 * mx, 2 * my, fc="#1b6e2e", ec="none", alpha=0.25, zorder=10))
    if zoom is None:
        lab = [(1, "вход", -1, 1), (2, "прямой", 1, 1), (3, "связанный", -1, -1), (4, "развязанный", 1, -1)]
        for n, t, sx, sy in lab:
            if P["feed"] == "div":
                ax.annotate("%d  %s" % (n, t), (sx * ns["X_b"], sy * ns["y_fc"]), xytext=(8 * sx, 0), textcoords="offset points",
                            ha="left" if sx > 0 else "right", va="center", fontsize=10)
            else:
                ax.annotate("%d  %s" % (n, t), (sx * ns["x_fc"], sy * ns["Y_b"]), xytext=(0, 9 * sy), textcoords="offset points",
                            ha="center", va="bottom" if sy > 0 else "top", fontsize=10)
        if P["feed"] == "div":
            ax.set_xlim(-ns["X_b"] - 2.6, ns["X_b"] + 2.6)
            ax.set_ylim(-ns["Y_b"] - 0.3, ns["Y_b"] + 0.3)
        else:
            ax.set_xlim(-ns["X_b"] - 0.3, ns["X_b"] + 0.3)
            ax.set_ylim(-ns["Y_b"] - 0.9, ns["Y_b"] + 0.9)
    else:
        ax.set_xlim(zoom[0], zoom[1])
        ax.set_ylim(zoom[2], zoom[3])
    ax.set_aspect("equal")
    ax.set_xlabel("x, мм")
    ax.set_ylabel("y, мм")
    _comma(ax)
    if title:
        ax.set_title(title, fontsize=11)
    if own and path:
        fig.tight_layout()
        fig.savefig(path, dpi=170)
        plt.close(fig)
    return ax


def plot_sparams(f, S, path, title="", req=lm.REQ, extra=None):
    """Четыре панели: S-параметры, разбаланс, разность фаз, K_стU. Полоса закрашена, требования линиями.
    extra: список (подпись, f, S) для наложения других расчётов штрихами."""
    c = lm.curves(f, S)
    m = lm.metrics(f, S, req)
    fig, axs = plt.subplots(2, 2, figsize=(12.5, 8.6))
    for ax in axs.flat:
        ax.axvspan(req["f1"], req["f2"], color="#fff1b8", alpha=0.75, zorder=0, lw=0)
        ax.grid(True, color="#cccccc", lw=0.5)
        ax.set_xlim(f[0], f[-1])
        ax.set_xlabel("Частота, ГГц")
        _comma(ax)
    ax = axs[0, 0]
    ax.plot(f, c["s21"], color="#1f77b4", lw=1.8, label="прямой выход, |S₂₁|")
    ax.plot(f, c["s31"], color="#d62728", lw=1.8, label="связанный выход, |S₃₁|")
    ax.plot(f, c["s11"], color="#2ca02c", lw=1.4, label="отражение, |S₁₁|")
    ax.plot(f, c["s41"], color="#7f7f7f", lw=1.4, label="развязанный порт, |S₄₁|")
    ax.axhline(-3.01, color="k", ls=":", lw=0.9)
    ax.axhline(-17.7, color="#2ca02c", ls="--", lw=0.9)
    ax.set_ylim(-55, 0)
    ax.set_ylabel("дБ")
    ax.text(f[0] + 0.1, -2.2, "деление пополам, -3,01 дБ", fontsize=8.5, va="bottom")
    ax.text(f[0] + 0.1, -17.2, "предел отражения и развязки, -17,7 дБ", fontsize=8.5, va="bottom", color="#2ca02c")
    ax.legend(loc="lower center", fontsize=8.5, framealpha=0.95, ncol=2)
    ax.set_title("Коэффициенты передачи и отражения", fontsize=10.5)
    ax = axs[0, 1]
    ax.plot(f, c["imb"], color="#8c2bc8", lw=1.8)
    for v in (-req["imb"], req["imb"]):
        ax.axhline(v, color="r", ls="--", lw=1.0)
    ax.axhline(0, color="k", lw=0.6)
    ax.set_ylim(-2, 2)
    ax.set_ylabel("|S₃₁| - |S₂₁|, дБ")
    ax.set_title("Разбаланс амплитуд: в полосе от %s до %s дБ, предел ±0,5 дБ"
                 % (ru(m["imb_min"]).replace("-", "-"), ("%+.2f" % m["imb_max"]).replace(".", ",")), fontsize=10.5)
    ax = axs[1, 0]
    ax.plot(f, c["dph"] + 90, color="#c8762b", lw=1.8)
    for v in (90 - req["dph"], 90 + req["dph"]):
        ax.axhline(v, color="r", ls="--", lw=1.0)
    ax.axhline(90, color="k", lw=0.6)
    ax.set_ylim(75, 105)
    ax.set_ylabel("arg S₃₁ - arg S₂₁, градусы")
    ax.set_title("Разность фаз выходов: в полосе от %s до %s°, предел 90 ± 5°"
                 % (ru(90 + m["dph_min"], 1), ru(90 + m["dph_max"], 1)), fontsize=10.5)
    ax = axs[1, 1]
    cols = ["#2ca02c", "#1f77b4", "#d62728", "#7f7f7f"]
    names = ["вход (порт 1)", "прямой (порт 2)", "связанный (порт 3)", "развязанный (порт 4)"]
    for i in range(4):
        ax.plot(f, c["vswr"][:, i], color=cols[i], lw=1.5, label=names[i])
    ax.axhline(req["vswr"], color="r", ls="--", lw=1.0)
    ax.set_ylim(1.0, 2.0)
    ax.set_ylabel("K_стU")
    ax.legend(loc="upper center", fontsize=8.5, ncol=2, framealpha=0.95)
    ax.set_title("K_стU входов: в полосе не больше %s, предел 1,3" % ru(m["vswr_max"]), fontsize=10.5)
    if extra:
        for lab, f2, S2 in extra:
            c2 = lm.curves(f2, S2)
            axs[0, 0].plot(f2, c2["s21"], color="#1f77b4", lw=1.0, ls="--")
            axs[0, 0].plot(f2, c2["s31"], color="#d62728", lw=1.0, ls="--")
            axs[0, 0].plot(f2, c2["s11"], color="#2ca02c", lw=1.0, ls="--")
            axs[0, 0].plot(f2, c2["s41"], color="#7f7f7f", lw=1.0, ls="--")
            axs[0, 1].plot(f2, c2["imb"], color="#8c2bc8", lw=1.0, ls="--", label=lab)
            axs[1, 0].plot(f2, c2["dph"] + 90, color="#c8762b", lw=1.0, ls="--", label=lab)
            axs[1, 1].plot(f2, c2["vmax"], color="k", lw=1.0, ls="--", label=lab + ", худший порт")
        axs[0, 1].plot([], [], color="#8c2bc8", lw=1.8, label="основной расчёт")
        axs[0, 1].legend(fontsize=8.5, loc="lower center")
        axs[1, 1].legend(loc="upper center", fontsize=8.5, ncol=2, framealpha=0.95)
    if title:
        fig.suptitle(title, fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96) if title else None)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return m


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1].endswith(".s4p"):
        f, S = lm.read_snp(sys.argv[1])
        out = FIG / (Path(sys.argv[1]).stem + ".png")
        plot_sparams(f, S, out, title=sys.argv[2] if len(sys.argv) > 2 else "")
        print(out)
    else:
        P = json.loads(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else {}
        out = FIG / (sys.argv[2] if len(sys.argv) > 2 else "layout_test.png")
        e, w, info = ll.check_geometry(ll.full_params(P))
        print("ошибки:", e, "замечания:", w)
        print(json.dumps(info, indent=1))
        draw_layout(P, out, title="Топология моста (проверка)")
        ns = ll.evaluate(ll.full_params(P))
        draw_layout(P, str(out).replace(".png", "_zoom.png"), zoom=(-ns["x_bo"] - 0.3, -ns["L"] / 2 + 0.6, -1.6, 1.6))
        print(out)
