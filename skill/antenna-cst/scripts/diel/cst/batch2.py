# -*- coding: utf-8 -*-
"""Пакетный расчёт вариантов ячейки: N рабочих, у каждого свой CST (тихий режим).

python batch.py cases.json N        - запуск (готовые варианты с metrics.json пропускаются)
cases.json: {"tag": {параметры}, ...}
Захват варианта - атомарное создание runs/<tag>.lock (O_CREAT|O_EXCL), см. память.
"""
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(r"C:\WORK\diel\cst")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"


def worker(cases_path, wid, dc=False):
    sys.path.insert(0, str(ROOT))
    import celllib2 as cl
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8"))
    log = open(ROOT / ("worker4_%s.log" % wid), "a", encoding="utf-8")
    de = None
    for tag, over in cases.items():
        d = ROOT / "runs4" / tag
        if (d / "metrics.json").exists():
            continue
        lock = ROOT / "runs4" / (tag + ".lock")
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
        except FileExistsError:
            continue
        t0 = time.time()
        try:
            if de is None:
                de = cl.start_de()
            m = cl.run_case(de, tag, over, dc=dc)
            msg = "%s ok %.1f мин %s" % (tag, (time.time() - t0) / 60,
                                         {k: round(m[k], 5) for k in ("S11max_dB", "loss_max_dB", "err_eps_pct", "err_tand", "L1_est_mm")
                                          if k in m})
        except Exception as e:
            msg = "%s FAIL %s" % (tag, repr(e)[:300])
            traceback.print_exc(file=log)
            try:
                de.close()
            except Exception:
                pass
            de = None
        print(msg, file=log, flush=True)
        print(msg, flush=True)
    if de is not None:
        de.close()


def main(cases_path, n, ndc=0):
    """n локальных рабочих + ndc фронтендов кластера (каждый шлёт по одной точке на DC)."""
    (ROOT / "runs4").mkdir(exist_ok=True)
    procs = []
    for k in range(ndc):
        procs.append(subprocess.Popen([PY, "-u", __file__, "worker", cases_path, "d%d" % k, "dc"], cwd=str(ROOT)))
        time.sleep(3)
    for k in range(n):
        procs.append(subprocess.Popen([PY, "-u", __file__, "worker", cases_path, str(k)], cwd=str(ROOT)))
        time.sleep(3)
    for p in procs:
        p.wait()
    print("batch done", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        worker(sys.argv[2], sys.argv[3], dc=len(sys.argv) > 4 and sys.argv[4] == "dc")
    else:
        # python batch.py cases.json N_local [N_dc]
        main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2,
             int(sys.argv[3]) if len(sys.argv) > 3 else 0)
