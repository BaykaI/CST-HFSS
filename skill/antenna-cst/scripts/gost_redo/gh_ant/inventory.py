# -*- coding: utf-8 -*-
"""Инвентаризация 03_Чертежи всех 31 пакета gh_ant: листы PNG/DXF, PDF, README, время изменения, число страниц PDF."""
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g  # noqa: E402

IDS = sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))
tot = 0
for aid in IDS:
    A = g.load_ant(aid)
    st = g.load_state(A)
    PK = Path(st["package"]["path"])
    d = PK / "03_Чертежи"
    print("== %s | %s | %s" % (aid, A["kind"], PK.name))
    if not d.is_dir():
        print("   НЕТ ПАПКИ")
        continue
    for f in sorted(d.iterdir()):
        extra = ""
        if f.suffix.lower() == ".pdf":
            n = f.read_bytes().count(b"/Type /Page\n") + f.read_bytes().count(b"/Type /Page ") + \
                f.read_bytes().count(b"/Type/Page>>")
            import re
            n = len(re.findall(rb"/Type\s*/Page[^s]", f.read_bytes()))
            extra = " стр.%d" % n
        if f.suffix.lower() == ".png" and f.stem.startswith("Лист"):
            tot += 1
        print("   %-60s %9d %s%s" % (f.name, f.stat().st_size, time.strftime("%d.%m %H:%M", time.localtime(f.stat().st_mtime)), extra))
print("листов PNG:", tot)
