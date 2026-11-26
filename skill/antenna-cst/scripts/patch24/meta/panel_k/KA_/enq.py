# -*- coding: utf-8 -*-
"""enq.py <файл json со списком [тег, параметры]> : проверка геометрии и постановка в q6.json под блокировкой."""
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib
QF = mslib.ROOT / "q6.json"
LOCK = mslib.ROOT / "q6.lock"
items = json.load(open(sys.argv[1], encoding="utf-8"))
dry = "--dry" in sys.argv
for tag, P in items:
    assert tag.startswith("KA_")
    F = dict(mslib.PL.DEFAULT); F.update(mslib.BASE); F.update(mslib.MS_DEFAULT); F.update(P)
    e = mslib.check_geom(F)
    hc = mslib.hole_clearance(F)
    print(tag, "геометрия:", repr(e), "до стоек %.2f мм" % hc, "число колец", len(mslib.ring_polys(F)), "нижняя", len(mslib.ring_polys(mslib.low_params(F))) if F.get("low") else "-")
    if e or hc < mslib.HOLE_KEEP:
        raise SystemExit("не ставлю: " + tag)
if dry:
    raise SystemExit(0)
t0 = time.time()
while True:
    try:
        fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        break
    except FileExistsError:
        if time.time() - t0 > 60:
            raise SystemExit("блокировка занята больше 60 с")
        time.sleep(0.5)
try:
    lst = json.load(open(QF, encoding="utf-8")) if QF.exists() else []
    have = [t for t, _ in lst]
    for tag, P in items:
        if tag not in have and not (mslib.ROOT / "runs" / tag).exists():
            lst.append([tag, P])
            print("поставлен", tag)
    tmp = QF.with_suffix(".tmp_KA")
    tmp.write_text(json.dumps(lst, ensure_ascii=False, indent=0), encoding="utf-8")
    os.replace(tmp, QF)
finally:
    os.close(fd)
    LOCK.unlink()
print("в очереди всего", len(lst))
