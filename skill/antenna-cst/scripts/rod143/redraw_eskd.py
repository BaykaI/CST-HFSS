# -*- coding: utf-8 -*-
"""Перерисовка чертежей семейства rod143 по ЕСКД (без CST): только листы PDF/PNG/DXF + README в 03_Чертежи.
DXF «Стержень_*_1-1.dxf» для станка и прочие файлы пакетов не трогает.
  python redraw_eskd.py            -> в пакеты на рабочем столе
  python redraw_eskd.py <папка>    -> пробный вывод в <папка>\\143 и <папка>\\34"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\rod143")
import rod_eskd as rde  # noqa: E402
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702

PROD = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн")
P143 = json.load(open(r"C:\WORK\rod143\final\metrics.json", encoding="utf-8"))["params"]

if len(sys.argv) > 1:
    o143, o34 = Path(sys.argv[1]) / "143", Path(sys.argv[1]) / "34"
else:
    o143 = _libpath.pkg_dir("Rod_ABS_14.3GHz_WG16x8-D16") / "03_Чертежи"
    o34 = _libpath.pkg_dir("Rod_ABS_34GHz_статья") / "03_Чертежи"
n = rde.drawings_143(P143, o143) + rde.drawings_34(o34)
print("замечаний check():", n)
