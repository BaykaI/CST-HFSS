# -*- coding: utf-8 -*-
"""Открыть КОПИЮ проекта CST (оригинал не трогать), распаковать, выгрузить: историю (Model.mod), параметры,
дерево результатов (1D/фарфилды), версию. Свой DE закрывается в конце.
  inspect_cst.py <копия.cst> <папка_вывода>"""
import json
import shutil
import sys
from pathlib import Path

import cst.interface as ci
import cst.results as cr

src = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
try:
    prj = de.open_project(str(src))
    fn = out / "params.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim h As Integer, i As Long\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  For i = 0 To GetNumberOfParameters - 1\n    Print #h, GetParameterName(i) & " = " & GetParameterSValue(i) & " = " & CStr(GetParameterNValue(i))\n  Next i\n'
        '  Close #h\nEnd Sub\n' % fn, timeout=300)
    prj.save()
    d = src.with_suffix("")
    for p in ("Model/3D/Model.mod",):
        if (d / p).exists():
            shutil.copy(d / p, out / "Model.mod")
    pf = cr.ProjectFile(str(src), allow_interactive=True)
    m3 = pf.get_3d()
    items = m3.get_tree_items()
    (out / "tree.txt").write_text("\n".join(items), encoding="utf-8")
    print("параметров:", len(fn.read_text(errors="replace").splitlines()), "| результатов в дереве:", len(items))
    print("\n".join(i for i in items if i.startswith("1D Results\\S-Parameters") or "arfield" in i)[:3000])
finally:
    de.close()
