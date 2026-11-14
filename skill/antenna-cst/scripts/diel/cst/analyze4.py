# -*- coding: utf-8 -*-
"""Сводка серии CST v4 (runs4): таблица, графики, выводы -> C:\\WORK\\diel\\cst\\report4\\"""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, r"C:\WORK\diel\dielectric-waveguide")
import nrw_waveguide as nw  # noqa: E402

RUNS = Path(r"C:\WORK\diel\cst\runs4")
OUT = Path(r"C:\WORK\diel\cst\report4")
OUT.mkdir(exist_ok=True)


def load(tag):
    d = RUNS / tag
    if not (d / "metrics.json").exists():
        return None
    m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    r = np.load(d / "res.npz")
    m["_f"], m["_Sc"] = r["f"], r["Sc"]
    if (d / "eps.npz").exists():
        e = np.load(d / "eps.npz")
        m["_eps"] = e["eps_it"]
    return m


M = {d.name[2:]: load(d.name) for d in sorted(RUNS.iterdir()) if d.is_dir() and d.name.startswith("R_")}
M = {k: v for k, v in M.items() if v}
sys.path.insert(0, r"C:\WORK\diel\cst")
import celllib2 as c2  # noqa: E402
for m in M.values():                       # оценка положения образца - уточнённым методом (наклон фазы)
    if m["params"]["smp"] > 0:
        m["L1_est_mm"] = c2.positions(m["_f"], m["_Sc"], None, m["params"])[0]
ref = M.get("n_e27")

# ------------------------------------------------ поправка на стенки по пустой пластине
for lossy, empty in (("s1e7", "s1e7e"), ("s5e6", "s5e6e")):
    if lossy in M and empty in M:
        m, e = M[lossy], M[empty]
        P = m["params"]
        f = m["_f"] * 1e9
        corr = nw.wall_loss_correction(f, P["a"] * 1e-3, P["Ls"] * 1e-3, m["_eps"], e["_Sc"], P["Li"] * 1e-3)
        n = len(f)
        sel = slice(n // 20, -n // 20)
        m["err_tand_wallcorr"] = float(np.median((-corr.imag / corr.real)[sel]) - P["tand"])
        m["empty_loss_dB"] = float(-20 * np.log10(np.abs(e["_Sc"][:, 1, 0])).mean())

# ------------------------------------------------ таблица
ORDER = [("Номинал", ["n_empty", "n_e27", "n_e98", "n_e40", "n_e27_fine", "L5"]),
         ("Щель в стыках, плоский торец", ["gU005", "gU010", "gU020", "gU050", "gU020e"]),
         ("Щель в стыках, поясок + занижение 0,03", ["gL000", "gL010", "gL020", "gL050"]),
         ("Щель по пояску: глубина занижения вне пояска", ["gU002", "gL002", "gL005", "gL005_r10", "gL005_r200",
                                                         "gL010_r10", "gL010", "gL010_r200", "gL010_w3", "gL020_r10"]),
         ("Перекос стыка 1 (клин)", ["tilt010", "tilt020", "tilt050", "tilt050_e98", "tilt050e"]),
         ("Смещение пластины", ["dx020", "dx025", "dx050", "dx100", "dy050", "dy100", "dy100e", "dx050_e98", "dy050_e98"]),
         ("Зазор образца по b", ["gb005", "gb010", "gb020", "gb010_e98"]),
         ("Положение образца", ["z000", "z015", "zin05", "zin3"]),
         ("Потери стенок пластины", ["s1e7", "s1e7e", "s5e6", "s5e6e"])]
DESC = {"n_empty": "пустая пластина", "n_e27": "ε 2,7, tgδ 0,008", "n_e98": "ε 9,8, tgδ 0,001",
        "n_e40": "ε 4,0, tgδ 0,03", "n_e27_fine": "ε 2,7, мелкая сетка", "L5": "образец 5 мм в пластине 15",
        "gU002": "2 мкм, плоский торец", "gL002": "2 мкм, занижение 0,03", "gL005": "5 мкм, занижение 0,03",
        "gL005_r10": "5 мкм, занижение 0,01", "gL005_r200": "5 мкм, занижение 0,2", "gL010_r10": "10 мкм, занижение 0,01",
        "gL010_r200": "10 мкм, занижение 0,2", "gL010_w3": "10 мкм, поясок 3 мм", "gL020_r10": "20 мкм, занижение 0,01",
        "dx020": "x 0,02", "dx025": "x 0,025", "dx050_e98": "x 0,05, ε 9,8", "dy050_e98": "y 0,05, ε 9,8",
        "gU005": "5 мкм", "gU010": "10 мкм", "gU020": "20 мкм", "gU050": "50 мкм", "gU020e": "20 мкм, пустая",
        "gL000": "контакт по пояску", "gL010": "10 мкм", "gL020": "20 мкм", "gL050": "50 мкм",
        "tilt010": "0→10 мкм", "tilt020": "0→20 мкм", "tilt050": "0→50 мкм", "tilt050_e98": "0→50 мкм, ε 9,8",
        "tilt050e": "0→50 мкм, пустая", "dx050": "x 0,05", "dx100": "x 0,10", "dy050": "y 0,05", "dy100": "y 0,10",
        "dy100e": "y 0,10, пустая", "gb005": "5 мкм", "gb010": "10 мкм", "gb020": "20 мкм", "gb010_e98": "10 мкм, ε 9,8",
        "z000": "у порта 1", "z015": "у порта 2", "zin05": "заехал в порт 1 на 0,5", "zin3": "заехал в порт 1 на 3",
        "s1e7": "σ 1e7", "s1e7e": "σ 1e7, пустая", "s5e6": "σ 5e6", "s5e6e": "σ 5e6, пустая"}


def fmt(v, f="%+.3f"):
    return "—" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f % v


lines = ["| Группа | Вариант | max\\|S11\\| пустой, дБ | потери+утечка max, дБ | Δε′ медиана / пик, % | ΔtgΔ·10³ медиана / пик | после поправки | L1 оценка / факт, мм |",
         "|---|---|---|---|---|---|---|---|"]


def peaks(m):
    e = m["_eps"]
    n = len(e)
    sl = slice(n // 20, n - n // 20)
    de = 100 * (e.real / m["params"]["eps"] - 1)
    dt = 1e3 * (-e.imag / e.real - m["params"]["tand"])
    i, j = np.argmax(np.abs(de[sl])), np.argmax(np.abs(dt[sl]))
    return de[sl][i], dt[sl][j]
for grp, tags in ORDER:
    for t in tags:
        m = M.get(t)
        if not m:
            continue
        smp = m["params"]["smp"] > 0
        corr = ""
        if "err_eps_pct_gapcorr" in m:
            corr = "зазор: %s %%, %s" % (fmt(m["err_eps_pct_gapcorr"]), fmt(1e3 * m["err_tand_gapcorr"], "%+.2f"))
        if "err_tand_wallcorr" in m:
            corr = "стенки: ΔtgΔ·10³ %s" % fmt(1e3 * m["err_tand_wallcorr"], "%+.2f")
        lines.append("| %s | %s | %s | %.3f | %s | %s | %s | %s |" % (
            grp, DESC.get(t, t), fmt(m["S11max_dB"], "%.1f") if not smp else "",
            m["loss_max_dB"],
            ("%s / %s" % (fmt(m.get("err_eps_pct")), fmt(peaks(m)[0]))) if smp else "",
            ("%s / %s" % (fmt(1e3 * m["err_tand"], "%+.2f"), fmt(peaks(m)[1], "%+.2f"))) if smp else "",
            corr, ("%.3f / %.3f" % (m["L1_est_mm"], m["L1_true_mm"])) if smp else ""))
        grp = ""
(OUT / "таблица.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ------------------------------------------------ графики
def curve(ax, tags, labels, key="eps", ref_val=2.7):
    for t, lab in zip(tags, labels):
        m = M.get(t)
        if not m or "_eps" not in m:
            continue
        e = m["_eps"]
        if key == "eps":
            ax.plot(m["_f"], 100 * (e.real / m["params"]["eps"] - 1), lw=1.3, label=lab)
        else:
            ax.plot(m["_f"], 1e3 * (-e.imag / e.real - m["params"]["tand"]), lw=1.3, label=lab)


fig, ax = plt.subplots(2, 3, figsize=(16, 8.6))
groups = [("Щель в стыках (плоский торец)", ["n_e27", "gU005", "gU010", "gU020", "gU050"], ["0", "5 мкм", "10 мкм", "20 мкм", "50 мкм"]),
          ("Перекос стыка 1 (клин 0→g)", ["n_e27", "tilt010", "tilt020", "tilt050"], ["0", "10 мкм", "20 мкм", "50 мкм"]),
          ("Поясок + занижение 0,03 мм", ["gL000", "gL010", "gL020", "gL050"], ["контакт", "10 мкм", "20 мкм", "50 мкм"])]
for k, (title, tags, labs) in enumerate(groups):
    curve(ax[0, k], tags, labs, "eps")
    curve(ax[1, k], tags, labs, "tan")
    ax[0, k].set_title(title)
    ax[0, k].set_ylabel("ошибка ε′, %")
    ax[1, k].set_ylabel("ошибка tgδ ×10³ (tgδ = 8×10⁻³)")
    for a_ in ax[:, k]:
        a_.grid(alpha=0.3)
        a_.set_xlabel("f, ГГц")
        a_.legend(fontsize=8)
fig.suptitle("Стык пластина–порт: образец ε′ = 2,7, tgδ = 0,008, CST FD (кластер)")
fig.tight_layout()
fig.savefig(OUT / "01_стыки.png", dpi=120)
plt.close(fig)

fig, ax = plt.subplots(2, 3, figsize=(16, 8.6))
groups = [("Смещение пластины относительно портов", ["n_e27", "dx050", "dx100", "dy050", "dy100"], ["0", "x 0,05", "x 0,10", "y 0,05", "y 0,10"]),
          ("Зазор образца по b (без поправки)", ["n_e27", "gb005", "gb010", "gb020"], ["0", "5 мкм", "10 мкм", "20 мкм"]),
          ("Положение образца", ["z000", "n_e27", "z015", "zin05", "zin3"], ["у порта 1", "посередине", "у порта 2", "в порт 0,5", "в порт 3"])]
for k, (title, tags, labs) in enumerate(groups):
    curve(ax[0, k], tags, labs, "eps")
    curve(ax[1, k], tags, labs, "tan")
    ax[0, k].set_title(title)
    ax[0, k].set_ylabel("ошибка ε′, %")
    ax[1, k].set_ylabel("ошибка tgδ ×10³")
    for a_ in ax[:, k]:
        a_.grid(alpha=0.3)
        a_.set_xlabel("f, ГГц")
        a_.legend(fontsize=8)
fig.suptitle("Смещения, зазор по b, положение образца: ε′ = 2,7, tgδ = 0,008")
fig.tight_layout()
fig.savefig(OUT / "02_смещения_зазор_положение.png", dpi=120)
plt.close(fig)

fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
for t, lab in (("n_empty", "идеальный стык"), ("gU020e", "щель 20 мкм"), ("tilt050e", "перекос 0→50 мкм"), ("dy100e", "смещение y 0,1")):
    m = M.get(t)
    if m:
        ax[0].plot(m["_f"], 20 * np.log10(np.abs(m["_Sc"][:, 0, 0]) + 1e-12), lw=1.3, label=lab)
        lo = 1 - np.abs(m["_Sc"][:, 0, 0]) ** 2 - np.abs(m["_Sc"][:, 1, 0]) ** 2
        ax[1].plot(m["_f"], 100 * lo, lw=1.3, label=lab)
for t, lab in (("n_e27", "PEC"), ("s1e7", "σ = 1·10⁷"), ("s5e6", "σ = 5·10⁶")):
    m = M.get(t)
    if m:
        e = m["_eps"]
        ax[2].plot(m["_f"], 1e3 * (-e.imag / e.real), lw=1.3, label=lab + " без поправки")
ax[0].set_ylabel("|S11| пустой пластины, дБ")
ax[1].set_ylabel("1−|S11|²−|S21|², % (утечка + потери)")
ax[2].set_ylabel("tgδ ×10³ (истинное 8)")
ax[2].axhline(8, color="k", lw=0.8, ls="--")
for a_ in ax:
    a_.grid(alpha=0.3)
    a_.set_xlabel("f, ГГц")
    a_.legend(fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "03_пустая_и_стенки.png", dpi=120)
plt.close(fig)
print("ok")
