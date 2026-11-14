# -*- coding: utf-8 -*-
"""Сборка пакета «Тройник_14.3ГГц_13.9-14.7_куб35» по шаблону производственного архива + zip.
Источники (только чтение): C:\\WORK\\tee5 (итоговый проект v3 с результатами сетки 40, STEP детали),
C:\\WORK\\tees_pkg\\t143 (export — STL/STEP полости и .bas, fig — графики, draw — чертежи)."""
import json
import shutil
import zipfile
from pathlib import Path

import numpy as np

NAME = "Тройник_14.3ГГц_13.9-14.7_куб35"
BASE = "Тройник_14.3ГГц_куб35"
W = Path(r"C:\WORK\tees_pkg\t143")
PK = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн\!Элементы волноводного тракта") / NAME
ZIP = Path(r"C:\WORK\tees_pkg\out") / (NAME + ".zip")
SRC_PRJ = Path(r"C:\WORK\tee5\final143c\m40_L10.cst")
SRC_STEP = Path(r"C:\WORK\tee5\step143\Тройник_14.3ГГц_куб35.stp")
D = {k: PK / k for k in ("01_STEP_STL", "02_CST", "03_Чертежи", "04_Характеристики")}

if PK.exists():
    shutil.rmtree(PK)
for d in D.values():
    d.mkdir(parents=True)


def readme(path, text):
    Path(path).write_text(text.strip() + "\n", encoding="utf-8")


R = json.load(open(W / "cst" / "result.json", encoding="utf-8"))
M = json.load(open(W / "fig" / "metrics.json", encoding="utf-8"))
ru = lambda x, nd=2: ("%.*f" % (nd, x)).replace(".", ",")

# ---------------------------------------------------------------- 01 STEP/STL
shutil.copy2(SRC_STEP, D["01_STEP_STL"] / (BASE + ".stp"))
shutil.copy2(W / "export" / "metal.stl", D["01_STEP_STL"] / (BASE + ".stl"))
shutil.copy2(W / "export" / "air.stp", D["01_STEP_STL"] / (BASE + "_полость_воздух.stp"))
vm = R["metal"]["shapes"]["Metal:Cube"]["vol"]
va = R["air"]["shapes"]["Vac:Core"]["vol"]
readme(D["01_STEP_STL"] / "README.txt", f"""
{BASE}.stp — ДЕТАЛЬ: металлический куб 35 × 35 × 35 мм с внутренней полостью тройника, одно тело (STEP AP214 из CST 2026).
   Объём металла {ru(vm)} мм³ (куб 42 875 − полость {ru(va)}); сверено обратным импортом STEP в CST (24.09.2026): {ru(36751.7585)} мм³.
{BASE}.stl — та же деталь для просмотра/печати: двоичный STL в миллиметрах, координаты как в STEP, {R['stl_metal']['ntri']} треугольника
   (цилиндры штырей — многогранники; объём по STL {ru(R['stl_metal']['vol'])} мм³). Для производства основной файл — STEP.
{BASE}_полость_воздух.stp — ПОЛОСТЬ (воздух) тем же положением: X 9,5…35, Y 13,5…35, Z 0…35, объём {ru(va)} мм³.
   Нужна для проверки модели, литья/гальванопластики по выплавляемой модели, расчётов в других программах.

Система координат (STEP, STL и чертежи 03_Чертежи): начало — угол куба, мм, куб 0…35 по всем осям.
   X — к Н-плечу, Y — к Е-плечу, Z — вдоль боковых плеч.
Порты (отверстия 16 × 8 мм, отцентрованы на гранях):
   порт 1, Н-плечо       — грань X = 35: Y 13,5…21,5 (8), Z 9,5…25,5 (16)
   порт 2, Е-плечо       — грань Y = 35: X 9,5…25,5 (16), Z 13,5…21,5 (8)
   порт 3, боковое       — грань Z = 0:  X 9,5…25,5 (16), Y 13,5…21,5 (8)
   порт 4, боковое       — грань Z = 35: X 9,5…25,5 (16), Y 13,5…21,5 (8)
   Грани X = 0 и Y = 0 глухие. Крепёжные отверстия фланцев в модели НЕ заданы — сверлить по ответным фланцам 16 × 8.
Металл внутри полости (входит в тело детали): брусок 2,56 × 6,41 (стоит на полу секции и поднимается в ступеньку Е-плеча),
   штырь у окна Н-плеча ⌀3,70 × 2,20, центральный двухъярусный штырь ⌀1,6 × 1,1 + ⌀1,0 × 0,8, ступенька пола Н-плеча 3,58 × 1,14.
Материал: латунь Л63 (допускается Д16Т/АМг6); в расчёте стенки — идеальный проводник (PEC), потери не учитывались.
Шероховатость стенок каналов Ra ≤ 0,8 мкм, неуказанные отклонения каналов ±0,02 мм — рекомендации; допуски расчётом не исследовались
   (см. ПАСПОРТ.txt, п. 3). Внутренние углы в модели острые.""")

# ---------------------------------------------------------------- 02 CST
dst = D["02_CST"]
shutil.copy2(SRC_PRJ, dst / (BASE + ".cst"))
shutil.copytree(SRC_PRJ.with_suffix(""), dst / BASE, ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))
shutil.copy2(W / "cst" / (BASE + "_CST2024.bas"), dst / (BASE + "_CST2024.bas"))
rb = R["bas"]["shapes"]["Vac:Core"]
rr = R["ref"]["shapes"]["Vac:Core"]
readme(dst / "README.txt", f"""
{BASE}.cst — итоговый проект CST Studio Suite 2026 (версия v3) С РЕЗУЛЬТАТАМИ: решатель Time Domain, гексагональная сетка
   40 шагов на длину волны, S-параметры 4 × 4 в 13,3…15,3 ГГц. Открыть в CST 2026: 1D Results → S-Parameters.
   Модель — «воздух»: тело Vac:Core (вакуум) в фоне PEC; брусок, штыри и ступенька пола вычтены из воздуха (это металл).
   Начало координат модели — в центре стыка у стенки X = 0 боковых плеч (НЕ угол куба): координаты детали
   X_куба = x + 9,5, Y_куба = y + 13,5, Z_куба = z + 17,5.
   Порты 1…4 (волноводные, по одной моде H10): 1 — Н-плечо (+x), 2 — Е-плечо (+y), 3 — боковое (−z), 4 — боковое (+z).
   ВАЖНО: порты стоят на Lg = 10 мм ДАЛЬШЕ граней куба — за каждой гранью отрезок волновода 16 × 8, как присоединённый
   волновод за фланцем. Порт прямо на грани ловит затухающие поля от ступенек и завышает КСВН (на v5: Е-плечо 1,198 вместо 1,159).
   Модули S от Lg не зависят, фазы — отнесены к плоскостям портов (10 мм за гранями).
   Параметры (Parameters): размеры элементов — см. 03_Чертежи и ПАСПОРТ; cube = 35, a × b = 16 × 8; xV3 = xV (связаны — не разрывать).
   Параметры xV4, yV4, zV4, yd, td, wd — остатки исследований, в геометрии не используются.

{BASE}_CST2024.bas — макрос, строящий ту же модель с нуля в пустом проекте CST 2024 (и новее):
   File → New → пустой проект MW & RF & Optical (MWS) → Home → Macros → Run Macro → выбрать .bas.
   Макрос задаёт {R['bas']['nparams']} параметра и {17} пунктов истории (единицы мм/ГГц, фон PEC, 7 блоков полости,
   брусок, штыри, ступенька, 4 порта, частоты 13,3…15,3 ГГц) + сетку Hex 20 шагов на волну; затем Simulation → Start (Time Domain).
   Для итоговых цифр — сетка 40 (Mesh → Global Properties → Cells per wavelength 40/40); сетка 20 даёт те же КСВН с точностью ±0,005.
   Проверено (07.10.2026, в CST 2026, пустой проект): тело одно — Vac:Core, объём {ru(rb['vol'], 3)} мм³ = эталон {ru(rr['vol'], 3)} мм³,
   габарит совпал до 1e-6 мм, портов {R['bas']['nports']} (эталон {R['ref']['nports']}). CST 2024 на этом ПК нет — в нём макрос не запускался.""")

# ---------------------------------------------------------------- 03 чертежи
# листы по ЕСКД и README строит drawings.py (12.10.2026: рамка/надпись ГОСТ 2.104 через C:\WORK\gostlib\eskd.py)
for f in sorted((W / "draw").glob("*")):
    if f.suffix in (".pdf", ".png", ".dxf"):
        shutil.copy2(f, D["03_Чертежи"] / f.name)
shutil.copy2(W / "draw" / "README.txt", D["03_Чертежи"] / "README.txt")

# ---------------------------------------------------------------- 04 характеристики
for f in ("КСВН.png", "Деление.png", "Фазы.png", "Развязки.png", "Модель.png"):
    shutil.copy2(W / "fig" / f, D["04_Характеристики"] / f)
shutil.copy2(W / "export" / "model_ports.png", D["04_Характеристики"] / "Модель_CST_порты.png")
# Touchstone из экспорта итогового проекта (модуль дБ + фаза)
src = Path(r"C:\WORK\tee5\final143c")


def ld(view, i, j):
    a = []
    for ln in (src / ("m40_L10_%s_S%d%d.txt" % (view, i, j))).read_text(errors="replace").splitlines():
        t = ln.split()
        if len(t) >= 2:
            try:
                a.append((float(t[0]), float(t[1])))
            except ValueError:
                pass
    return np.array(a)


f = ld("magnitudedb", 1, 1)[:, 0]
L = ["! Waveguide magic tee 16x8, 14.3 GHz (13.9-14.7), cube 35 mm, version v3. CST 2026 TD, hex mesh 40 cells/wavelength",
     "! Ports: 1 H-arm (face X=35), 2 E-arm (face Y=35), 3 side (face Z=0), 4 side (face Z=35)",
     "! Reference planes: 10 mm outside the cube faces (16x8 waveguide stubs). S normalized to waveguide port impedance.",
     "# GHZ S DB R 50"]
ld.cache = {(i, j): (ld("magnitudedb", i, j)[:, 1], ld("phase", i, j)[:, 1]) for i in range(1, 5) for j in range(1, 5)}
for n in range(len(f)):
    row = ["%.4f" % f[n]]
    for i in range(1, 5):
        cells = []
        for j in range(1, 5):
            m, p = ld.cache[(i, j)]
            cells.append("%.5f %.3f" % (m[n], p[n]))
        row.append("  ".join(cells))
    L.append(row[0] + " " + row[1] + "\n " + row[2] + "\n " + row[3] + "\n " + row[4])
(D["04_Характеристики"] / "S-параметры_сетка40.s4p").write_text("\n".join(L) + "\n", encoding="ascii")
readme(D["04_Характеристики"] / "README.txt", """
КСВН.png — КСВН всех 4 портов, полоса 13,9–14,7 ГГц выделена, требование 1,2 и цель доводки 1,15 — линиями.
Деление.png — деление мощности на боковые плечи из Н-плеча (S31, S41) и Е-плеча (S32, S42) и разбаланс амплитуд.
Фазы.png — разность фаз на боковых плечах: из Н — 0°, из Е — 180°.
Развязки.png — развязка Е/Н (S21) и между боковыми плечами (S43).
Модель.png — полость в кубе (схема по параметрам проекта); Модель_CST_порты.png — модель CST с портами (вынесены на 10 мм).
S-параметры_сетка40.s4p — Touchstone 4 порта, 13,3…15,3 ГГц, 1001 точка, дБ/градусы, из итогового проекта CST
   (сетка 40). Опорные плоскости фаз — на 10 мм за гранями куба (плоскости портов модели).
Все данные — расчёт CST (стенки PEC, без потерь), пересчёт для архива не выполнялся — взяты результаты итогового проекта.""")

# ---------------------------------------------------------------- паспорт
shutil.copy2(W / "ПАСПОРТ.txt", PK / "ПАСПОРТ.txt")

# ---------------------------------------------------------------- zip
ZIP.parent.mkdir(exist_ok=True)
if ZIP.exists():
    ZIP.unlink()
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(PK.rglob("*")):
        z.write(p, Path(NAME) / p.relative_to(PK))
n = sum(1 for p in PK.rglob("*") if p.is_file())
print("пакет:", PK, "файлов", n)
print("zip:", ZIP, "%.1f МБ" % (ZIP.stat().st_size / 2 ** 20))
