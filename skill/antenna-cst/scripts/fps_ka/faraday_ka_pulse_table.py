# -*- coding: utf-8 -*-
"""Таблица соответствия «рабочий импульс ↔ фаза» и дискрет управления.
Вход: results_faraday_ka/pulse_stair/ — Mz_NI<k>.txt (Maxwell, лестница импульсов после одного сброса) и
hfss_NI<k>.json (HFSS, фаза для каждого уровня). Проверка: точки 4/8/12 А·вит из подробного расчёта pulse/.
Фаза отсчитывается от состояния после сброса (N·I = 0) — это «ноль» фазовращателя при управлении.
Выход: pulse_stair/Таблица_импульс_фаза.csv, Дискреты_5бит.csv, Дискреты_6бит.csv, discrete.txt, FIG12_pulse_table.png."""
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import faraday_ka_build as F  # noqa: E402
import faraday_ka_post as PP  # noqa: E402
from faraday_ka_pulse_hfss import smat  # noqa: E402

P = F.P
ROOT = os.path.join(F.ROOT, "results_faraday_ka")
D = os.path.join(ROOT, os.environ.get("FPS_POUT", "pulse_stair"))
FIG = os.environ.get("FPS_FIG", "FIG12_pulse_table.png")
TURNS = (20, 40, 60)                   # варианты числа витков для пересчёта в ток
ru = lambda x, nd=1: ("%.*f" % (nd, x)).replace(".", ",")


def load():
    rows = []
    for fn in glob.glob(os.path.join(D, "hfss_NI*.json")):
        d = json.load(open(fn)); f, S = smat(d)
        rows.append((d["NI"], f, np.unwrap(np.angle(PP.cp(S)["T_RR"])), abs(PP.cp(S)["T_RR"]), np.mean(d["profile_M4pi"])))
    rows.sort(key=lambda r: r[0])
    return rows


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
    rows = load()
    f = rows[0][1]
    ni = np.array([r[0] for r in rows]); m = np.array([r[4] for r in rows]) / P["M4pi"]
    ph0 = rows[0][2]
    dphi = np.array([np.degrees(r[2] - ph0) for r in rows])               # [уровень, частота]
    il = np.array([-20 * np.log10(r[3]) for r in rows])
    ifr = [int(np.argmin(abs(f - x))) for x in (P["f1"], P["f0"], P["f2"])]
    i0 = ifr[1]
    for k in range(1, len(ni)):                                            # без скачков на 360° по уровням
        dphi[k] -= 360 * np.round((dphi[k] - dphi[k - 1]) / 360)
    # проверка по подробному расчёту
    chk = []
    pf = os.path.join(ROOT, "pulse", "pulse_summary.json")
    if os.path.exists(pf):
        ref = json.load(open(pf))
        for k in ("4", "8", "12"):
            if k in ref and float(k) in ni:
                chk.append("N·I = %s: 4πM подробный расчёт %s Гс, лестница %s Гс" % (
                    k, ru(ref[k]["M4pi_mean"], 0), ru(m[list(ni).index(float(k))] * P["M4pi"], 0)))
    # прямая таблица
    with open(os.path.join(D, "Таблица_импульс_фаза.csv"), "w", encoding="utf-8-sig") as fh:
        fh.write("N·I, А·вит;" + ";".join("I при %d вит., мА" % n for n in TURNS) +
                 ";m;Δφ 32 ГГц, °;Δφ 34 ГГц, °;Δφ 36 ГГц, °;потери 34 ГГц, дБ\n")
        for k in range(len(ni)):
            fh.write(";".join([ru(ni[k], 1)] + [ru(ni[k] / n * 1000, 0) for n in TURNS] + [ru(m[k], 3)] +
                              [ru(dphi[k, i], 1) for i in ifr] + [ru(il[k, i0], 2)]) + "\n")
    # обратная таблица: дискреты фазы → требуемый импульс (интерполяция по монотонной кривой на 34 ГГц)
    rng = -dphi[-1, i0]
    slope = np.gradient(-dphi[:, i0], ni)
    lines = ["Импульсное управление ФВ Фарадея, 34 ГГц. Ноль фазы — состояние после сброса (N·I = 0).",
             "Диапазон фазы после сброса: 0…−%s° (рабочий импульс 0…%s А·вит)." % (ru(rng), ru(ni[-1], 0)),
             "Крутизна dφ/d(N·I): максимум %s °/А·вит (при %s А·вит), у краёв < 5 °/А·вит." % (ru(slope.max()), ru(ni[np.argmax(slope)], 1))]
    lines += chk
    for bits in (4, 5, 6):
        lsb = 360 / 2 ** bits
        tgt = np.arange(0, 360, lsb)
        ok = tgt <= rng + 1e-9
        need = np.interp(tgt[ok], -dphi[:, i0], ni)
        dni = []                                                        # допуск на импульс: ± пол-дискрета
        for t in tgt[ok]:
            s_ = np.interp(t, -dphi[:, i0], slope)
            dni.append(lsb / 2 / max(s_, 1e-6))
        with open(os.path.join(D, "Дискреты_%dбит.csv" % bits), "w", encoding="utf-8-sig") as fh:
            fh.write("код;Δφ, °;N·I, А·вит;допуск ±, А·вит;" + ";".join("I при %d вит., мА" % n for n in TURNS) +
                     ";Δφ 32 ГГц, °;Δφ 36 ГГц, °\n")
            for c, (t, n_, d_) in enumerate(zip(tgt[ok], need, dni)):
                p32 = np.interp(n_, ni, dphi[:, ifr[0]]); p36 = np.interp(n_, ni, dphi[:, ifr[2]])
                fh.write(";".join([str(c), ru(-t, 2), ru(n_, 2), ru(d_, 2)] + [ru(n_ / n * 1000, 0) for n in TURNS] +
                                  [ru(p32, 1), ru(p36, 1)]) + "\n")
        lines.append("%d бит (шаг %s°): достижимо %d из %d кодов; самый жёсткий допуск на импульс ±%s А·вит (±%s мА при 40 вит.)"
                     % (bits, ru(lsb, 2), ok.sum(), len(tgt), ru(min(dni), 2), ru(min(dni) / 40 * 1000, 1)))
    open(os.path.join(D, "discrete.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    # рисунок
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
    for i, lab in zip(ifr, ("32 ГГц", "34 ГГц", "36 ГГц")):
        ax[0].plot(ni, dphi[:, i], "o-" if i == i0 else "-", ms=3, label=lab)
    ax[0].set_xlabel("рабочий импульс N·I, А·вит"); ax[0].set_ylabel("Δφ относительно состояния после сброса, °")
    ax[0].set_title("Фаза от импульса"); ax[0].grid(True, alpha=.4); ax[0].legend(fontsize=8)
    ax[1].plot(ni, slope, "o-", ms=3)
    ax[1].set_xlabel("N·I, А·вит"); ax[1].set_ylabel("dφ/d(N·I), °/А·вит"); ax[1].set_title("Крутизна управления (34 ГГц)")
    ax[1].grid(True, alpha=.4)
    lsb = 360 / 32; tgt = np.arange(0, min(rng, 360 - lsb) + 1e-9, lsb); need = np.interp(tgt, -dphi[:, i0], ni)
    ax[2].step(need, -tgt, where="post", label="5 бит, шаг 11,25°")
    ax[2].plot(ni, dphi[:, i0], "-", color="gray", lw=1, label="характеристика 34 ГГц")
    ax[2].set_xlabel("N·I, А·вит"); ax[2].set_ylabel("Δφ, °"); ax[2].set_title("Дискреты фазы → импульс")
    ax[2].grid(True, alpha=.4); ax[2].legend(fontsize=8)
    for a in ax:
        a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, FIG), dpi=150)


if __name__ == "__main__":
    main()
