# -*- coding: utf-8 -*-
from pathlib import Path
from cst.results import ProjectFile
p = ProjectFile(r"C:\WORK\antenna_check\A34_W125_calculated.cst", allow_interactive=True)
r3 = p.get_3d()
names = r3.get_tree_items()
print("tree items:", len(names))
for n in names:
    if "1D Results" in n and ("S-Param" in n or "VSWR" in n or "Balance" in n):
        print("  ", n)
