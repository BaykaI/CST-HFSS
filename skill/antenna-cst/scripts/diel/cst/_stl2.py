# -*- coding: utf-8 -*-
import cst.interface as ci
from pathlib import Path
import sys
D = Path(sys.argv[1]); TAG = sys.argv[2]; S = D / "stl"; S.mkdir(exist_ok=True)
names = [l.split("|")[0] for l in (D / (TAG + "_тела.txt")).read_text(encoding="cp1251").splitlines() if l.strip()]
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
try:
    prj = de.open_project(str(D / sys.argv[3]))
    for i, full in enumerate(names):
        c, n = full.split(":")
        prj.schematic.execute_vba_code('Sub Main()\n With STL\n .Reset\n .FileName "%s"\n .Component "%s"\n .Name "%s"\n .ScaleToUnit True\n .Write\n End With\nEnd Sub\n' % (S / ("%02d.stl" % i), c, n), timeout=600)
    prj.close()
finally:
    de.close()
print(len(names))
