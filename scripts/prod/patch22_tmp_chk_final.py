# -*- coding: utf-8 -*-
import collections
import zipfile
from pathlib import Path

import ezdxf

O = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\Patch_Uslot_2.2-2.9GHz_KB6160")
for n in ("A_FEED", "B_PATCH", "PIN_shtyr"):
    d = ezdxf.readfile(O / "03_Чертежи" / (n + ".dxf"))
    print(n, dict(collections.Counter((e.dxftype(), e.dxf.layer) for e in d.modelspace())))
z = zipfile.ZipFile(r"C:\WORK\prod\out\Patch_Uslot_2.2-2.9GHz_KB6160.zip")
names = z.namelist()
print(len(names), "tmp:", [x for x in names if x.lower().endswith(".tmp")])
print([x for x in names if "04_" in x or "B_PATCH/" in x or "03_" in x])
print((O / "01_Gerber_Rezonit" / "A_FEED" / "README.txt").read_text(encoding="utf-8")[:900])
