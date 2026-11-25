# -*- coding: utf-8 -*-
"""Подбор метаповерхности Нелдером-Мидом через общую очередь видеокарты (сам CST не запускает).
  msopt_q.py <префикс> <start.json> vars=a,b,c mode=bw|lhcp|lp|dir [maxfev=25] [holes=1] [steps=a:1,b:0.5]
             [wK=..] [wE=..] [wC=..] [wB=..] [wD=..] [wG=..] [q=optq.json]
Каждая точка дописывается в список q (по умолчанию optq.json), её считает msq.py; клиент ждёт metrics.json
(или error.txt) и считает цель msobj.evaluate. Журнал opt_<префикс>.log, лучшее best_<префикс>.json.
holes=1 - кольца не ближе HOLE_KEEP к стойкам и плата не меньше 53 мм (крепление на стойках платы патча)."""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402
import msobj  # noqa: E402

STEPS = dict(gm=1.0, pm=1.0, pmy=1.0, am=1.0, amy=1.0, wm=0.5, cm=1.0, tm=0.3, Sm=8.0, rot=5.0, eps_m=0.4, cscale=0.4)
LIM = dict(gm=(0.5, 90.0), pm=(5.0, 60.0), pmy=(5.0, 60.0), am=(3.0, 60.0), amy=(3.0, 60.0), wm=(0.3, 5.0),
           cm=(0.0, 9.0), tm=(0.5, 3.2), Sm=(40.0, 200.0), rot=(-90.0, 180.0), eps_m=(2.0, 10.0), cscale=(0.0, 1.0))

prefix = sys.argv[1]
start = json.load(open(sys.argv[2], encoding="utf-8"))
kw = dict(a.split("=", 1) for a in sys.argv[3:])
VARS = kw["vars"].split(",")
MODE = kw.get("mode", "bw")
MAXFEV = int(kw.get("maxfev", 25))
HOLES = kw.get("holes", "1") == "1"
for s_ in filter(None, kw.get("steps", "").split(",")):
    k, v = s_.split(":")
    STEPS[k] = float(v)
W = {k: float(kw[k]) for k in ("wK", "wE", "wC", "wB", "wD", "wG", "fc", "sh") if k in kw}
QF = mslib.ROOT / kw.get("q", "optq.json")
LOCK = mslib.ROOT / (QF.stem + ".lock")
LOG = mslib.ROOT / ("opt_%s.log" % prefix)
BEST = mslib.ROOT / ("best_%s.json" % prefix)


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def full_params(P):
    f = dict(mslib.PL.DEFAULT)
    f.update(mslib.BASE)
    f.update(mslib.MS_DEFAULT)
    f.update(P)
    return f


def enqueue(tag, P):
    t0 = time.time()
    while True:
        try:
            fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.time() - t0 > 60:          # брошенная блокировка
                try:
                    LOCK.unlink()
                except Exception:
                    pass
            time.sleep(0.5)
    try:
        lst = json.load(open(QF, encoding="utf-8")) if QF.exists() else []
        if tag not in [t for t, _ in lst]:
            lst.append([tag, P])
            tmp = QF.with_suffix(".tmp_" + prefix)
            tmp.write_text(json.dumps(lst, ensure_ascii=False, indent=0), encoding="utf-8")
            os.replace(tmp, QF)
    finally:
        os.close(fd)
        LOCK.unlink()


def wait_result(tag, timeout=4 * 3600):
    d = mslib.ROOT / "runs" / tag
    t0 = time.time()
    while time.time() - t0 < timeout:
        if (d / "metrics.json").exists() and (d / "data.npz").exists():
            time.sleep(2)
            return "ok"
        if (d / "error.txt").exists():
            return (d / "error.txt").read_text(encoding="utf-8")[:300]
        time.sleep(15)
    return "таймаут"


MSKEYS = ("ms", "Nm", "pm", "pmy", "am", "amy", "wm", "cm", "rot", "ccut", "cscale", "hcut", "Nmy", "mesh_fine", "mesh_xf", "tm", "gm", "Sm", "ms_shape",
          "ms_side", "eps_m", "tand_m")


SUBS = ("low", "top2")                                   # вложенные платы: нижняя и третья (над основной)


def _norm(d):
    return json.dumps({k: (round(float(v), 3) if isinstance(v, (int, float)) else v) for k, v in d.items()},
                      sort_keys=True) if d else ""


def mskey(F):
    k = tuple(round(float(F.get(k) or 0.0), 3) for k in MSKEYS) + (_norm(F.get("low")),)
    return k + ((_norm(F.get("top2")),) if F.get("top2") else ())


def gv(P, v):
    """Значение переменной v ("am", "low.am", "top2.gm") в словаре параметров."""
    if "." in v:
        b, k = v.split(".", 1)
        return P[b][k]
    return P[v]


def sv(P, v, val):
    if "." in v:
        b, k = v.split(".", 1)
        P[b][k] = val
    else:
        P[v] = val


def existing():
    """Уже посчитанные варианты: ключ параметров МП -> тег (чтобы не считать повторно)."""
    idx = {}
    for mf in (mslib.ROOT / "runs").glob("*/metrics.json"):
        try:
            p = json.load(open(mf, encoding="utf-8"))["params"]
            idx.setdefault(mskey(p), mf.parent.name)
        except Exception:
            pass
    return idx


cache = {}
state = dict(n=0, best=None)


def evaluate(x):
    P = dict(start)
    for b in SUBS:
        if b in P:
            P[b] = dict(P[b])
    for v, val in zip(VARS, x):
        lo, hi = LIM[v.split(".")[-1]]
        sv(P, v, round(float(np.clip(val, lo, hi)), 3))
    out_pen = sum(max(0.0, LIM[v.split(".")[-1]][0] - val) + max(0.0, val - LIM[v.split(".")[-1]][1]) for v, val in zip(VARS, x))
    key = tuple(gv(P, v) for v in VARS)
    if key in cache:
        return cache[key] + out_pen
    F = full_params(P)
    err = mslib.check_geom(F)
    if not err and HOLES:
        hc = mslib.hole_clearance(F)
        if hc < mslib.HOLE_KEEP:
            err = "кольца у стоек: %.2f мм < %.1f" % (hc, mslib.HOLE_KEEP)
        elif F["Sm"] < 53.0:
            err = "плата меньше 53 мм, не встаёт на стойки"
    if err:
        J = 10.0 + 5 * out_pen
        log("  нельзя:", err, {v: gv(P, v) for v in VARS}, "J=%.2f" % J)
        cache[key] = J
        return J
    old = existing().get(mskey(F))
    if old:
        tag = old
        log("  точка уже посчитана:", tag)
    else:
        state["n"] += 1
        tag = "%s_%03d" % (prefix, state["n"])
        if not (mslib.ROOT / "runs" / tag / "metrics.json").exists():
            enqueue(tag, P)
    st = wait_result(tag)
    if st != "ok":
        log("  ОШИБКА", tag, st)
        cache[key] = 20.0
        return 20.0
    J, s = msobj.evaluate(MODE, msobj.load(tag), W)
    cache[key] = J
    log("  %s %s | %s" % (tag, " ".join("%s=%g" % (v, gv(P, v)) for v in VARS),
                          " ".join("%s=%s" % (k, ("%.3f" % v) if isinstance(v, float) else
                                              ("%.3f-%.3f" % tuple(v) if isinstance(v, tuple) else v)) for k, v in s.items())))
    if state["best"] is None or J < state["best"][0]:
        state["best"] = (J, tag, P)
        BEST.write_text(json.dumps(dict(J=J, tag=tag, mode=MODE, params=P, summary=s), indent=1, ensure_ascii=False,
                                   default=str), encoding="utf-8")
        log("  * лучший", tag, "J %.3f" % J)
    return J + out_pen


x0 = np.array([float((start[v.split(".", 1)[0]].get(v.split(".", 1)[1], 0.0) if "." in v
                      else start.get(v, mslib.MS_DEFAULT.get(v, 0.0))) or 0.0) for v in VARS])
sim = [x0]
for i, v in enumerate(VARS):
    x = x0.copy()
    x[i] += STEPS.get(v, STEPS[v.split(".")[-1]])
    sim.append(x)
log("старт", prefix, MODE, {v: float(x0[i]) for i, v in enumerate(VARS)}, "maxfev", MAXFEV, "шаги",
    {v: STEPS.get(v, STEPS[v.split(".")[-1]]) for v in VARS}, W)
r = minimize(evaluate, x0, method="Nelder-Mead",
             options=dict(maxfev=MAXFEV, initial_simplex=np.array(sim), xatol=0.05, fatol=0.005))
log("итог", prefix, "J %.3f" % r.fun, state["best"][1] if state["best"] else "-", "вызовов", r.nfev)
