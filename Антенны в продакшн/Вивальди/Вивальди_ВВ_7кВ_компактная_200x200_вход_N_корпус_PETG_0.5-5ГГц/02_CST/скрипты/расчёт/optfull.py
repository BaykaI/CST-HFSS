# -*- coding: utf-8 -*-
"""Оптимизация формы на облегчённой ПОЛНОЙ модели (кабель RG-213 + балун, без ферритов, кабель 130-150 мм,
запас 100 мм; ~4-6 мин на вариант), Нелдер-Мид, один CST, сторож зависаний + повтор, кэш с диска.
python optfull.py <имя> <cfg.json>;  cfg: {"base": tag | params.json, "maxev": N, "X0": {...}, "band": [0.5, 5.0],
"target": 1.5, "wE": 0.2}.  Переменные: rl = R*L, qd = Q*yd, kc = xc/xg, kd = yd/L, xa, xe, Lb, Wb, hl (рамка).
Цель J = КСВНмакс + 0,5*КСВНсред + 2*сред(max(0, КСВН - target)) - wE*rE (полоса band)."""
import hashlib
import json
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
ENV = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
sys.path.insert(0, str(D))
import fullq  # noqa: E402

name = sys.argv[1]
cfg = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
BASE = fullq.params({"base": cfg["base"], **cfg.get("FIX", {})})
X0, MAXEV = cfg["X0"], int(cfg.get("maxev", 40))
BAND, TGT, WE = tuple(cfg.get("band", (0.5, 5.0))), float(cfg.get("target", 1.5)), float(cfg.get("wE", 0.2))
LIM = dict(rl=(2.5, 14.0), qd=(1.0, 7.0), kc=(0.55, 1.0), kd=(0.2, 0.85), xa=(5.0, 40.0), xe=(1.25, 3.0),
           Lb=(5.0, 250.0), Wb=(8.0, 30.0), hl=(20.0, 44.0), ft=(5.0, 120.0), fc=(5.0, 150.0), Tb=(4.0, 14.0),
           Lbal=(25.0, 45.0), mix=(0.2, 1.0), pw=(1.2, 6.0), ysl=(60.0, 130.0), rsl=(3.2, 5.0),
           ytg=(45.0, 120.0))
HV = bool(cfg.get("hv", False))
HV_AIR, HV_TRI = float(cfg.get("hv_air", 2.5)), float(cfg.get("hv_tri", 1.0))
HV_PE = float(cfg.get("hv_pe", 99.0))      # предел поля в пластике (печатный корпус: поры)
keys = list(X0)
lo = np.array([LIM[k][0] for k in keys])
hi = np.array([LIM[k][1] for k in keys])
log = open(D / "logs" / ("optfull_%s.log" % name), "a", encoding="utf-8")
cache, best = {}, [1e9, None]


def make_P(x):
    P = dict(BASE)
    q = dict(rl=P["R"] * P["yh"], qd=P["Q"] * P["yd"], kc=P["xc"] / P["xg"], kd=P["yd"] / P["yh"])
    q.update({k: float(v) for k, v in zip(keys, x)})
    P.update(R=q["rl"] / P["yh"], yd=q["kd"] * P["yh"], xc=q["kc"] * P["xg"])
    P["Q"] = q["qd"] / P["yd"]
    for k in ("xa", "xe", "Lb", "Wb", "hl", "ft", "fc", "Tb", "Lbal", "mix", "pw", "ysl", "rsl", "ytg"):
        if k in q:
            P[k] = q[k]
    if float(P.get("ytg", 0)) > 0:          # язык вкладыша: не дальше конца канта - 5 мм, не короче Lb + 5
        P["ytg"] = float(np.clip(P["ytg"], P["Lb"] + 5.0, max(P["Lb"] + 5.0, P.get("ysl", 1e3) - 5.0)))
    if P.get("wl", 0) > 0:
        P["Lext"] = max(P.get("Lext", 130.0), P["hl"] + P["wl"] + 30.0)
    return {k: (round(v, 5) if isinstance(v, float) else v) for k, v in P.items()}


def run_one(tag, P):
    rd = D / "runs" / tag
    if (rd / "p7.json").exists() and (rd / "res.npz").exists():
        return True
    (D / (tag + ".json")).write_text(json.dumps(P, ensure_ascii=False, indent=0), encoding="utf-8")
    for attempt in (1, 2):
        with open(D / "logs" / (tag + ".txt"), "w", encoding="utf-8") as fh:
            if HV:      # расчёт сразу с датчиками E (td7: импульс 7 кВ) - пробой входит в цель
                subprocess.run([PY, str(D / "td7.py"), tag, str(D / (tag + ".json")), "7000"], stdout=fh,
                               stderr=subprocess.STDOUT, env=ENV)
            else:
                subprocess.run([PY, str(D / "v7lib.py"), tag, str(D / (tag + ".json"))], stdout=fh,
                               stderr=subprocess.STDOUT, env=ENV)
        if (rd / "res.npz").exists():
            break
        log.write("повтор %s\n" % tag)
        log.flush()
    if not (rd / "res.npz").exists():
        return False
    with open(D / "logs" / (tag + "_p7.txt"), "w", encoding="utf-8") as fh:
        subprocess.run([PY, str(D / "p7.py"), tag], stdout=fh, stderr=subprocess.STDOUT, env=ENV)
    return (rd / "p7.json").exists()


def evaluate(u):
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
    try:
        ok = run_one(tag, P)
    except Exception:
        log.write("ОШИБКА %s\n%s\n" % (tag, traceback.format_exc()))
        ok = False
    if not ok:
        cache[key] = 50.0
        log.write("ОШИБКА %s\n" % tag)
        log.flush()
        return 50.0 + pen
    rd = D / "runs" / tag
    z = np.load(rd / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    sel = (f >= BAND[0]) & (f <= BAND[1])
    p = json.load(open(rd / "p7.json", encoding="utf-8"))
    rE = p["rE_pk_90_90"] / 1e3
    A, B, C = float(v[sel].max()), float(v[sel].mean()), float(np.mean(np.maximum(0, v[sel] - TGT)))
    J = A + 0.5 * B + 2.0 * C - WE * rE
    hvs = ""
    if HV and (rd / "td7.json").exists():
        import hvq
        h = hvq.hv_classify(tag)
        J += 2.0 * max(0.0, h["air"][0] - HV_AIR) + 3.0 * max(0.0, h["tri"][0] - HV_TRI) + 2.0 * max(0.0, h["pe"][0] - HV_PE)
        hvs = " пробой: воздух %.2f, тройная %.2f, ПЭ %.2f" % (h["air"][0], h["tri"][0], h["pe"][0])
    cache[key] = J
    if J < best[0]:
        best[0], best[1] = J, tag
    frac = float(np.mean(v[sel] <= TGT))
    log.write("%s J=%.3f КСВНмакс=%.2f@%.2f сред=%.2f доля<=%.1f: %.0f%% rE=%.2f кВ %s %.1fмин %s%s\n" % (
        tag, J, A, float(f[sel][np.argmax(v[sel])]), B, TGT, 100 * frac, rE,
        json.dumps({k: round(float(xx), 4) for k, xx in zip(keys, x)}), (time.time() - t0) / 60,
        "ЛУЧШИЙ" if best[1] == tag else "", hvs))
    log.flush()
    return J + pen


q0 = dict(rl=BASE["R"] * BASE["yh"], qd=BASE["Q"] * BASE["yd"], kc=BASE["xc"] / BASE["xg"], kd=BASE["yd"] / BASE["yh"],
          xa=BASE["xa"], xe=BASE["xe"], Lb=BASE["Lb"], Wb=BASE["Wb"], hl=BASE.get("hl", 112.0),
          ft=BASE.get("ft", 20.0), fc=BASE.get("fc", 30.0), Tb=BASE.get("Tb", 8.0), Lbal=BASE.get("Lbal", 80.0),
          mix=BASE.get("mix", 1.0), pw=BASE.get("pw", 2.0), ysl=BASE.get("ysl", 100.0), rsl=BASE.get("rsl", 3.5),
          ytg=BASE.get("ytg", 70.0))
X0 = {k: (q0[k] if v is None else v) for k, v in X0.items()}
u0 = (np.array([X0[k] for k in keys]) - lo) / (hi - lo)
sim = [u0] + [u0 + 0.12 * np.eye(len(keys))[i] * (1 if u0[i] < 0.8 else -1) for i in range(len(keys))]
log.write("старт %s: base=%s X0=%s band=%s target=%g\n" % (name, cfg["base"], json.dumps(X0), BAND, TGT))
log.flush()
minimize(evaluate, u0, method="Nelder-Mead", options=dict(maxfev=MAXEV, initial_simplex=np.array(sim),
                                                          xatol=0.01, fatol=0.01))
log.write("КОНЕЦ: лучший %s J=%.3f\n" % (best[1], best[0]))
log.flush()
print("лучший", best, flush=True)
