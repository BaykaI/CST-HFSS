# -*- coding: utf-8 -*-
"""Nelder-Mead по CST для стержневой антенны D16 @14,3 ГГц.
  opt.py <имя> <A|B> [maxfev]
  A — согласующая ступенька (Rtr, Ltr), B — внутренний конус-клин (Lti, Rti); общие Lin, Lp, Lc, Rt.
Каждая точка — отдельный процесс rodlib.py (свой экземпляр CST), журнал opt_<имя>.log, кэш в runs/."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\rod143")
import rodlib as rl

PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
name, topo = sys.argv[1], sys.argv[2]
maxfev = int(sys.argv[3]) if len(sys.argv) > 3 else 70
dc = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
x0u = json.loads(sys.argv[5]) if len(sys.argv) > 5 else None
K = rl.K
if topo == "A":
    keys = ["Rtr", "Ltr", "Lin", "Lp", "Lc", "Rt"]
    x0 = [1.41 * K, 2.42 * K, 16.5 * K, 0.5 * K, 28 * K, 1.0 * K]
    lo = [1.0, 0.5, 10, 0.0, 30, 0.5]
    hi = [7.9, 20, 70, 30, 120, 6]
    fixed = {"Lti": 0.0}
elif topo in ("M", "MB"):      # только согласование (ступенька или клин + посадка), профиль снаружи — из базовой точки
    BASEP = json.load(open(Path(rl.ROOT) / "runs" / "sw3_01" / "metrics.json", encoding="utf-8"))["params"]
    BASEP.update(Lc0=65.0, Lt=28.0, Lr=37.0)
    if topo == "M":
        keys = ["Rtr", "Ltr", "Lin"]
        x0 = [3.25, 5.58, 36.0]
        lo = [1.0, 0.5, 20]
        hi = [7.9, 20, 80]
        fixed = dict({k: v for k, v in BASEP.items() if k not in keys}, Lti=0.0)
    else:
        keys = ["Lti", "Rti", "Lin"]
        x0 = [20.0, 0.5, 36.0]
        lo = [3.0, 0.3, 15]
        hi = [45, 6, 70]
        fixed = dict({k: v for k, v in BASEP.items() if k not in keys}, Ltr=0.0)
elif topo == "M2S":     # двухступенчатое согласование + посадка
    BASEP = json.load(open(Path(rl.ROOT) / "runs" / "sw3_01" / "metrics.json", encoding="utf-8"))["params"]
    BASEP.update(Lc0=65.0, Lt=28.0, Lr=37.0)
    keys = ["Rtr", "Ltr", "Rtr2", "Ltr2", "Lin"]
    x0 = [3.3, 5.5, 5.8, 5.5, 45.0]
    lo = [1.0, 0.5, 2.0, 0.5, 20]
    hi = [7.0, 15, 7.9, 15, 75]
    fixed = dict({k: v for k, v in BASEP.items() if k not in keys}, Lti=0.0)
elif topo == "Z":      # ступенька + профиль Цукера снаружи (короткий конус у фланца, затем пологий)
    keys = ["Rtr", "Ltr", "Lin", "Lp", "L1", "R1", "Lc", "Rt"]
    x0 = [1.41 * K, 2.42 * K, 46.4, 0.5 * K, 15.0, 5.0, 60.0, 3.0]
    lo = [1.0, 0.5, 10, 0.0, 3.0, 3.0, 20, 1.0]
    hi = [7.9, 20, 70, 30, 40, 7.9, 120, 5.0]
    fixed = {"Lti": 0.0}
else:
    keys = ["Lti", "Rti", "Lin", "Lp", "Lc", "Rt"]
    x0 = [20.0, 0.5, 20.0, 0.5 * K, 28 * K, 1.0 * K]
    lo = [3.0, 0.3, 10, 0.0, 30, 0.5]
    hi = [40, 6, 55, 30, 120, 6]
    fixed = {"Ltr": 0.0}
fixed["dc"] = dc
if x0u:
    x0 = [x0u.get(k, v) for k, v in zip(keys, x0)]
lo, hi = np.array(lo), np.array(hi)
LOG = Path(rl.ROOT) / ("opt_%s.log" % name)
n = [0]
best = [1e9, None]


def J(m):
    sll = max(m["sll%s%s" % (p, f)] for p in "EH" for f in ("13.9", "14.3", "14.7"))   # худший вне главного лепестка
    # минимумы КСВН вне полосы — штраф 0,05 + 0,1 на ГГц удаления от края (минимумы должны быть в полосе)
    b0, b1 = rl.BAND
    pen = sum(0.05 + 0.1 * (b0 - fm if fm < b0 else fm - b1) for fm, vm in m.get("mins_out", []))
    return m["vswr"] + 0.04 * max(0.0, 15.0 - m["G14.3"]) + 0.04 * max(0.0, sll + 20.0) + pen


def f(x):
    x = np.clip(x, lo, hi)
    n[0] += 1
    tag = "%s_%03d" % (name, n[0])
    P = dict(fixed, **{k: float(v) for k, v in zip(keys, x)})
    try:
        out = subprocess.run([PY, str(Path(rl.ROOT) / "rodlib.py"), tag, json.dumps(P)], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=1800, env=dict(__import__("os").environ, PYTHONIOENCODING="utf-8"))
        m = json.loads(out.stdout.strip().splitlines()[-1])
        j = J(m)
        line = "%s J=%.4f vswr=%.3f G=%.2f sllE=%.1f sllH=%.1f %s" % (tag, j, m["vswr"], m["G14.3"], max(m["sllE" + f] for f in ("13.9", "14.3", "14.7")), max(m["sllH" + f] for f in ("13.9", "14.3", "14.7")),
                                                                         " ".join("%s=%.3f" % kv for kv in P.items() if kv[0] in keys)) + " min=" + ",".join("%.2f" % x[0] for x in m.get("mins", []))
    except Exception as e:
        j = 9.0
        line = "%s ОТКАЗ %s %s" % (tag, repr(e)[:150], json.dumps(P))
    if j < best[0]:
        best[:] = [j, P]
        line += "  *"
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    return j


step = np.array([(h - l) * 0.12 for l, h in zip(lo, hi)])
sim = [np.array(x0)] + [np.array(x0) + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
res = minimize(f, x0, method="Nelder-Mead", options=dict(maxfev=maxfev, initial_simplex=np.array(sim), xatol=0.05, fatol=0.003))
with open(LOG, "a", encoding="utf-8") as fh:
    fh.write("ИТОГ J=%.4f %s\n" % (best[0], json.dumps(best[1])))
