# -*- coding: utf-8 -*-
"""Очередь расчётов полной модели (кабель RG-213, трубка-балун, ферриты): строго по одному решателю.
python fullq.py <jobs.json>;  jobs: [[tag, {"base": tag0 | параметры, ...изменения}], ...]
После каждого расчёта - p7 (импульс PPM0731) и строка итога с временем."""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
ENV = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}


def params(Pj):
    Pj = dict(Pj)
    if "base" in Pj:
        b = Pj.pop("base")
        src = D / (b + ".json")
        P = json.loads(src.read_text(encoding="utf-8")) if src.exists() else \
            json.load(open(D / "runs" / b / "metrics.json", encoding="utf-8"))["params"]
    else:
        P = {}
    if "Lnew" in Pj:                       # та же безразмерная форма при другой длине
        k = Pj.pop("Lnew") / P["yh"]
        P.update(yh=P["yh"] * k, R=P["R"] / k, yd=P["yd"] * k, Q=P["Q"] / k, yre=P.get("yre", 0) * k)
    if "Wnew" in Pj:                       # та же форма при другой ширине раскрыва
        k = Pj.pop("Wnew") / 2.0 / P["xg"]
        P.update(xg=P["xg"] * k, xc=P["xc"] * k, fc=P["fc"] * k, ft=P["ft"] * k)
    P.update(Pj)
    return P


def line(tag):
    d = D / "runs" / tag
    z = np.load(d / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    p = json.load(open(d / "p7.json", encoding="utf-8"))
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    sel = (f >= 0.7) & (f <= 5.0)
    return ("%-12s КСВН %s | макс 0,7-5: %.2f@%.2f | rE ось %.2f кВ | отраж %.0f%% | %.1f мин" % (
        tag, " ".join("%.2g:%.2f" % (x, np.interp(x, f, v)) for x in (0.5, 0.55, 0.6, 0.65, 0.7, 0.8, 1, 1.5, 2, 3, 5)),
        v[sel].max(), f[sel][np.argmax(v[sel])], p["rE_pk_90_90"] / 1e3, 100 * p["refl_energy"], m.get("t_min", 0)))


if __name__ == "__main__":
    jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for tag, Pj in jobs:
        if (D / "runs" / tag / "p7.json").exists():
            print(line(tag), flush=True)
            continue
        P = params(Pj)
        (D / (tag + ".json")).write_text(json.dumps(P, ensure_ascii=False, indent=0), encoding="utf-8")
        t0 = time.time()
        with open(D / "logs" / (tag + ".txt"), "w", encoding="utf-8") as fh:
            subprocess.run([PY, str(D / "v7lib.py"), tag, str(D / (tag + ".json"))], stdout=fh, stderr=subprocess.STDOUT,
                           env=ENV)
        with open(D / "logs" / (tag + "_p7.txt"), "w", encoding="utf-8") as fh:
            subprocess.run([PY, str(D / "p7.py"), tag], stdout=fh, stderr=subprocess.STDOUT, env=ENV)
        try:
            print(line(tag) + "  [%.1f мин всего]" % ((time.time() - t0) / 60), flush=True)
        except Exception as e:
            print("ОШИБКА %s: %r" % (tag, e), flush=True)
    print("ГОТОВО", flush=True)
