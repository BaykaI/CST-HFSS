# -*- coding: utf-8 -*-
"""Очередь лучей всей решётки на копиях построенного проекта: arr_beam -> arr_post -> arr_map. Лог beams.log.
  beam_queue.py src_tag beams.json      (beams = [[tag, {fref, pol, th0, ph0, ff, threads}, "f1,f2,..."], ...])"""
import json
import subprocess
import sys
import time
from pathlib import Path

PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
W = Path(r"C:\WORK\starlink_mini\cst")
LOG = W / "beams.log"
src = sys.argv[1]
beams = json.load(open(sys.argv[2], encoding="utf-8"))


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def run(args, timeout):
    p = subprocess.run([PY] + args, cwd=str(W), capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, env=dict(__import__("os").environ, PYTHONIOENCODING="utf-8"))
    out = "\n".join(l for l in (p.stdout + "\n" + p.stderr).splitlines() if "interactive" not in l)
    return p.returncode, out


log("старт очереди лучей", len(beams), "от", src)
for tag, B, fq in beams:
    if (W / "arr" / tag / "post.json").exists() and (W / "arr" / tag / ("map_%s.json" % tag)).exists():
        log("пропуск", tag)
        continue
    t0 = time.time()
    rc, out = run(["arr_beam.py", src, tag, json.dumps(B)], 4 * 3600)
    log(tag, "решатель rc=%d за %.1f мин:" % (rc, (time.time() - t0) / 60), out.strip().splitlines()[-1] if out.strip() else "")
    if rc != 0 or not ("ok=True" in out or "ok=False" in out):
        log("  ОШИБКА решателя", tag, out[-600:].replace("\n", " | "))
        continue
    rc, out = run(["arr_post.py", tag, fq], 3600)
    for l in out.splitlines():
        if "КУ" in l or "Traceback" in l or "не выгружена" in l:
            log("  ", l[:300])
    rc, out = run(["arr_map.py", tag, fq], 3600)
    for l in out.splitlines()[-4:]:
        log("  ", l[:300])
log("конец очереди")
