# -*- coding: utf-8 -*-
"""Пакет вариантов антенны на метаповерхности (mant.py) на кластере CST DC.
Схема из C:\\WORK\\tee5\\dcps2.py: несколько своих фронтендов, у каждого перебор из ОДНОЙ точки (параметр-пустышка ci),
решатель FD на тетраэдрах уходит на узел. Результаты (S11, ДН) читаются из проекта после возврата.
python dcvk.py <варианты.json> <база.json> [число фронтендов=4] [local]
Журнал logs_dc.txt (строка на вариант), runs/<tag>/res.json как у vklib.run."""
import json
import queue
import shutil
import subprocess
import sys
import threading
import time

import numpy as np

import batch
import mant
import vklib

ROOT = mant.ROOT
pl = vklib.pl
LOG = ROOT / "logs_dc.txt"
PIDF = ROOT / "_dc_pids.txt"
TIMEOUT = 2400          # с на точку (fd локально 4-5 мин)
wlock = threading.Lock()


def wlog(txt):
    with wlock:
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(txt + "\n")
        print(txt, flush=True)


def start_de():
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    with wlock:
        with open(PIDF, "a") as fh:
            fh.write("%d\n" % de.pid())
    return de


def run_dc(de, P, tag, ff_freqs, mesh, local=False):
    d = ROOT / "runs" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    prj_path = d / (tag + ".cst")
    prj = de.new_mws()
    try:
        prj.save(str(prj_path), allow_overwrite=True)
        mant.build(prj, dict(P), ff_freqs, mesh=mesh)
        prj.save()
        t0 = time.time()
        V = lambda code, t=600: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)  # noqa: E731
        if local:
            V("  FDSolver.Start", TIMEOUT)
        else:
            # один удалённый расчёт целиком (не перебор): в проект возвращаются и трёхмерные результаты (ДН);
            # перебор параметров через DC возвращает только кривые - "Farfield could not be calculated"
            V('  With FDSolver\n    .UseDistributedComputing "True"\n    .NetworkComputingStrategy "RunRemote"\n  End With')
            V("  FDSolver.Start", TIMEOUT)
        dt = time.time() - t0
        prj.save()
        res = pl.read_1d(prj_path)
        out = dict(params=P, solver="dc" if not local else "local", t_min=dt / 60, f=res["f"].tolist(),
                   s11_re=res["s11"].real.tolist(), s11_im=res["s11"].imag.tolist())
        if ff_freqs:
            pts = vklib.cut_points()
            ff = pl.export_ff(prj, d, freqs=list(ff_freqs), pts=pts)
            out["pts"] = pts
            out["ff"] = {"%g" % f: dict(Et_re=v["Et"].real.tolist(), Et_im=v["Et"].imag.tolist(),
                                       Ep_re=v["Ep"].real.tolist(), Ep_im=v["Ep"].imag.tolist(),
                                       grz=v["grz"], rad=v.get("rad"), tot=v.get("tot"))
                         for f, v in ff.items()}
        (d / "res.json").write_text(json.dumps(out), encoding="utf-8")
        return out
    finally:
        for fn in (prj.save, prj.close):
            try:
                fn()
            except Exception:
                pass


def report(tag, P, keys, o, t):
    r = batch.metrics(o)
    txt = batch.line(tag, P, keys, r, t)
    if o.get("ff"):
        txt += " | ЭЛЛ " + " ".join("%.2f:%s%.2f" % q for q in batch.ellip(o))
        txt += " | конус 30° " + " ".join("%.2f" % q for q in batch.ellip_cone(o, 30))
        fk = sorted(o["ff"], key=float)
        txt += " | КУ " + " ".join("%.1f" % (10 * np.log10(o["ff"][k]["grz"])) for k in fk)
        txt += " | КПД " + " ".join("%.2f" % o["ff"][k]["rad"] for k in fk)
    return txt


jobs = queue.Queue()


def worker(wid, local):
    de = start_de()
    while True:
        job = jobs.get()
        if job is None:
            break
        tag, P, keys, FF, mesh = job
        t0 = time.time()
        for attempt in (1, 2):
            try:
                o = run_dc(de, P, tag, FF, mant.MESH[mesh], local=local)
                wlog("[f%d] " % wid + report(tag, P, keys, o, (time.time() - t0) / 60))
                break
            except Exception as e:  # noqa: BLE001
                wlog("%s [f%d] %s ОШИБКА (попытка %d, %.1f мин) %s" % (
                    time.strftime("%H:%M"), wid, tag, attempt, (time.time() - t0) / 60, str(e).strip()[-300:]))
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(de.pid())], capture_output=True, timeout=60)
                except Exception:
                    pass
                time.sleep(5)
                de = start_de()
        jobs.task_done()
    try:
        de.close()
    except Exception:
        pass


if __name__ == "__main__":
    VAR = json.load(open(sys.argv[1], encoding="utf-8"))
    base = json.load(open(sys.argv[2], encoding="utf-8"))
    base = base.get("params", base)
    NFE = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    local = len(sys.argv) > 4 and sys.argv[4] == "local"
    batch.B1, batch.B2 = (2.35, 2.55), (2.38, 2.50)
    vklib.DEFAULT = {}
    for V in VAR:
        V = dict(V)
        tag = V.pop("tag")
        FF = V.pop("ff", [2.38, 2.41, 2.44, 2.47, 2.50])
        mesh = V.pop("mesh", "fd")
        P = dict(mant.DEFAULT)
        P.update(base)
        for kk, vv in V.items():           # "+0.1" / "-0.1" - приращение к базе
            P[kk] = round(float(P[kk]) + float(vv), 4) if isinstance(vv, str) and vv[:1] in "+-" else vv
        jobs.put((tag, P, list(V.keys()), FF, mesh))
    th = [threading.Thread(target=worker, args=(i, local), daemon=True) for i in range(min(NFE, len(VAR)))]
    for t in th:
        t.start()
        time.sleep(8)
    jobs.join()
    for _ in th:
        jobs.put(None)
    for t in th:
        t.join(timeout=120)
    wlog("ПАКЕТ ГОТОВ %s" % sys.argv[1])
