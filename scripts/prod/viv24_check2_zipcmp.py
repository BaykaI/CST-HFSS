# -*- coding: utf-8 -*-
"""Сравнение zip с папкой пакета (имена, размеры, CRC32)."""
import sys, zipfile, zlib
from pathlib import Path
DIR = Path(sys.argv[1]); ZIP = Path(sys.argv[2])
z = zipfile.ZipFile(ZIP)
zi = {i.filename: i for i in z.infolist() if not i.is_dir()}
root = DIR.name
fs = {}
for p in DIR.rglob("*"):
    if p.is_file():
        fs[(root + "/" + p.relative_to(DIR).as_posix())] = p
only_z = sorted(set(zi) - set(fs)); only_f = sorted(set(fs) - set(zi))
bad = []
for k in sorted(set(zi) & set(fs)):
    p = fs[k]
    if p.stat().st_size != zi[k].file_size:
        bad.append((k, "size", p.stat().st_size, zi[k].file_size)); continue
    c = 0
    with open(p, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 20), b""):
            c = zlib.crc32(ch, c)
    if c != zi[k].CRC:
        bad.append((k, "crc"))
print("файлов: zip %d, папка %d; только в zip %d, только в папке %d, различаются %d" % (len(zi), len(fs), len(only_z), len(only_f), len(bad)))
for x in only_z[:20]: print("  только zip:", x)
for x in only_f[:20]: print("  только папка:", x)
for x in bad[:20]: print("  различие:", x)
