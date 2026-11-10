# -*- coding: utf-8 -*-
"""Оптимизация формы компактной Вивальди при заданных W x L (быстрая модель v7fast, Нелдер-Мид, один CST).
python opt7.py <имя> <cfg.json>;  cfg: {"W":..,"L":..,"X0":{..},"FIX":{..},"maxev":N}
Переменные (безразмерные): rl = R*L, qd = Q*yd, kc = xc/xg, kd = yd/L, xa, xe, Lb, Tb, Wb.
Цель J = КСВН макс(0,6-5 ГГц) + 0,5*КСВН средн(0,5-5) + 0,15*max(0, КСВН(0,5) - 3) - 0,25*rE(кВ, ось, имп. паспорта)
+ штраф 0,5 за минимум КСВН < 1,3 вне 0,5-5 ГГц (минимумы - в полосе)."""
import hashlib
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7fast as FS  # noqa: E402

V, L = FS.V, FS.L
sys.stdout.reconfigure(encoding="utf-8")
name = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
W, LL, X0, FIX, MAXEV = cfg["W"], cfg["L"], cfg["X0"], cfg.get("FIX", {}), int(cfg.get("maxev", 60))
BMAX = tuple(cfg.get("band_max", (0.6, 5.0)))     # полоса, где минимизируется максимум КСВН
WE = float(cfg.get("wE", 0.25))                    # вес поля на оси, 1/кВ
LOWCAP = float(cfg.get("lowcap", 99.0))            # мягкий штраф: КСВН ниже BMAX[0] выше LOWCAP
LIM = dict(rl=(2.5, 12.0), qd=(1.0, 6.0), kc=(0.55, 1.0), kd=(0.2, 0.85), xa=(5.0, 35.0), xe=(1.25, 3.0),
           Lb=(20.0, 160.0), Tb=(4.0, 12.0), Wb=(8.0, 30.0))
keys = list(X0)
lo = np.array([LIM[k][0] for k in keys])
hi = np.array([LIM[k][1] for k in keys])
log = open(L.ROOT / "logs" / ("opt_%s.log" % name), "a", encoding="utf-8")
cache, best = {}, [1e9, None]
de = V.start_de()


def make_P(x):
    q = dict(rl=6.576, qd=3.36, kc=0.9, kd=0.48)
    q.update({k: float(v) for k, v in zip(keys, x)})
    fx = {k: v for k, v in q.items() if k in ("xa", "xe", "Lb", "Tb", "Wb")}
    P = FS.params(dict(W=W, L=LL, **FIX, **fx))
    P.update(R=q["rl"] / LL, yd=q["kd"] * LL, xc=q["kc"] * W / 2)
    P["Q"] = q["qd"] / P["yd"]
    return {k: (round(v, 5) if isinstance(v, float) else v) for k, v in P.items()}


def evaluate(u):
    global de
    x = lo + (hi - lo) * np.clip(u, 0, 1)
    pen = float(np.sum(np.maximum(0, u - 1) + np.maximum(0, -u))) * 10
    P = make_P(x)
    if P["xc"] <= P["xa"] + 15:
        return 50.0 + pen
    key = hashlib.md5(json.dumps(P, sort_keys=True).encode()).hexdigest()[:8]
    if key in cache:
        return cache[key] + pen
    tag = "%s_%s" % (name, key)
    t0 = time.time()
    rd = L.ROOT / "runs" / tag
    try:
        if (rd / "pulse7.json").exists() and (rd / "res.npz").exists():      # уже посчитан (перезапуск оптимизации)
            p = json.load(open(rd / "pulse7.json", encoding="utf-8"))
        else:
            for attempt in (1, 2):                 # сторож снимает зависший решатель -> повтор того же варианта
                try:
                    V.run_design(de, P, tag, ff=True)
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    log.write("повтор %s после сбоя решателя\n" % tag)
                    log.flush()
                    try:
                        de.close()
                    except Exception:
                        pass
                    de = V.start_de()
            p = FS.pulse(tag)
    except Exception:
        log.write("ОШИБКА %s\n%s\n" % (tag, traceback.format_exc()))
        log.flush()
        try:
            de.close()
        except Exception:
            pass
        de = V.start_de()
        cache[key] = 50.0
        return 50.0 + pen
    z = np.load(L.ROOT / "runs" / tag / "res.npz")
    f, v = z["f"], V.vswr(z["s50"])
    b1, b2 = (f >= BMAX[0]) & (f <= BMAX[1]), (f >= 0.5) & (f <= 5.0)
    blow = (f >= 0.5) & (f < BMAX[0])
    A, B, C = float(v[b1].max()), float(v[b2].mean()), float(np.interp(0.5, f, v))
    mins = [(f[i], v[i]) for i in range(1, len(v) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1] and v[i] < 1.3]
    out_min = sum(1 for fm, vm in mins if fm < 0.5 or fm > 5.0)
    rE = p["rE_90_90"] / 1e3
    lowpen = 0.2 * max(0.0, float(v[blow].max()) - LOWCAP) if blow.any() else 0.0
    J = A + 0.5 * B + 0.15 * max(0.0, C - 3.0) - WE * rE + 0.5 * out_min + lowpen
    cache[key] = J
    if J < best[0]:
        best[0], best[1] = J, tag
    log.write("%s J=%.3f КСВНмакс(полоса)=%.2f@%.2f сред=%.2f КСВН(0,5)=%.2f rE=%.2f кВ отраж=%.0f%% %s %.1fмин %s\n" % (
        tag, J, A, float(f[b1][np.argmax(v[b1])]), B, C, rE, 100 * p["refl"],
        json.dumps({k: round(float(xx), 4) for k, xx in zip(keys, x)}), (time.time() - t0) / 60,
        "ЛУЧШИЙ" if best[1] == tag else ""))
    log.flush()
    return J + pen


u0 = (np.array([X0[k] for k in keys]) - lo) / (hi - lo)
sim = [u0] + [u0 + 0.15 * np.eye(len(keys))[i] * (1 if u0[i] < 0.8 else -1) for i in range(len(keys))]
log.write("старт %s: W=%g L=%g FIX=%s X0=%s\n" % (name, W, LL, json.dumps(FIX), json.dumps(X0)))
log.flush()
try:
    minimize(evaluate, u0, method="Nelder-Mead", options=dict(maxfev=MAXEV, initial_simplex=np.array(sim),
                                                              xatol=0.01, fatol=0.01))
    log.write("КОНЕЦ: лучший %s J=%.3f\n" % (best[1], best[0]))
finally:
    log.flush()
    try:
        de.close()
    except Exception:
        pass
print("лучший", best, flush=True)
