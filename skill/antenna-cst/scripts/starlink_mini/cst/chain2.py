# -*- coding: utf-8 -*-
"""Решётка с элементом best_elem2: построение -> луч приёма по нормали (без готовой матрицы) -> очередь лучей на её копии."""
import json
import subprocess
import sys
import time
from pathlib import Path

PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
W = Path(r"C:\WORK\starlink_mini\cst")
LOG = W / "beams.log"
ENV = dict(__import__("os").environ, PYTHONIOENCODING="utf-8")


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def run(args, timeout=5 * 3600):
    p = subprocess.run([PY] + args, cwd=str(W), capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, env=ENV)
    out = [l for l in (p.stdout + "\n" + p.stderr).splitlines() if "interactive" not in l and l.strip()]
    return p.returncode, out


ELEM = "C:/WORK/starlink_mini/cst/results/best_elem2.json"
log("chain2: построение решётки C0 с элементом o6_043")
rc, out = run(["arr.py", "build", "C0", json.dumps(dict(sel="all", spw=12, elem=ELEM, sheet=1, pstep=8, gnpt=4, solver="td",
                                                       fref=11.7, pol="R", th0=0, ph0=0, ff=[11.7], fmin=10.0, fmax=15.5, ss=-30))])
for l in out[-3:]:
    log("  ", l[:200])
if rc != 0:
    log("chain2: ОШИБКА построения")
    sys.exit(1)
rc, out = run(["arr_beam.py", "C0", "C1_rx_R_0", json.dumps(dict(fref=11.7, pol="R", th0=0, ph0=0, ff=[11.7], threads=8))])
log("C1_rx_R_0:", out[-1][:160] if out else rc)
for sc, fq in (("arr_post.py", "10.7,11.7,12.7"), ("arr_map.py", "10.7,11.7,12.7")):
    rc, out = run([sc, "C1_rx_R_0", fq], 3600)
    for l in out[-4:]:
        if "КУ" in l or "K_full" in l or "Traceback" in l:
            log("  ", l[:300])
beams = [["C2_tx_L_0", dict(fref=14.25, pol="L", th0=0, ph0=0, ff=[14.25], threads=8, keep=1), "14.0,14.25,14.5"],
         ["C3_tx_L_45_0", dict(fref=14.25, pol="L", th0=45, ph0=0, ff=[14.25], threads=8, keep=1), "14.0,14.25,14.5"],
         ["C4_rx_R_55_0", dict(fref=11.7, pol="R", th0=55, ph0=0, ff=[11.7], threads=8, keep=1), "10.7,11.7,12.7"],
         ["C5_tx_L_55_0", dict(fref=14.25, pol="L", th0=55, ph0=0, ff=[14.25], threads=8, keep=1), "14.0,14.25,14.5"]]
(W / "beamsC.json").write_text(json.dumps(beams, ensure_ascii=False), encoding="utf-8")
rc, out = run(["beam_queue.py", "C1_rx_R_0", str(W / "beamsC.json")], 8 * 3600)
log("chain2: конец", rc)
