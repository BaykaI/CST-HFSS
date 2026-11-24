# -*- coding: utf-8 -*-
import sys, shutil
from pathlib import Path
sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell
sys.argv = ["shots.py", "none"]
import shots as S
OUT = S.OUT
dst = OUT / "dbg.cst"
shutil.copy2(S.SRC / "element" / "element.cst", dst)
de = S.de if False else cell.start_de(clean=False)
prj = de.open_project(str(dst))
S.vba(prj, 'On Error Resume Next\nComponent.Delete "air"\nSolid.Delete "stack:SpacerBg"\nPort.Delete "1"\nPort.Delete "2"\nPort.Delete "3"\nPort.Delete "4"')
S.vba(prj, S.colors(35, 0, 95, 92, 80))
S.shot(prj, "dbg_s1", S.V, 900, 600)
S.shot(prj, "dbg_s2", S.V, 1800, 1200)
S.shot(prj, "dbg_s3", S.V, 2400, 1600)
S.vba(prj, S.colors(35, 0, 100, 100, 100))
S.shot(prj, "dbg_s4", S.V, 1800, 1200)
prj.close(); de.close()
