# -*- coding: utf-8 -*-
"""Архив антенны из статьи (Русов и др., ABS, 34 ГГц, проект разработчика ABS_ANT «как есть»).
  make_pkg_art.py -> Desktop\\Антенны в продакшн\\Rod_ABS_34GHz_статья + zip в C:\\WORK\\rod143\\out"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\WORK\rod143")
import rod_eskd as rde
import pkglib as pl
import rodpkg as rp
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702

ru = pl.ru
A = Path(r"C:\WORK\rod143\art34")
O = A / "out"
NAME = "Rod_ABS_34GHz_статья"
PK = _libpath.pkg_dir(NAME)
D = {k: PK / k for k in ("01_STEP_STL", "02_CST", "03_Чертежи", "04_Характеристики")}
shutil.rmtree(PK, ignore_errors=True)
for d in D.values():
    d.mkdir(parents=True)
m = json.load(open(O / "metrics.json", encoding="utf-8"))
R = np.load(O / "res.npz")
FF = [float(x) for x in R["ff"]]
art = json.load(open(A / "vswr_article.json", encoding="utf-8"))
f, v = R["f"], pl.vswr(R["s11"])
band = (33.0, 35.0)
log = []

# размеры модели разработчика (параметры проекта)
P = dict(lam=8.8, R1=3.6, R2=2.9, Rtr=1.41, Ltr=2.42, Lkr=16.5, L4=17.0, L5=45.0, Rtip=1.0, t=0.6)

# ---------------- 01 STEP/STL
shutil.copy2(O / "export" / "assembly_34GHz.stp", D["01_STEP_STL"] / "Сборка_34GHz.stp")
shutil.copy2(O / "export" / "rod_34GHz.stl", D["01_STEP_STL"] / "Стержень_ABS_34GHz.stl")
rp.readme(D["01_STEP_STL"] / "README.txt", """
Сборка_34GHz.stp — модель разработчика целиком (STEP AP214 из CST 2026): круглый волновод D5,8, гильза D7,2, стержень
(три тела: ступенька, цилиндр, конус). Ось антенны — Z, излучение в сторону -Z; торец гильзы — z = -16,5 мм.
Стержень_ABS_34GHz.stl — стержень одним файлом для печати, двоичный STL в миллиметрах, координаты модели.
Печать (по статье): ABS, предварительная сушка, сопло 0,2 мм, 100 % концентрическое заполнение, ось стержня вертикально;
после печати — мелкая шлифовка и контроль диаметров (D7,2 под гильзу — посадка без зазора).""")

# ---------------- 02 CST
rp.copy_cst(O / "ABS_ANT_34GHz.cst", D["02_CST"], "ABS_ANT_34GHz")
pars = [("lam", "8.8"), ("R1", "3.6"), ("R2", "2.9"), ("Rtr", "1.41"), ("Ltr", "2.42"), ("Lkr", "16.5")]
n = pl.make_bas(O / "ABS_ANT_34GHz", D["02_CST"] / "ABS_ANT_34GHz_CST2024.bas", pars,
                ["ABS rod antenna 34 GHz (Rusov et al.), developer model ABS_ANT as is + farfield monitors 33-35 GHz",
                 "Run in CST 2024: new MWS project (template Antenna - Waveguide), Macros -> Run, then start TD solver.",
                 "Pick...FromId items (port, picks) refer to face/edge numbers; check port 1 on the D5.8 waveguide after the run."])
rp.readme(D["02_CST"] / "README.txt", """
ABS_ANT_34GHz.cst — проект CST Studio Suite 2026 с результатами (копия проекта разработчика ABS_ANT без изменений
геометрии; добавлены мониторы дальнего поля 33; 33,5; 34; 34,5; 35 ГГц и выполнен пересчёт решателем во временной области).
ABS_ANT_34GHz_CST2024.bas — макрос для CST 2024: строит модель с нуля (параметры + все пункты истории, %d пунктов).
Порядок: New Project -> MW & RF & Optical -> Antennas -> Waveguide, затем Home -> Macros -> Run Macro -> выбрать .bas,
затем запустить решатель Time Domain. Порт и выборы (Pick ...FromId) ссылаются на номера граней/рёбер — после
выполнения проверить, что порт 1 лежит на торце волновода D5,8.""" % n)

# ---------------- 03 чертежи - ЕСКД (C:\WORK\gostlib\eskd.py через rod_eskd.py): ROD-34-01 стержень 4:1,
# ROD-34-00 МЧ установка 4:1; PDF + PNG + DXF листов + README; DXF контура 1:1 для станка - ниже
prof = [(0, P["Rtr"]), (P["Ltr"], P["Rtr"]), (P["Ltr"], P["R1"]), (P["L4"], P["R1"]), (P["L5"], P["Rtip"])]
rde.drawings_34(D["03_Чертежи"], log, P=dict(rde.P34, **P))
rp.write_dxf_profile(D["03_Чертежи"] / "Стержень_34GHz_1-1.dxf", prof)

# ---------------- 04 характеристики
ext = [(np.array(art["model_dev"])[:, 0], np.array(art["model_dev"])[:, 1], "расчёт разработчика (КСВН15_финал.xlsx)", "-"),
       (np.array(art["meas"])[:, 0], np.array(art["meas"])[:, 1], "измерение (КСВН15_финал.xlsx)", "o")]
pl.plot_vswr(f, v, band, D["04_Характеристики"] / "КСВН.png", "КСВН антенны 34 ГГц: пересчёт CST 2026, расчёт разработчика, измерение",
             extra=ext)
cuts = ((0, "сечение φ = 0° (плоскость xz)"), (90, "сечение φ = 90° (плоскость yz)"))
pl.plot_polar(R, FF, D["04_Характеристики"] / "ДН_полярные.png", "Реализованное усиление, дБи (θ от оси стержня), CST 2026", cuts)
pl.plot_cart(R, 34.0, D["04_Характеристики"] / "ДН_34ГГц_нормированная.png", "Нормированная ДН на 34 ГГц", cuts)
pl.plot_gain(m, FF, D["04_Характеристики"] / "Усиление_КПД.png", "Усиление по оси и КПД излучения (CST 2026, потери ABS учтены)")
for nm, src in (("Модель_перспектива.png", "model_persp.png"), ("Модель_сбоку.png", "model_side.png")):
    shutil.copy2(O / "img" / src, D["04_Характеристики"] / nm)

# ---------------- паспорт
sel = (f >= band[0]) & (f <= band[1])
G = {x: m["G%g" % x] for x in FF}
sll = {x: max(m["sllE%g" % x], m["sllH%g" % x]) for x in FF}
meas = np.array(art["meas"])
txt = """ПАСПОРТ
Диэлектрическая стержневая антенна Ka-диапазона 34 ГГц (ABS) — антенна из статьи Русова Ю.С. и др.
«Быстрое прототипирование диэлектрической стержневой антенны средствами 3D-печати».
Архив собран {date} по модели разработчика ABS_ANT (геометрия без изменений), пересчёт в CST Studio Suite 2026.

1. НАЗНАЧЕНИЕ И СОСТАВ
Стержень из ABS вставляется в латунную гильзу ⌀7,2 на круглом волноводе ⌀5,8 (за ним переход с прямоугольного
волновода — в модели не отражён, порт стоит в круглом волноводе ⌀5,8, мода TE11).
Стержень: ступенька ⌀2,82×2,42 мм — цилиндр ⌀7,2×14,58 мм — конус ⌀7,2→⌀2 длиной 28 мм; общая длина 45 мм,
из гильзы выступает на 28,5 мм.

2. ХАРАКТЕРИСТИКИ
КСВН, пересчёт CST 2026:  {vtab}
КСВН, макс. в 33–35 ГГц: {vmax} (расчёт разработчика 1,05–1,26; измерение 1,04–1,14 при 33–35 ГГц)
Реализованное усиление по оси, дБи: {gtab}
Ширина луча по −3 дБ на 34 ГГц: {bw}°
Излучательный КПД (потери ABS tgδ 0,0055): {eff}
Уровень вне главного лепестка (|θ| ≥ 35°), худший по сечениям: {sll}
По статье: относительная полоса по КСВН ≤ 1,2 — 3,5 %, усиление 12–13 дБи (метод проводящего экрана).

3. ЗАМЕЧАНИЯ
- «Плечи» диаграммы около ±40–50° на уровне −7…−10 дБ — излучение среза гильзы: стержень выходит из гильзы
  сразу диаметром ⌀7,2 (≈0,8λ). Снижаются профилем Цукера (короткий конус у среза до ⌀≈0,45λ, затем пологий),
  как в антенне 14,3 ГГц того же архива.
- Пересчёт CST 2026 совпадает с расчётом разработчика по КСВН в пределах 0,03; измерение лучше обоих на 0,05–0,15.
- Сечения φ = 0° и φ = 90° названы по осям модели: плоскость поляризации порта в проекте разработчика не задана явно.

4. ФАЙЛЫ
01_STEP_STL — сборка STEP и стержень STL (мм) для печати;
02_CST — проект CST 2026 с результатами и макрос для CST 2024;
03_Чертежи — PDF (2 листа: стержень 4:1, установка в волновод) и DXF контура стержня 1:1;
04_Характеристики — КСВН (пересчёт, расчёт разработчика, измерение), ДН, усиление и КПД, виды модели.
""".format(date="07.10.2026",
           vtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.2f" % np.interp(x, f, v))) for x in FF),
           vmax=ru("%.2f" % v[sel].max()),
           gtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.1f" % G[x])) for x in FF),
           bw=ru("%.0f–%.0f" % (min(m["bwE34"], m["bwH34"]), max(m["bwE34"], m["bwH34"]))),
           eff=ru("%.2f–%.2f" % (min(m["eff"]["%g" % x][0] for x in FF), max(m["eff"]["%g" % x][0] for x in FF))),
           sll=ru("%.1f…%.1f дБ" % (min(sll.values()), max(sll.values()))))
(PK / "ПАСПОРТ.txt").write_text(txt, encoding="utf-8")

zp = Path(r"C:\WORK\rod143\out"); zp.mkdir(exist_ok=True)
shutil.make_archive(str(zp / NAME), "zip", PK.parent, NAME)
print("\n".join(log))
print("готово:", PK)
