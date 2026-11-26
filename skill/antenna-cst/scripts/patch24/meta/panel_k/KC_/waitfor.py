import sys, time
from pathlib import Path
R = Path(r"C:\WORK\patch24\meta\runs")
tags = sys.argv[2:]
t0 = time.time()
while time.time() - t0 < float(sys.argv[1]):
    if all((R / t / "metrics.json").exists() or (R / t / "error.txt").exists() for t in tags):
        break
    time.sleep(10)
print({t: ("готов" if (R / t / "metrics.json").exists() else "ошибка" if (R / t / "error.txt").exists() else "нет") for t in tags}, "%.0f с" % (time.time() - t0))
