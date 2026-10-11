# -*- coding: utf-8 -*-
"""Картинки модели с видимым портом (торец SMA, y = -d_Y/2) из КОПИИ рассчитанного проекта (сам проект не трогается).
  img_edge.py <tag> [full]   -> runs/<tag>/img/model_edge_*.png (full: model_top.png, model_bottom.png)"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\prod\patch22")
import p22lib as L

tag = sys.argv[1]
d = L.RUNS / tag / "img"; d.mkdir(parents=True, exist_ok=True)
tmp = L.W / "tmp" / ("imgcopy_" + tag)
if tmp.exists():
    shutil.rmtree(tmp, ignore_errors=True)
tmp.mkdir(parents=True)
shutil.copy2(L.RUNS / tag / (tag + ".cst"), tmp / (tag + ".cst"))
shutil.copytree(L.RUNS / tag / tag, tmp / tag, ignore=shutil.ignore_patterns("*.lok", "Result", "Temp"))
de = L.start_de()
prj = de.open_project(str(tmp / (tag + ".cst")))
try:
    base = ' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n'
    variants = {
        "bottom_view": ' Plot.RestoreView "Bottom"\n',
        "left_view": ' Plot.RestoreView "Left"\n',
        "persp_rot": ' Plot.RestoreView "Perspective"\n On Error Resume Next\n Plot.RotationAngle 60\n Plot.Rotate "Down"\n Plot.RotationAngle 30\n Plot.Rotate "Left"\n On Error GoTo 0\n',
    }
    if "full" in sys.argv[2:]:                      # заново виды сверху/снизу (у исходной модели старые картинки - не те виды)
        variants = {"top": ' Plot.RestoreView "Front"\n', "bottom": ' Plot.RestoreView "Back"\n'}
    for nm, v in variants.items():
        p = d / (("model_%s.png" if "full" in sys.argv[2:] else "model_edge_%s.png") % nm)
        try:
            L.V(prj, base + v + ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100' % p, 600)
        except Exception as e:
            print(nm, "ERR", e)
        print(nm, p.exists(), flush=True)
finally:
    prj.close(); de.close()
