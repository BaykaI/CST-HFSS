# -*- coding: utf-8 -*-
"""Сравнение трёх патчей 2,45 ГГц RHCP: Резонит (5 плат), 1,6+1,2 (не Резонит), воздушный (2 платы на стойках)."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

W = Path(r"C:\WORK\patch24\thick_fr4")
RUNS = [("rz1f_L24.10", "Резонит: 5 плат 2,0×4+1,0, 45×45×9,0", "#1f5fbf"),
        ("td12f_L24.22", "1,6×5+1,2 (не Резонит), 45×45×9,2", "#e8871e"),
        (sys.argv[1] if len(sys.argv) > 1 else "airF_x9", "Воздушный: 1,5+воздух 5+1,5, 55×55×8,0", "#2a9d4b")]
F5 = (2.4, 2.425, 2.45, 2.475, 2.5)
fig, axs = plt.subplots(2, 2, figsize=(14, 9.5))
rows = []
for run, lab, col in RUNS:
    d = np.load(W / "runs" / run / "data.npz"); m = json.loads((W / "runs" / run / "metrics.json").read_text(encoding="utf-8"))
    g = np.abs(d["s11"]); vs = (1 + g) / (1 - g)
    axs[0, 0].plot(d["f"], vs, lw=2, color=col, label=lab)
    fc = [float(k) for k in sorted(m["ell_min_cone"])]
    axs[0, 1].plot(fc, [m["ell_min_cone"]["%.3f" % f] for f in fc], "o-", lw=2, color=col, label=lab)
    axs[1, 0].plot(fc, [m["ell_broadside"]["%.3f" % f] for f in fc], "s--", lw=1.5, color=col, label=lab)
    th, ph, ng = d["theta"], d["phi"], int(d["ng"])
    k = int(np.argmin(np.abs(d["ff_freqs"].astype(float) - 2.45)))
    ER, EL = pl.circ(d["Et"][k], d["Ep"][k])
    cal = d["grz"][k] / (np.abs(d["Et"][k][0]) ** 2 + np.abs(d["Ep"][k][0]) ** 2)
    G = 10 * np.log10(np.maximum(cal * np.abs(ER) ** 2, 1e-6))
    i1 = [i for i in range(ng, len(th)) if ph[i] == 0]; i2 = [i for i in range(ng, len(th)) if ph[i] == 180]
    axs[1, 1].plot(np.concatenate([-th[i2][::-1], th[i1][1:]]), np.concatenate([G[i2][::-1], G[i1][1:]]), lw=2, color=col, label=lab)
    rows.append((lab, m["vswr_max"], [m["ell_min_cone"]["%.3f" % f] for f in F5], [m["ell_broadside"]["%.3f" % f] for f in F5],
                 min(m["hpbw"]["2.450"].values()), max(m["hpbw"]["2.450"].values()),
                 min(m["grhcp_bs_dbi"].values()), max(m["grhcp_bs_dbi"].values()), min(v for v in m["eff_tot"].values() if v)))
a = axs[0, 0]; a.axvspan(2.4, 2.5, color="#ddd", lw=0); a.axhline(1.4, color="#c0392b", ls="--", lw=1); a.set_xlim(2.3, 2.6); a.set_ylim(1, 2.2)
a.set_title("КСВН (требование ≤ 1,4)"); a.set_xlabel("ГГц"); a.grid(alpha=0.3); a.legend(fontsize=8, loc="upper center")
a = axs[0, 1]; a.axvspan(2.4, 2.5, color="#ddd", lw=0); [a.axhline(y, color="#c0392b", ls=":", lw=1) for y in (0.6, 0.7)]
a.set_xlim(2.37, 2.53); a.set_ylim(0.2, 1); a.set_title("Эллиптичность RHCP: минимум в конусе θ ≤ 45°"); a.set_xlabel("ГГц"); a.grid(alpha=0.3)
a.legend(fontsize=8, loc="lower center")
a = axs[1, 0]; a.axvspan(2.4, 2.5, color="#ddd", lw=0); a.set_xlim(2.37, 2.53); a.set_ylim(0.2, 1); a.grid(alpha=0.3)
a.set_title("Эллиптичность RHCP на нормали (θ = 0)"); a.set_xlabel("ГГц"); a.legend(fontsize=8, loc="lower center")
a = axs[1, 1]; a.set_xlim(-90, 90); a.set_ylim(-20, 9); a.set_xticks(range(-90, 91, 15)); a.grid(alpha=0.3)
a.set_title("ДН RHCP, 2450 МГц, φ = 0°"); a.set_xlabel("θ, град"); a.set_ylabel("дБи"); a.legend(fontsize=8, loc="lower center")
fig.suptitle("Патч 2,45 ГГц RHCP — три конструкции (CST, мелкая сетка, SMA + кабель 150 мм)")
fig.tight_layout(); fig.savefig(W / "cmp" / "три_патча.png", dpi=110)
for r in rows:
    print("%s | КСВН ≤ %.2f | конус %s | нормаль %s | ДН %.0f–%.0f° | %.1f–%.1f дБи | КПД ≥ %.2f" % (
        r[0], r[1], "/".join("%.2f" % v for v in r[2]), "/".join("%.2f" % v for v in r[3]), r[4], r[5], r[6], r[7], r[8]))
