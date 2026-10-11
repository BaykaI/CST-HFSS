# -*- coding: utf-8 -*-
"""Конечная решётка N x N цельнометаллических Вивальди с волноводным питанием.

Геометрия элемента - как в ячейке build_viv.py (параметры берутся оттуда же,
можно переопределить аргументами имя=значение). Каждый ряд вдоль X - одна
пластина толщиной s с N щелями; N^2 двухгребневых волноводов в общем
основании, N^2 волноводных портов на Zmin. Нумерация портов:
    port = j*N + i + 1,  центр элемента x_i = (i - (N-1)/2)*d, y_j = (j - (N-1)/2)*d.
Боковые и верхняя границы открытые, Zmin - электрическая (торец основания).
Решатель - временной (все порты по очереди -> полная S-матрица), мониторы
дальнего поля на 13,5 / 14,25 / 15 ГГц.

  build_arr.py <N> <путь.cst> [имя=значение ...]
"""
import shutil
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\viv")
from build_viv import PARAMS, brick

N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
PROJECT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(r"C:\WORK\viv\viv_arr%d.cst" % N)
OVER = dict(a.split("=", 1) for a in sys.argv[3:])
CHECK = PROJECT.with_suffix(".chk.txt")
FF = ("13.5", "14.25", "15")

ARRAY_VBA = '''Dim d As Double, g As Double, L As Double, R As Double, tp As Double, s As Double
Dim bw As Double, aw As Double, Lw As Double, N As Integer, g2 As Double, l2 As Double
g2 = RestoreDoubleParameter("g2")
l2 = RestoreDoubleParameter("l2")
d = RestoreDoubleParameter("d")
g = RestoreDoubleParameter("g")
L = RestoreDoubleParameter("L")
R = RestoreDoubleParameter("R")
tp = RestoreDoubleParameter("tip")
s = RestoreDoubleParameter("s")
bw = RestoreDoubleParameter("bw")
aw = RestoreDoubleParameter("aw")
Lw = RestoreDoubleParameter("Lw")
N = CInt(RestoreDoubleParameter("Nel"))
Dim xe As Double, c1 As Double, c2 As Double, z As Double, k As Integer
Dim i As Integer, j As Integer, xc As Double, yc As Double, nm As String
Const NP As Integer = 60
xe = d / 2 - tp / 2
c1 = (xe - g / 2) / (Exp(R * L) - 1)
c2 = g / 2 - c1
Dim edg As Double, ebx As Double, eby As Double, sd As Integer, xr As Double
Dim NY As Integer, kw As Double, kh As Double, zz As Double
edg = RestoreDoubleParameter("edge")
ebx = RestoreDoubleParameter("ebx")
eby = RestoreDoubleParameter("eby")
NY = CInt(RestoreDoubleParameter("NY"))     ' число рядов (1 - полоса, периодичная по Y)
kw = RestoreDoubleParameter("kw")           ' краевой лепесток: масштаб ширины
kh = RestoreDoubleParameter("kh")           ' краевой лепесток: масштаб высоты
' основание (ebx, eby - расширение за край решётки по X и Y)
With Brick
  .Reset
  .Name "Base"
  .Component "Metal"
  .Material "PEC"
  .Xrange -N * d / 2 - ebx, N * d / 2 + ebx
  .Yrange -NY * d / 2 - eby, NY * d / 2 + eby
  .Zrange -Lw, 0
  .Create
End With
For j = 0 To NY - 1
  yc = (j - (NY - 1) / 2) * d
  ' пластина ряда j
  With Brick
    .Reset
    .Name "Fin" & j
    .Component "Metal"
    .Material "PEC"
    .Xrange -N * d / 2, N * d / 2
    .Yrange yc - s / 2, yc + s / 2
    .Zrange 0, L
    .Create
  End With
  For i = 0 To N - 1
    xc = (i - (N - 1) / 2) * d
    nm = i & "_" & j
    ' волновод с гребнями
    With Brick
      .Reset
      .Name "WG" & nm
      .Component "Cut"
      .Material "Vacuum"
      .Xrange xc - bw / 2, xc + bw / 2
      .Yrange yc - aw / 2, yc + aw / 2
      .Zrange -Lw, 0
      .Create
    End With
    Solid.Subtract "Metal:Base", "Cut:WG" & nm
    ' гребни: у щели (z = -l2..0) зазор g, ниже - зазор g2 (ступенька-трансформатор)
    Dim zr(1) As Double, gg(1) As Double, q As Integer
    zr(0) = -l2: zr(1) = -Lw
    gg(0) = g: gg(1) = g2
    For q = 0 To 1
      With Brick
        .Reset
        .Name "RP" & q & "_" & nm
        .Component "Metal"
        .Material "PEC"
        .Xrange xc + gg(q) / 2, xc + bw / 2
        .Yrange yc - s / 2, yc + s / 2
        .Zrange zr(q), IIf(q = 0, 0, -l2)
        .Create
      End With
      With Brick
        .Reset
        .Name "RM" & q & "_" & nm
        .Component "Metal"
        .Material "PEC"
        .Xrange xc - bw / 2, xc - gg(q) / 2
        .Yrange yc - s / 2, yc + s / 2
        .Zrange zr(q), IIf(q = 0, 0, -l2)
        .Create
      End With
      Solid.Add "Metal:Base", "Metal:RP" & q & "_" & nm
      Solid.Add "Metal:Base", "Metal:RM" & q & "_" & nm
    Next q
    ' щель Вивальди
    WCS.ActivateWCS "local"
    WCS.SetNormal 0, -1, 0
    WCS.SetOrigin xc, yc + s / 2, 0
    WCS.SetUVector 1, 0, 0
    With Polygon
      .Reset
      .Name "sp" & nm
      .Curve "sc" & nm
      .Point g / 2, -0.5
      For k = 0 To NP
        z = L * k / NP
        .LineTo c1 * Exp(R * z) + c2, z
      Next k
      .LineTo xe, L + 0.5
      .LineTo -xe, L + 0.5
      For k = NP To 0 Step -1
        z = L * k / NP
        .LineTo -(c1 * Exp(R * z) + c2), z
      Next k
      .LineTo -g / 2, -0.5
      .LineTo g / 2, -0.5
      .Create
    End With
    With ExtrudeCurve
      .Reset
      .Name "Slot" & nm
      .Component "Cut"
      .Material "Vacuum"
      .Thickness s
      .Twistangle "0.0"
      .Taperangle "0.0"
      .DeleteProfile "True"
      .Curve "sc" & nm & ":sp" & nm
      .Create
    End With
    WCS.ActivateWCS "global"
    Solid.Subtract "Metal:Fin" & j, "Cut:Slot" & nm
  Next i
  ' краевой лепесток (edge = 1): пластина за крайней щелью достраивается до полного
  ' лепестка - наружная кромка по зеркальному профилю x = xc + d - xs(z), острие как у
  ' внутренних; без питания и нагрузок, это продолжение металла, не элемент
  If edg > 0.5 Then
    For sd = -1 To 1 Step 2
      xr = sd * (N - 1) / 2 * d
      WCS.ActivateWCS "local"
      WCS.SetNormal 0, -1, 0
      WCS.SetOrigin 0, yc + s / 2, 0
      WCS.SetUVector 1, 0, 0
      With Polygon
        .Reset
        .Name "lp" & j & "_" & (sd + 1)
        .Curve "lc" & j & "_" & (sd + 1)
        ' наружная кромка: x = xr + d/2 + kw*(d/2 - xs(z/kh)), высота kh*L
        ' (kw = kh = 1 - зеркальный профиль щели, как у внутреннего лепестка)
        .Point xr + sd * d / 2, 0
        For k = 0 To NP
          zz = L * k / NP
          .LineTo xr + sd * (d / 2 + kw * (d / 2 - (c1 * Exp(R * zz) + c2))), kh * zz
        Next k
        .LineTo xr + sd * d / 2, kh * L
        .LineTo xr + sd * d / 2, 0
        .Create
      End With
      With ExtrudeCurve
        .Reset
        .Name "Leaf" & j & "_" & (sd + 1)
        .Component "Metal"
        .Material "PEC"
        .Thickness s
        .Twistangle "0.0"
        .Taperangle "0.0"
        .DeleteProfile "True"
        .Curve "lc" & j & "_" & (sd + 1) & ":lp" & j & "_" & (sd + 1)
        .Create
      End With
      WCS.ActivateWCS "global"
      Solid.Add "Metal:Fin" & j, "Metal:Leaf" & j & "_" & (sd + 1)
    Next sd
  End If
  Solid.Add "Metal:Base", "Metal:Fin" & j
Next j
' порты
For j = 0 To NY - 1
  yc = (j - (NY - 1) / 2) * d
  For i = 0 To N - 1
    xc = (i - (N - 1) / 2) * d
    With Port
      .Reset
      .PortNumber j * N + i + 1
      .NumberOfModes "1"
      .AdjustPolarization "False"
      .PolarizationAngle "0.0"
      .ReferencePlaneDistance "0"
      .Coordinates "Free"
      .Orientation "zmin"
      .PortOnBound "True"
      .ClipPickedPortToBound "False"
      .Xrange xc - bw / 2, xc + bw / 2
      .Yrange yc - aw / 2, yc + aw / 2
      .Zrange -Lw, -Lw
      .Create
    End With
  Next i
Next j'''


def main():
    PROJECT.parent.mkdir(parents=True, exist_ok=True)
    for p in (PROJECT, PROJECT.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    prj = de.new_mws()
    prj.save(str(PROJECT), allow_overwrite=True)
    V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
    pars = [(n, OVER.get(n, v)) for n, v, _ in PARAMS if n not in ("theta", "phi", "hair")]
    pars.append(("Nel", str(N)))
    for k, v in (("edge", "0"), ("ebx", "0"), ("eby", "0"), ("NY", str(N)), ("kw", "1"), ("kh", "1")):
        pars.append((k, OVER.get(k, v)))                            # доработка края решётки
    V("\n".join('  StoreParameter "%s", "%s"' % kv for kv in pars))

    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
                    '.XminSpace "0.0"\n.XmaxSpace "0.0"\n.YminSpace "0.0"\n.YmaxSpace "0.0"\n'
                    '.ZminSpace "0.0"\n.ZmaxSpace "0.0"\nEnd With')
    H("array", ARRAY_VBA)
    # NY = 1: полоса из N элементов, бесконечная по Y (периодичность без сдвига фазы -
    # для сканирования в E-плоскости все ряды синфазны)
    ybnd = "periodic" if OVER.get("NY", str(N)) == "1" else "expanded open"
    H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n'
                    '.Ymin "%s"\n.Ymax "%s"\n.Zmin "electric"\n'
                    '.Zmax "expanded open"\n.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\n'
                    '.YPeriodicShift "0.0"\nEnd With' % (ybnd, ybnd))
    H("freq", 'Solver.FrequencyRange "f_min", "f_max"')
    H("farfields", "\n".join(
        'With Monitor\n.Reset\n.Name "farfield (f=%s)"\n.Domain "Frequency"\n.FieldType "Farfield"\n'
        '.MonitorValue "%s"\n.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With' % (f, f)
        for f in FF))
    V('  ChangeSolverType "HF Time Domain"\n'
      '  With Mesh\n    .MeshType "PBA"\n  End With\n'
      '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "Version", 1%\n'
      '    .Set "StepsPerWaveNear", "15"\n    .Set "StepsPerWaveFar", "15"\n'
      '    .Set "StepsPerBoxNear", "10"\n    .Set "StepsPerBoxFar", "1"\n  End With\n'
      '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "All"\n'
      '    .StimulationMode "All"\n    .SteadyStateLimit "-40"\n    .MeshAdaption "False"\n'
      '    .SParaSymmetry "False"\n  End With')
    prj.save()
    V('  RebuildOnParametricChange False, False\n'
      '  Dim f As Integer\n  f = FreeFile\n  Open "%s" For Output As #f\n'
      '  Print #f, "shapes=" & Solid.GetNumberOfShapes\n'
      '  Print #f, "metal=" & Solid.GetVolume("Metal:Base")\n'
      '  Print #f, "ports=" & Port.StartPortNumberIteration\n  Close #f' % CHECK, 3600)
    print(CHECK.read_text(errors="replace").strip(), flush=True)
    prj.save()
    de.close()
    print("модель сохранена:", PROJECT, flush=True)


if __name__ == "__main__":
    main()
