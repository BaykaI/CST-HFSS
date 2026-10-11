# -*- coding: utf-8 -*-
"""Nelder-Mead по точной копии схемы (1:1), цель = max КСВН в B8/B3 + притяжение резонансов к центрам полос.
  opt_copy2.py tag=... [nl=7] [x_t=.. d_t=.. ...] [maxfev=120]"""
import json, sys, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
A = {k: v for k, v in (a.split("=", 1) for a in sys.argv[1:])}
f = lambda k, d: float(A.get(k, d))
SC = f("sc", 1.0)                                   # масштаб всей копии (все длины)
NOSC = {"t_sub", "t_cu", "eps", "tand", "nm", "nl", "rounded", "fmin", "fmax"}
BASE = {k: (v * SC if k not in NOSC else v) for k, v in gl.COPY.items()}
if "base" in A:                                         # абсолютные размеры из json (например, сжатая лучшая точка)
    BASE = dict(json.load(open(A["base"], encoding="utf-8"))); SC = 1.0
X = ["x_t", "d_t", "m_a", "L9f", "Lge", "xb3", "wb3", "w9"]
WIDE = f("wide", 0) > 0
if WIDE:
    X += ["wf", "we"]
FIX = dict({k: v for k, v in BASE.items() if k not in X}, cp=1.0, nl=f("nl", 7.0), fmin=0.5)
x0 = np.array([f(k, BASE[k]) for k in X])
LO = np.array([20, 8, 4, 10, 25, 15.3, 1.5, 1.0]) * SC; HI = np.array([70, 45, 11.2, 70, 80, 45, 10, 11.0]) * SC
if WIDE:
    LO = np.r_[LO, 0.6, 0.5]; HI = np.r_[HI, 5.0, 3.0]
TAG = A.get("tag", "optcopy2"); LOG = gl.ROOT / (TAG + ".log"); hist = []
FC = (0.92, 1.795)


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a); print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def reson(tag):
    d = np.load(gl.ROOT / "runs" / tag / "s11.npz"); fr = d["f"]; g = np.abs(d["s11"])
    v = (1 + g) / (1 - np.minimum(g, 0.9999))
    out = []
    for a, b in ((0.5, 1.35), (1.35, 2.6)):
        m = (fr >= a) & (fr <= b); out.append(float(fr[m][np.argmin(v[m])]))
    return out


de = gl.start_de(); log("CST pid", de.pid(), FIX)


def ev(v):
    global de
    v = np.clip(v, LO, HI); P = dict(FIX, **dict(zip(X, map(float, v))))
    Lb = P["Lb"]
    if (P["x_t"] < P["xb3"] + P["wb3"] + 1 or P["x_t"] + P["d_t"] + 3 > Lb - 2 or (P["Lge"] + 2 > Lb - P["L9f"] and P["Wb"] / 2 - P["wf"] < P.get("Wc", P["Wb"]) / 2 + 3)
            or P.get("Wc", P["Wb"]) > P["Wb"] or P["xb3"] + P["wb3"] > Lb - P["L9f"] - 2
            or P["Lge"] < P["xb3"] + P["wb3"] or P["w9"] > P["Wb"] - 2 * P.get("wf", 1.0) - 1
            or (P["d_t"] - P["m_w"]) / (2 * (P["nl"] - 1)) < P["m_w"] / 2 + 0.2
            or P["m_a"] / 2 > (P.get("Wc", P["Wb"]) / 2 - P["we"] - 0.8 if P["x_t"] < P["Lge"] else P["Wb"] / 2 - P["wf"] - 1) or P["iy1"] >= P["rcl"] or P["iy2"] - P["iy1"] < 0.3
            or P["x_t"] + P["m_w"] / 2 - (P["d_t"] - P["m_w"]) / (2 * (P["nl"] - 1)) < P["xb3"] + P["wb3"] + 0.3):
        return 60.0
    tag = "%s_%03d" % (TAG, len(hist) + 1)
    try:
        m = gl.run_design(de, P, tag, keep=False)
        f1, f2 = reson(tag)
    except Exception as e:
        log("ОТКАЗ", tag, repr(e)[:200])
        if not de.is_connected(): de = gl.start_de()
        return 60.0
    vm = max(m["vswr1"], m["vswr2"])
    pen = 20 * sum(max(0.0, abs(np.log(fx / fc)) - 0.03) for fx, fc in zip((f1, f2), FC))
    cost = vm + pen
    hist.append(dict(P=P, vswr1=m["vswr1"], vswr2=m["vswr2"], f1=f1, f2=f2, cost=cost))
    log("%3d %s -> B8 %.2f  B3 %.2f  рез %.0f/%.0f МГц  КСВН %.2f  цель %.2f" % (
        len(hist), " ".join("%s=%.2f" % (k, P[k]) for k in X), m["vswr1"], m["vswr2"], f1 * 1e3, f2 * 1e3, vm, cost))
    return cost


BND = dict(x_t=(20, 70), d_t=(8, 45), m_a=(4, 11.2), L9f=(10, 70), Lge=(25, 80), xb3=(15.3, 45), wb3=(1.5, 10),
           w9=(1, 11), wf=(0.6 / 1.3, 5 / 1.3), we=(0.5 / 1.3, 3 / 1.3), w_c=(0.15, 1.2), iy1=(0.8, 1.8), rcl=(1.0, 2.5))
if "base" in A:
    BND.update(Wc=(12, 40), L9f=(10, 95), m_a=(4, 58), w9=(1, 30), wf=(0.6, 10), we=(0.5, 6), Wb=(15, 60), w_c=(0.2, 1.6), iy1=(1.0, 2.4))
if "xs" in A:                                           # свой набор параметров: xs=x_t,L9f,...
    X = A["xs"].split(",")
    FIX = dict({k: f(k, v) for k, v in BASE.items() if k not in X}, cp=1.0, nl=f("nl", 7.0), fmin=0.5)
    x0 = np.array([f(k, BASE[k]) for k in X])
    LO = np.array([BND[k][0] for k in X]) * SC; HI = np.array([BND[k][1] for k in X]) * SC
steps = [float(v) for v in A["steps"].split(",")] if "steps" in A else [3, 5, 1.2, 10, 8, 3, 1.5, 2] + ([0.8, 0.5] if WIDE else [])
minimize(ev, x0, method="Nelder-Mead", options=dict(maxfev=int(f("maxfev", 120)), xatol=0.05, fatol=0.01,
         initial_simplex=np.vstack([x0] + [x0 + np.eye(len(X))[i] * d for i, d in enumerate(steps)])))
best = min(hist, key=lambda h: max(h["vswr1"], h["vswr2"]))
(gl.ROOT / (TAG + "_best.json")).write_text(json.dumps(dict(best=best, hist=hist), ensure_ascii=False, indent=1), encoding="utf-8")
log("ЛУЧШЕЕ", json.dumps(best, ensure_ascii=False)); log("DONE")
