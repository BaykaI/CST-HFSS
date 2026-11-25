# -*- coding: utf-8 -*-
"""Подбор размеров опорного моста Ланге прямым поиском по CST (с кэшем посчитанных точек).

Этап 1 (ньютоновский, по модам). Возбуждая порты 1 и 3 синфазно и противофазно, получаем отражения чётной и нечётной
мод: Ге = S11 + S31, Го = S11 - S31. У согласованного моста со связью C оба отражения в четвертьволновой точке
равны C по модулю, а четвертьволновые частоты мод совпадают. Четыре цели (|Ге|, |Го|, fe, fo) и четыре размера
(w, s, L, lt): якобиан конечными разностями, затем шаги Ньютона с поправкой Бройдена.
Этап 2 (доводка). Покоординатный поиск по целевой функции langemetrics.goal в рабочей полосе.

  python design.py <имя серии> '{исходные параметры}' [сетка] [число шагов Ньютона] [число проходов доводки]
"""
import json
import sys
import time
import traceback

import numpy as np

import langelib as ll
import langemetrics as lm
import modes

KN = ["w", "s", "L", "lt"]
STEP = dict(w=0.025, s=0.03, L=0.35, lt=0.35, hov=0.2, wb=0.08)
LO = dict(w=0.12, s=0.100, L=0.6, lt=0.15, hov=0.0, wb=0.12)
HI = dict(w=0.40, s=0.35, L=4.5, lt=3.0, hov=1.2, wb=0.5)
TRUST = dict(w=0.06, s=0.07, L=0.9, lt=0.7)
TARGET = np.array([0.716, 0.716, 12.7, 12.7])        # |Ге|, |Го|, fe, fo: связь 2,9 дБ, центр 12,7 ГГц
WT = np.array([1 / 0.02, 1 / 0.02, 1 / 0.3, 1 / 0.3])

series = sys.argv[1]
BASE = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
MESHN = sys.argv[3] if len(sys.argv) > 3 else "fd"
NNEWT = int(sys.argv[4]) if len(sys.argv) > 4 else 6
NPOL = int(sys.argv[5]) if len(sys.argv) > 5 else 2
WIDE = dict(fmin=2.0, fmax=22.0)
LOG = ll.RES / ("design_%s.json" % series)
hist = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
de = None
count = [0]


def clip(P):
    for k in list(STEP):
        if k in P:
            P[k] = float(min(max(P[k], LO[k]), HI[k]))
    return P


def prep(P):
    P = dict(BASE, **P)
    P.update(WIDE)
    clip(P)
    for k in KN + ["hov", "wb"]:
        if k in P:
            P[k] = round(P[k], 4)
    if P.get("jtype", "top") == "top" and float(P.get("jeps", 9.8)) <= 1.0:
        P["lj"] = round(2 * (P.get("w", ll.DEFAULT["w"]) + P.get("s", ll.DEFAULT["s"])), 4)   # проволочка от пальца к пальцу
    P["fdx"] = ll.auto_fdx(P)
    return P


def evalp(P, note=""):
    global de
    P = prep(P)
    key = ll.cache_key(ll.full_params(P), MESHN)
    for h in hist:
        if h["key"] == key:
            return h
    if de is None:
        de = ll.start_de()
    count[0] += 1
    tag = "%s_%03d" % (series, len(hist) + 1)
    try:
        m = ll.run(de, P, tag, mesh=MESHN, keep=False)
    except Exception:
        traceback.print_exc()
        try:
            de.close()
        except Exception:
            pass
        de = ll.start_de()
        m = ll.run(de, P, tag, mesh=MESHN, keep=False)
    f, S = lm.read_snp(m["snp"])
    d = modes.diag(f, S)
    h = dict(key=key, tag=m["tag"], x={k: P[k] for k in KN + ["hov", "wb"] if k in P}, diag=d, goal=m["goal"], note=note,
             imb=[m["imb_min"], m["imb_max"]], dph=[m["dph_min"], m["dph_max"]], vswr=m["vswr_max"], iso=m["iso_min"],
             loss=m["loss_max"], t_min=m["t_min"])
    hist.append(h)
    LOG.write_text(json.dumps(hist, indent=1, ensure_ascii=False), encoding="utf-8")
    print("[%s] %s  %s | |Ге| %.3f на %.1f, |Го| %.3f на %.1f | цель %.3f, разбаланс %+.2f/%+.2f, фаза %+.1f/%+.1f, K %.2f, "
          "развязка %.1f | %s" % (time.strftime("%H:%M"), m["tag"], " ".join("%s=%.3f" % kv for kv in h["x"].items()),
                                   d["ge"], d["fe"], d["go"], d["fo"], m["goal"], m["imb_min"], m["imb_max"], m["dph_min"],
                                   m["dph_max"], m["vswr_max"], m["iso_min"], note), flush=True)
    ll.log_progress("подбор опорного моста (%s): расчёт %d, цель %.2f, разбаланс %+.2f/%+.2f дБ, K_стU %.2f, развязка %.1f дБ / "
                    "идёт прямой поиск по CST, %.1f мин на расчёт / осталось до 30 расчётов"
                    % (series, len(hist), m["goal"], m["imb_min"], m["imb_max"], m["vswr_max"], m["iso_min"], m["t_min"]))
    return h


def yvec(h):
    d = h["diag"]
    return np.array([d["ge"], d["go"], d["fe"], d["fo"]])


def newton(x0):
    x = np.array([x0[k] for k in KN], float)
    h0 = evalp(dict(zip(KN, x)), "исходная")
    y = yvec(h0)
    J = np.zeros((4, 4))
    for j, k in enumerate(KN):
        xp = x.copy()
        xp[j] += STEP[k] if xp[j] + STEP[k] <= HI[k] else -STEP[k]
        hp = evalp(dict(zip(KN, xp)), "якобиан d" + k)
        xr = np.array([hp["x"][q] for q in KN])
        J[:, j] = (yvec(hp) - y) / (xr[j] - x[j])
    print("якобиан (строки |Ге|, |Го|, fe, fo; столбцы w, s, L, lt):\n", np.round(J, 3), flush=True)
    best = (float(np.linalg.norm((y - TARGET) * WT)), x.copy(), h0)
    for it in range(NNEWT):
        r = (TARGET - y) * WT
        A = J * WT[:, None]
        sc = np.array([TRUST[k] for k in KN])
        dx, *_ = np.linalg.lstsq(np.vstack([A * sc[None, :], 0.15 * np.eye(4)]), np.concatenate([r, np.zeros(4)]), rcond=None)
        dx = dx * sc
        g = min(1.0, 1.0 / max(np.abs(dx / sc).max(), 1e-9))
        dx *= g
        xn = np.array([min(max(x[j] + dx[j], LO[k]), HI[k]) for j, k in enumerate(KN)])
        hn = evalp(dict(zip(KN, xn)), "шаг Ньютона %d" % (it + 1))
        xn = np.array([hn["x"][q] for q in KN])
        yn = yvec(hn)
        dxr = xn - x
        if np.linalg.norm(dxr) > 1e-6:
            J += np.outer((yn - y) - J @ dxr, dxr / sc ** 2) / float((dxr / sc) @ (dxr / sc))     # поправка Бройдена
        e = float(np.linalg.norm((yn - TARGET) * WT))
        if e < best[0]:
            best = (e, xn.copy(), hn)
        x, y = xn, yn
        if e < 1.0:
            break
    return best


def polish(x0, keys, passes=2):
    cur = evalp(dict(x0), "доводка: начало")
    xb = dict(cur["x"])
    step = {k: STEP[k] * 0.5 for k in keys}
    for p in range(passes):
        improved = False
        for k in keys:
            for sg in (+1, -1):
                xt = dict(xb)
                xt[k] = xb[k] + sg * step[k]
                if xt[k] < LO[k] - 1e-9 or xt[k] > HI[k] + 1e-9:
                    continue
                ht = evalp(xt, "доводка %s%+.3f" % (k, sg * step[k]))
                if ht["goal"] < cur["goal"] - 0.005:
                    cur, xb, improved = ht, dict(ht["x"]), True
                    break
        if not improved:
            step = {k: v * 0.5 for k, v in step.items()}
    return cur


if __name__ == "__main__":
    x0 = {k: float(BASE.get(k, ll.DEFAULT[k])) for k in KN}
    if NNEWT > 0:
        e, xb, hb = newton(x0)
        print("после этапа 1: невязка %.2f, %s" % (e, hb["x"]), flush=True)
        # лучшая по целевой функции среди посчитанных
    hb = min(hist, key=lambda h: h["goal"])
    print("лучшая по цели: %s цель %.3f %s" % (hb["tag"], hb["goal"], hb["x"]), flush=True)
    if NPOL > 0:
        hb = polish(hb["x"], KN, NPOL)
    hb = min(hist, key=lambda h: h["goal"])
    print("ИТОГ %s: цель %.3f %s, расчётов в этом запуске %d, всего точек %d" % (hb["tag"], hb["goal"], hb["x"], count[0], len(hist)))
