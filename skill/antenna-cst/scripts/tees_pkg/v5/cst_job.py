# -*- coding: utf-8 -*-
"""Один СВОЙ экземпляр CST (тихий режим), без расчётов: геометрия и проверки для пакета тройника v5.
  img    - картинка модели (полость + отрезки волноводов до портов)
  air    - полость в кубе (Lg = 0), начало в углу куба -> air.stp, air_raw.stl
  metal  - металлический куб с полостью -> metal.stp, metal_raw.stl (+ картинка)
  halfA  - половина X 0..17,5 (разъём по X = 17,5) -> halfA.stp/.stl
  halfB  - половина X 17,5..35 -> halfB.stp/.stl
  ref    - итоговый проект как есть: тела, объёмы, параметры, порты
  bas    - макрос CST 2024 в пустом проекте: тела, объёмы, параметры, порты
Все результаты -> work\\geo\\*.txt (info), work\\geo\\*.stp/.stl, work\\img\\*.png. Исходники не меняются (копии)."""
import atexit
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

W = Path(r"C:\WORK\tees_pkg\v5\work")
SRC = W / "tee5_src.cst"
GEO = W / "geo"
IMG = W / "pics"
BAS = W / "Тройник_v5_куб35_CST2024.bas"
GEO.mkdir(exist_ok=True)
IMG.mkdir(exist_ok=True)
ONLY = sys.argv[1:]

INFO = r'''  Dim h As Integer, i As Long, n As String, m As String, pn As Long, np As Long
  Dim x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double
  h = FreeFile
  Open "%s" For Output As #h
  Print #h, "nshapes=" & Solid.GetNumberOfShapes
  For i = 0 To Solid.GetNumberOfShapes - 1
    n = Solid.GetNameOfShapeFromIndex(i)
    Solid.GetLooseBoundingBoxOfShape n, x0, x1, y0, y1, z0, z1
    m = ""
    On Error Resume Next
    m = Solid.GetMaterialNameForShape(n)
    On Error GoTo 0
    Print #h, "shape=" & n & ";" & CStr(Solid.GetVolume(n)) & ";" & CStr(x0) & ";" & CStr(x1) & ";" & CStr(y0) & ";" & CStr(y1) & ";" & CStr(z0) & ";" & CStr(z1) & ";" & m
  Next i
  Print #h, "nparams=" & GetNumberOfParameters
  For i = 0 To GetNumberOfParameters - 1
    Print #h, "par=" & GetParameterName(i) & ";" & CStr(GetParameterNValue(i))
  Next i
  np = 0
  Port.StartPortNumberIteration
  pn = Port.GetNextPortNumber
  Do While pn > 0
    np = np + 1
    pn = Port.GetNextPortNumber
  Loop
  Print #h, "nports=" & np
  Close #h'''

TO_CORNER = '''With Transform
.Reset
.Name "%s"
.Vector "-(a/2-cube/2)", "-(b/2-cube/2)", "cube/2"
.UsePickedPoints "False"
.InvertPickedPoints "False"
.MultipleObjects "False"
.GroupObjects "False"
.Repetitions "1"
.MultipleSelection "False"
.Transform "Shape", "Translate"
End With'''

CUBE = '''With Brick
.Reset
.Name "Cube"
.Component "Metal"
.Material "PEC"
.Xrange "a/2-cube/2", "a/2+cube/2"
.Yrange "b/2-cube/2", "b/2+cube/2"
.Zrange "-cube/2", "cube/2"
.Create
End With
Solid.Subtract "Metal:Cube", "Vac:Core"'''

# после переноса в угол куба: отрезать половину брусом (координаты куба 0..cube)
CUTBOX = '''With Brick
.Reset
.Name "Box"
.Component "Cut"
.Material "PEC"
.Xrange "%s", "%s"
.Yrange "-1", "cube+1"
.Zrange "-1", "cube+1"
.Create
End With
Solid.Subtract "Metal:Cube", "Cut:Box"'''


def kill_lok(p):
    for f in p.with_suffix("").rglob("*.lok"):
        try:
            f.unlink()
        except OSError:
            pass


def fresh(name, with_results=False):
    dst = W / (name + ".cst")
    for p in (dst, dst.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(SRC, dst)
    ign = ["*.lok", "Temp", "ModelCache", "*.tmp"] + ([] if with_results else ["Result"])
    shutil.copytree(SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True, ignore=shutil.ignore_patterns(*ign))
    return dst


de = ci.DesignEnvironment()
atexit.register(lambda: de.close())
de.set_quiet_mode(True)
print("свой DE pid", de.pid(), flush=True)


def V(prj, code, t=900):
    return prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)


def info(prj, name):
    fn = GEO / (name + "_info.txt")
    V(prj, INFO % fn)
    print("  ", name, fn.read_text(encoding="cp1251", errors="replace").splitlines()[:6], flush=True)


def stl(prj, comp, nm, fn):
    V(prj, 'With STL\n.Reset\n.FileName "%s"\n.Component "%s"\n.Name "%s"\n.ScaleToUnit True\n.Write\nEnd With' % (fn, comp, nm))


def step(prj, fn):
    if fn.exists():
        fn.unlink()
    V(prj, 'With STEP\n.Reset\n.FileName "%s"\n.WriteAll\nEnd With' % fn)


def image(prj, fn, view="Perspective", w=1600, h=1100):
    V(prj, ' SelectTreeItem "Components"\n Plot.DrawBox False\n On Error Resume Next\n Plot.DrawWorkplane False\n On Error GoTo 0\n Plot.WireFrame False\n Plot.RestoreView "%s"\n'
           ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", %d, %d' % (view, fn, w, h))


def lg0(prj):
    V(prj, '  StoreParameter "Lg", "0"\n  RebuildOnParametricChange False, False', 1800)


def run(name, fn):
    if ONLY and name not in ONLY:
        return
    t0 = time.time()
    print(name, "...", flush=True)
    try:
        fn()
    except Exception as e:
        print("  ОШИБКА", name, repr(e)[:600], flush=True)
    print("  %.1f с" % (time.time() - t0), flush=True)


def j_img():
    p = fresh("img")
    prj = de.open_project(str(p))
    image(prj, IMG / "cavity_persp.png")
    info(prj, "img")
    prj.close()


def j_air():
    p = fresh("air")
    prj = de.open_project(str(p))
    lg0(prj)
    prj.model3d.add_to_history("cavity to cube corner", TO_CORNER % "Vac:Core")
    info(prj, "air")
    stl(prj, "Vac", "Core", GEO / "air_raw.stl")
    step(prj, GEO / "air.stp")
    image(prj, IMG / "air_persp.png")
    prj.save()
    prj.close()


def j_metal():
    p = fresh("metal")
    prj = de.open_project(str(p))
    lg0(prj)
    prj.model3d.add_to_history("metal cube", CUBE)
    prj.model3d.add_to_history("origin to cube corner", TO_CORNER % "Metal:Cube")
    info(prj, "metal")
    stl(prj, "Metal", "Cube", GEO / "metal_raw.stl")
    step(prj, GEO / "metal.stp")
    image(prj, IMG / "metal_persp.png")
    prj.save()
    prj.close()


def j_half(tag, x0, x1):
    def f():
        p = fresh(tag)
        prj = de.open_project(str(p))
        lg0(prj)
        prj.model3d.add_to_history("metal cube", CUBE)
        prj.model3d.add_to_history("origin to cube corner", TO_CORNER % "Metal:Cube")
        prj.model3d.add_to_history("cut half", CUTBOX % (x0, x1))
        info(prj, tag)
        stl(prj, "Metal", "Cube", GEO / (tag + "_raw.stl"))
        step(prj, GEO / (tag + ".stp"))
        image(prj, IMG / (tag + "_persp.png"))
        prj.save()
        prj.close()
    return f


def j_ref():
    p = fresh("ref", with_results=False)
    prj = de.open_project(str(p))
    info(prj, "ref")
    prj.close()


def j_bas():
    dst = W / "bascheck.cst"
    for p in (dst, dst.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    prj = de.new_mws()
    prj.save(str(dst), allow_overwrite=True)
    prj.schematic.execute_vba_code(BAS.read_text(encoding="ascii"), timeout=1800)
    prj.save()
    info(prj, "bas")
    image(prj, IMG / "bas_persp.png")
    prj.close()


def j_pics():
    """Картинки детали без портов (порты не переносились вместе с телом); половину B поворачиваем
    плоскостью разъёма к наблюдателю. Проекты не сохраняются. Плюс пробный STL с мелкой огранкой."""
    for tag in ("metal", "halfA", "halfB", "air"):
        p = W / (tag + ".cst")
        kill_lok(p)
        prj = de.open_project(str(p))
        V(prj, '  On Error Resume Next\n' + "\n".join('  Port.Delete "%d"' % k for k in (1, 2, 3, 4)) + '\n  On Error GoTo 0')
        if tag == "halfB":
            V(prj, 'With Transform\n.Reset\n.Name "Metal:Cube"\n.Center "cube/2", "cube/2", "cube/2"\n.Angle "0", "180", "0"\n'
                   '.MultipleObjects "False"\n.GroupObjects "False"\n.Repetitions "1"\n.MultipleSelection "False"\n'
                   '.Transform "Shape", "Rotate"\nEnd With')
        image(prj, IMG / (tag + "_clean.png"))
        if tag == "halfB":
            try:
                V(prj, 'With STL\n.Reset\n.FileName "%s"\n.Component "Metal"\n.Name "Cube"\n.ScaleToUnit True\n'
                       '.NormalTolerance "5"\n.SurfaceTolerance "0.002"\n.Write\nEnd With' % (GEO / "tol_test.stl"))
            except Exception as e:
                print("  STL tol:", repr(e)[:300])
        prj.close()


def j_stlfine():
    """STL с мелкой огранкой цилиндра штыря для всех деталей (если поддерживается)."""
    for tag, comp, nm in (("metal", "Metal", "Cube"), ("halfA", "Metal", "Cube"), ("halfB", "Metal", "Cube"), ("air", "Vac", "Core")):
        p = W / (tag + ".cst")
        kill_lok(p)
        prj = de.open_project(str(p))
        V(prj, 'With STL\n.Reset\n.FileName "%s"\n.Component "%s"\n.Name "%s"\n.ScaleToUnit True\n'
               '.NormalTolerance "5"\n.SurfaceTolerance "0.002"\n.Write\nEnd With' % (GEO / (tag + "_fine_raw.stl"), comp, nm))
        prj.close()


if "pics" in ONLY:
    run("pics", j_pics)
if "stlfine" in ONLY:
    run("stlfine", j_stlfine)
run("img", j_img)
run("air", j_air)
run("metal", j_metal)
run("halfA", j_half("halfA", "cube/2", "cube+1"))     # оставляет X 0..17,5
run("halfB", j_half("halfB", "-1", "cube/2"))         # оставляет X 17,5..35
run("ref", j_ref)
run("bas", j_bas)
print("готово", flush=True)
