# -*- coding: utf-8 -*-
"""Длительность импульса → намагниченность → фаза (управление по вольт-секундам).
Основа — статическая характеристика Maxwell (гистерезис, LiZn-скобы, Lf 26): после сброса рабочий импульс N·I
переводит стержень в остаточное состояние m(N·I) (pulse_lizn26/Таблица_импульс_фаза.csv, там же фаза от N·I).
Динамика (её в Maxwell нет — расчёт был квазистатическим):
  * обмотка N витков, сопротивление цепи R (обмотка + ключ), импульс напряжения V длительностью T;
  * металлизация стержня (Cu 3 мкм по периметру 4·s на длине Lf) — короткозамкнутый виток R_s, его ток
    I_e = (dΦ/dt)/R_s размагничивает (правило Ленца);
  * феррит квазистатичен (собственное время перемагничивания ~ нс ≪ мкс): пока N·i − I_e больше порога F(m)
    (ампер-витки, которыми статически достигается состояние m), поток меняется; после импульса — стоит (память).
  Уравнения: V = R·i + N·dΦ/dt;  N·i − (dΦ/dt)/R_s = F(m)  →  dΦ/dt = (N·V/R − F)/(N²/R + 1/R_s),  Φ = A·4πMr·m.
Выход: pulse_time/Таблица_длительность_фаза.csv, Коды_5бит_длительность.csv, time.txt, FIG14_pulse_time.png."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import faraday_ka_build as F  # noqa: E402

ROOT = os.path.join(F.ROOT, "results_faraday_ka")
SRC = os.path.join(ROOT, "pulse_lizn26", "Таблица_импульс_фаза.csv")
OUT = os.path.join(ROOT, "pulse_time")
os.makedirs(OUT, exist_ok=True)
ru = lambda x, nd=1: ("%.*f" % (nd, x)).replace(".", ",")

s = 1.45e-3                 # сторона стержня, м
A = s * s                   # сечение, м²
Lf = 26e-3                  # длина ферритового участка (под обмоткой), м
BR = 0.22                   # 4πMr, Тл (m = 1 ↔ 2200 Гс)
RHO = 1.72e-8               # медь, Ом·м
T_MET = 3e-6                # металлизация, м
N = int(os.environ.get("FPS_N", "40"))
V = float(os.environ.get("FPS_V", "2.0"))          # амплитуда импульса, В
R_EXT = float(os.environ.get("FPS_REXT", "0.35"))  # ключ + выводы, Ом
D_WIRE = 0.1e-3             # ПЭВ-2 0,1
a_mean = 2 * (s / 2 + 0.05e-3 + 0.15e-3)           # сторона средней линии обмотки, м
R_COIL = RHO * N * 4 * a_mean / (np.pi * D_WIRE ** 2 / 4)
R = R_COIL + R_EXT
R_S = RHO * 4 * s / (Lf * T_MET)                    # короткозамкнутый виток металлизации


def load():
    rows = [l.strip().split(";") for l in open(SRC, encoding="utf-8-sig")][1:]
    num = lambda v: float(v.replace(",", "."))
    ni = np.array([num(r[0]) for r in rows]); m = np.array([num(r[4]) for r in rows])
    ph = np.array([[num(r[5]), num(r[6]), num(r[7])] for r in rows])
    return ni, m, ph


def simulate(T, ni, m_tab, dt=0.005e-6):
    """Состояние m после импульса V длительностью T из состояния после сброса; макс. ток в импульсе."""
    m0, m_end = m_tab[0], m_tab[-1]
    mF = m_tab[::-1]; FF = ni[::-1]                     # F(m): ампер-витки, дающие состояние m (m убывает с N·I)
    Fm = lambda mm: np.interp(mm, mF, FF)
    m, t, imax = m0, 0.0, 0.0
    while t < T - 1e-15:
        h = min(dt, T - t)
        dphi = (N * V / R - Fm(m)) / (N * N / R + 1 / R_S)     # Вб/с (модуль), ≥ 0
        dphi = max(dphi, 0.0) if m > m_end + 1e-6 else 0.0
        i = (V - N * dphi) / R
        imax = max(imax, i)
        m -= dphi * h / (A * BR)
        m = max(m, m_end)
        t += h
    return m, imax


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    FMT = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ","))
    ni, m_tab, ph = load()
    # фаза как функция m (по статической таблице; m убывает)
    phm = lambda mm, k: np.interp(-mm, -m_tab, ph[:, k])
    # время полного переключения
    Ts = np.arange(0, 80e-6, 0.25e-6)
    res = [simulate(T, ni, m_tab) for T in Ts]
    mm = np.array([r[0] for r in res]); im = np.array([r[1] for r in res])
    i_full = int(np.argmax(mm <= m_tab[-1] + 1e-3)) if (mm <= m_tab[-1] + 1e-3).any() else len(Ts) - 1
    T_full = Ts[i_full]
    # таблица с шагом 1 мкс до насыщения
    sel = [k for k, T in enumerate(Ts) if abs(T * 1e6 - round(T * 1e6)) < 1e-6 and T <= T_full + 2e-6]
    with open(os.path.join(OUT, "Таблица_длительность_фаза.csv"), "w", encoding="utf-8-sig") as fh:
        fh.write("T, мкс;V·T, мкВ·с;m;4πM, Гс;Δφ 32 ГГц, °;Δφ 34 ГГц, °;Δφ 36 ГГц, °;ток в импульсе макс, А\n")
        for k in sel:
            fh.write(";".join([ru(Ts[k] * 1e6, 0), ru(V * Ts[k] * 1e6, 0), ru(mm[k], 3), ru(mm[k] * 2200, 0)] +
                              [ru(phm(mm[k], j), 1) for j in range(3)] + [ru(im[k], 2)]) + "\n")
    # коды 5 бит на 34 ГГц: длительность и допуск (± пол-дискрета)
    p34 = np.array([phm(x, 1) for x in mm])
    lsb = 11.25
    lines = []
    with open(os.path.join(OUT, "Коды_5бит_длительность.csv"), "w", encoding="utf-8-sig") as fh:
        fh.write("код;Δφ 34 ГГц, °;T, мкс;допуск ±, мкс;Δφ 32 ГГц, °;Δφ 36 ГГц, °\n")
        dmin = 1e9
        for c in range(32):
            tg = -c * lsb
            T = np.interp(-tg, -p34, Ts)
            slope = abs(np.interp(T, Ts, np.gradient(p34, Ts)))        # °/с
            tol = lsb / 2 / max(slope, 1e-9)
            dmin = min(dmin, tol) if c > 0 else dmin
            mT = np.interp(T, Ts, mm)
            fh.write(";".join([str(c), ru(tg, 2), ru(T * 1e6, 2), ru(tol * 1e6, 2), ru(phm(mT, 0), 1), ru(phm(mT, 2), 1)]) + "\n")
    rate = abs(np.gradient(p34, Ts)).max() * 1e-6
    lines += ["Управление длительностью импульса (вольт-секунды). Расчёт: статическая характеристика Maxwell (гистерезис,",
              "LiZn-скобы, Lf 26 мм) + цепь питания + короткозамкнутый виток металлизации. Сначала сброс, затем импульс.",
              "N = %d вит. ПЭВ-2 0,1, R обмотки %s Ом + ключ %s Ом, V = %s В; металлизация Cu 3 мкм: R_s = %s мОм."
              % (N, ru(R_COIL, 2), ru(R_EXT, 2), ru(V, 1), ru(R_S * 1e3, 2)),
              "Полное переключение (m = +1,08 → −1,08): %s мкс (%s мкВ·с), ток в импульсе до %s А." % (
                  ru(T_full * 1e6, 1), ru(V * T_full * 1e6, 0), ru(im.max(), 2)),
              "Скорость набора фазы на 34 ГГц: до %s °/мкс; 5 бит: самый жёсткий допуск на длительность ±%s мкс." % (
                  ru(rate, 1), ru(dmin * 1e6, 2)),
              "Без металлизации (R_s → ∞) полное переключение было бы %s мкс: виток металлизации замедляет в %s раза." % (
                  ru(T_full * 1e6 / (1 + R / (N * N * R_S)), 1), ru(1 + R / (N * N * R_S), 2)),
              "Пересчёт на другие N и V: время ∝ N/V (при N·V/R ≫ 16 А·вит), т. е. задаётся вольт-секундами на виток."]
    open(os.path.join(OUT, "time.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    ax[0].plot(Ts * 1e6, mm * 2200, lw=2)
    ax[0].set_xlabel("длительность импульса T, мкс (V = %s В, N = %d)" % (ru(V, 1), N)); ax[0].set_ylabel("4πM после импульса, Гс")
    ax[0].set_title("Намагниченность от длительности импульса"); ax[0].grid(True, alpha=.4)
    for j, lab in enumerate(("32 ГГц", "34 ГГц", "36 ГГц")):
        ax[1].plot(Ts * 1e6, [phm(x, j) for x in mm], label=lab)
    ax[1].set_xlabel("длительность импульса T, мкс"); ax[1].set_ylabel("Δφ относительно состояния после сброса, °")
    ax[1].set_title("Фазовый сдвиг от длительности импульса"); ax[1].grid(True, alpha=.4); ax[1].legend(fontsize=8)
    for a in ax:
        a.set_xlim(0, T_full * 1e6 * 1.15)
        a.xaxis.set_major_formatter(FMT); a.yaxis.set_major_formatter(FMT)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "FIG14_pulse_time.png"), dpi=150)


if __name__ == "__main__":
    main()
