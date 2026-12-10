# -*- coding: utf-8 -*-
"""Очередь расчётов антенны на металлическом кубе (C:\\WORK\\cube_ant).
  cq.py список1.json[,список2.json,...] [wait] [cpu] [name=gpu]
Списки вариантов [[тег, параметры], ...] перечитываются перед каждым вариантом (дописывать можно на ходу) и
обслуживаются по очереди. Несколько обработчиков работают с одними списками: вариант захватывается файлом
claims/<тег> (атомарно, os.open O_EXCL). Посчитанные (runs/<тег>/metrics.json) и упавшие (error.txt) пропускаются.
Расчёт делает cubelib.run(de, P, tag, log) -> словарь метрик, строку журнала даёт cubelib.line(m). cubelib.py
перечитывается перед каждым вариантом (правки подхватываются); пока его нет, обработчик ждёт.
wait - не завершаться без работы; cpu - без видеокарты (P["gpu"] = 0). Остановка файлом STOP_<имя> или
STOP_<имя первого списка>. Журнал runs_<имя первого списка>.log."""
import importlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
sys.path.insert(0, str(ROOT))

lists = [Path(p) if Path(p).is_absolute() else ROOT / p for p in sys.argv[1].split(",")]
opts = sys.argv[2:]
kw = dict(o.split("=", 1) for o in opts if "=" in o)
WAIT = "wait" in opts
CPU = "cpu" in opts
NAME = kw.get("name", "cpu" if CPU else "gpu")
LOG = ROOT / ("runs_%s.log" % lists[0].stem)
STOPS = [ROOT / ("STOP_%s" % lists[0].stem), ROOT / ("STOP_%s" % NAME)]
CLAIMS = ROOT / "claims"
CLAIMS.mkdir(exist_ok=True)
(ROOT / "runs").mkdir(exist_ok=True)


def log(*a):
    s = time.strftime("%H:%M:%S ") + "[%s] " % NAME + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def done(tag):
    d = ROOT / "runs" / tag
    return (d / "metrics.json").exists() or (d / "error.txt").exists()


def claim(tag):
    try:
        fd = os.open(str(CLAIMS / tag), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, ("%s %s" % (NAME, time.strftime("%H:%M:%S"))).encode())
        os.close(fd)
        return True
    except FileExistsError:
        return False


def first_job(lst):
    try:
        jobs = json.load(open(lst, encoding="utf-8")) if lst.exists() else []
    except Exception as e:
        log("  список %s не читается: %r" % (lst.name, e))
        return None
    for tag, P in jobs:
        if done(tag) or (CLAIMS / tag).exists():
            continue
        if claim(tag):
            return tag, P
    return None


def start_de():
    import atexit
    import cst.interface as ci
    de_ = ci.DesignEnvironment()
    de_.set_quiet_mode(True)
    atexit.register(lambda: de_.close() if de_.is_connected() else None)
    return de_


log("старт", ",".join(p.name for p in lists), "ожидание" if WAIT else "", "процессор" if CPU else "видеокарта")
de = None
cubelib = None
turn = 0
idle = False
while True:
    if any(s.exists() for s in STOPS):
        log("остановлено файлом", [s.name for s in STOPS if s.exists()])
        break
    if not (ROOT / "cubelib.py").exists():          # библиотеки модели ещё нет: ждать, ничего не захватывая
        if not idle:
            log("  нет cubelib.py, жду")
            idle = True
        time.sleep(15)
        continue
    job = None
    for k in range(len(lists)):
        i = (turn + k) % len(lists)
        job = first_job(lists[i])
        if job:
            turn = (i + 1) % len(lists)
            break
    if job is None:
        if not WAIT:
            break
        if not idle:
            log("  нет вариантов, жду")
            idle = True
        time.sleep(10)
        continue
    idle = False
    tag, P = job
    try:
        cubelib = importlib.reload(cubelib) if cubelib else importlib.import_module("cubelib")
        if de is None:
            de = start_de()
        P = dict(P)
        if CPU:
            P["gpu"] = 0
        m = cubelib.run(de, P, tag, log=log)
        log("  " + cubelib.line(m))
    except Exception as e:
        d = ROOT / "runs" / tag
        d.mkdir(parents=True, exist_ok=True)
        (d / "error.txt").write_text(repr(e)[:3000], encoding="utf-8")
        log("  ОШИБКА", tag, repr(e)[:300])
        try:
            if de is None or not de.is_connected():
                de = start_de()
        except Exception:
            de = start_de()
log("конец")
