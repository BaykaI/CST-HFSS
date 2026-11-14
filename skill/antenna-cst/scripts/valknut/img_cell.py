# -*- coding: utf-8 -*-
"""Картинки ячейки метаповерхности без воздушного блока (только геометрия, без расчёта)."""
import os, sys
os.environ["PATCH_KEEP_LOK"] = "1"
sys.path.insert(0, r"C:\WORK\valknut")
import mcell
from pathlib import Path
d = mcell.ROOT / "mruns" / "img_only"
d.mkdir(parents=True, exist_ok=True)
de = mcell.pl.start_de()
prj = de.new_mws()
prj.save(str(d / "img_only.cst"), allow_overwrite=True)
P = dict(mcell.DEFAULT); P["noair"] = 1
mcell.build(prj, P)
prj.save()
img = d / "img"; img.mkdir(exist_ok=True)
for view, nm in (("Front", "top"), ("Perspective", "persp")):
    prj.schematic.execute_vba_code(
        'Sub Main()\n Plot.DrawBox False\n Plot.WireFrame False\n'
        ' Plot.RestoreView "%s"\n Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100\nEnd Sub\n'
        % (view, img / ("cell_%s.png" % nm)), timeout=600)
prj.close()
print("ok")
