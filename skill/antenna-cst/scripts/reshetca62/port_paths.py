# -*- coding: utf-8 -*-
"""Перенос со второго ПК: пути reshetca62_review -> C:\\WORK\\reshetca62, CST 2024 -> 2026. Однократно."""
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPL = [
    (r"C:\Users\koste\HFSS\reshetca62_review", HERE),
    ("/c/Users/koste/HFSS/reshetca62_review", "/c/WORK/reshetca62"),
    (r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries",
     r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries"),
    ('"/c/Program Files (x86)/Microsoft Visual Studio/Shared/Python39_64/python.exe"',
     '"/c/Program Files/CST Studio Suite 2026/Python/python.exe"'),
]
for f in glob.glob(os.path.join(HERE, "**", "*.py"), recursive=True) + glob.glob(os.path.join(HERE, "*.sh")):
    if os.path.basename(f) == "port_paths.py":
        continue
    t = open(f, encoding="utf-8").read()
    t2 = t
    for a, b in REPL:
        t2 = t2.replace(a, b)
    if t2 != t:
        open(f, "w", encoding="utf-8", newline="").write(t2)
        print("исправлен", os.path.relpath(f, HERE))
