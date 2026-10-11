# -*- coding: utf-8 -*-
"""Металлический куб 35 мм с полостью тройника -> STEP для SolidWorks/КОМПАС.

Берётся итоговая модель, отрезки волновода за гранями убираются (Lg = 0), затем
из металлического куба вычитается вакуумная полость. Штырь, брусок и ступенька
в полости - это металл (в модели они вычтены из вакуума), поэтому в детали
они остаются материалом.

Система координат STEP: начало - угол куба, оси как в модели CST
(X - к Н-плечу, Y - к Е-плечу, Z - вдоль боковых плеч), всё в мм, куб 0..35."""
import shutil
import time
from pathlib import Path

import cst.interface as ci

SRC = Path(r"C:\WORK\tee5\tee143c_final.cst")
DST = Path(r"C:\WORK\tee5\step143\tee143_metal.cst")
STEP = Path(r"C:\WORK\tee5\step143\Тройник_14.3ГГц_куб35.stp")
LOG = Path(r"C:\WORK\tee5\step143\volumes.txt")
DST.parent.mkdir(exist_ok=True)

for p in (DST, DST.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()
shutil.copy2(SRC, DST)
shutil.copytree(SRC.with_suffix(""), DST.with_suffix(""), dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
prj = de.open_project(str(DST))
V = lambda code, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

# только устройство внутри куба
V('  StoreParameter "Lg", "0"\n  RebuildOnParametricChange False, False')
V('  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
  '  Print #h, "vacuum=" & Solid.GetVolume("Vac:Core")\n  Close #h' % LOG)

# металлический куб с центром в центре стыка (a/2, b/2, 0) и вычитание полости
prj.model3d.add_to_history("metal cube", '''With Brick
.Reset
.Name "Cube"
.Component "Metal"
.Material "PEC"
.Xrange "a/2-cube/2", "a/2+cube/2"
.Yrange "b/2-cube/2", "b/2+cube/2"
.Zrange "-cube/2", "cube/2"
.Create
End With
Solid.Subtract "Metal:Cube", "Vac:Core"''')
# перенос начала координат в угол куба - удобно для чертежа и станка
prj.model3d.add_to_history("origin to cube corner", '''With Transform
.Reset
.Name "Metal:Cube"
.Vector "-(a/2-cube/2)", "-(b/2-cube/2)", "cube/2"
.UsePickedPoints "False"
.InvertPickedPoints "False"
.MultipleObjects "False"
.GroupObjects "False"
.Repetitions "1"
.MultipleSelection "False"
.Transform "Shape", "Translate"
End With''')
V('  Dim h2 As Integer\n  h2 = FreeFile\n  Open "%s" For Append As #h2\n'
  '  Print #h2, "metal=" & Solid.GetVolume("Metal:Cube")\n'
  '  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double\n'
  '  Solid.GetLooseBoundingBoxOfShape "Metal:Cube", x0, x1, y0, y1, z0, z1\n'
  '  Print #h2, "bbox x " & x0 & " .. " & x1 & "  y " & y0 & " .. " & y1 & "  z " & z0 & " .. " & z1\n'
  '  Print #h2, "shapes=" & Solid.GetNumberOfShapes\n  Close #h2' % LOG)

if STEP.exists():
    STEP.unlink()
V('  With STEP\n    .Reset\n    .FileName "%s"\n    .WriteAll\n  End With' % STEP, 900)
prj.save()
de.close()
time.sleep(1)
print(LOG.read_text(encoding="cp1251", errors="replace").strip())
print("STEP: %s  (%.0f КБ)" % (STEP, STEP.stat().st_size / 1024) if STEP.exists() else "STEP НЕ СОЗДАН")
