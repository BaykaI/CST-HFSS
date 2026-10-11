# -*- coding: utf-8 -*-
"""Папка 05_Измерения: копия данных ВАЦ + сравнение с моделью CST (КСВН, |S11|), таблица и README.
python meas_cmp.py <пакет> <папка эксперимента> <res.npz модели> [полоса f1 f2]"""
import sys
import shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pkg, exp, mres = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
b1, b2 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (13.9, 14.7)
out = pkg / "05_Измерения"
raw = out / ("ВАЦ_" + exp.name.replace("Эксперимент_", ""))
raw.mkdir(parents=True, exist_ok=True)
for f in exp.iterdir():
    shutil.copy2(f, raw / f.name)

# измерение (Touchstone RI)
fm, sm = [], []
for line in open(exp / "S11_RI.s1p", encoding="utf-8", errors="replace"):
    if line[:1] in "!#" or not line.strip():
        continue
    a = line.split()
    fm.append(float(a[0]) / 1e9); sm.append(complex(float(a[1]), float(a[2])))
fm, sm = np.array(fm), np.array(sm)
r = np.load(mres)
fs, ss = r["f"], r["s11"]
vs = lambda s: (1 + np.abs(s)) / (1 - np.minimum(np.abs(s), 0.999))
vm, vmod = vs(sm), vs(ss)
vmod_i = np.interp(fm, fs, vmod)


def mins(f, v, win=9, prom=0.015):
    """Минимумы по сглаженной кривой (скользящее среднее), глубина провала >= prom с обеих сторон в окне +-0,25 ГГц."""
    k = np.ones(win) / win
    vs_ = np.convolve(np.pad(v, win // 2, mode="edge"), k, mode="valid") if len(v) > win else v
    res = []
    for i in range(1, len(vs_) - 1):
        if vs_[i] < vs_[i - 1] and vs_[i] <= vs_[i + 1] and vs_[i] < 1.3:
            l = vs_[(f >= f[i] - 0.25) & (f < f[i])]
            r_ = vs_[(f > f[i]) & (f <= f[i] + 0.25)]
            if len(l) and len(r_) and l.max() - vs_[i] >= prom and r_.max() - vs_[i] >= prom:
                if res and f[i] - res[-1][0] < 0.12:          # близкие — один минимум (берём меньший)
                    if vs_[i] < res[-1][1]:
                        res[-1] = (f[i], vs_[i])
                    continue
                res.append((f[i], vs_[i]))
    return res


fig, ax = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
for a in ax:
    a.axvspan(b1, b2, color="g", alpha=0.08, label="рабочая полоса %.1f–%.1f ГГц" % (b1, b2))
ax[0].plot(fm, vm, "k-", lw=1.6, label="измерение ВАЦ")
ax[0].plot(fs, vmod, "r--", lw=1.4, label="модель CST")
ax[0].set_xlim(fm[0], fm[-1]); ax[0].set_ylim(1, max(1.6, vm.max() * 1.05))
ax[0].set_ylabel("КСВН"); ax[0].grid(alpha=0.3); ax[0].legend()
for f0, v0 in mins(fm, vm):
    ax[0].annotate("%.2f ГГц\n%.3f" % (f0, v0), (f0, np.interp(f0, fm, vm)), xytext=(0, 26), textcoords="offset points",
                   ha="center", fontsize=8, bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.5),
                   arrowprops=dict(arrowstyle="-", lw=0.5))
ax[0].set_title("КСВН: измерение и модель")
ax[1].plot(fm, 20 * np.log10(np.abs(sm)), "k-", lw=1.6, label="измерение ВАЦ")
ax[1].plot(fs, 20 * np.log10(np.abs(ss)), "r--", lw=1.4, label="модель CST")
ax[1].set_ylabel("|S11|, дБ"); ax[1].set_xlabel("частота, ГГц"); ax[1].grid(alpha=0.3); ax[1].legend()
fig.tight_layout()
fig.savefig(out / "КСВН_измерение_и_модель.png", dpi=110)

sel = (fm >= b1) & (fm <= b2)
selm = (fs >= b1) & (fs <= b2)
rows = []
for f0 in (b1, (b1 + b2) / 2, b2):
    rows.append("  %6.2f ГГц   изм. %.3f   модель %.3f   разность %+.3f" %
                (f0, np.interp(f0, fm, vm), np.interp(f0, fs, vmod), np.interp(f0, fm, vm) - np.interp(f0, fs, vmod)))
mm, mo = mins(fm, vm), mins(fs[(fs >= fm[0]) & (fs <= fm[-1])], vmod[(fs >= fm[0]) & (fs <= fm[-1])])
txt = f"""СРАВНЕНИЕ ИЗМЕРЕНИЯ С МОДЕЛЬЮ — {exp.name}

Измерение: данные в папке {raw.name} (копия папки эксперимента без изменений; описание — Описание.txt).
Модель: проект 02_CST (расчёт CST, порт TE10 на входе прямоугольного волновода).

Рабочая полоса {b1:.1f}–{b2:.1f} ГГц:
  КСВН макс:   изм. {vm[sel].max():.3f}   модель {vmod[selm].max():.3f}
  КСВН средн.: изм. {vm[sel].mean():.3f}   модель {vmod[selm].mean():.3f}
  Расхождение КСВН в полосе: макс. {np.abs(vm[sel] - vmod_i[sel]).max():.3f}

Опорные точки:
""" + "\n".join(rows) + f"""

Минимумы КСВН (<1,3):
  измерение: {", ".join("%.2f ГГц (%.3f)" % x for x in mm) or "нет"}
  модель:    {", ".join("%.2f ГГц (%.3f)" % x for x in mo) or "нет"}
  В рабочей полосе: измерение — {", ".join("%.2f" % x[0] for x in mm if b1 <= x[0] <= b2) or "нет"}; модель — {", ".join("%.2f" % x[0] for x in mo if b1 <= x[0] <= b2) or "нет"}

Вне полосы: КСВН измерения выше {b2:.1f} ГГц: макс. {vm[fm > b2].max() if (fm > b2).any() else float('nan'):.3f}
  (модель {vmod[(fs > b2) & (fs <= fm[-1])].max() if ((fs > b2) & (fs <= fm[-1])).any() else float('nan'):.3f}).

Примечания:
- Плоскость калибровки — фланец волновода (калибровочный набор указан в Описание.txt); в модели порт на входе
  прямоугольного участка. Сравнивается модуль (КСВН, |S11|), фаза зависит от положения опорной плоскости.
- Импеданс системы прибора 1 Ом (волноводная нормировка) — модуль S11 от этого не зависит.

ФАЙЛЫ:
  КСВН_измерение_и_модель.png — графики
  {raw.name}\\ — исходные данные ВАЦ (s1p, csv, состояние прибора, скриншот)
"""
(out / "Сравнение.txt").write_text(txt, encoding="utf-8-sig")
print(txt)
