# -*- coding: utf-8 -*-
"""Очередь вариантов метаповерхности.
  msq.py list1.json[,list2.json,...] [fine] [wait] [cpu] [name=gpu]
Списки перечитываются перед каждым вариантом (в них можно дописывать на ходу) и обслуживаются по очереди:
вариант из первого, затем из второго и т.д. (если в списке нет непосчитанных, ход переходит к следующему).
Так разведка (свой список) чередуется с запросами оптимизаторов (optq.json).
Несколько обработчиков (видеокарта и процессор) работают с одними списками: вариант захватывается файлом
claims/<тег> (атомарно), чужие захваченные пропускаются. cpu - считать без видеокарты.
Посчитанные теги (есть metrics.json) и упавшие (error.txt) пропускаются. wait - не завершаться, когда работы нет,
а ждать новых вариантов. Файл STOP_<имя> (или STOP_<имя первого списка> для всех) останавливает обработчик после
текущего варианта. Журнал runs_<имя первого списка>.log."""
import importlib
import json
import os
import sys
import time
from pathlib import Path

os.environ["PATCH_KEEP_LOK"] = "1"
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

lists = [Path(p).resolve() for p in sys.argv[1].split(",")]
opts = sys.argv[2:]
kw = dict(o.split("=", 1) for o in opts if "=" in o)
mesh = mslib.PL.MESH_FINE if "fine" in opts else mslib.PL.MESH_COARSE
WAIT = "wait" in opts
CPU = "cpu" in opts
NAME = kw.get("name", "cpu" if CPU else "gpu")
LOG = mslib.ROOT / ("runs_%s.log" % lists[0].stem)
STOPS = [mslib.ROOT / ("STOP_%s" % lists[0].stem), mslib.ROOT / ("STOP_%s" % NAME)]
CLAIMS = mslib.ROOT / "claims"
CLAIMS.mkdir(exist_ok=True)


def log(*a):
    s = time.strftime("%H:%M:%S ") + "[%s] " % NAME + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def done(tag):
    d = mslib.ROOT / "runs" / tag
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


de = mslib.PL.start_de()
log("старт", ",".join(p.name for p in lists), "сетка", mesh, "ожидание" if WAIT else "", "процессор" if CPU else "видеокарта")
turn = 0
idle = False
while True:
    if any(s.exists() for s in STOPS):
        log("остановлено файлом", [s.name for s in STOPS if s.exists()])
        break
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
        importlib.reload(mslib)          # правки mslib.py подхватываются следующим вариантом
        P = dict(P)
        if CPU:
            P["gpu"] = 0
        m = mslib.run_ms(de, P, tag, mesh=mesh, log=log)
        log("  " + mslib.line(m))
    except Exception as e:
        d = mslib.ROOT / "runs" / tag
        d.mkdir(parents=True, exist_ok=True)
        (d / "error.txt").write_text(repr(e)[:2000], encoding="utf-8")
        log("  ОШИБКА", tag, repr(e)[:300])
        try:
            if not de.is_connected():
                de = mslib.PL.start_de()
        except Exception:
            de = mslib.PL.start_de()
log("конец")
