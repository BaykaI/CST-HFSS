# -*- coding: utf-8 -*-
"""Двойной волноводный тройник (магический тройник) по патенту RU 2 360 335 C1.

Волноводы 16 x 8 мм, вся конструкция вписана в куб 35 x 35 x 35 мм, все четыре
входа выведены на грани куба и отцентрованы на них - под привинчивание фланцев.

Модель рисуется ВАКУУМОМ: строится только внутренний объём волноводов, фон
задан PEC, поэтому всё, что не вакуум - металл. Согласующие элементы не
добавляются телами, а ВЫЧИТАЮТСЯ из вакуума: вычтенный объём автоматически
становится металлом фона.

Запуск встроенным Python из CST:
    "C:\\Program Files\\CST Studio Suite 2026\\AMD64\\python\\python.bat" build_tee.py

Скрипт только строит и сохраняет модель, расчёт не запускает - дальше
оптимизация вручную.

СИСТЕМА КООРДИНАТ (начало - центр стыка):
    x - ось боковых плеч (1) и (2), порты 1 и 2 на гранях x = -+Lc
    y - ось Н-плеча (3), порт 3 на грани y = -Lc
    z - ось Е-плеча (4), порт 4 на грани z = +Lc
Сечения (a - широкая стенка, b - узкая):
    боковые плечи: a вдоль y, b вдоль z
    Н-плечо:       a вдоль x, b вдоль z   (ответвляется от узкой стенки)
    Е-плечо:       a вдоль y, b вдоль x   (ответвляется от широкой стенки)

СОГЛАСУЮЩИЕ ЭЛЕМЕНТЫ ПАТЕНТА (позиции по фиг.1):
    (5) симметричные диафрагмы в Н-плече, отодвинутые от плоскости стыка:
        s1 - отступ от стыка, l1 - толщина вдоль оси, w1 - выступ со стенки
    (7) одиночная диафрагма - СТОЛБИК в плоскости симметрии тройника (x = 0).
        Стоит на дне волновода боковых плеч и выступает в Е-плечо:
        h - высота выступа над плоскостью стыка, t7 - толщина, w7 - ширина
        (зазоры до узких стенок получаются (a - w7)/2)
    (6) N рядов симметричных диафрагм в Е-плече, по одной паре на ряд.
        При N_rows = 1 это ровно две мембраны, как на фиг.1:
        s3 - отступ первого ряда ОТ ТОРЦА СТОЛБИКА (так в реферате),
        l2 - толщина ряда, w2 - выступ со стенки, l3 - шаг между рядами
"""
import sys
import time
import shutil
from pathlib import Path

import cst.interface as ci

PROJECT = Path(r"C:\WORK\tee\magic_tee_final.cst")
CHECK = PROJECT.parent / "buildcheck.txt"

# --------------------------------------------------------------- параметры
# Всё, что имеет смысл крутить оптимизатором, вынесено сюда.
PARAMS = [
    # --- волновод и габарит (менять не предполагается) ---
    ("a",       "16",   "широкая стенка волновода, мм"),
    ("b",       "8",    "узкая стенка волновода, мм"),
    ("cube",    "35",   "сторона габаритного куба, мм"),
    ("Lc",      "cube/2", "от центра стыка до грани куба = до фланца"),

    # --- (5) симметричные диафрагмы в Н-плече ---
    ("s1",      "6.90",  "(5) отступ диафрагм Н-плеча от плоскости стыка"),
    ("l1",      "0.73",  "(5) толщина диафрагм Н-плеча вдоль оси плеча"),
    ("w1",      "1.45",  "(5) выступ диафрагм Н-плеча с узких стенок"),

    # --- (7) одиночная диафрагма: столбик со дна, выступающий в Е-плечо ---
    ("h",       "1.69",  "(7) выступ столбика в Е-плечо над плоскостью стыка"),
    ("t7",      "0.51",  "(7) толщина столбика вдоль оси боковых плеч"),
    ("w7",      "1.00",  "(7) ширина столбика; зазоры до узких стенок = (a-w7)/2"),

    # --- (6) ряды симметричных диафрагм в Е-плече ---
    # Отсчёт от ТОРЦА столбика, обращённого в Е-плечо, - так в реферате.
    ("s3",      "4.61",  "(6) отступ первого ряда от торца столбика"),
    ("l2",      "1.06",  "(6) толщина ряда вдоль оси Е-плеча"),
    ("w2",      "1.52",  "(6) выступ диафрагм с узких стенок Е-плеча"),
    ("l3",      "3.0",  "(6) шаг между рядами, если рядов больше одного"),
    ("N_rows",  "1",    "(6) число рядов; 1 ряд = две мембраны, как на фиг.1"),

    # --- расчёт ---
    ("f_min",   "12.0", "нижняя частота, ГГц"),
    ("f_max",   "16.0", "верхняя частота, ГГц"),
]


def main():
    PROJECT.parent.mkdir(parents=True, exist_ok=True)
    for f in ci.running_design_environments():
        try:
            ci.DesignEnvironment.connect(f).close()
        except Exception:
            pass
    time.sleep(2)
    for p in (PROJECT, PROJECT.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()

    de = ci.DesignEnvironment()
    prj = de.new_mws()
    prj.save(str(PROJECT), allow_overwrite=True)

    lines = ['  StoreParameter "%s", "%s"' % (n, v) for n, v, _ in PARAMS]
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n",
                                   timeout=600)

    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')

    # ------------------------------------------------------- фон = металл
    H("background pec", 'With Background\n.ResetBackground\n.Type "Pec"\n'
                        '.XminSpace "0"\n.XmaxSpace "0"\n.YminSpace "0"\n'
                        '.YmaxSpace "0"\n.ZminSpace "0"\n.ZmaxSpace "0"\nEnd With')
    H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n'
                    '.Ymin "electric"\n.Ymax "electric"\n'
                    '.Zmin "electric"\n.Zmax "electric"\nEnd With')

    # ------------------------------------------- внутренний объём: вакуум
    def vac(name, xr, yr, zr):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "Vac"\n.Material "Vacuum"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n'
                '.Create\nEnd With' % (name, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))

    # боковые плечи (1) и (2) - сквозной волновод вдоль x
    H("side arms", vac("Side", ("-Lc", "Lc"), ("-a/2", "a/2"), ("-b/2", "b/2")))
    # Н-плечо (3) - от узкой стенки y = -a/2 наружу вдоль -y
    H("H arm", vac("HArm", ("-a/2", "a/2"), ("-Lc", "-a/2"), ("-b/2", "b/2")))
    # Е-плечо (4) - от широкой стенки z = +b/2 наружу вдоль +z
    H("E arm", vac("EArm", ("-b/2", "b/2"), ("-a/2", "a/2"), ("b/2", "Lc")))
    H("unite vacuum", 'Solid.Add "Vac:Side", "Vac:HArm"\n'
                      'Solid.Add "Vac:Side", "Vac:EArm"')

    # ------------------------------------------ согласующие элементы: вычесть
    def metal(name, xr, yr, zr):
        return ('With Brick\n.Reset\n.Name "%s"\n.Component "Cut"\n.Material "PEC"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n'
                '.Create\nEnd With' % (name, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))

    # (5) симметричные диафрагмы в Н-плече, на узких стенках x = -+a/2
    # ёмкостные: растут с широких стенок z = -+b/2 навстречу друг другу
    H("(5) H-arm capacitive diaphragms", "\n".join([
        metal("D5L", ("-a/2", "a/2"), ("-a/2-s1-l1", "-a/2-s1"), ("-b/2", "-b/2+w1")),
        metal("D5R", ("-a/2", "a/2"), ("-a/2-s1-l1", "-a/2-s1"), ("b/2-w1", "b/2")),
        'Solid.Subtract "Vac:Side", "Cut:D5L"',
        'Solid.Subtract "Vac:Side", "Cut:D5R"']))

    # (7) одиночная диафрагма - столбик в плоскости симметрии x = 0. Стоит на
    # дне волновода боковых плеч и выступает в Е-плечо на высоту h над стыком.
    H("(7) post on the floor", "\n".join([
        metal("D7", ("-t7/2", "t7/2"), ("-w7/2", "w7/2"), ("-b/2", "b/2+h")),
        'Solid.Subtract "Vac:Side", "Cut:D7"']))

    # (6) N рядов симметричных диафрагм в Е-плече, на узких стенках y = -+a/2
    # Цикл на VBA, чтобы N_rows оставалось параметром и переживало перестроение.
    H("(6) E-arm diaphragm rows", '''Dim n As Integer
Dim z0 As Double
For n = 0 To CInt(RestoreDoubleParameter("N_rows")) - 1
  z0 = RestoreDoubleParameter("b")/2 + RestoreDoubleParameter("h") _
       + RestoreDoubleParameter("s3") + n * RestoreDoubleParameter("l3")
  With Brick
    .Reset
    .Name "D6L" & n
    .Component "Cut"
    .Material "PEC"
    .Xrange "-b/2", "-b/2+w2"
    .Yrange "-a/2", "a/2"
    .Zrange CStr(z0), CStr(z0 + RestoreDoubleParameter("l2"))
    .Create
  End With
  With Brick
    .Reset
    .Name "D6R" & n
    .Component "Cut"
    .Material "PEC"
    .Xrange "b/2-w2", "b/2"
    .Yrange "-a/2", "a/2"
    .Zrange CStr(z0), CStr(z0 + RestoreDoubleParameter("l2"))
    .Create
  End With
  Solid.Subtract "Vac:Side", "Cut:D6L" & n
  Solid.Subtract "Vac:Side", "Cut:D6R" & n
Next n''')

    # ------------------------------------------------------------- порты
    def port(num, label, orient, xr, yr, zr):
        return ('With Port\n.Reset\n.PortNumber "%d"\n.Label "%s"\n'
                '.NumberOfModes "1"\n.Coordinates "Free"\n.Orientation "%s"\n'
                '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n'
                '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n'
                '.Create\nEnd With'
                % (num, label, orient, xr[0], xr[1], yr[0], yr[1], zr[0], zr[1]))

    H("ports", "\n".join([
        port(1, "Side1", "xmin", ("-Lc", "-Lc"), ("-a/2", "a/2"), ("-b/2", "b/2")),
        port(2, "Side2", "xmax", ("Lc", "Lc"),   ("-a/2", "a/2"), ("-b/2", "b/2")),
        port(3, "Harm",  "ymin", ("-a/2", "a/2"), ("-Lc", "-Lc"), ("-b/2", "b/2")),
        port(4, "Earm",  "zmax", ("-b/2", "b/2"), ("-a/2", "a/2"), ("Lc", "Lc"))]))

    H("freq", 'Solver.FrequencyRange "f_min", "f_max"')

    # ------------------------------------------------------------ решатель
    prj.schematic.execute_vba_code('''
Sub Main()
  With MeshSettings
    .SetMeshType "Hex"
    .Set "Version", 1%
    .Set "StepsPerWaveNear", "20"
    .Set "StepsPerWaveFar", "20"
    .Set "StepsPerBoxNear", "20"
  End With
  With Mesh
    .MeshType "PBA"
  End With
  ChangeSolverType("HF Time Domain")
  With Solver
    .StimulationPort "All"
    .StimulationMode "All"
    .SteadyStateLimit "-40"
    .CalculateModesOnly "False"
  End With
End Sub
''', timeout=900)
    prj.save()

    # ------------------------------------------- проверка, что всё построилось
    prj.schematic.execute_vba_code(
        'Sub Main()\n'
        '  RebuildOnParametricChange False, False\n'
        '  Dim f As Integer\n  f = FreeFile\n'
        '  Open "%s" For Output As #f\n'
        '  Print #f, "solids=" & Solid.GetNumberOfShapes\n'
        '  Print #f, "vacuum_volume=" & Solid.GetVolume("Vac:Side")\n'
        '  Print #f, "bbox_ok=" & CStr(Solid.GetNumberOfShapes > 0)\n'
        '  Close #f\nEnd Sub\n' % str(CHECK), timeout=1800)
    print(CHECK.read_text(errors="replace").strip(), flush=True)

    prj.save()
    print("модель сохранена: %s" % PROJECT, flush=True)
    print("расчёт не запускался - запускайте оптимизацию вручную", flush=True)


if __name__ == "__main__":
    sys.exit(main())
