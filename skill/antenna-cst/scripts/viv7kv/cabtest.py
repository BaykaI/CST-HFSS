# -*- coding: utf-8 -*-
"""Влияние реального кабеля: в облегчённой модели оплётка уходит в поглощающую границу (бесконечный кабель).
Здесь кабель Lext до металлической стенки генератора gp x gp (синфазный ток отражается), без ферритов и с ферритами.
python cabtest.py <base_tag> [Lext=500] [gp=220];  пишет logs/cabtest_<base>.txt"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
ENV = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8", "V7_STALL": "600"}
sys.path.insert(0, str(D))
import fullq  # noqa: E402

base = sys.argv[1]
Lx = float(sys.argv[2]) if len(sys.argv) > 2 else 500.0
gp = float(sys.argv[3]) if len(sys.argv) > 3 else 220.0
jobs = [("CB_%s" % base[:8], dict(Lext=Lx, gp=gp, nfer=0)),
        ("CBF_%s" % base[:8], dict(Lext=Lx, gp=gp, nfer=3, fer_y0=55.0, Lfer=25.0, fer_gap=2.0, tfer=6.0,
                                   mu_f=10.0, tandm_f=1.0, eps_f=12.0))]


def summ(tag, lab):
    z = np.load(D / "runs" / tag / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    b = (f >= 0.5) & (f <= 5.0)
    lo = (f >= 0.5) & (f <= 1.0)
    return "%-26s КСВН макс %.2f@%.2f | 0,5-1 ГГц макс %.2f | сред %.2f | %s" % (
        lab, v[b].max(), f[b][np.argmax(v[b])], v[lo].max(), v[b].mean(),
        " ".join("%g:%.2f" % (x, np.interp(x, f, v)) for x in (0.5, 0.6, 0.7, 0.8, 1, 1.5, 2, 3, 4, 5)))


print(summ(base, base + " (кабель в границу)"), flush=True)
for tag, ch in jobs:
    rd = D / "runs" / tag
    if not (rd / "res.npz").exists():
        P = fullq.params({"base": base, **ch})
        (D / (tag + ".json")).write_text(json.dumps(P, ensure_ascii=False, indent=0), encoding="utf-8")
        with open(D / "logs" / (tag + ".txt"), "w", encoding="utf-8") as fh:
            subprocess.run([PY, str(D / "v7lib.py"), tag, str(D / (tag + ".json"))], stdout=fh,
                           stderr=subprocess.STDOUT, env=ENV)
    try:
        lab = "кабель %g мм + стенка %g" % (Lx, gp) + (" + 3 феррита" if ch.get("nfer") else "")
        print(summ(tag, lab), flush=True)
    except Exception as e:
        print("ОШИБКА %s: %r" % (tag, e), flush=True)
