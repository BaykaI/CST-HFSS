# -*- coding: utf-8 -*-
"""Повторная синхронизация собранного пакета C:\\WORK\\prod\\viv24\\pkg\\<NAME> в папку на рабочем столе
(если при сборке какой-то файл там был открыт, например PDF в Acrobat).  sync_pkg.py"""
import shutil
from pathlib import Path

NAME = "Vivaldi_2.4GHz_91x171"
SRC = Path(r"C:\WORK\prod\viv24\pkg") / NAME
DST = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн") / NAME
busy = []
want = {p.relative_to(SRC) for p in SRC.rglob("*")}
for p in sorted(DST.rglob("*"), key=lambda q: -len(q.parts)):
    if p.relative_to(DST) not in want:
        try:
            p.unlink() if p.is_file() else p.rmdir()
        except OSError:
            busy.append(str(p))
for p in sorted(SRC.rglob("*")):
    q = DST / p.relative_to(SRC)
    if p.is_dir():
        q.mkdir(parents=True, exist_ok=True); continue
    try:
        if q.exists() and q.stat().st_size == p.stat().st_size and abs(q.stat().st_mtime - p.stat().st_mtime) < 2:
            continue
        shutil.copy2(p, q)
    except OSError:
        busy.append(str(q))
print("занятые файлы (не обновлены):", busy if busy else "нет")
