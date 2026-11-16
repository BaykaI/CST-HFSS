# -*- coding: utf-8 -*-
"""Серия вариантов ячейки на кластере CST DC: несколько своих фронтендов, каждый вариант - один удалённый FD-расчёт.
  scan_dc.py list.json [фронтендов=3]      лог scan_<имя>.log, готовые теги пропускаются.
*.lok не трогает (рядом может работать локальный оптимизатор)."""
import json
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

lst = Path(sys.argv[1])
NFE = int(sys.argv[2]) if len(sys.argv) > 2 else 3
LOG = cell.ROOT / ("scan_%s.log" % lst.stem)
lock = threading.Lock()


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    with lock:
        print(s, flush=True)
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write(s + "\n")


jobs = queue.Queue()
for tag, P in json.load(open(lst, encoding="utf-8")):
    if not (cell.ROOT / "runs" / tag / "metrics.json").exists():
        jobs.put((tag, P))
log("старт DC", lst.name, jobs.qsize(), "вариантов,", NFE, "фронтендов")


def worker(w):
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    while True:
        try:
            tag, P = jobs.get_nowait()
        except queue.Empty:
            break
        for attempt in (1, 2):
            t0 = time.time()
            try:
                cell.run(de, dict(P), tag, log=lambda *a: log("[f%d]" % w, *a), remote=True)
                break
            except Exception as e:  # noqa: BLE001
                log("  ОШИБКА [f%d] %s попытка %d (%.1f мин) %s" % (w, tag, attempt, (time.time() - t0) / 60, repr(e)[-250:]))
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(de.pid())], capture_output=True, timeout=60)
                except Exception:
                    pass
                time.sleep(5)
                de = ci.DesignEnvironment()
                de.set_quiet_mode(True)
    try:
        de.close()
    except Exception:
        pass


th = [threading.Thread(target=worker, args=(w,)) for w in range(NFE)]
for t in th:
    t.start()
    time.sleep(20)
for t in th:
    t.join()
log("конец")
