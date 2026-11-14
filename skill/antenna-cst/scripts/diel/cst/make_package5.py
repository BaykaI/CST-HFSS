# -*- coding: utf-8 -*-
"""Производственный пакет стенда v5 -> C:\\WORK\\diel\\package_stand_v5 + zip."""
import shutil
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\diel\cst")
sys.argv = sys.argv[:1]
from mech_view import read_stl  # noqa: E402

SRC = Path(r"C:\WORK\diel\cst")
M5 = SRC / "mech" / "stand5"
PK = Path(r"C:\WORK\diel\package_stand_v5")
if PK.exists():
    shutil.rmtree(PK)
D = {k: PK / k for k in ("01_STEP", "02_STL_мм", "03_Чертежи", "04_CST", "05_Анализ_CST", "06_3D_просмотр")}
for d in D.values():
    d.mkdir(parents=True)

# 1. STEP
shutil.copy2(M5 / "Стенд_16x8_v5.stp", D["01_STEP"] / "Стенд_16x8_v5_сборка.stp")
for f in sorted((M5 / "parts").glob("*.stp")):
    shutil.copy2(f, D["01_STEP"] / f.name)
(D["01_STEP"] / "README.txt").write_text(
    "STEP AP214 из CST 2026. Тела названы по позициям спецификации (01..18), см. ПАСПОРТ.txt.\n"
    "Все детали - в координатах сборки: ось канала = Z, торец порта 1 (плоскость калибровки) = Z0,\n"
    "X - вдоль широкой стенки a, Y - вверх (вдоль b). Единицы - мм.\n"
    "Пластины 03/03a/03b лежат в положении на стенде (Z 0..L).\n", encoding="utf-8")


# 2. STL в мм (CST пишет в метрах)
def write_stl_mm(tri, path):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    with open(path, "wb") as fh:
        fh.write(b"STL mm, stand 16x8 v5".ljust(80, b" "))
        fh.write(struct.pack("<I", len(tri)))
        for k in range(len(tri)):
            fh.write(struct.pack("<12fH", *n[k], *tri[k].reshape(-1), 0))


import cst.interface as ci  # noqa: E402
tmp = PK / "_tmp_stl"
tmp.mkdir()
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    for prj_path in sorted((M5 / "parts").glob("p*.cst")):
        stp = None
        prj = de.open_project(str(prj_path))
        lst = tmp / (prj_path.stem + ".txt")
        prj.schematic.execute_vba_code(
            'Sub Main()\n Dim h As Integer, i As Integer\n h = FreeFile\n Open "%s" For Output As #h\n'
            ' For i = 0 To Solid.GetNumberOfShapes - 1\n  Print #h, Solid.GetNameOfShapeFromIndex(i)\n Next i\n'
            ' Close #h\nEnd Sub\n' % lst, timeout=600)
        for j, full in enumerate(lst.read_text(encoding="cp1251").split()):
            c, n = full.split(":")
            out = tmp / ("%s_%d.stl" % (prj_path.stem, j))
            prj.schematic.execute_vba_code(
                'Sub Main()\n With STL\n .Reset\n .FileName "%s"\n .Component "%s"\n .Name "%s"\n .ScaleToUnit True\n'
                ' .Write\n End With\nEnd Sub\n' % (out, c, n), timeout=600)
            nm = n.replace("O12", "D12").replace("O5", "D5")
            write_stl_mm(read_stl(out).astype(np.float32), D["02_STL_мм"] / (nm + ".stl"))
        prj.close()
finally:
    de.close()
shutil.rmtree(tmp, ignore_errors=True)
(D["02_STL_мм"] / "README.txt").write_text(
    "Двоичные STL в миллиметрах, координаты сборки (ось канала = Z). Для печати AlSi10Mg: порты 1/2, пластины\n"
    "(держатель, Line2, Reflect), задняя стойка. Припуски на обработку в STL НЕ заложены - добавить по маршруту из\n"
    "ПАСПОРТ.txt (торцы +1,0; канал печатать 14x6 как технологическое отверстие под проволоку ЭЭО; Ø10/Ø16 - на 2 мм меньше).\n",
    encoding="utf-8")

# 3. Чертежи - по ЕСКД (drawings5.py + C:\WORK\gostlib\eskd.py); README.txt пишет сам генератор
import drawings5  # noqa: E402
if drawings5.build(M5 / "drawings"):
    print("ВНИМАНИЕ: в чертежах есть замечания check() - смотреть PNG")
for f in sorted((M5 / "drawings").iterdir()):
    shutil.copy2(f, D["03_Чертежи"] / f.name)

# 4. CST
import bas_export  # noqa: E402
bas_export.em_bas(D["04_CST"] / "Ячейка_16x8_ЭМ_CST2024.bas", {"smp": 1})
bas_export.stand_bas(D["04_CST"] / "Стенд_16x8_v5_мех_CST2024.bas")
prj_src = SRC / "runs4" / "R_n_e27"
shutil.copy2(prj_src / "R_n_e27.cst", D["04_CST"] / "Ячейка_e2.7_номинал_CST2026.cst")
shutil.copytree(prj_src / "R_n_e27", D["04_CST"] / "Ячейка_e2.7_номинал_CST2026", ignore=shutil.ignore_patterns("*.lok", "Temp"))
scr = D["04_CST"] / "скрипты"
scr.mkdir()
for f in ("celllib.py", "celllib2.py", "batch2.py", "analyze4.py", "analyze5.py", "v4_R.json", "v4_R2.json", "v4_R3.json",
          "stand2.py", "stand4.py", "stand5.py", "mech.py", "drawings5.py", "bas_export.py", "make_viewer5.py",
          "make_viewer4.py", "_stl2.py", "interf.py"):
    shutil.copy2(SRC / f, scr / f)
shutil.copy2(Path(r"C:\WORK\gostlib\eskd.py"), scr / "eskd.py")      # библиотека ЕСКД для drawings5.py
(D["04_CST"] / "README.txt").write_text(
    "Ячейка_16x8_ЭМ_CST2024.bas - ЭМ-модель (порт 1 | стык | пластина 15 мм с образцом | стык | порт 2) для CST 2024+:\n"
    "  новый проект MWS -> Macros -> Run Macro -> файл; параметры: eps, tand, Ls, z1, gb, g1/g2 (щели стыков), tilt1,\n"
    "  dx/dy (смещение пластины), sigma (стенки пластины), land/rel (поясок/занижение), pr (отвод торцов порта).\n"
    "  Затем Simulation -> Start (FD, тетраэдры); S-параметры отнести к торцам портов сдвигом на Lf = 10 мм.\n"
    "Стенд_16x8_v5_мех_CST2024.bas - механическая модель стенда (все детали с именами позиций).\n"
    "Ячейка_e2.7_номинал_CST2026.cst - проект CST 2026 с результатами (ε 2,7, tgδ 0,008, образец 14,85 в пластине 15).\n"
    "скрипты/ - Python (CST 2026): celllib2.py (модель+обработка), batch2.py (кластер DC: python batch2.py cases.json 2 8),\n"
    "  analyze5.py (графики), stand5.py (механика), drawings5.py (чертежи), make_viewer5.py (3D-просмотр).\n",
    encoding="utf-8")

# 5. Анализ
for f in sorted((SRC / "report5").iterdir()):
    shutil.copy2(f, D["05_Анализ_CST"] / f.name)

# 6. Просмотр
shutil.copy2(M5 / "Стенд_просмотр.html", D["06_3D_просмотр"] / "Стенд_просмотр.html")
(D["06_3D_просмотр"] / "README.txt").write_text(
    "Открыть в браузере (нужен интернет: three.js с cdnjs). Онлайн-версия: https://claude.ai/artifact/M8Gr8mnPwPz1MGMXon5Ag8\n",
    encoding="utf-8")

# 7. Паспорт
shutil.copy2(SRC / "ПАСПОРТ_стенд_v5.txt", PK / "ПАСПОРТ.txt")

zp = PK.parent / "Стенд_16x8_v5_пакет.zip"
if zp.exists():
    zp.unlink()
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in PK.rglob("*"):
        if f.is_file():
            z.write(f, f.relative_to(PK.parent))
print("пакет:", PK, " zip:", zp, "%.1f МБ" % (zp.stat().st_size / 1e6))
