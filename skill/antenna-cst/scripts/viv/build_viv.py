# -*- coding: utf-8 -*-
"""Ячейка бесконечной решётки: цельнометаллическая Вивальди с волноводным питанием.

Ku, 13,5-15 ГГц, одна линейная поляризация (E по X), излучение в +Z,
сканирование до 30 град. Квадратная сетка d x d.

Питание - двухгребневый волновод (узкая сторона bw по X, широкая aw по Y,
гребни ширины s с зазором g по X) в металлическом основании z = -Lw..0.
Гребни продолжаются металлической пластиной толщиной s (по Y), в которой
прорезана экспоненциальная щель Вивальди: полуширина щели
    xs(z) = C1*exp(R*z) + C2,  xs(0) = g/2,  xs(L) = d/2 - tip/2.
Лепестки соседних ячеек смыкаются на границе ячейки.

Граничные условия - по шаблону CST «phased array unit cell»: X/Y - unit cell,
Zmin - electric (волноводный порт 1 на торце волновода), Zmax - expanded open
(порт Флоке). Угол сканирования - параметры theta, phi.

  build_viv.py <путь.cst>
"""
import shutil
import sys
from pathlib import Path

import cst.interface as ci

PROJECT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\WORK\viv\viv_cell.cst")
CHECK = PROJECT.with_suffix(".chk.txt")

PARAMS = [
    ("d",     "12",    "шаг решётки по X и Y"),
    ("aw",    "d-1.5", "широкая сторона волновода (по Y), стенка 1,5 мм"),
    ("bw",    "6.5",   "узкая сторона волновода (по X, вдоль E)"),
    ("s",     "3.0",   "ширина гребня = толщина пластины Вивальди (по Y)"),
    ("g",     "1.2",   "зазор между гребнями = начальная ширина щели"),
    ("g2",    "1.2",   "зазор гребней ниже ступеньки (g2 = g - ступеньки нет)"),
    ("l2",    "3",     "длина участка с зазором g у щели (ступенька гребня)"),
    ("Lw",    "8",     "длина волноводного отрезка до порта"),
    ("L",     "22",    "длина щели Вивальди"),
    ("R",     "0.15",  "коэффициент раскрыва щели, 1/мм"),
    ("tip",   "0.4",   "толщина кромки лепестка на конце"),
    ("hair",  "12",    "воздух над лепестками до порта Флоке"),
    ("theta", "0",     "угол сканирования от нормали"),
    ("phi",   "0",     "азимут сканирования: 0 - E-плоскость, 90 - H-плоскость"),
    ("f_min", "12.5",  "ГГц"),
    ("f_max", "16",    "ГГц"),
]

# щель: полигон в плоскости XZ, N точек на каждую кромку; строится VBA-кодом
# при каждой перестройке, поэтому геометрия остаётся параметрической
SLOT_VBA = '''Dim d As Double, g As Double, L As Double, R As Double, tp As Double, s As Double
d = RestoreDoubleParameter("d")
g = RestoreDoubleParameter("g")
L = RestoreDoubleParameter("L")
R = RestoreDoubleParameter("R")
tp = RestoreDoubleParameter("tip")
s = RestoreDoubleParameter("s")
Dim xe As Double, c1 As Double, c2 As Double, z As Double, i As Integer
Const N As Integer = 60
xe = d / 2 - tp / 2
c1 = (xe - g / 2) / (Exp(R * L) - 1)
c2 = g / 2 - c1
WCS.ActivateWCS "local"
WCS.SetNormal 0, -1, 0
WCS.SetOrigin 0, s / 2, 0
WCS.SetUVector 1, 0, 0
With Polygon
  .Reset
  .Name "slotprof"
  .Curve "slotcurve"
  .Point g / 2, -0.5
  For i = 0 To N
    z = L * i / N
    .LineTo c1 * Exp(R * z) + c2, z
  Next i
  .LineTo xe, L + 0.5
  .LineTo -xe, L + 0.5
  For i = N To 0 Step -1
    z = L * i / N
    .LineTo -(c1 * Exp(R * z) + c2), z
  Next i
  .LineTo -g / 2, -0.5
  .LineTo g / 2, -0.5
  .Create
End With
With ExtrudeCurve
  .Reset
  .Name "Slot"
  .Component "Cut"
  .Material "Vacuum"
  .Thickness s
  .Twistangle "0.0"
  .Taperangle "0.0"
  .DeleteProfile "True"
  .Curve "slotcurve:slotprof"
  .Create
End With
WCS.ActivateWCS "global"
Solid.Subtract "Metal:Fin", "Cut:Slot"'''


def brick(name, comp, mat, xr, yr, zr):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With'
            % (name, comp, mat, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))


def main():
    PROJECT.parent.mkdir(parents=True, exist_ok=True)
    for p in (PROJECT, PROJECT.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    de = ci.DesignEnvironment()          # свой экземпляр; чужие не трогаем
    de.set_quiet_mode(True)
    prj = de.new_mws()
    prj.save(str(PROJECT), allow_overwrite=True)
    V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
    V("\n".join('  StoreParameter "%s", "%s"' % (n, v) for n, v, _ in PARAMS))

    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
                    '.XminSpace "0.0"\n.XmaxSpace "0.0"\n.YminSpace "0.0"\n.YmaxSpace "0.0"\n'
                    '.ZminSpace "0.0"\n.ZmaxSpace "0.0"\nEnd With')
    # основание с двухгребневым волноводом
    H("base", brick("Base", "Metal", "PEC", ("-d/2", "d/2"), ("-d/2", "d/2"), ("-Lw", "0")))
    H("waveguide", brick("WG", "Cut", "Vacuum", ("-bw/2", "bw/2"), ("-aw/2", "aw/2"), ("-Lw", "0")) +
      '\nSolid.Subtract "Metal:Base", "Cut:WG"')
    # гребни: у щели (z = -l2..0) зазор g, ниже (z = -Lw..-l2) зазор g2 - ступенька-трансформатор
    H("ridges", "\n".join([
        brick("RidgeP", "Metal", "PEC", ("g/2", "bw/2"), ("-s/2", "s/2"), ("-l2", "0")),
        brick("RidgeM", "Metal", "PEC", ("-bw/2", "-g/2"), ("-s/2", "s/2"), ("-l2", "0")),
        brick("RidgeP2", "Metal", "PEC", ("g2/2", "bw/2"), ("-s/2", "s/2"), ("-Lw", "-l2")),
        brick("RidgeM2", "Metal", "PEC", ("-bw/2", "-g2/2"), ("-s/2", "s/2"), ("-Lw", "-l2")),
        'Solid.Add "Metal:Base", "Metal:RidgeP"', 'Solid.Add "Metal:Base", "Metal:RidgeM"',
        'Solid.Add "Metal:Base", "Metal:RidgeP2"', 'Solid.Add "Metal:Base", "Metal:RidgeM2"']))
    # пластина Вивальди со щелью
    H("fin", brick("Fin", "Metal", "PEC", ("-d/2", "d/2"), ("-s/2", "s/2"), ("0", "L")))
    H("slot", SLOT_VBA)
    H("unite", 'Solid.Add "Metal:Base", "Metal:Fin"')
    # воздух до порта Флоке (задаёт высоту расчётной области)
    H("air", brick("Air", "Air", "Vacuum", ("-d/2", "d/2"), ("-d/2", "d/2"), ("0", "L+hair")))

    H("port", 'With Port\n.Reset\n.PortNumber "1"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
              '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n'
              '.Orientation "zmin"\n.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
              '.Xrange "-bw/2", "bw/2"\n.Yrange "-aw/2", "aw/2"\n.Zrange "-Lw", "-Lw"\n.Create\nEnd With')
    H("floquet", 'With FloquetPort\n.Reset\n.SetDialogTheta "0"\n.SetDialogPhi "0"\n'
                 '.SetSortCode "+beta/pw"\n.SetCustomizedListFlag "False"\n.Port "Zmax"\n'
                 '.SetNumberOfModesConsidered "2"\nEnd With')
    H("boundaries", 'With Boundary\n.Xmin "unit cell"\n.Xmax "unit cell"\n.Ymin "unit cell"\n'
                    '.Ymax "unit cell"\n.Zmin "electric"\n.Zmax "expanded open"\n'
                    '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\n'
                    '.XPeriodicShift "0.0"\n.YPeriodicShift "0.0"\n.ZPeriodicShift "0.0"\n'
                    '.PeriodicUseConstantAngles "False"\n.SetPeriodicBoundaryAngles "theta", "phi"\n'
                    '.SetPeriodicBoundaryAnglesDirection "outward"\n.UnitCellFitToBoundingBox "True"\n'
                    '.UnitCellDs1 "0.0"\n.UnitCellDs2 "0.0"\n.UnitCellAngle "90.0"\nEnd With')
    H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
    V('  ChangeSolverType "HF Frequency Domain"\n'
      '  With FDSolver\n    .Reset\n    .SetMethod "Tetrahedral", "General purpose"\n'
      '    .Stimulation "All", "All"\n    .LowFrequencyStabilization "False"\n  End With\n'
      '  With Mesh\n    .MeshType "Tetrahedral"\n  End With')
    prj.save()
    V('  RebuildOnParametricChange False, False\n'
      '  Dim f As Integer\n  f = FreeFile\n  Open "%s" For Output As #f\n'
      '  Print #f, "shapes=" & Solid.GetNumberOfShapes\n'
      '  Print #f, "metal=" & Solid.GetVolume("Metal:Base")\n  Close #f' % CHECK, 1800)
    print(CHECK.read_text(errors="replace").strip(), flush=True)
    prj.save()
    de.close()
    print("модель сохранена:", PROJECT, flush=True)


if __name__ == "__main__":
    main()
