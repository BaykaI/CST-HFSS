# -*- coding: utf-8 -*-
"""Пошаговые снимки построения модели CST итоговой антенны 7 кВ (N200P2) тем же кодом, что в расчётах (v7lib):
после выбранных записей истории - Plot.ExportImage. Только геометрия, без расчёта; проект во временной папке.
CST-питон: python snap_build.py"""
import json
import shutil
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib  # noqa: E402  (подменяет F.build_feed на build_v7r: лапы + ввод + рамка + язык + розетка N)

V, F = v7lib.V, v7lib.F
D = Path(r"C:\WORK\pres_claude_cst")
OUT = D / "img_build"
TMP = D / "_snap_prj"
shutil.rmtree(TMP, ignore_errors=True)
TMP.mkdir()
OUT.mkdir(exist_ok=True)
P = json.load(open(r"C:\WORK\viv7kv\runs\N200P2_8ba9c5d3\metrics.json", encoding="utf-8"))["params"]
full = dict(F.FBASE)
full.update(P)

SNAP = {"arm L": "01_lapy", "rim merge": "02_kromka", "sleeve insert": "03_kanty", "cut": "04_kabel_balun",
        "merge": "05_nozhka", "block insert": "06_vkladysh", "frame merge": "07_ramka", "tongue insert": "08_yazyk",
        "nconn": "09_razem"}
de = V.start_de()
prj = de.new_mws()
prj.save(str(TMP / "snap.cst"), allow_overwrite=True)
H0 = prj.model3d.add_to_history
log = []
t0 = time.time()


def shot(name):
    f = OUT / (name + ".png")
    prj.schematic.execute_vba_code('Sub Main()\n  Plot.DrawWorkplane "false"\n  Plot.RestoreView "Perspective"\n'
                                   '  Plot.ZoomToStructure\n'
                                   '  Plot.ExportImage "%s", 1400, 1000\nEnd Sub\n' % f, timeout=300)


def H(name, code):
    H0(name, code)
    log.append((name, code.count("\n") + 1, round(time.time() - t0, 1)))
    if name in SNAP:
        shot(SNAP[name])


prj.model3d.add_to_history = H
F.build_feed(prj, full)
prj.save()
shot("10_full")
(OUT / "history.json").write_text(json.dumps(log, ensure_ascii=False, indent=0), encoding="utf-8")
print("записей истории", len(log), "строк VBA", sum(n for _, n, _ in log), "время %.0f с" % (time.time() - t0))
prj.close()
de.close()
