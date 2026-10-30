# -*- coding: utf-8 -*-
"""Подбор размеров излучателя в регулярном круглом волноводе ⌀6,2 мм (трубка ⌀7 мм, пластина 30×30×2 мм), ε = 2,4.
  python opt_rad.py <тип> [число расчётов] [x0 через запятую]
типы: step  — ступенчатый: ступень-трансформатор внутри волновода (радиус r1, длина l1), снаружи три цилиндра ⌀6,2 / ⌀4,6 / ⌀3,0
              высотой h1, h2, h3;                       x = [r1, l1, h1, h2, h3]
      cone  — конусный: внутренний конус длиной lc до заполнения, заполненный участок lf, вынос цилиндра prot,
              наружный конус длиной L до ⌀1;            x = [lc, lf, prot, L]
      prof  — профилированный (длинный): внутренний конус lc, заполнение lf, наружный пологий конус ⌀6,2 → ⌀4,4 длиной Lb
              и концевой конус ⌀4,4 → ⌀1 длиной Lt;      x = [lc, lf, Lb, Lt]
      dome  — короткий с полуэллипсоидной головкой: внутренний конус lc, заполнение lf, вынос цилиндра prot,
              головка ⌀6,2 высотой h;                  x = [lc, lf, prot, h]
Цель — наибольший КСВН в 33–35 ГГц -> work/opt_<тип>.json, лог work/opt_<тип>.log"""
import json
import os
import subprocess
import sys
import time

import numpy as np
from scipy.optimize import minimize

BASE = r"C:\WORK\reshetca7"
os.chdir(BASE)
PY39 = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
RG, WALL, ZF = 3.1, 0.4, -34.0
FAM = sys.argv[1]
NF = int(sys.argv[2]) if len(sys.argv) > 2 else 40
X0 = {"step": [2.0, 2.4, 2.0, 3.0, 3.0], "cone": [20.0, 5.0, 1.0, 28.0], "prof": [20.0, 5.0, 22.0, 12.0],
      "dome": [16.0, 4.0, 1.0, 3.5]}[FAM]
LO = {"step": [0.8, 0.5, 0.3, 0.5, 0.5], "cone": [6, 0.3, 0.05, 12], "prof": [6, 0.3, 8, 4], "dome": [4, 0.3, 0.0, 1.0]}[FAM]
HI = {"step": [2.9, 6.0, 8.0, 8.0, 8.0], "cone": [28, 12, 6, 36], "prof": [28, 12, 34, 20], "dome": [28, 12, 6, 8]}[FAM]


def ellipsoid(r, h, z0, n=8):
    """полуэллипсоид радиуса r и высоты h над z0 ступенями-конусами"""
    t = np.linspace(0, np.pi / 2, n + 1)
    z, rr = z0 + h * np.sin(t), r * np.cos(t)
    rr[-1] = 0.02
    return [["cone", float(rr[i]), float(rr[i + 1]), float(z[i]), float(z[i + 1])] for i in range(n)]


def elem(x, fam=FAM):
    if fam == "step":
        r1, l1, h1, h2, h3 = x
        di = [["cyl", r1, 0, -l1 - 8.0, -8.0 + 1e-3], ["cyl", RG, 0, -8.0, h1],
              ["cyl", 2.3, 0, h1, h1 + h2], ["cyl", 1.5, 0, h1 + h2, h1 + h2 + h3]]
        di[0][3] = -8.0                           # трансформатор вплотную к заполненному участку
    elif fam == "cone":
        lc, lf, prot, L = x
        di = [["cone", 0.05, RG, -lf - lc, -lf], ["cyl", RG, 0, -lf, prot], ["cone", RG, 0.5, prot, prot + L]]
    elif fam == "prof":
        lc, lf, Lb, Lt = x
        di = [["cone", 0.05, RG, -lf - lc, -lf], ["cyl", RG, 0, -lf, 0.0], ["cone", RG, 2.2, 0.0, Lb],
              ["cone", 2.2, 0.5, Lb, Lb + Lt]]
    else:
        lc, lf, prot, h = x
        di = [["cone", 0.05, RG, -lf - lc, -lf], ["cyl", RG, 0, -lf, prot]] + ellipsoid(RG, h, prot)
    return {"guide": [[RG, ZF, 0]], "diel": di, "wall": WALL}


def spec(name, x, fam=FAM, layout=((0, 0, 1),), **kw):
    s = {"name": name, "layout": [list(p) for p in layout], "elem": elem(x, fam), "metal": "plate_tubes", "plate_t": 2.0,
         "plate_size": [30.0, 30.0], "mesh": 12, "sym": True, "eps": 2.4, "tand": 0.0055, "fr": [33, 33.5, 34, 34.5, 35]}
    s.update(kw)
    json.dump(s, open("specs/%s.json" % name, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return name


def vswr(name, f1=33.0, f2=35.0):
    S = json.load(open(r"work\%s_out\summary.json" % name, encoding="utf-8"))
    for it, d in S["s"].items():
        if "S-Parameters" in it and isinstance(d, dict):
            f = np.array(d["x"])
            g = np.abs([complex(*z) for z in d["y"]])
            v = (1 + g) / (1 - np.minimum(g, 0.999))
            return float(v[(f >= f1) & (f <= f2)].max()), f, v
    raise RuntimeError("нет S11")


if __name__ == "__main__":
    hist = []
    log = open(r"work\opt_%s.log" % FAM, "a", encoding="utf-8")

    def cost(x):
        x = np.clip(x, LO, HI)
        name = "r_%s_%03d" % (FAM, len(hist))
        spec(name, x)
        t = time.time()
        subprocess.run([PY39, "gen.py", r"specs\%s.json" % name], capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        try:
            v, f, vv = vswr(name)
            # минимумы КСВН должны лежать в полосе: штраф за спад к краю полосы снаружи
            out = vv[(f < 33) | (f > 35)]
            pen = 0.0 if out.size == 0 else max(0.0, v - out.min()) * 0.3
        except Exception:  # noqa: BLE001
            v, pen = 9.0, 0.0
        hist.append((list(map(float, x)), v))
        msg = "%s %s КСВН %.3f штраф %.3f %.0f с" % (name, np.round(x, 3).tolist(), v, pen, time.time() - t)
        log.write(msg + "\n")
        log.flush()
        print(msg, flush=True)
        return v + pen

    x0 = np.array([float(a) for a in sys.argv[3].split(",")]) if len(sys.argv) > 3 else np.array(X0, float)
    if NF == 1:
        cost(x0)
    else:
        st = (np.array(HI) - np.array(LO)) * 0.15
        simplex = [x0] + [x0 + np.eye(len(x0))[i] * st[i] for i in range(len(x0))]
        minimize(cost, x0, method="Nelder-Mead", options={"maxfev": NF, "xatol": 0.05, "fatol": 0.003, "initial_simplex": simplex})
    best = min(hist, key=lambda t: t[1])
    json.dump({"fam": FAM, "best": best, "hist": hist}, open(r"work\opt_%s.json" % FAM, "w", encoding="utf-8"))
    print("ЛУЧШЕЕ", best, flush=True)
