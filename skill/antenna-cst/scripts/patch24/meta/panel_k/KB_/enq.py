# -*- coding: utf-8 -*-
"""enq.py check|go <файл json со списком [тег, параметры]>: проверка геометрии и постановка в q6.json под блокировкой."""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib
QF = Path(r"C:\WORK\patch24\meta\q6.json"); LOCK = Path(r"C:\WORK\patch24\meta\q6.lock")

def check(P):
    F = dict(mslib.PL.DEFAULT); F.update(mslib.BASE); F.update(mslib.MS_DEFAULT); F.update(P)
    e = mslib.check_geom(F)
    hc = mslib.hole_clearance(F)
    # высоты
    hs = sorted([(P[k]["gm"], P[k].get("tm", 0.8)) for k in ("low", "top2") if P.get(k)] + [(P["gm"], P.get("tm", 0.8))])
    if hs[0][0] < 2.0: e += " нижняя плата ниже 2 мм;"
    for a, b in zip(hs, hs[1:]):
        if b[0] - (a[0] + a[1]) < 3.0 - 1e-9: e += " между платами меньше 3 мм;"
    if hs[-1][0] + hs[-1][1] > 60: e += " верх выше 60;"
    if hc < 2.3: e += " медь ближе 2,3 мм к стойке (%.2f);" % hc
    return e, hc

def enqueue(items):
    t0 = time.time()
    while True:
        try:
            fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY); break
        except FileExistsError:
            if time.time() - t0 > 60:
                try: LOCK.unlink()
                except Exception: pass
            time.sleep(0.5)
    try:
        lst = json.load(open(QF, encoding="utf-8")) if QF.exists() else []
        have = [t for t, _ in lst]
        for tag, P in items:
            if tag not in have: lst.append([tag, P])
        tmp = QF.with_suffix(".tmp_KB")
        tmp.write_text(json.dumps(lst, ensure_ascii=False, indent=0), encoding="utf-8")
        os.replace(tmp, QF)
    finally:
        os.close(fd); LOCK.unlink()

if __name__ == "__main__":
    items = json.load(open(sys.argv[2], encoding="utf-8"))
    ok = True
    for tag, P in items:
        assert tag.startswith("KB_")
        e, hc = check(P)
        n = [len(mslib.ring_polys(dict(mslib.MS_DEFAULT, **B))) for B in [P] + [P[k] for k in ("low", "top2") if P.get(k)]]
        print(tag, "ошибка: " + e if e else "геометрия в порядке", "до стоек %.2f" % hc, "колец", n)
        ok = ok and not e
    if sys.argv[1] == "go" and ok:
        enqueue(items); print("поставлено", len(items))
