# -*- coding: utf-8 -*-
"""Решётка 8x8 (вариант края A) с новыми параметрами ячейки: копия viv_arr8eA.cst -> <новый.cst>,
параметры имя=значение, перестройка, проверка. Свой экземпляр CST (тихий), чужие не трогаются.
  arr_new.py <новый.cst> L=... R=... tip=... g=... l2=..."""
import shutil
import sys
from pathlib import Path

import cst.interface as ci

SRC = Path(r"C:\WORK\viv\viv_arr8eA.cst")
dst = Path(sys.argv[1])
pars = dict(a.split("=", 1) for a in sys.argv[2:])
for p in (dst, dst.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()
shutil.copy2(SRC, dst)
shutil.copytree(SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    prj = de.open_project(str(dst))
    V = lambda code, t=3600: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
    chk = dst.with_suffix(".chk.txt")
    V("\n".join('  StoreParameter "%s", "%s"' % kv for kv in pars.items()) +
      '\n  RebuildOnParametricChange False, False\n  Dim f As Integer\n  f = FreeFile\n'
      '  Open "%s" For Output As #f\n  Print #f, "shapes=" & Solid.GetNumberOfShapes\n'
      '  Print #f, "L=" & RestoreDoubleParameter("L") & " g=" & RestoreDoubleParameter("g") & '
      '" l2=" & RestoreDoubleParameter("l2") & " R=" & RestoreDoubleParameter("R") & " tip=" & RestoreDoubleParameter("tip")\n'
      '  Close #f' % chk)
    prj.save()
    print(chk.read_text(errors="replace").strip(), flush=True)
finally:
    de.close()
