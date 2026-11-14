# -*- coding: utf-8 -*-
"""Картинки антенны на метаповерхности (только геометрия, без расчёта): python img_ant.py <name> '{json}'"""
import json
import os
import sys

os.environ["PATCH_KEEP_LOK"] = "1"
sys.path.insert(0, r"C:\WORK\valknut")
import mant  # noqa: E402

name = sys.argv[1]
P = dict(mant.DEFAULT)
if len(sys.argv) > 2 and sys.argv[2]:
    P.update(json.loads(sys.argv[2]))
d = mant.ROOT / "img" / name
d.mkdir(parents=True, exist_ok=True)
de = mant.vklib.pl.start_de()
prj = de.new_mws()
prj.save(str(d / (name + ".cst")), allow_overwrite=True)
mant.build(prj, P, [], mesh=mant.MESH["fd"])
prj.save()
for view, nm in (("Perspective", "persp"), ("Front", "top")):
    prj.schematic.execute_vba_code(
        'Sub Main()\n Plot.DrawBox False\n Plot.WireFrame False\n Plot.RestoreView "%s"\n Plot.ZoomToStructure\n'
        ' Plot.Update\n Plot.ExportImage "%s", 1600, 1100\nEnd Sub\n' % (view, d / ("%s_%s.png" % (name, nm))), timeout=600)
prj.close()
print("ok")
