# -*- coding: utf-8 -*-
"""Проекты для пакета: копия расчётного проекта с результатами (Save As в pkgcst/) + картинки модели и 3D-ДН.
  final_save.py <run_tag> <имя_проекта_в_пакете> [img_prefix]"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L

tag, name = sys.argv[1], sys.argv[2]
pref = sys.argv[3] if len(sys.argv) > 3 else None
PK = L.ROOT / "pkgcst"; PK.mkdir(exist_ok=True)
IMG = L.ROOT / "img"; IMG.mkdir(exist_ok=True)
src = L.RUNS / tag / (tag + ".cst")
dst = PK / (name + ".cst")
for p in (dst, PK / name):
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()
de = L.start_de()
try:
    prj = de.open_project(str(src))
    if pref:
        for view, nm, wf in (("Perspective", "persp", False), ("Front", "top", False), ("Back", "bottom", False),
                             ("Perspective", "wire", True)):
            try:
                L.vba(prj, ' SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame %s\n Plot.RestoreView "%s"\n'
                           ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100'
                      % ("True" if wf else "False", view, IMG / ("%s_%s.png" % (pref, nm))), 600)
            except Exception as e:
                print("картинка", nm, repr(e)[:200])
        L.vba(prj, ' Plot.WireFrame False', 60)
        from PIL import Image, ImageStat

        def _black(p):
            try:
                return ImageStat.Stat(Image.open(p).convert("L")).mean[0] < 40
            except Exception:
                return True
        for k, fr in enumerate((5.0, 5.0, 5.5, 6.0)):     # первый снимок ДН у CST бывает чёрным - 5,0 повторяется
            if k == 1 and not _black(IMG / ("%s_ff3d_%g.png" % (pref, fr))):
                continue
            try:
                L.vba(prj, '  SelectTreeItem "Farfields\\farfield (f=%g) [1]"\n  FarfieldPlot.Reset\n  FarfieldPlot.SetPlotMode "realized gain"\n'
                           '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.SetScaleLinear False\n  FarfieldPlot.SetLogRange "30"\n'
                           '  FarfieldPlot.Plot\n  Plot.RestoreView "Perspective"\n  Plot.Update\n  Plot.ExportImage "%s", 1400, 1100'
                      % (fr, IMG / ("%s_ff3d_%g.png" % (pref, fr))), 600)
            except Exception as e:
                print("3D ДН", fr, repr(e)[:200])
        L.vba(prj, '  SelectTreeItem "Components"', 60)
    prj.save(str(dst), include_results=True, allow_overwrite=True)
    print("сохранено", dst)
    prj.close()
finally:
    de.close()
