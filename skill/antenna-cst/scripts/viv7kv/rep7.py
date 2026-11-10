# -*- coding: utf-8 -*-
"""Итоговые графики: КСВН и излучённый импульс (ось) кандидатов против ТЕМ-рупора 11x13x40, таблица.
python rep7.py <out.png> tag1[:подпись] tag2[:подпись] ..."""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
out = Path(sys.argv[1])
items = [a.split(":", 1) if ":" in a else (a, a) for a in sys.argv[2:]]
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
rows = []
for tag, lab in items:
    d = D / "runs" / tag
    z = np.load(d / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    p = json.load(open(d / "p7.json", encoding="utf-8"))
    w = np.load(d / "p7_wave.npz")
    t, e = w["t"], w["90_90"]
    ax[0].plot(f, v, lw=1.3, label=lab)
    k = int(np.argmax(np.abs(e)))
    sel = slice(max(0, k - 400), k + 1200)
    ax[1].plot((t[sel] - t[k]) * 1e9, e[sel] / 1e3, lw=1.2, label=lab)
    b = (f >= 0.5) & (f <= 5.0)
    rows.append((lab, float(v[b].max()), float(np.mean(v[b] <= 1.5)), float(np.mean(v[b] <= 2.0)),
                 p["rE_pk_90_90"] / 1e3, 100 * p["refl_energy"]))
ax[0].set_ylim(1, 4)
ax[0].set_xlim(0.3, 5.5)
ax[0].axhline(1.5, color="g", lw=0.8, ls="--")
ax[0].axhline(2.0, color="r", lw=0.8, ls="--")
ax[0].axvspan(0.5, 5.0, color="g", alpha=0.05)
ax[0].set_xlabel("f, ГГц")
ax[0].set_title("КСВН (вход 50 Ом)")
ax[0].grid(alpha=0.3)
ax[0].legend(fontsize=8)
ax[1].set_xlabel("t, нс")
ax[1].set_title("Излучённое поле на оси, rE, кВ (PPM0731, 7 кВ)")
ax[1].grid(alpha=0.3)
ax[1].legend(fontsize=8)
fig.tight_layout()
fig.savefig(out, dpi=110)
print("%-28s %8s %9s %9s %9s %8s" % ("вариант", "КСВНмакс", "<=1,5, %", "<=2, %", "rE, кВ", "отр., %"))
for r in rows:
    print("%-28s %8.2f %9.0f %9.0f %9.2f %8.0f" % (r[0], r[1], 100 * r[2], 100 * r[3], r[4], r[5]))
