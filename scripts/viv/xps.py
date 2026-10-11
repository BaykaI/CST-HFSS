# -*- coding: utf-8 -*-
"""Доводка ячейки Вивальди с учётом кросс-поляризации в диагональной плоскости.
Цель: J = max КСВН(0; 30E; 30H; 30D) + 0.1*среднее + 0.04*max(0, кросс_D30 + 21 дБ) (худший по 13.5/14.25/15).
Меняется только раскрыв (L, R, tip, g, l2): гребневый волновод (bw, s, g2) и переход к тракту прежние.
Поиск по образцу (компас), 4 своих экземпляра CST (cellx.py), состояние в xps/state.json.
  xps.py [раундов]"""
import json
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil

sys.path.insert(0, r"C:\WORK\viv")
import cellx_eval as ce

W = Path(r"C:\WORK\viv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
ST = W / "xps" / "state.json"
ST.parent.mkdir(exist_ok=True)
ANG = [("b0", 0, 0), ("e30", 30, 0), ("h30", 30, 90), ("d30", 30, 45)]
START = dict(L=11.0, R=0.15, tip=0.4, g=1.1, l2=5.64)
STEP = dict(L=1.0, R=0.03, tip=0.2, g=0.15, l2=0.8)
MIN = dict(L=0.15, R=0.004, tip=0.03, g=0.02, l2=0.1)
BND = dict(L=(6, 22), R=(0.02, 0.6), tip=(0.1, 3.0), g=(0.4, 2.5), l2=(0.5, 7.5))
NR = int(sys.argv[1]) if len(sys.argv) > 1 else 15
lock = threading.Lock()
cnt = [0]


def run1(p, ang):
    with lock:
        cnt[0] += 1
        tag = "x%04d_%s" % (cnt[0], ang[0])
    args = [PY, "-u", str(W / "cellx.py"), tag, str(ang[1]), str(ang[2])] + ["%s=%.5g" % kv for kv in p.items()]
    subprocess.run(args, cwd=str(W), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3600)
    try:
        o, v = ce.xpol(tag)
    except Exception:
        return None
    for q in (W / "cellx" / (tag + ".cst"), W / "cellx" / tag):
        shutil.rmtree(q, ignore_errors=True) if q.is_dir() else q.unlink(missing_ok=True)
    return v, max(a for a, b, c in o)


def evaluate(pts):
    jobs = [(i, a) for i in range(len(pts)) for a in ANG]
    with ThreadPoolExecutor(4) as ex:
        rr = list(ex.map(lambda ja: run1(pts[ja[0]], ja[1]), jobs))
    out = []
    for i in range(len(pts)):
        r = rr[i * 4:(i + 1) * 4]
        if any(x is None for x in r):
            out.append(dict(J=99))
            continue
        v = [x[0] for x in r]
        xp = r[3][1]
        out.append(dict(J=max(v) + 0.1 * sum(v) / 4 + 0.04 * max(0, xp + 21), v=v, xp=xp))
    return out


def ok(p):
    return all(BND[k][0] <= p[k] <= BND[k][1] for k in p)


def main():
    if ST.exists():
        S = json.loads(ST.read_text(encoding="utf-8"))
    else:
        S = dict(cur=START, step=STEP, m=evaluate([START])[0], round=0)
        ST.write_text(json.dumps(S, indent=1), encoding="utf-8")
        print("старт", S["m"], flush=True)
    while S["round"] < NR and any(S["step"][k] > MIN[k] for k in S["step"]):
        cand = []
        for k in S["cur"]:
            for sg in (1, -1):
                p = dict(S["cur"])
                p[k] = round(p[k] + sg * S["step"][k], 5)
                if ok(p):
                    cand.append((k, p))
        res = evaluate([p for k, p in cand])
        best = min(range(len(cand)), key=lambda i: res[i]["J"])
        S["round"] += 1
        if res[best]["J"] < S["m"]["J"] - 1e-4:
            k = cand[best][0]
            S["cur"], S["m"] = cand[best][1], res[best]
            S["step"][k] *= 1.3
            print("раунд %d: %s -> J %.4f %s" % (S["round"], k, S["m"]["J"], S["m"]), S["cur"], flush=True)
        else:
            S["step"] = {k: v * 0.5 for k, v in S["step"].items()}
            print("раунд %d: без улучшения, шаг /2" % S["round"], flush=True)
        ST.write_text(json.dumps(S, indent=1), encoding="utf-8")
    print("итог", S, flush=True)


if __name__ == "__main__":
    main()
