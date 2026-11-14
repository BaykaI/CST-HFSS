# -*- coding: utf-8 -*-
"""Итоговые графики анализа CST (серия R_, плотная частотная сетка) -> report5\\*.png + таблица.md"""
import json
import shutil
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUNS = Path(r"C:\WORK\diel\cst\runs4")
OUT = Path(r"C:\WORK\diel\cst\report5")
OUT.mkdir(exist_ok=True)


def L(t):
    d = RUNS / ("R_" + t)
    m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    r = np.load(d / "res.npz")
    m["f"], m["Sc"] = r["f"], r["Sc"]
    if (d / "eps.npz").exists():
        m["e"] = np.load(d / "eps.npz")["eps_it"]
    return m


def err(m):
    e, P = m["e"], m["params"]
    return 100 * (e.real / P["eps"] - 1), 1e3 * (-e.imag / e.real - P["tand"])


def stat(m):
    de, dt = err(m)
    n = len(de)
    s = slice(n // 20, n - n // 20)
    return np.median(de[s]), np.abs(de[s]).max(), np.median(dt[s]), np.abs(dt[s]).max()


plt.rcParams.update({"font.size": 10})

# 1. Стык: ошибка tgδ от щели для вариантов торца
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
opts = [("Плоский торец, бобышка □35", ["n_e27", "gU002", "gU005", "gU010", "gU020", "gU050"], [0, 2, 5, 10, 20, 50]),
        ("Плоский торец, бобышка ~24 (v5: 26×18)", ["S24_g000", "S24_g002", "S24_g005", "S24_g010"], [0, 2, 5, 10]),
        ("Поясок + занижение 0,03", ["gL000", "gL002", "gL005", "gL010", "gL020", "gL050"], [0, 2, 5, 10, 20, 50]),
        ("Поясок + занижение 0,08", ["gL000", "gL002_r80", "gL005_r80"], [0, 2, 5]),
        ("Поясок + занижение 0,2", ["gL000", "gL005_r200", "gL010_r200"], [0, 5, 10])]
for lab, tags, g in opts:
    st = [stat(L(t)) for t in tags]
    ax[0].plot(g, [s[2] for s in st], "o-", label=lab)
    ax[1].plot(g, [s[3] for s in st], "o-", label=lab)
ax[0].set_title("Медиана ошибки tgδ по полосе")
ax[1].set_title("Пик ошибки tgδ (узкие резонансы)")
for a_ in ax:
    a_.set_xlabel("щель в каждом стыке, мкм")
    a_.set_ylabel("ΔtgΔ ×10³ (tgδ образца 8×10⁻³)")
    a_.grid(alpha=0.3)
    a_.legend(fontsize=8)
ax[1].set_yscale("symlog", linthresh=0.5)
fig.suptitle("Стык пластина–порт: ε′ = 2,7, tgδ = 0,008 (CST FD, кластер)")
fig.tight_layout()
fig.savefig(OUT / "01_стык_варианты.png", dpi=130)
plt.close(fig)


def curves(ax2, tags, labs, title):
    for t, lb in zip(tags, labs):
        m = L(t)
        de, dt = err(m)
        ax2[0].plot(m["f"], de, lw=1.3, label=lb)
        ax2[1].plot(m["f"], dt, lw=1.3, label=lb)
    ax2[0].set_title(title)
    ax2[0].set_ylabel("ошибка ε′, %")
    ax2[1].set_ylabel("ошибка tgδ ×10³")
    for a_ in ax2:
        a_.grid(alpha=0.3)
        a_.set_xlabel("f, ГГц")
        a_.legend(fontsize=8)


fig, ax = plt.subplots(2, 3, figsize=(16, 8.4))
curves(ax[:, 0], ["n_e27", "dx025", "dx050", "dx100"], ["0", "x 0,025", "x 0,05", "x 0,10"], "Смещение пластины по x (TE20 у 14,4 ГГц)")
curves(ax[:, 1], ["n_e27", "dy050", "dy100", "dy050_e98"], ["0", "y 0,05", "y 0,10", "y 0,05, ε 9,8"], "Смещение пластины по y")
curves(ax[:, 2], ["z000", "n_e27", "z015", "zin05", "zin3"], ["у порта 1", "посередине", "у порта 2", "в порт 0,5", "в порт 3"],
       "Положение образца (метод S21S12−S11S22)")
fig.suptitle("Смещения пластины и положение образца: ε′ = 2,7, tgδ = 0,008")
fig.tight_layout()
fig.savefig(OUT / "02_смещения_положение.png", dpi=130)
plt.close(fig)

fig, ax = plt.subplots(2, 2, figsize=(12, 8.4))
curves(ax[:, 0], ["n_e27", "gb005", "gb010", "gb020"], ["0", "5 мкм", "10 мкм", "20 мкм"], "Зазор образца по b, ε′ = 2,7 (без поправки)")
curves(ax[:, 1], ["n_e98", "gb003_e98", "gb010_e98", "gb010_e98_sym"], ["0", "3 мкм сверху", "10 мкм сверху", "10 мкм поровну"],
       "Зазор по b, ε′ = 9,8: запертые моды при одностороннем зазоре")
ax[1, 1].set_yscale("symlog", linthresh=1)
fig.tight_layout()
fig.savefig(OUT / "03_зазор_b.png", dpi=130)
plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
for t, lb in (("n_e27", "PEC"), ("s1e7", "σ = 1·10⁷ См/м"), ("s5e6", "σ = 5·10⁶ См/м")):
    m = L(t)
    de, dt = err(m)
    ax[0].plot(m["f"], 8 + dt, lw=1.3, label=lb + ", без поправки")
for t, lb in (("n_empty", "PEC"), ("s1e7e", "σ = 1·10⁷"), ("s5e6e", "σ = 5·10⁶")):
    m = L(t)
    ax[1].plot(m["f"], -20 * np.log10(np.abs(m["Sc"][:, 1, 0])) * 1000, lw=1.3, label=lb)
ax[0].axhline(8, color="k", lw=0.8, ls="--")
ax[0].set_ylabel("tgδ ×10³ (истинное 8)")
ax[1].set_ylabel("потери пустой пластины 15 мм, мдБ")
for a_ in ax:
    a_.grid(alpha=0.3)
    a_.set_xlabel("f, ГГц")
    a_.legend(fontsize=8)
fig.suptitle("Потери стенок пластины (ЭЭО AlSi10Mg): поправка по пустой пластине убирает смещение до ±0,01×10⁻³")
fig.tight_layout()
fig.savefig(OUT / "04_стенки.png", dpi=130)
plt.close(fig)

src = Path(r"C:\WORK\diel\cst\report4\таблица.md")
if src.exists():
    shutil.copy2(src, OUT / "таблица_всех_вариантов.md")
print("ok")

# 5. Реальная геометрия v5 (бобышка 26x18, полость 8 мм вокруг) - PEC против алюминия (σ = 2e7)
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
for t, lb, st_ in (("v5_g002", "бобышка 26×18, PEC, щель 2 мкм", "--"), ("v5L_g000", "бобышка 26×18, Al, без щели", "-"),
                   ("v5L_g002", "бобышка 26×18, Al, щель 2 мкм", "-"), ("v5L_g005", "бобышка 26×18, Al, щель 5 мкм", "-"),
                   ("b35L_g002", "бобышка □35, Al, щель 2 мкм", ":"), ("flatL_g002", "плоский торец, Al, щель 2 мкм", ":")):
    m = L(t)
    de, dt = err(m)
    ax[0].plot(m["f"], dt, st_, lw=1.3, label=lb)
    ax[1].plot(m["f"], 1e3 * (1 - np.abs(m["Sc"][:, 0, 0]) ** 2 - np.abs(m["Sc"][:, 1, 0]) ** 2), st_, lw=1.3, label=lb)
ax[0].set_ylim(-1, 3)
ax[0].set_ylabel("ошибка tgδ ×10³ (без поправки на стенки)")
ax[1].set_ylabel("1−|S11|²−|S21|², ×10⁻³")
ax[1].set_yscale("log")
for a_ in ax:
    a_.grid(alpha=0.3)
    a_.set_xlabel("f, ГГц")
    a_.legend(fontsize=8)
fig.suptitle("Стык в реальной геометрии v5: резонансы щели с идеальными стенками (PEC) гасятся потерями алюминия")
fig.tight_layout()
fig.savefig(OUT / "05_стык_v5_PEC_и_алюминий.png", dpi=130)
plt.close(fig)
print("ok5")
