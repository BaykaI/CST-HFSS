# -*- coding: utf-8 -*-
"""Перевод STL из выгрузки CST (текстовый, метры) в двоичный STL в миллиметрах: stl_mm.py <папка> [...]
Файл заменяется на месте; повторный запуск безопасен (двоичные файлы пропускаются)."""
import struct
import sys
from pathlib import Path

import numpy as np


def read_ascii(fn):
    v = []
    with open(fn, encoding="latin-1") as fh:
        for line in fh:
            s = line.split()
            if s and s[0] == "vertex":
                v.append((float(s[1]), float(s[2]), float(s[3])))
    return np.array(v, dtype=np.float64).reshape(-1, 3, 3)


def write_bin(fn, T, name=b"CST export, mm"):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-30)
    rec = np.zeros(len(T), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, T
    with open(fn, "wb") as fh:
        fh.write(name.ljust(80, b" "))
        fh.write(struct.pack("<I", len(T)))
        fh.write(rec.tobytes())


tot = 0
for d in sys.argv[1:]:
    for fn in sorted(Path(d).glob("*.stl")):
        with open(fn, "rb") as fh:
            head = fh.read(5)
        if head != b"solid":
            continue
        T = read_ascii(fn)
        if len(T) == 0:
            continue
        if np.abs(T).max() < 1.0:           # метры -> мм
            T = T * 1000.0
        write_bin(fn, T)
        tot += 1
print("переведено файлов:", tot)
