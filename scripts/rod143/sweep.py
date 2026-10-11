# -*- coding: utf-8 -*-
"""Параллельный перебор точек на кластере: sweep.py <имя> <json-список вариантов (поправки к базе)> [база.json]
Каждая точка — свой процесс rodlib.py с dc=1; итог в sweep_<имя>.log."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(r"C:\WORK\rod143")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
name = sys.argv[1]
variants = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
base = json.loads((ROOT / "runs" / sys.argv[3] / "metrics.json").read_text(encoding="utf-8"))["params"] if len(sys.argv) > 3 else {}
LOG = ROOT / ("sweep_%s.log" % name)


def run(i_v):
    i, v = i_v
    P = dict(base, **v, dc=1)
    tag = "%s_%02d" % (name, i)
    try:
        out = subprocess.run([PY, str(ROOT / "rodlib.py"), tag, json.dumps(P)], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=2700,
                             env=dict(__import__("os").environ, PYTHONIOENCODING="utf-8"))
        m = json.loads(out.stdout.strip().splitlines()[-1])
        s = max(m["sll%s%s" % (p, f)] for p in "EH" for f in ("13.9", "14.3", "14.7"))
        line = "%s vswr=%.3f G=%.2f sll=%.1f %s" % (tag, m["vswr"], m["G14.3"], s, json.dumps(v))
    except Exception as e:
        line = "%s ОТКАЗ %s %s" % (tag, repr(e)[:120], json.dumps(v))
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


with ThreadPoolExecutor(len(variants)) as ex:
    list(ex.map(run, enumerate(variants)))
with open(LOG, "a", encoding="utf-8") as fh:
    fh.write("ГОТОВО\n")
