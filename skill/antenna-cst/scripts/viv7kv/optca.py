# -*- coding: utf-8 -*-
"""Оптимизация комбинированной антенны (ca.py), Нелдер-Мид, по одному расчёту, кэш с диска.
python optca.py <имя> <cfg.json>; cfg: {"base": {...параметры ca...}, "X0": {...}, "maxev": N, "target": 2.0, "wE": 0.2}
Цель J = КСВНмакс + 0,5*КСВНсред + 2*сред(max(0, КСВН - target)) - wE*rE (0,5-5 ГГц)."""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
ENV = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
name = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
BASE, X0, MAXEV = cfg["base"], cfg["X0"], int(cfg.get("maxev", 90))
SCRIPT = cfg.get("script", "ca.py")
TGT, WE = float(cfg.get("target", 2.0)), float(cfg.get("wE", 0.2))
LIM = dict(w0=(6.0, 30.0), g=(3.0, 8.0), y1=(20.0, 150.0), g1=(5.0, 80.0), w1=(15.0, 140.0), Wa=(60.0, 200.0),
           Wl=(8.0, 100.0), H=(80.0, 200.0), Lpe=(10.0, 80.0), D=(120.0, 200.0), W=(50.0, 200.0),
           L=(100.0, 220.0), Z2=(80.0, 260.0), ph=(1.0, 3.5), Gm=(0.01, 0.12))
LIM.update({k: tuple(v) for k, v in cfg.get("LIM", {}).items()})
keys = list(X0)
lo = np.array([LIM[k][0] for k in keys])
hi = np.array([LIM[k][1] for k in keys])
log = open(D / "logs" / ("optca_%s.log" % name), "a", encoding="utf-8")
cache, best = {}, [1e9, None]


def evaluate(u):
    x = lo + (hi - lo) * np.clip(u, 0, 1)
    pen = float(np.sum(np.maximum(0, u - 1) + np.maximum(0, -u))) * 10
    P = dict(BASE)
    P.update({k: round(float(v), 3) for k, v in zip(keys, x)})
    # геометрические ограничения: излом внутри, электрод не выше верха, раскрыв не шире основания
    if SCRIPT == "ca.py":
        if P.get("y1", 0) >= P.get("D", 200) - 20 or P.get("g1", 0) >= P.get("H", 180) - 10:
            return 50.0 + pen
        P["Wa"] = min(P.get("Wa", 180), P.get("W", 200))
    P["Wl"] = min(P.get("Wl", 30), P.get("W", 200))
    key = hashlib.md5(json.dumps(P, sort_keys=True).encode()).hexdigest()[:8]
    if key in cache:
        return cache[key] + pen
    tag = "%s_%s" % (name, key)
    rd = D / "runs" / tag
    t0 = time.time()
    if not (rd / "p7.json").exists():
        for attempt in (1, 2):
            r = subprocess.run([PY, str(D / SCRIPT), tag, json.dumps(P)], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", env=ENV)
            if (rd / "p7.json").exists():
                break
            log.write("повтор %s: %s\n" % (tag, r.stderr[-300:].replace("\n", " ")))
            log.flush()
    if not (rd / "p7.json").exists():
        cache[key] = 50.0
        return 50.0 + pen
    z = np.load(rd / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    sel = (f >= 0.5) & (f <= 5.0)
    p = json.load(open(rd / "p7.json", encoding="utf-8"))
    rE = p["rE_pk_90_90"] / 1e3
    A, B, C = float(v[sel].max()), float(v[sel].mean()), float(np.mean(np.maximum(0, v[sel] - TGT)))
    J = A + 0.5 * B + 2.0 * C - WE * rE
    cache[key] = J
    if J < best[0]:
        best[0], best[1] = J, tag
    eff = 1 - s[sel] ** 2
    log.write("%s J=%.3f КСВНмакс=%.2f@%.2f сред=%.2f <=2: %.0f%% КПДрассогл мин %.2f сред %.2f rE=%.2f %s %.1fмин %s\n" % (
        tag, J, A, float(f[sel][np.argmax(v[sel])]), B, 100 * np.mean(v[sel] <= 2), eff.min(), eff.mean(), rE,
        json.dumps({k: round(float(xx), 2) for k, xx in zip(keys, x)}), (time.time() - t0) / 60,
        "ЛУЧШИЙ" if best[1] == tag else ""))
    log.flush()
    return J + pen


u0 = (np.array([X0[k] for k in keys]) - lo) / (hi - lo)
sim = [u0] + [u0 + 0.12 * np.eye(len(keys))[i] * (1 if u0[i] < 0.8 else -1) for i in range(len(keys))]
log.write("старт %s: base=%s X0=%s\n" % (name, json.dumps(BASE), json.dumps(X0)))
log.flush()
minimize(evaluate, u0, method="Nelder-Mead", options=dict(maxfev=MAXEV, initial_simplex=np.array(sim),
                                                          xatol=0.005, fatol=0.005))
log.write("КОНЕЦ: лучший %s J=%.3f\n" % (best[1], best[0]))
log.flush()
print("лучший", best, flush=True)
