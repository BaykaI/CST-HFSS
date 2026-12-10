# -*- coding: utf-8 -*-
"""Снять из очереди (q.json, qopt.json) ещё не начатые варианты с заданными приставками: без claims/<тег>,
без runs/<тег>/metrics.json и error.txt. Под тем же замком <список>.lock, что у cubelib.enqueue.
  python qprune.py U1_,U2_,U3_,D1_ [go]"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
pref = tuple(sys.argv[1].split(","))
go = "go" in sys.argv


def started(t):
    d = ROOT / "runs" / t
    return (ROOT / "claims" / t).exists() or (d / "metrics.json").exists() or (d / "error.txt").exists()


for name in ("q.json", "qopt.json"):
    lp = ROOT / name
    lock = lp.with_suffix(".lock")
    t0 = time.time()
    while True:
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.time() - t0 > 120:
                raise TimeoutError(str(lock))
            time.sleep(0.5)
    try:
        cur = json.load(open(lp, encoding="utf-8")) if lp.exists() else []
        drop = [t for t, _ in cur if t.startswith(pref) and not started(t)]
        print(name, "снимаю:", drop)
        if go and drop:
            keep = [[t, p] for t, p in cur if t not in set(drop)]
            tmp = lp.with_name(lp.name + ".tmp%d" % os.getpid())
            tmp.write_text(json.dumps(keep, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, lp)
    finally:
        os.close(fd)
        try:
            os.remove(lock)
        except OSError:
            pass
