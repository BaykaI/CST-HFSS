# -*- coding: utf-8 -*-
"""Подгонка неизвестных размеров ввода под измеренный заказчиком КСВН (1,15–1,5 в 1,5–1,8 ГГц).
Нелдер–Мид, один CST (DE переиспользуется), кэш по хэшу параметров, лог logs/gopt_<имя>.log.
CST-питон: python gopt.py <имя> <cfg.json>; cfg: {"X0": {"hl": 4, ...}, "FIX": {...}, "maxev": 40}
Цель J = КСВН_макс + 0,5·КСВН_ср + 2·ср(КСВН − 1,5)^+ в 1,5–1,8 ГГц + 0,3, если минимум КСВН вне полосы."""
import hashlib
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\gnss_helix")
import glib  # noqa: E402

name = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
FIX, X0, MAXEV = cfg.get("FIX", {}), cfg["X0"], int(cfg.get("maxev", 40))
ZEND = float(cfg.get("zend", 31.0))          # верх верхнего витка (ось провода) — по фото 5: 36,9 − 5 − 0,6
NTFIX = cfg.get("nt_fix")                    # число регулярных витков задано (фото) -> шаг из z1 и ZEND
LIM = dict(ha=(0.7, 6.0), hl=(0.7, 4.0), rtv_w=(1.5, 6.0), eps_rtv=(2.5, 3.5), dlow=(35.0, 120.0), dramp=(30.0, 200.0), z1=(7.0, 13.5), rf=(27.5, 33.0), R=(24.6, 25.4),
           pitch=(7.8, 8.8))
keys = list(X0)
lo = np.array([LIM[k][0] for k in keys])
hi = np.array([LIM[k][1] for k in keys])
log = open(glib.ROOT / "logs" / ("gopt_%s.log" % name), "a", encoding="utf-8")
cache, best = {}, [1e9, None]
de = [glib.start_de()]


def make_P(x):
    P = dict(FIX)
    P.update({k: round(float(v), 4) for k, v in zip(keys, x)})
    if NTFIX:
        P["nt"] = float(NTFIX)
        P["pitch"] = round((ZEND - P.get("z1", glib.DEF["z1"])) / P["nt"], 4)
    else:
        pitch = P.get("pitch", glib.DEF["pitch"])
        P["nt"] = round(max(1.5, (ZEND - P.get("z1", glib.DEF["z1"])) / pitch), 4)   # верх спирали фиксирован фото
    return P


def evaluate(u):
    x = lo + (hi - lo) * np.clip(u, 0, 1)
    pen = float(np.sum(np.maximum(0, u - 1) + np.maximum(0, -u))) * 10
    P = make_P(x)
    key = hashlib.md5(json.dumps(P, sort_keys=True).encode()).hexdigest()[:8]
    if key in cache:
        return cache[key] + pen
    P["tag"] = "%s_%s" % (name, key)
    t0 = time.time()
    try:
        o = glib.run_one(de[0], P, log=lambda s: None)
    except Exception:
        log.write("ОШИБКА %s\n%s\n" % (P["tag"], traceback.format_exc()))
        log.flush()
        try:
            de[0].close()
        except Exception:
            pass
        de[0] = glib.start_de()
        cache[key] = 50.0
        return 50.0 + pen
    f, v = np.array(o["f"]), np.array(o["vswr"])
    b = (f >= 1.5) & (f <= 1.8)
    A, B, C = float(v[b].max()), float(v[b].mean()), float(np.mean(np.maximum(0, v[b] - 1.5)))
    fmin = float(f[(f >= 1.3) & (f <= 2.0)][np.argmin(v[(f >= 1.3) & (f <= 2.0)])])
    J = A + 0.5 * B + 2.0 * C + (0.3 if not (1.5 <= fmin <= 1.8) else 0.0)
    ar = np.array(o.get("AR0", [np.nan] * len(f)))
    cache[key] = J
    if J < best[0]:
        best[0], best[1] = J, P["tag"]
    log.write("%s J=%.3f КСВН макс %.2f сред %.2f мин @%.3f; AR0 в полосе %.1f..%.1f дБ; %s %.1f мин %s\n" % (
        P["tag"], J, A, B, fmin, np.nanmin(ar[b]), np.nanmax(ar[b]), json.dumps({k: P[k] for k in keys + ["nt", "pitch"] if k in P}),
        (time.time() - t0) / 60, "ЛУЧШИЙ" if best[1] == P["tag"] else ""))
    log.flush()
    return J + pen


u0 = (np.array([X0[k] for k in keys]) - lo) / (hi - lo)
sim = [u0] + [u0 + float(cfg.get("step", 0.15)) * np.eye(len(keys))[i] * (1 if u0[i] < 0.75 else -1) for i in range(len(keys))]
log.write("старт %s: X0=%s FIX=%s zend=%g\n" % (name, json.dumps(X0), json.dumps(FIX), ZEND))
log.flush()
minimize(evaluate, u0, method="Nelder-Mead", options=dict(maxfev=MAXEV, initial_simplex=np.array(sim), xatol=0.01, fatol=0.01))
log.write("КОНЕЦ: лучший %s J=%.3f\n" % (best[1], best[0]))
log.flush()
de[0].close()
print("лучший", best, flush=True)
