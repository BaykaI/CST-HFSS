# -*- coding: utf-8 -*-
"""Рисунки отчёта (русские подписи, десятичная запятая) по данным единого проекта:
U1 — напряжение и ток обмотки во времени; U2 — 4πM во времени для всех Tp; U3 — 4πM после импульса от Tp;
U4 — набег фазы 0…360° от Tp (32/34/36 ГГц); U5 — коды 5 бит → длительность импульса (34 ГГц)."""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

R = r"C:\Users\koste\HFSS\results_faraday_ka"
PD, U = os.path.join(R, "pulse_dyn"), os.path.join(R, "unified")
FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
K = 1e4 / (40 * 1.45e-3 ** 2)


def rd(fn):
    rows = list(csv.reader(open(os.path.join(PD, fn), encoding="utf-8")))
    out = {}
    for r in rows[1:]:
        out.setdefault(float(r[0]), []).append((float(r[1]), float(r[2])))
    return {k: np.array(sorted(v)) for k, v in out.items()}


def style(ax):
    ax.grid(True, alpha=.4)
    ax.xaxis.set_major_formatter(FMT); ax.yaxis.set_major_formatter(FMT)


def figs_maxwell():
    I = rd("Tok_obmotki_ot_vremeni.csv"); P = rd("Potokoscceplenie_obmotki_ot_vremeni.csv")
    tr, ts = 10.0, 6.0
    fig, ax = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    for tp in (6.0, 18.0, 30.0):
        t = np.linspace(0, 52, 1041)
        v = np.where(t < tr, -8, np.where(t < tr + ts, 0, np.where(t < tr + ts + tp, 2, 0)))
        ax[0].plot(t, v, label="Tp = %g мкс" % tp)
        ax[1].plot(I[tp][:, 0], I[tp][:, 1], "o-", ms=3, label="Tp = %g мкс" % tp)
    ax[0].set_ylabel("напряжение на обмотке, В"); ax[1].set_ylabel("ток обмотки, А"); ax[1].set_xlabel("время, мкс")
    ax[0].set_title("Сброс −8 В 10 мкс, пауза 6 мкс, рабочий импульс +2 В длительностью Tp")
    for a in ax:
        style(a); a.legend(fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(U, "U1_impuls_tok.png"), dpi=150); plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 5))
    for tp in sorted(P):
        ax.plot(P[tp][:, 0], P[tp][:, 1] * K, "o-", ms=3, label="Tp = %g мкс" % tp)
    ax.set_xlabel("время, мкс"); ax.set_ylabel("4πM, Гс"); ax.set_title("Намагниченность стержня во времени")
    style(ax); ax.legend(fontsize=9, ncol=3)
    fig.tight_layout(); fig.savefig(os.path.join(U, "U2_M_vo_vremeni.png"), dpi=150); plt.close(fig)
    d = json.load(open(os.path.join(PD, "maxwell_dyn.json")))
    tp = [0.0] + d["Tp_us"]; m = [d["M_reset_G"]] + d["M4pi_G"]
    ex = d.get("extrap", [])
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(tp, m, "o-", lw=2, label="расчёт Maxwell")
    if ex:
        ax.plot([tp[-1]] + [e["Tp_us"] for e in ex], [m[-1]] + [e["M4pi_G"] for e in ex], "s--", color="gray",
                label="продолжение до насыщения")
    for a, b in zip(tp, m):
        ax.annotate(("%.0f" % b).replace(".", ","), (a, b), (a + 0.6, b - 230), fontsize=9)
    ax.axhline(0, color="k", lw=.6)
    ax.set_xlabel("длительность рабочего импульса Tp, мкс"); ax.set_ylabel("4πM после импульса, Гс")
    ax.set_title("Намагниченность стержня после импульса (сброс −8 В, затем +2 В × Tp, 40 витков)")
    style(ax); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(U, "U3_M_ot_Tp.png"), dpi=150); plt.close(fig)


def figs_phase():
    d = json.load(open(os.path.join(U, "faza_ot_tp.json")))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for fr in ("32", "34", "36"):
        a = np.array(d["data"][fr]); a[0, 1] = 0.0
        x, y = [], []
        for i in range(len(a)):                     # разрыв линии при переходе через 360°
            if i and a[i, 1] < a[i - 1, 1] - 180:
                x.append(np.nan); y.append(np.nan)
            x.append(a[i, 0]); y.append(a[i, 1])
        ax.plot(x, y, "o-", ms=4, label="%s ГГц" % fr)
    ax.axvline(d["TZ"], color="gray", lw=.8, ls=":")
    ax.axvspan(30, 42, color="gray", alpha=.12)
    ax.text(30.4, 345, "4πM продолжена", fontsize=8, color="gray")
    ax.text(d["TZ"] + 0.3, 20, "4πM = 0", fontsize=9, color="gray")
    ax.set_ylim(0, 360); ax.set_yticks(range(0, 361, 45))
    ax.set_xlabel("длительность рабочего импульса Tp, мкс"); ax.set_ylabel("набег фазы, °")
    ax.set_title("Набег фазы круговой волны относительно состояния после сброса")
    style(ax); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(U, "U4_faza_ot_Tp.png"), dpi=150); plt.close(fig)


if __name__ == "__main__":
    import sys
    if "phase" in sys.argv:
        figs_phase()
    else:
        figs_maxwell()
    print("ok")
