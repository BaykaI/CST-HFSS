# -*- coding: utf-8 -*-
"""Подбор размеров миниатюрного варианта по CST (как opt.py, но через langemini.run: с приведением плоскостей портов).

Невязки на пяти частотах полосы 10,7-14,5 ГГц: комплексные S11, S22, S33, S44 (согласование) и S41, S32 (развязка),
приведённые к пределу 0,13 (K_стU 1,3); разность уровней выходов, приведённая к 0,5 дБ; отклонение разности фаз от 90 градусов,
приведённое к 5 градусам. Метод наименьших квадратов, якобиан конечными разностями, журнал results/opt_<серия>.json.

  python miniopt.py <серия> <файл задания json> [сетка] [наибольшее число расчётов]
задание: {"base": {...}, "knobs": {"w": [старт, мин, макс, шаг], ...}}
"""
import json
import sys
import time
import traceback

import numpy as np
from scipy.optimize import least_squares

import langelib as ll
import langemetrics as lm
import langemini as mi

series = sys.argv[1]
JOB = json.loads(open(sys.argv[2], encoding="utf-8").read())
MESHN = sys.argv[3] if len(sys.argv) > 3 else "fd1"
BUDGET = int(sys.argv[4]) if len(sys.argv) > 4 else 25
BASE, KN = JOB["base"], list(JOB["knobs"])
X0 = np.array([JOB["knobs"][k][0] for k in KN], float)
LO = np.array([JOB["knobs"][k][1] for k in KN], float)
HI = np.array([JOB["knobs"][k][2] for k in KN], float)
ST = np.array([JOB["knobs"][k][3] for k in KN], float)
WIMB = float(JOB.get("w_imb", 1.0))
IMB0 = float(JOB.get("imb0", 0.0))     # сдвиг цели по разбалансу: грубая сетка завышает связь примерно на 0,3 дБ
FQ = (10.7, 11.65, 12.6, 13.55, 14.5)
LOG = ll.RES / ("opt_%s.json" % series)
hist = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
de = [None]
nrun = [0]
NRES = len(FQ) * 14


class Stop(Exception):
    pass


def residuals(f, S):
    r = []
    for q in FQ:
        k = int(np.argmin(abs(f - q)))
        for (i, j) in ((0, 0), (1, 1), (2, 2), (3, 3), (3, 0), (2, 1)):
            r += [S[k, i, j].real / 0.13, S[k, i, j].imag / 0.13]
        r.append(WIMB * (lm.db(S[k, 2, 0]) - lm.db(S[k, 1, 0]) - IMB0) / 0.5)
        r.append(lm.wrap(np.degrees(np.angle(S[k, 2, 0] / S[k, 1, 0])) - 90.0) / 5.0)
    return np.array(r, float)


def evalx(x):
    P = dict(BASE)
    for k, v in zip(KN, x):
        P[k] = round(float(v), 4)
    try:
        Pf = mi.prep(P)
        key = ll.cache_key(Pf, MESHN)
    except Exception as e:
        print("  отказ параметров:", e, flush=True)
        return np.full(NRES, 8.0), None
    for h in hist:
        if h["key"] == key:
            f, S = lm.read_snp(h["snp"])
            return residuals(f, S), h
    if nrun[0] >= BUDGET:
        raise Stop()
    nrun[0] += 1
    tag = "%s_%03d" % (series, len(hist) + 1)
    m = None
    for attempt in (1, 2):
        try:
            if de[0] is None:
                de[0] = ll.start_de()
            m = mi.run(de[0], P, tag, mesh=MESHN, keep=False, log=lambda *a: None)
            break
        except ValueError as e:                      # геометрия не строится: большая невязка
            print("  отказ геометрии:", e, flush=True)
            return np.full(NRES, 8.0), None
        except Exception:
            traceback.print_exc()
            try:
                de[0].close()
            except Exception:
                pass
            de[0] = None
    if m is None:
        return np.full(NRES, 8.0), None
    f, S = lm.read_snp(m["snp"])
    r = residuals(f, S)
    h = dict(key=key, tag=m["tag"], x={k: P[k] for k in KN}, goal=m["goal"], cost=float(r @ r), snp=m["snp"],
             imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]], vswr=m["vswr_max"], iso=m["iso_min"],
             loss=m["loss_max"], t_min=m["t_min"], params=m["params"])
    hist.append(h)
    LOG.write_text(json.dumps(hist, indent=1, ensure_ascii=False), encoding="utf-8")
    print("[%s] %s %s | невязка %.1f цель %.2f | разбаланс %+.2f/%+.2f дБ, фаза %+.1f/%+.1f, K_стU %.2f, развязка %.1f дБ, "
          "потери %.2f дБ" % (time.strftime("%H:%M"), m["tag"], " ".join("%s=%.3f" % kv for kv in h["x"].items()), h["cost"],
                              m["goal"], m["imb_min"], m["imb_max"], m["dph_min"], m["dph_max"], m["vswr_max"], m["iso_min"],
                              m["loss_max"]), flush=True)
    best = min(hist, key=lambda q: q["goal"])
    ll.log_progress("%s, подбор: расчёт %d из %d (%.1f мин каждый), лучший пока: разбаланс %+.2f/%+.2f дБ (предел ±0,5), "
                    "K_стU %.2f (предел 1,3), развязка %.1f дБ (требование 17) / идёт поиск по CST / осталось около %.0f мин"
                    % (JOB.get("note", series), nrun[0], BUDGET, m["t_min"], best["imb"][0], best["imb"][1], best["vswr"],
                       best["iso"], (BUDGET - nrun[0]) * (m["t_min"] + 0.3)))
    return r, h


U0 = 10.0        # сдвиг нормированной переменной: шаг конечных разностей scipy относителен


def fun(u):
    x = X0 + (u - U0) * ST
    r, _ = evalx(x)
    return r


if __name__ == "__main__":
    try:
        res = least_squares(fun, np.full(len(KN), U0), bounds=(U0 + (LO - X0) / ST - 1e-9, U0 + (HI - X0) / ST + 1e-9),
                            diff_step=float(JOB.get("diff", 1.0)) / U0, x_scale=1.0, xtol=0.02, ftol=1e-3, max_nfev=30)
        print("least_squares:", res.message)
    except Stop:
        print("исчерпано число расчётов")
    if hist:
        for nm, key in (("по сумме квадратов невязок", "cost"), ("по целевой функции", "goal")):
            b = min(hist, key=lambda q: q[key])
            print("ЛУЧШАЯ %s: %s %s | цель %.3f невязка %.1f | разбаланс %+.2f/%+.2f, фаза %+.1f/%+.1f, K %.2f, развязка %.1f, "
                  "потери %.2f" % (nm, b["tag"], b["x"], b["goal"], b["cost"], b["imb"][0], b["imb"][1], b["dph"][0], b["dph"][1],
                                   b["vswr"], b["iso"], b["loss"]))
