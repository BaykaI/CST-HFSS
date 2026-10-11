# -*- coding: utf-8 -*-
"""Двойной волноводный тройник v5 — чистая параметрическая модель.

Воспроизводит геометрию проекта «Тройникv5.cst» (Денис), но:
  * порты заданы через параметры (Coordinates "Free"), а не пиками граней —
    при изменении геометрии они не теряются и не съезжают;
  * длины плеч отсчитываются от центра стыка (Lx, Ly, Lz), по умолчанию
    = cube/2, то есть конструкция вписана в куб и порты лежат на его гранях.

Координаты как в исходном проекте: основной волновод x 0..a, y 0..b, вдоль z.
Центр стыка — (a/2, b/2, 0).
  порт 1 — Н-плечо, +x, грань x = a/2 + Lx
  порт 2 — Е-плечо, +y, грань y = b/2 + Ly
  порт 3 — боковое, -z, грань z = -Lz
  порт 4 — боковое, +z, грань z = +Lz

Рисуется вакуумом, фон PEC; металлические элементы вычитаются из вакуума.

Запуск:
  "C:\\Program Files\\CST Studio Suite 2026\\AMD64\\python\\python.bat" build_tee5.py [путь.cst]
"""
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

PROJECT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\WORK\tee5\tee5_final.cst")
CHECK = PROJECT.with_suffix(".chk.txt")
# тип диафрагм Е-плеча: "cap", "ind" или "" (нет)
EDIA = sys.argv[2] if len(sys.argv) > 2 else ""

PARAMS = [
    # --- волновод и габарит ---
    ("a",    "16",    "широкая стенка"),
    ("b",    "8",     "узкая стенка"),
    ("cube", "35",    "сторона габаритного куба"),
    ("Lg",   "10",     "отрезок волновода 16x8 за гранью куба до порта"),
    ("Lx",   "cube/2+Lg", "от центра стыка до порта Н-плеча"),
    ("Ly",   "cube/2+Lg", "от центра стыка до порта Е-плеча"),
    ("Lz",   "cube/2+Lg", "от центра стыка до портов боковых плеч"),
    # --- центральная секция (уменьшенное сечение основного волновода) ---
    ("xV",   "14.884",    "ширина секции по x"),
    ("yV",   "6.527",     "высота секции по y"),
    ("zV",   "34.4",  "длина секции по z"),
    # --- окно к Н-плечу ---
    ("xV2",  "4.016",   "длина окна по x"),
    ("zV2",  "18.633",  "ширина окна по z"),
    # --- ступенька к Е-плечу ---
    ("xV3",  "xV",    "ширина ступеньки по x"),
    ("yV3",  "7.877",     "высота ступеньки по y"),
    ("zV3",  "9.312",     "ширина ступеньки по z"),
    # --- штырь у окна Н-плеча ---
    ("r1",   "1.524",     "радиус штыря"),
    ("h1",   "2.779",   "верх штыря по y"),
    ("x1",   "13.638",    "положение штыря по x"),
    # --- брусок с пола в Е-плечо ---
    ("x2",   "2.622",     "толщина бруска по x"),
    ("z2",   "6.933",   "ширина бруска по z"),
    ("h2",   "14.496",  "верх бруска по y"),
    # --- ступенька на полу Н-плеча у окна ---
    # (в оригинале её роль невольно играл «выключенный» штырь: h3 = 0 при r3 = 13
    #  давал диск 0,5 мм, лежащий на полу Н-плеча до x = 25,7)
    ("hs",   "0.908",   "высота ступеньки"),
    # --- вторая ступень Е-плеча (двухсекционный трансформатор) ---
    ("xV4",  "15.5",  "ширина второй ступени по x"),
    ("yV4",  "5.3",   "длина второй ступени по y"),
    ("zV4",  "8.6",   "ширина второй ступени по z"),
    # --- диафрагмы Е-плеча (элемент 6 патента) ---
    ("yd",   "18",    "центр диафрагм по y"),
    ("td",   "1",     "толщина диафрагм"),
    ("wd",   "1",     "выступ диафрагм"),
    ("ls",   "3.851",     "длина ступеньки по x от окна"),
    # --- центральный ступенчатый штырь под осью Е-плеча (вариант "cone") ---
    ("xc",   "a/2",   "положение штыря по x"),
    ("rc1",  "0.8",   "радиус нижнего яруса"),
    ("dh1",  "1.0",   "высота нижнего яруса от пола секции"),
    ("rc2",  "0.5",   "радиус верхнего яруса"),
    ("dh2",  "1.0",   "высота верхнего яруса"),
    # --- расчёт ---
    ("f_min", "13",   "ГГц"),
    ("f_max", "15",   "ГГц"),
    # производные
    ("y0",   "(b-yV)/2", "низ центральной секции"),
    ("y1",   "(b+yV)/2", "верх центральной секции"),
]


def main():
    PROJECT.parent.mkdir(parents=True, exist_ok=True)
    for p in (PROJECT, PROJECT.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()

    de = ci.DesignEnvironment()          # свой экземпляр; чужие не трогаем
    prj = de.new_mws()
    prj.save(str(PROJECT), allow_overwrite=True)
    V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
    V("\n".join('  StoreParameter "%s", "%s"' % (n, v) for n, v, _ in PARAMS))

    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("background pec", 'With Background\n.ResetBackground\n.Type "Pec"\n'
                        '.XminSpace "0"\n.XmaxSpace "0"\n.YminSpace "0"\n'
                        '.YmaxSpace "0"\n.ZminSpace "0"\n.ZmaxSpace "0"\nEnd With')
    H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n'
                    '.Ymax "electric"\n.Zmin "electric"\n.Zmax "electric"\nEnd With')

    def brick(name, comp, mat, xr, yr, zr):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With'
                % (name, comp, mat, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))

    V_ = lambda n, xr, yr, zr: brick(n, "Vac", "Vacuum", xr, yr, zr)
    H("side arm -z", V_("SideM", ("0", "a"), ("0", "b"), ("-Lz", "-zV/2")))
    H("side arm +z", V_("SideP", ("0", "a"), ("0", "b"), ("zV/2", "Lz")))
    H("central section", V_("Core", ("0", "xV"), ("y0", "y1"), ("-zV/2", "zV/2")))
    H("H window", V_("HWin", ("xV", "xV+xV2"), ("y0", "y1"), ("-zV2/2", "zV2/2")))
    H("H arm", V_("HArm", ("xV+xV2", "a/2+Lx"), ("0", "b"), ("-a/2", "a/2")))
    H("E step", V_("EStep", ("a/2-xV3/2", "a/2+xV3/2"), ("y1", "y1+yV3"), ("-zV3/2", "zV3/2")))
    if EDIA == "st2":
        # вторая ступень Е-плеча: двухсекционный трансформатор на всю длину от секции
        # до фланца (~ lambda_g/2); обычный волновод 16x8 начинается над ней
        H("E step 2", V_("EStep2", ("a/2-xV4/2", "a/2+xV4/2"), ("y1+yV3", "y1+yV3+yV4"),
                         ("-zV4/2", "zV4/2")))
        H("E arm", V_("EArm", ("0", "a"), ("y1+yV3+yV4", "b/2+Ly"), ("-b/2", "b/2")))
        arms = ("SideM", "SideP", "HWin", "HArm", "EStep", "EStep2", "EArm")
    else:
        H("E arm", V_("EArm", ("0", "a"), ("y1+yV3", "b/2+Ly"), ("-b/2", "b/2")))
        arms = ("SideM", "SideP", "HWin", "HArm", "EStep", "EArm")
    H("unite", "\n".join('Solid.Add "Vac:Core", "Vac:%s"' % n for n in arms))

    # металл: вычитается из вакуума
    H("post 1", 'With Cylinder\n.Reset\n.Name "Post1"\n.Component "Cut"\n.Material "PEC"\n'
                '.OuterRadius "r1"\n.InnerRadius "0"\n.Axis "y"\n.Yrange "y0", "h1"\n'
                '.Xcenter "x1"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With\n'
                'Solid.Subtract "Vac:Core", "Cut:Post1"')
    H("block", brick("Block", "Cut", "PEC", ("0", "x2"), ("y0", "h2"), ("-z2/2", "z2/2")) +
          '\nSolid.Subtract "Vac:Core", "Cut:Block"')
    # ступенька на полу Н-плеча сразу за окном
    H("H floor step", brick("HStep", "Cut", "PEC", ("xV+xV2", "xV+xV2+ls"), ("0", "hs"), ("-a/2", "a/2")) +
          '\nSolid.Subtract "Vac:Core", "Cut:HStep"')

    # центральный ступенчатый штырь (аналог ступенчатого конуса широкополосных
    # двойных тройников): на полу секции в плоскости симметрии z = 0 под Е-плечом
    if EDIA == "cone":
        cyl = ('With Cylinder\n.Reset\n.Name "%s"\n.Component "Cut"\n.Material "PEC"\n'
               '.OuterRadius "%s"\n.InnerRadius "0"\n.Axis "y"\n.Yrange "%s", "%s"\n'
               '.Xcenter "xc"\n.Zcenter "0"\n.Segments "0"\n.Create\nEnd With')
        H("center stepped post", "\n".join([
            cyl % ("Cone1", "rc1", "y0", "y0+dh1"),
            cyl % ("Cone2", "rc2", "y0+dh1", "y0+dh1+dh2"),
            'Solid.Subtract "Vac:Core", "Cut:Cone1"', 'Solid.Subtract "Vac:Core", "Cut:Cone2"']))

    # симметричные диафрагмы в Е-плече (элемент 6 патента) - второй согласующий
    # элемент для двухрезонансного согласования. yd - центр по y, td - толщина,
    # wd - выступ. Ёмкостные растут с широких стенок z = +-b/2, индуктивные -
    # с узких x = 0 и x = a.
    if EDIA == "cap":
        H("E diaphragms (capacitive)", "\n".join([
            brick("ED1", "Cut", "PEC", ("0", "a"), ("yd-td/2", "yd+td/2"), ("-b/2", "-b/2+wd")),
            brick("ED2", "Cut", "PEC", ("0", "a"), ("yd-td/2", "yd+td/2"), ("b/2-wd", "b/2")),
            'Solid.Subtract "Vac:Core", "Cut:ED1"', 'Solid.Subtract "Vac:Core", "Cut:ED2"']))
    elif EDIA == "ind":
        H("E diaphragms (inductive)", "\n".join([
            brick("ED1", "Cut", "PEC", ("0", "wd"), ("yd-td/2", "yd+td/2"), ("-b/2", "b/2")),
            brick("ED2", "Cut", "PEC", ("a-wd", "a"), ("yd-td/2", "yd+td/2"), ("-b/2", "b/2")),
            'Solid.Subtract "Vac:Core", "Cut:ED1"', 'Solid.Subtract "Vac:Core", "Cut:ED2"']))

    def port(num, orient, xr, yr, zr):
        return ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n'
                '.Coordinates "Free"\n.Orientation "%s"\n.PortOnBound "True"\n'
                '.ClipPickedPortToBound "False"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With'
                % (num, orient, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))

    H("ports", "\n".join([
        port(1, "xmax", ("a/2+Lx", "a/2+Lx"), ("0", "b"), ("-a/2", "a/2")),
        port(2, "ymax", ("0", "a"), ("b/2+Ly", "b/2+Ly"), ("-b/2", "b/2")),
        port(3, "zmin", ("0", "a"), ("0", "b"), ("-Lz", "-Lz")),
        port(4, "zmax", ("0", "a"), ("0", "b"), ("Lz", "Lz"))]))
    H("freq", 'Solver.FrequencyRange "f_min", "f_max"')

    V('  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "Version", 1%\n'
      '    .Set "StepsPerWaveNear", "20"\n    .Set "StepsPerWaveFar", "20"\n'
      '    .Set "StepsPerBoxNear", "10"\n    .Set "StepsPerBoxFar", "10"\n  End With\n'
      '  With Mesh\n    .MeshType "PBA"\n  End With\n'
      '  ChangeSolverType("HF Time Domain")\n'
      '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "All"\n'
      '    .StimulationMode "All"\n    .SteadyStateLimit "-50"\n'
      '    .MeshAdaption "False"\n  End With')
    prj.save()
    V('  RebuildOnParametricChange False, False\n'
      '  Dim f As Integer\n  f = FreeFile\n  Open "%s" For Output As #f\n'
      '  Print #f, "solids=" & Solid.GetNumberOfShapes\n'
      '  Print #f, "vacuum=" & Solid.GetVolume("Vac:Core")\n  Close #f' % CHECK, 1800)
    print(CHECK.read_text(errors="replace").strip(), flush=True)
    prj.save()
    de.close()
    print("модель сохранена:", PROJECT, flush=True)


if __name__ == "__main__":
    main()
