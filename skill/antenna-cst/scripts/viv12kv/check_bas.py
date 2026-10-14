# -*- coding: utf-8 -*-
"""Проверка макроса CST 2024: прогон в пустом проекте, сравнение числа тел и объёмов с итоговым проектом G8."""
import sys
import time
from pathlib import Path

import cst.interface as ci

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv12kv\Итоговая_модель_CST_G8")
TMP = Path(r"C:\WORK\viv12kv\_bascheck")
TMP.mkdir(exist_ok=True)
LOG = TMP / "out.txt"
CNT = ('Dim h As Integer\nh = FreeFile\nOpen "%s" For Append As #h\nPrint #h, "%s shapes=" & Solid.GetNumberOfShapes\n'
       'Dim i As Integer\nDim v As Double\nv = 0\nFor i = 0 To Solid.GetNumberOfShapes - 1\n'
       'v = v + Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\nNext i\nPrint #h, "%s volume=" & CStr(v)\nClose #h')


def main():
    if LOG.exists():
        LOG.unlink()
    for f in D.rglob("*.lok"):
        f.unlink()
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    try:
        prj = de.open_project(str(D / "Vivaldi_12kV_G8.cst"))
        prj.schematic.execute_vba_code("Sub Main()\n" + CNT % (LOG, "orig", "orig") + "\nEnd Sub\n", timeout=600)
        prj.close()
        new = de.new_mws()
        new.save(str(TMP / "bas.cst"), allow_overwrite=True)
        bas = (D / "Vivaldi_12kV_G8_CST2024.bas").read_bytes().decode("cp1251")
        body = bas[bas.index("Sub Main()"):]
        t0 = time.time()
        new.schematic.execute_vba_code(body.replace("\r\n", "\n"), timeout=3600)
        new.schematic.execute_vba_code("Sub Main()\n" + CNT % (LOG, "bas", "bas") + "\nEnd Sub\n", timeout=600)
        print("макрос выполнен за %.1f мин" % ((time.time() - t0) / 60))
        new.save()
        new.close()
    finally:
        de.close()
    print(LOG.read_text(encoding="cp1251", errors="replace"))


if __name__ == "__main__":
    main()
