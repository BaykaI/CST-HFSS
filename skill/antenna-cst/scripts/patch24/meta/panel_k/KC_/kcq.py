# -*- coding: utf-8 -*-
"""Варианты KC_ и постановка в очередь q6.json (под блокировкой, как enqueue в msopt_q.py).
   kcq.py check          - проверка геометрии всех вариантов
   kcq.py put тег [тег]  - поставить в очередь"""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib
QF = mslib.ROOT / "q6.json"
LOCK = mslib.ROOT / "q6.lock"
LAT = dict(Nm=3, pm=14, am=12.0, wm=1.5, tm=0.8, gm=3.0, Sm=60, ccut=1)     # решётка как в K1

def plate(a, b, g, rot=45, cm=0, low=LAT, top2=None, w=None):
    """Сплошная пластина a x b (wm = половина меньшей стороны) или широкое кольцо (w задан)."""
    P = dict(Nm=1, pm=60, am=a, amy=b, wm=(min(a, b) / 2 if w is None else w), cm=cm, tm=0.8, gm=g, Sm=60, rot=rot)
    if low:
        P["low"] = dict(low)
    if top2:
        P["top2"] = dict(top2)
    return P

V = {}
exec(open(Path(__file__).with_name("variants.py"), encoding="utf-8").read())

def full(P):
    F = dict(mslib.PL.DEFAULT); F.update(mslib.BASE); F.update(mslib.MS_DEFAULT); F.update(P)
    return F

def check(P):
    F = full(P)
    return mslib.check_geom(F), mslib.hole_clearance(F)

def enqueue(tag, P):
    t0 = time.time()
    while True:
        try:
            fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.time() - t0 > 120:
                raise SystemExit("блокировка q6.lock не освобождается, ничего не записано")
            time.sleep(0.5)
    try:
        lst = json.load(open(QF, encoding="utf-8")) if QF.exists() else []
        if tag not in [t for t, _ in lst]:
            lst.append([tag, P])
            tmp = QF.with_suffix(".tmp_KC")
            tmp.write_text(json.dumps(lst, ensure_ascii=False, indent=0), encoding="utf-8")
            os.replace(tmp, QF)
            print("в очереди:", tag, "всего", len(lst))
        else:
            print("уже есть:", tag)
    finally:
        os.close(fd)
        LOCK.unlink()

if __name__ == "__main__":
    if sys.argv[1] == "check":
        for t, P in V.items():
            e, hc = check(P)
            print("%-26s %s | до стоек %.2f | %s" % (t, e or "ок", hc, json.dumps(P, ensure_ascii=False)))
    elif sys.argv[1] == "put":
        for t in sys.argv[2:]:
            e, hc = check(V[t])
            if e or hc < 2.3:
                print("НЕ ставлю", t, e, hc); continue
            if (mslib.ROOT / "runs" / t).exists():
                print("уже считался", t); continue
            enqueue(t, V[t])
