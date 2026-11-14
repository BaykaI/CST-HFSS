# -*- coding: utf-8 -*-
"""Параллельный поиск по образцу для антенны на метаповерхности (mant.py): за раунд считаются все точки
центр ± шаг по каждому параметру; часть на кластере CST DC (dcvk.run_dc), одна локально.
python opt_dc.py <конфиг.json> [раундов=6]
Конфиг: {"pfx": "o1", "base": "файл.json", "fix": {...}, "names": [...], "step": [...], "lim": {имя: [мин, макс]},
         "ndc": 3, "nloc": 1, "ff": [...], "B2": [2.38, 2.50]}
Журнал logs_<pfx>.txt, лучший <pfx>_best.json."""
import json
import queue
import subprocess
import sys
import threading
import time

import numpy as np

import batch
import dcvk
import mant
import vklib

ROOT = mant.ROOT
A = json.load(open(sys.argv[1], encoding="utf-8"))
NR = int(sys.argv[2]) if len(sys.argv) > 2 else 6
PFX = A["pfx"]
dcvk.LOG = ROOT / ("logs_%s.txt" % PFX)
NAMES, STEP = A["names"], list(A["step"])
FF = A.get("ff", [2.38, 2.41, 2.44, 2.47, 2.50])
batch.B1, batch.B2 = (2.35, 2.55), tuple(A.get("B2", (2.38, 2.50)))
base = json.load(open(ROOT / A["base"], encoding="utf-8"))
base = base.get("params", base)
vklib.DEFAULT = {}

jobs, res, rlock = queue.Queue(), {}, threading.Lock()
count = [0]


def params(x):
    P = dict(mant.DEFAULT)
    P.update(base)
    P.update(A.get("fix", {}))
    for n, v in zip(NAMES, x):
        P[n] = round(float(v), 3)
    return P


def cost(o):
    r = batch.metrics(o)
    k = [q if s == "R" else -q for _, s, q in batch.ellip(o)]
    c = 2.0 * max(0.0, r["v2"] - 1.35) + (1 - float(np.mean(k))) + 2.0 * max(0.0, 0.75 - min(k))
    return c, r


def worker(wid, local):
    de = dcvk.start_de()
    while True:
        job = jobs.get()
        if job is None:
            break
        key, tag, P = job
        t0 = time.time()
        out = None
        for attempt in (1, 2):
            try:
                o = dcvk.run_dc(de, P, tag, FF, mant.MESH["fd"], local=local)
                c, r = cost(o)
                out = c
                dcvk.wlog("[%s%d] " % ("L" if local else "f", wid) + dcvk.report(tag, P, NAMES, o, (time.time() - t0) / 60)
                          + " | ЦЕЛЬ %.3f" % c)
                break
            except Exception as e:  # noqa: BLE001
                dcvk.wlog("%s [%d] %s ОШИБКА (попытка %d) %s" % (time.strftime("%H:%M"), wid, tag, attempt, str(e).strip()[-200:]))
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(de.pid())], capture_output=True, timeout=60)
                except Exception:
                    pass
                time.sleep(5)
                de = dcvk.start_de()
        with rlock:
            res[key] = 1e3 if out is None else out
        jobs.task_done()
    try:
        de.close()
    except Exception:
        pass


def ok(x):
    for n, v in zip(NAMES, x):
        lo, hi = A["lim"][n]
        if not lo <= v <= hi:
            return False
    P = params(x)
    return abs(P["yf"]) <= P["Lp"] / 2 - 1.0 and 14.5 * max(P["fs"], P.get("fsy") or 0) * P["p"] / 16 <= P["p"] - 0.3


def evaluate(xs):
    todo = []
    for x in xs:
        key = tuple(np.round(x, 3))
        if key in res or not ok(x) or key in [t[0] for t in todo]:
            continue
        count[0] += 1
        todo.append((key, "%s%03d" % (PFX, count[0]), params(x)))
    for t in todo:
        jobs.put(t)
    jobs.join()
    return [res.get(tuple(np.round(x, 3)), 1e3) for x in xs]


if __name__ == "__main__":
    th = [threading.Thread(target=worker, args=(i, i >= A.get("ndc", 3)), daemon=True)
          for i in range(A.get("ndc", 3) + A.get("nloc", 1))]
    for t in th:
        t.start()
        time.sleep(8)
    x = np.array(A["x0"], float)
    nd = len(x)
    extra = []
    best = None
    for rnd in range(NR):
        cand = [x] + [x + s * np.eye(nd)[k] * STEP[k] for k in range(nd) for s in (1, -1)] + extra
        c = evaluate(cand)
        c0 = c[0]
        ib = int(np.argmin(c))
        # составной шаг: по каждой координате лучшее из направлений, если оно лучше центра
        d = np.zeros(nd)
        for k in range(nd):
            cp, cm = c[1 + 2 * k], c[2 + 2 * k]
            if min(cp, cm) < c0:
                d[k] = STEP[k] if cp < cm else -STEP[k]
        dcvk.wlog("РАУНД %d: центр %.3f, лучший %.3f (%s), шаги %s" % (
            rnd + 1, c0, c[ib], " ".join("%s=%.3f" % q for q in zip(NAMES, cand[ib])), " ".join("%.3g" % s for s in STEP)))
        if c[ib] < c0 - 1e-4:
            x = np.array(cand[ib], float)
            extra = [cand[0] + d] if np.count_nonzero(d) > 1 else []
        else:
            STEP = [s / 2 for s in STEP]
            extra = []
        if best is None or c[ib] < best:
            best = c[ib]
            (ROOT / ("%s_best.json" % PFX)).write_text(
                json.dumps(dict(cost=best, params=params(cand[ib])), ensure_ascii=False, indent=1), encoding="utf-8")
    for _ in th:
        jobs.put(None)
    for t in th:
        t.join(timeout=120)
    dcvk.wlog("ГОТОВО %s: цель %.3f" % (PFX, best))
