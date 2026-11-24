# -*- coding: utf-8 -*-
"""Сборка STL решётки по деталям: stl_merge.py <папка stl_array>
Тела одной группы (например 6149 листов нижних патчей) объединяются в один двоичный STL в мм; исходные текстовые
файлы (метры) удаляются после успешной записи группы."""
import struct
import sys
from pathlib import Path

import numpy as np

d = Path(sys.argv[1])
GROUPS = [
    ("p1__", "нижние_патчи_и_кольцевые_сетки.stl"),
    ("p2__", "верхние_патчи.stl"),
    ("metal__L1", "земля_L1_со_щелями.stl"),
    ("metal__L5", "земля_L5.stl"),
    ("metal__l0_0", "линии_питания_и_кольца_забора.stl"),
    ("pcb__Board", "плата.stl"),
    ("stack__pk0", "шайбы.stl"),
    ("stack__Film1", "плёнка_1.stl"),
    ("stack__Film2", "плёнка_2.stl"),
    ("stack__HC1", "соты_1.stl"),
    ("stack__HC2", "соты_2.stl"),
    ("stack__Radome", "обтекатель.stl"),
]


def read_any(fn):
    raw = fn.read_bytes()
    if raw[:5] == b"solid":
        v = np.array([[float(x) for x in l.split()[1:4]] for l in raw.decode("latin-1").splitlines()
                      if l.strip().startswith("vertex")], dtype=np.float64)
        return v.reshape(-1, 3, 3)
    n = int(np.frombuffer(raw[80:84], "<u4")[0])
    rec = np.frombuffer(raw[84:84 + 50 * n], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return rec["v"].astype(np.float64)


def write_bin(fn, T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-30)
    rec = np.zeros(len(T), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, T
    with open(fn, "wb") as fh:
        fh.write(b"CST export, mm".ljust(80, b" "))
        fh.write(struct.pack("<I", len(T)))
        fh.write(rec.tobytes())


used = set()
for prefix, name in GROUPS:
    files = sorted(f for f in d.glob(prefix + "*.stl") if f.name not in [g[1] for g in GROUPS])
    if not files:
        continue
    T = np.concatenate([read_any(f) for f in files])
    if np.abs(T).max() < 1.0:
        T = T * 1000.0
    write_bin(d / name, T)
    for f in files:
        f.unlink()
    print("%-40s тел %5d, треугольников %8d" % (name, len(files), len(T)))
left = [f.name for f in d.glob("*.stl") if f.name not in [g[1] for g in GROUPS]]
print("не вошли в группы:", left)
