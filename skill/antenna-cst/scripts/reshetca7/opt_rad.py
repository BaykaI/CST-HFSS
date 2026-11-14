# -*- coding: utf-8 -*-
"""Подбор размеров излучателя в регулярном круглом волноводе ⌀6,2 мм (трубка ⌀7 мм, пластина 30×30×2 мм), ε = 2,4.
  python opt_rad.py <тип> [число расчётов] [x0 через запятую]
типы: stepcone — ступенчато-конусный (как прежний гильзовый, но без гильзы): одна ступень ⌀2r1 длиной l1, заполнение lf,
              вынос prot, наружный конус L до ⌀1;  x = [r1, l1, lf, prot, L]
      short — укороченный: как конусный, но наружный конус 16 мм до ⌀2;  x = [lc, lf, prot]
      step2 — ступенчатый: две ступени-трансформатора в волноводе (ra, la; rb, lb), снаружи три цилиндра ⌀6,2 / 2r2 / 2r3
              высотой h1, h2, h3;                       x = [ra, la, rb, lb, h1, r2, h2, r3, h3]
      step  — ступенчатый: ступень-трансформатор внутри волновода (радиус r1, длина l1), снаружи три цилиндра ⌀6,2 / ⌀4,6 / ⌀3,0
              высотой h1, h2, h3;                       x = [r1, l1, h1, h2, h3]
      cone  — конусный: внутренний конус длиной lc до заполнения, заполненный участок lf, вынос цилиндра prot,
              наружный конус длиной L до ⌀1;            x = [lc, lf, prot, L]
      prof3 — длинный направленный: пологий конус ⌀6,2 → 2rb длиной Lb и концевой Lt; цель — КСВН и КНД ≥ 16,5 дБи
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
X0 = {"stepcone": [1.4, 2.4, 14.0, 0.4, 28.0], "prof3": [22.7, 4.9, 34.0, 14.0, 1.9], "short": [20.0, 5.0, 1.0], "prof2": [22.0, 5.0, 32.0, 14.0], "step2": [1.6, 2.5, 2.4, 2.3, 3.0, 2.4, 3.0, 1.6, 3.0], "step": [2.0, 2.4, 2.0, 3.0, 3.0], "cone": [20.0, 5.0, 1.0, 28.0], "prof": [20.0, 5.0, 22.0, 12.0],
      "dome": [16.0, 4.0, 1.0, 3.5]}[FAM]
LO = {"stepcone": [0.6, 0.5, 2.0, 0.0, 12.0], "prof3": [8, 0.3, 20, 6, 1.3], "short": [6, 0.3, 0.05], "prof2": [6, 0.3, 28, 8], "step2": [0.6, 0.5, 1.2, 0.5, 0.3, 1.2, 0.5, 0.6, 0.5], "step": [0.8, 0.5, 0.3, 0.5, 0.5], "cone": [6, 0.3, 0.05, 12], "prof": [6, 0.3, 8, 4], "dome": [4, 0.3, 0.0, 1.0]}[FAM]
HI = {"stepcone": [2.8, 6.0, 24.0, 4.0, 36.0], "prof3": [28, 12, 50, 24, 2.8], "short": [28, 12, 6], "prof2": [28, 12, 44, 24], "step2": [2.6, 6.0, 3.0, 6.0, 8.0, 3.0, 8.0, 2.6, 8.0], "step": [2.9, 6.0, 8.0, 8.0, 8.0], "cone": [28, 12, 6, 36], "prof": [28, 12, 34, 20], "dome": [28, 12, 6, 8]}[FAM]


def ellipsoid(r, h, z0, n=8):
    """полуэллипсоид радиуса r и высоты h над z0 ступенями-конусами"""
    t = np.linspace(0, np.pi / 2, n + 1)
    z, rr = z0 + h * np.sin(t), r * np.cos(t)
    rr[-1] = 0.02
    return [["cone", float(rr[i]), float(rr[i + 1]), float(z[i]), float(z[i + 1])] for i in range(n)]


def elem(x, fam=FAM):
    if fam == "step2":
        ra, la, rb, lb, h1, r2, h2, r3, h3 = x
        z0 = -8.0
        di = [["cyl", ra, 0, z0 - lb - la, z0 - lb], ["cyl", rb, 0, z0 - lb, z0], ["cyl", RG, 0, z0, h1],
              ["cyl", r2, 0, h1, h1 + h2], ["cyl", r3, 0, h1 + h2, h1 + h2 + h3]]
    elif fam == "step":
        r1, l1, h1, h2, h3 = x
        di = [["cyl", r1, 0, -l1 - 8.0, -8.0 + 1e-3], ["cyl", RG, 0, -8.0, h1],
              ["cyl", 2.3, 0, h1, h1 + h2], ["cyl", 1.5, 0, h1 + h2, h1 + h2 + h3]]
        di[0][3] = -8.0                           # трансформатор вплотную к заполненному участку
    elif fam == "short":
        lc, lf, prot = x
        di = [["cone", 0.05, RG, -lf - lc, -lf], ["cyl", RG, 0, -lf, prot], ["cone", RG, 1.0, prot, prot + 16.0]]
    elif fam == "cone":
        lc, lf, prot, L = x
        di = [["cone", 0.05, RG, -lf - lc, -lf], ["cyl", RG, 0, -lf, prot], ["cone", RG, 0.5, prot, prot + L]]
    elif fam == "stepcone":
        r1, l1, lf, prot, L = x
        di = [["cyl", r1, 0, -lf - l1, -lf], ["cyl", RG, 0, -lf, prot], ["cone", RG, 0.5, prot, prot + L]]
    elif fam == "prof3":
        lc, lf, Lb, Lt, rb = x
        di = [["cone", 0.05, RG, -lf - lc, -lf], ["cyl", RG, 0, -lf, 0.0], ["cone", RG, rb, 0.0, Lb],
              ["cone", rb, 0.4, Lb, Lb + Lt]]
    elif fam in ("prof", "prof2"):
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
        if FAM == "prof3" and v < 9:
            try:
                import rad_report as RR
                Dz = float(RR.pattern(name, "34")[0, 0])
            except Exception:  # noqa: BLE001
                Dz = 0.0
            pen += 0.12 * max(0.0, 16.5 - Dz)
        hist.append((list(map(float, x)), v, v + pen))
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
    best = min(hist, key=lambda t: t[-1])                # с учётом штрафов (минимумы вне полосы, КНД)
    json.dump({"fam": FAM, "best": best, "hist": hist}, open(r"work\opt_%s.json" % FAM, "w", encoding="utf-8"))
    print("ЛУЧШЕЕ", best, flush=True)
