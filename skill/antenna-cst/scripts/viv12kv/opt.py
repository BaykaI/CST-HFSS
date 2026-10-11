# -*- coding: utf-8 -*-
"""Оптимизация контура лап + блока горла (Нелдер-Мид, своя цепочка в своём CST).
python opt.py <имя> '<json: фикс. параметры>' '<json: старт>' [maxev]
Цель: max КСВН + 0,5*средний КСВН (50 Ом, y = 0) в BAND; штраф за выход за границы."""
import json
import sys
import time
import hashlib
import traceback
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

BAND = (0.30, 4.5)
name = sys.argv[1]
_cfg = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))     # {"FIX": {...}, "X0": {...}, "maxev": N}
FIX, X0, MAXEV = _cfg["FIX"], _cfg["X0"], int(_cfg.get("maxev", 80))
LIM = dict(R=(0.008, 0.04), Q=(0.008, 0.05), w0=(4.0, 40.0), xc=(150.0, 310.0), yd=(150.0, 420.0),
           Lb=(60.0, 380.0), xe=(0.8, 2.5), Wb=(10.0, 40.0), Tb=(4.0, 15.0), eps_b=(2.0, 6.0))
keys = list(X0)
lo = np.array([LIM[k][0] for k in keys])
hi = np.array([LIM[k][1] for k in keys])
log = open(r"C:\WORK\viv12kv\logs\opt_%s.log" % name, "a", encoding="utf-8")
de = V.start_de()
cache = {}
best = [1e9, None]


def J_of(m):
    """КСВН (max + 0,5 средний) + штраф за провалы усиления по оси: ниже 7 дБи на 0,8-4,5 ГГц и ниже 4 дБи на 0,4 ГГц."""
    J = m["vswr_max_b"] + 0.5 * m["vswr_mean_b"]
    g = m.get("G0", {})
    if g:
        hf = [v for k, v in g.items() if 0.79 <= float(k) <= 4.51]
        J += 0.3 * max(0.0, 7.0 - min(hf)) + 0.1 * max(0.0, 4.0 - g.get("0.4", 4.0))
        m["Gmin_hf"] = min(hf)
    return J


def evaluate(u):
    global de
    x = lo + (hi - lo) * np.clip(u, 0, 1)
    pen = float(np.sum(np.maximum(0, u - 1) + np.maximum(0, -u))) * 10
    P = dict(FIX)
    P.update({k: round(float(v), 4) for k, v in zip(keys, x)})
    P["xa"] = P.get("xe", V.BASE["xe"]) + P.pop("w0") if "w0" in P else P.get("xa", V.BASE["xa"])
    if P.get("xc", V.BASE["xc"]) <= P["xa"] + 20 or P.get("yd", V.BASE["yd"]) >= P.get("yh", V.BASE["yh"]) - 10:
        return 50.0 + pen
    key = hashlib.md5(json.dumps(P, sort_keys=True).encode()).hexdigest()[:8]
    if key in cache:
        return cache[key] + pen
    tag = "%s_%s" % (name, key)
    t0 = time.time()
    try:
        m = V.run_design(de, P, tag)
    except Exception:
        log.write("ОШИБКА %s %s\n%s\n" % (tag, json.dumps(P), traceback.format_exc()))
        log.flush()
        try:
            de.close()
        except Exception:
            pass
        de = V.start_de()
        cache[key] = 50.0
        return 50.0 + pen
    r = np.load(V.ROOT / "runs" / tag / "res.npz")
    f, s = r["f"], r["s50"]
    v = V.vswr(s)
    sel = (f >= BAND[0]) & (f <= BAND[1])
    m["vswr_max_b"], m["vswr_mean_b"] = float(v[sel].max()), float(v[sel].mean())
    J = J_of(m)
    cache[key] = J
    if J < best[0]:
        best[0], best[1] = J, tag
    log.write("%s J=%.3f max=%.2f@%.2f mean=%.2f Gmin_hf=%.1f %s %.1fмин %s\n" %
              (tag, J, m["vswr_max_b"], float(f[sel][np.argmax(v[sel])]), m["vswr_mean_b"], m.get("Gmin_hf", 0),
               json.dumps({k: P.get(k) for k in keys + ["xa"] if k in P}), (time.time() - t0) / 60,
               "ЛУЧШИЙ" if best[1] == tag else ""))
    log.flush()
    return J + pen


u0 = (np.array([X0[k] for k in keys]) - lo) / (hi - lo)
step = 0.12
sim = [u0] + [u0 + step * np.eye(len(keys))[i] * (1 if u0[i] < 0.8 else -1) for i in range(len(keys))]
log.write("старт %s: FIX=%s X0=%s\n" % (name, json.dumps(FIX), json.dumps(X0)))
log.flush()
try:
    res = minimize(evaluate, u0, method="Nelder-Mead",
                   options=dict(maxfev=MAXEV, initial_simplex=np.array(sim), xatol=0.01, fatol=0.01))
    log.write("КОНЕЦ: лучший %s J=%.3f\n" % (best[1], best[0]))
finally:
    log.flush()
    try:
        de.close()
    except Exception:
        pass
