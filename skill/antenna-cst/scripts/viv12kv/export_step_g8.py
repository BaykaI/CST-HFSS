# -*- coding: utf-8 -*-
"""STEP итоговой модели G8 (все тела) из копии проекта; путь экспорта - латиницей (кириллица ломает VBA)."""
import shutil
import sys
from pathlib import Path

import cst.interface as ci

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path(r"C:\WORK\viv12kv\Итоговая_модель_CST_G8")
TMP = Path(r"C:\WORK\viv12kv\_stepx")
TMP.mkdir(exist_ok=True)
shutil.copy2(SRC / "Vivaldi_12kV_G8.cst", TMP / "g8.cst")
if (TMP / "g8").exists():
    shutil.rmtree(TMP / "g8")
shutil.copytree(SRC / "Vivaldi_12kV_G8", TMP / "g8", ignore=shutil.ignore_patterns("Result", "Temp", "*.lok"))
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    prj = de.open_project(str(TMP / "g8.cst"))
    out = TMP / "g8_all.stp"
    prj.schematic.execute_vba_code('Sub Main()\nWith STEP\n.Reset\n.FileName "%s"\n.WriteAll\nEnd With\nEnd Sub\n' % out,
                                   timeout=900)
    prj.close()
finally:
    de.close()
print("STEP:", out, out.stat().st_size if out.exists() else "НЕТ")
