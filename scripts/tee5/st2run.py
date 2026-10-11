# -*- coding: utf-8 -*-
"""Тройник на 14,3 ГГц: двухзвенный трансформатор в Е-плече (вариант st2).

Однозвенная ступенька Е-плеча (yV3 ~ lambda_g/4) даёт V-образную кривую с
КСВН ~1,17 на краях полосы 13,9-14,7. Второе звено xV4 x yV4 x zV4 над ней
(до фланца куба) должно расширить полосу.

  st2run.py build   собрать tee143_st2.cst (build_tee5_final.py, вариант st2)
  st2run.py grid    сетка по второму звену от лучшей однозвенной точки
  st2run.py ps      поиск по образцу по всем параметрам, цель <= 1,14

Счёт - гибрид dcps2: 8 фронтендов на кластер по одной точке + 4 локально."""
import json
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0, r"C:\WORK\tee5")
import t5
import ps143
import dcps2

W = Path(r"C:\WORK\tee5")
MODEL = W / "tee143_st2.cst"
BASE_PT = json.loads((W / "ps143" / "state.json").read_text(encoding="utf-8"))["cur"]
Y_TOP = 4 + 17.5 - 0.3        # верх второго звена не ближе 0,3 мм к фланцу Е-плеча
ST2 = ["xV4", "yV4", "zV4"]

t5.SRC = MODEL
t5.BASE = dict(Lg=10, xV3="xV", f_min=13.3, f_max=15.3)
t5.BAND = (13.9, 14.7)
t5.MESH_STEPS = 20
dcps2.GEOM = dcps2.GEOM + ST2
dcps2.ROOT = W / "st2_fe"


def y1(p):
    return (8 + p["yV"]) / 2


def build():
    py = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
    subprocess.run([py, str(W / "build_tee5_final.py"), str(MODEL), "st2"], check=True)


def start_workers():
    th = [threading.Thread(target=dcps2.any_worker, args=(i,), daemon=True)
          for i in range(dcps2.NFE + dcps2.NLOC)]
    for t in th:
        t.start()


def stop_workers():
    import time
    for _ in range(dcps2.NFE + dcps2.NLOC):
        dcps2.jobs.put(None)
    time.sleep(40)


def grid():
    start_workers()
    pts = []
    for k3 in (1.0, 0.85):
        for yv4 in (2.0, 4.0, 6.0):
            for zv4 in (8.4, 8.8, 9.4):
                p = dict(BASE_PT, xV4=15.2, yV4=yv4, zV4=zv4)
                p["yV3"] = round(BASE_PT["yV3"] * k3, 4)
                if y1(p) + p["yV3"] + yv4 > Y_TOP:
                    continue
                pts.append(("k%.2f_y%.1f_z%.1f" % (k3, yv4, zv4), p))
    print("сетка: %d точек" % len(pts), flush=True)
    res = dcps2.evaluate(pts)
    ok = sorted([(k, p, res[k]) for k, p in pts if "obj" in res[k]], key=lambda r: r[2]["obj"])
    for k, p, m in ok:
        print("  %-20s %s" % (k, ps143.fmt(m)), flush=True)
    if ok:
        (W / "start143e.json").write_text(json.dumps(ok[0][1], indent=1), encoding="utf-8")
        print("лучшая:", ok[0][0], flush=True)


def grid2():
    """Сетка у точки биномиального двухзвенного трансформатора: первое звено выше
    (zV3 ~ 10,7), второе - промежуточное сечение 16 x ~8,6, длины ~ lambda_g/4,
    укороченные под место до фланца."""
    start_workers()
    pts = []
    for zv3 in (9.9, 10.7):
        for yv3 in (6.8, 7.4):
            for yv4 in (5.0, 6.4):
                for zv4 in (8.4, 8.8):
                    p = dict(BASE_PT, xV4=16.0, yV4=yv4, zV4=zv4, zV3=zv3, yV3=yv3)
                    if y1(p) + yv3 + yv4 > Y_TOP:
                        continue
                    pts.append(("z3%.1f_y3%.1f_y4%.1f_z4%.1f" % (zv3, yv3, yv4, zv4), p))
    print("сетка 2: %d точек" % len(pts), flush=True)
    res = dcps2.evaluate(pts)
    ok = sorted([(k, p, res[k]) for k, p in pts if "obj" in res[k]], key=lambda r: r[2]["obj"])
    for k, p, m in ok:
        print("  %-26s %s" % (k, ps143.fmt(m)), flush=True)
    if ok:
        (W / "start143e2.json").write_text(json.dumps(ok[0][1], indent=1), encoding="utf-8")
        print("лучшая:", ok[0][0], flush=True)


def ps():
    ps143.STATE = W / "ps143e" / "state.json"
    ps143.STATE.parent.mkdir(exist_ok=True)
    ps143.START = json.loads((W / "start143e.json").read_text(encoding="utf-8"))
    ps143.STEP = dict(ps143.STEP, xV4=0.3, yV4=0.4, zV4=0.3)
    ps143.BOUNDS = dict(ps143.BOUNDS, xV4=(12, 16), yV4=(0.5, 9), zV4=(6, 12),
                        yV3=(1.5, 11))
    base_feasible = ps143.feasible

    def feasible(p):
        why = base_feasible(p)
        if why:
            return why
        if y1(p) + p["yV3"] + p["yV4"] > Y_TOP:
            return "второе звено у фланца Е-плеча"
        return None

    ps143.feasible = feasible
    ps143.GOAL = 1.14
    ps143.evaluate = dcps2.evaluate
    ps143.pool_worker = dcps2.any_worker
    ps143.NWORK = dcps2.NFE + dcps2.NLOC
    ps143.main(40)


if __name__ == "__main__":
    try:
        {"build": build, "grid": grid, "grid2": grid2, "ps": ps}[sys.argv[1]]()
    finally:
        if sys.argv[1] != "build":
            stop_workers()
