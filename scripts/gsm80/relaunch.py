# -*- coding: utf-8 -*-
"""Мягкий перезапуск пула: STOP -> дождаться выхода всех рабочих (доделывают текущие точки) -> поднять заново.
  relaunch.py [nw] [ndc]"""
import sys
import time

sys.path.insert(0, r"C:\WORK\gsm80")
from pool import Pool, STOP

nw = int(sys.argv[1]) if len(sys.argv) > 1 else 2
ndc = int(sys.argv[2]) if len(sys.argv) > 2 else 10
STOP.touch()
t0 = time.time()
while Pool.alive() and time.time() - t0 < 1800:
    time.sleep(5)
print(time.strftime("%H:%M:%S"), "старые рабочие вышли:", not Pool.alive(), flush=True)
Pool(nw, ndc)
print(time.strftime("%H:%M:%S"), "пул поднят:", sorted(Pool.alive()), flush=True)
