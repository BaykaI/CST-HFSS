# -*- coding: utf-8 -*-
"""Доводка ячейки Вивальди: поиск по образцу, цель - худший активный КСВН
в 13,5-15 ГГц по направлениям 0, 30 E, 30 H, 30 диагональ (+0,1 * среднее).

Пул своих экземпляров CST (каждый со своей копией viv_cell.cst), задание =
(точка, угол). Состояние - cell_ps/state.json (можно продолжать).
  cell_ps.py [раундов] [потоков]"""
import json
import math
import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import cst.interface as ci

W = Path(r"C:\WORK\viv")
SRC = W / "viv_cell.cst"
OUT = W / "cell_ps"
OUT.mkdir(exist_ok=True)
STATE = OUT / "state.json"
BAND = (13.5, 15.0)
ANGLES = [(0, 0), (30, 0), (30, 90), (30, 45)]
START = dict(L=22.0, R=0.15, g=1.2, s=3.0, tip=0.4, bw=6.5)
STEP = dict(L=2.0, R=0.03, g=0.2, s=0.4, tip=0.2, bw=0.5)
BOUNDS = dict(L=(10, 40), R=(0.03, 0.5), g=(0.4, 3.0), s=(1.0, 6.0), tip=(0.1, 2.0), bw=(3.0, 10.5))
MIN_STEP = dict(L=0.25, R=0.004, g=0.03, s=0.05, tip=0.03, bw=0.06)
NROUND = int(sys.argv[1]) if len(sys.argv) > 1 else 20
NW = int(sys.argv[2]) if len(sys.argv) > 2 else 6
if "v2" in sys.argv[3:]:
    # v2: шаг решётки d - переменная (aw = d - 1,5), ступенька гребня g2 / l2
    SRC = W / "viv_cell2.cst"
    OUT = W / "cell_ps2"
    OUT.mkdir(exist_ok=True)
    STATE = OUT / "state.json"
    START = dict(json.loads((W / "cell_ps" / "state.json").read_text(encoding="utf-8"))["cur"],
                 d=12.0, g2=1.2, l2=3.0)
    STEP = dict(STEP, d=0.3, g2=0.3, l2=0.8)
    BOUNDS = dict(BOUNDS, d=(10.5, 12.8), g2=(0.4, 6.0), l2=(0.5, 7.5))
    MIN_STEP = dict(MIN_STEP, d=0.04, g2=0.04, l2=0.1)


def feasible(p):
    for k, (lo, hi) in BOUNDS.items():
        if not lo <= p[k] <= hi:
            return False
    d = p.get("d", 12.0)
    return (p["g"] < p["bw"] - 0.6 and p.get("g2", 0) < p["bw"] - 0.6 and p["s"] < d - 2.5
            and p["bw"] < d - 1.0 and p["tip"] < d - p["g"])


def vswr(db):
    r = 10 ** (db / 20)
    return (1 + r) / (1 - r)


jobs, done, lock = queue.Queue(), {}, threading.Lock()


def worker(wid):
    dst = OUT / ("w%d.cst" % wid)
    for p in (dst, dst.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(SRC, dst)
    shutil.copytree(SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))

    def opn():
        de = ci.DesignEnvironment()
        de.set_quiet_mode(True)
        return de, de.open_project(str(dst))

    de, prj = opn()
    while True:
        item = jobs.get()
        if item is None:
            break
        key, p, th, ph = item
        fn = OUT / ("w%d_S11.txt" % wid)
        try:
            V = lambda c, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
            pars = dict(p, theta=th, phi=ph)
            V("\n".join('  StoreParameter "%s", "%s"' % (k, v) for k, v in pars.items()) +
              "\n  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
              "  RebuildOnParametricChange False, False", 600)
            V("  FDSolver.Start", 1800)
            if fn.exists():
                fn.unlink()
            V('  SelectTreeItem("1D Results\\S-Parameters\\S1(1),1(1)")\n  Plot1D.PlotView "magnitudedb"\n'
              '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n    .FileName "%s"\n    .Execute\n  End With' % fn)
            vals = []
            for line in open(fn, errors="replace"):
                a = line.replace(",", ".").split()
                try:
                    fq, db = float(a[0]), float(a[1])
                except (ValueError, IndexError):
                    continue
                if BAND[0] <= fq <= BAND[1]:
                    vals.append(db)
            res = vswr(max(vals))
        except Exception as e:
            res = None
            try:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(de.pid())], capture_output=True, timeout=60)
            except Exception:
                pass
            time.sleep(3)
            de, prj = opn()
        with lock:
            done[(key, th, ph)] = res
        jobs.task_done()
    try:
        de.close()
    except Exception:
        pass


def evaluate(points):
    for key, p in points:
        for th, ph in ANGLES:
            jobs.put((key, p, th, ph))
    jobs.join()
    out = {}
    for key, p in points:
        v = [done.get((key, th, ph)) for th, ph in ANGLES]
        if None in v:
            out[key] = None
        else:
            out[key] = dict(v=v, obj=max(v) + 0.1 * sum(v) / len(v))
    return out


def fmt(m):
    return "0:%.3f E30:%.3f H30:%.3f D30:%.3f" % tuple(m["v"])


def main():
    th = [threading.Thread(target=worker, args=(i,), daemon=True) for i in range(NW)]
    for t in th:
        t.start()
    if STATE.exists():
        st = json.loads(STATE.read_text(encoding="utf-8"))
        cur, step, cm, rnd = st["cur"], st["step"], st["m"], st["round"]
        print("продолжение с раунда %d: %s" % (rnd, fmt(cm)), flush=True)
    else:
        cur, step, rnd = dict(START), dict(STEP), 0
        cm = evaluate([("start", cur)])["start"]
        print("старт: %s  цель %.3f" % (fmt(cm), cm["obj"]), flush=True)
    names = list(STEP)
    while rnd < NROUND and any(step[n] > MIN_STEP[n] for n in names):
        rnd += 1
        t0 = time.time()
        cands = []
        for n in names:
            for sg in (1, -1):
                p = dict(cur)
                p[n] = round(cur[n] + sg * step[n], 4)
                if feasible(p):
                    cands.append(("r%d_%s%s" % (rnd, n, "+" if sg > 0 else "-"), p, n))
        res = evaluate([(k, p) for k, p, _ in cands])
        ok = [(k, p, n, res[k]) for k, p, n in cands if res[k]]
        imp = sorted([c for c in ok if c[3]["obj"] < cm["obj"] - 1e-4], key=lambda c: c[3]["obj"])
        line = "раунд %2d (%4.1f мин, %d точек): " % (rnd, (time.time() - t0) / 60, len(cands))
        if imp:
            used, comb = set(), dict(cur)
            for k, p, n, m in imp:
                if n not in used:
                    comb[n] = p[n]
                    used.add(n)
            best = imp[0]
            np_, nm, how = best[1], best[3], best[0]
            if len(used) > 1 and feasible(comb):
                r = evaluate([("r%d_comb" % rnd, comb)])["r%d_comb" % rnd]
                if r and r["obj"] < nm["obj"]:
                    np_, nm, how = comb, r, "комбинация %d шагов" % len(used)
            cur, cm = dict(np_), nm
            for n in used:
                step[n] = min(step[n] * 1.3, STEP[n] * 2)
            print(line + "%s -> %s  цель %.3f" % (how, fmt(cm), cm["obj"]), flush=True)
        else:
            for n in names:
                step[n] /= 2
            print(line + "улучшений нет, шаги /2", flush=True)
        STATE.write_text(json.dumps(dict(cur=cur, step=step, m=cm, round=rnd), indent=1,
                                    ensure_ascii=False), encoding="utf-8")
    print("итог:", json.dumps(cur), fmt(cm), flush=True)
    for _ in th:
        jobs.put(None)
    time.sleep(20)


if __name__ == "__main__":
    main()
