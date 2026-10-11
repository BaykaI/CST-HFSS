# -*- coding: utf-8 -*-
"""Архив стержневой антенны ABS 14,3 ГГц для волновода 16x8 -> D16 (круг 65 / переход 28 / прямоуг. 37 мм).
  make_pkg_143.py -> Desktop\\Антенны в продакшн\\Rod_ABS_14.3GHz_WG16x8-D16 + zip в C:\\WORK\\rod143\\out"""
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\WORK\rod143")
import drawlib as dl
import pkglib as pl
import rodpkg as rp

ru = pl.ru
F = Path(r"C:\WORK\rod143\final")
NAME = "Rod_ABS_14.3GHz_WG16x8-D16"
PK = Path(r"C:\Users\Константин\Desktop\Антенны в продакшн") / NAME
D = {k: PK / k for k in ("01_STEP_STL", "02_CST", "03_Чертежи", "04_Характеристики")}
shutil.rmtree(PK, ignore_errors=True)
for d in D.values():
    d.mkdir(parents=True)
m = json.load(open(F / "metrics.json", encoding="utf-8"))
P = m["params"]
R = np.load(F / "res.npz")
FF = [float(x) for x in R["ff"]]
f, v = R["f"], pl.vswr(R["s11"])
band = (13.9, 14.7)
log = []
fm = lambda x: ru(("%.2f" % x).rstrip("0").rstrip("."))

# ---------------- профиль стержня (s от внутреннего конца, мм)
s1 = P["Ltr"]; s2 = s1 + P["Lin"]; s3 = s2 + P["Lp"]; s4 = s3 + P["L1"]; s5 = s4 + P["Lc"]
prof = [(0, P["Rtr"]), (s1, P["Rtr"]), (s1, P["Dw"] / 2), (s3, P["Dw"] / 2), (s4, P["R1"]), (s5, P["Rt"])]
LEN = s5

# ---------------- 01 STEP/STL
for src, dst in (("rod.stp", "Стержень_ABS_14.3GHz.stp"),
                 ("waveguide.stp", "Волновод_модель.stp"), ("assembly.stp", "Сборка_модель.stp")):
    shutil.copy2(F / "export" / src, D["01_STEP_STL"] / dst)


def revolve_stl(prof, z0, nseg=360):
    """STL тела вращения по профилю [(s, r)] (ось Z, z = z0 + s), торцы закрыты; треугольники наружу."""
    a = np.linspace(0, 2 * np.pi, nseg + 1)
    ring = lambda s, r: np.stack([r * np.cos(a), r * np.sin(a), np.full_like(a, z0 + s)], 1)
    tri = []
    for (sa, ra), (sb, rb) in zip(prof[:-1], prof[1:]):
        A, B = ring(sa, ra), ring(sb, rb)
        for i in range(nseg):
            if ra > 0 and rb > 0 or (sa != sb):
                tri += [(A[i], A[i + 1], B[i + 1]), (A[i], B[i + 1], B[i])]
    for s, r, sg in ((prof[0][0], prof[0][1], -1), (prof[-1][0], prof[-1][1], 1)):   # торцы
        C = np.array([0.0, 0.0, z0 + s]); E = ring(s, r)
        for i in range(nseg):
            tri.append((C, E[i + 1], E[i]) if sg < 0 else (C, E[i], E[i + 1]))
    t = np.array(tri, dtype=np.float32)
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    flip = (nrm * (t.mean(1) - np.array([0, 0, 1]) * t.mean(1)[:, 2:3])).sum(1) < 0      # радиальные грани — наружу
    side = np.abs(nrm[:, 2]) < 0.99 * np.linalg.norm(nrm, axis=1)
    t[flip & side] = t[flip & side][:, [0, 2, 1]]
    return t


from stlio import write_stl_mm  # noqa: E402
tri = revolve_stl(prof, -(P["Lin"] + P["Ltr"]))
write_stl_mm(tri, D["01_STEP_STL"] / "Стержень_ABS_14.3GHz.stl", "STL mm, ABS rod 14.3 GHz (revolve 1 deg)")
# контроль: объём тела по STL против объёма CST
vol = float(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6)
log.append("STL стержня: %d треугольников, объём %.1f мм³ (CST %.1f мм³)" % (len(tri), abs(vol), m["vol"]["rod"]))
rp.readme(D["01_STEP_STL"] / "README.txt", """
Стержень_ABS_14.3GHz.stp / .stl — стержень для печати (STL двоичный, мм). Координаты модели: ось антенны Z,
плоскость среза круглого фланца z = 0, стержень от z = {zin} (внутренний конец, ступенька) до z = {ztip} (вершина).
Волновод_модель.stp — металл в модели CST (для справки, НЕ для изготовления): круглый участок D16 длиной 65 мм,
переход круг -> прямоугольник 16x8 длиной 28 мм, прямоугольный участок 16x8 37 мм, фланцы 4 мм (по замерам изделия;
наружная форма упрощена). Сборка_модель.stp — всё вместе.
Печать: ABS, сушка, FDM, сопло 0,2 мм, заполнение 100 % концентрическое, ось стержня вертикально (вершиной вверх),
после печати — мелкая шлифовка цилиндра D16 до плотной посадки в волновод (как в работе Русова и др.).""".format(
    zin=fm(-(P["Lin"] + P["Ltr"])), ztip=fm(P["Lp"] + P["L1"] + P["Lc"])))

# ---------------- 02 CST
prj = sorted(F.glob("*.cst"))[0]
rp.copy_cst(prj, D["02_CST"], prj.stem)
pars = [(k, repr(float(vv))) for k, vv in P.items() if k not in ("dc", "merge")]
n = pl.make_bas(F / prj.stem, D["02_CST"] / (prj.stem + "_CST2024.bas"), pars,
                ["ABS rod antenna 14.3 GHz in WG 16x8 -> D16 transition (round 65 / taper 28 / rect 37 mm)",
                 "Run in CST 2024: new empty MWS project, Macros -> Run, then start the Time Domain solver.",
                 "Symmetry: x=0 magnetic, y=0 electric (port TE10, E || y)."])
rp.readme(D["02_CST"] / "README.txt", """
{nm}.cst — проект CST Studio Suite 2026 с результатами (решатель во временной области, сетка 25 шагов на длину волны,
симметрия: плоскость x = 0 — магнитная, y = 0 — электрическая; порт — волноводный TE10 на торце прямоугольного 16×8,
за портом заглушка, она на результат не влияет). Мониторы дальнего поля 13,9; 14,1; 14,3; 14,5; 14,7 ГГц.
{nm}_CST2024.bas — макрос для CST 2024: строит модель с нуля в пустом проекте ({n} пунктов истории + все параметры).
Порядок: New Project (MW & RF & Optical, любой шаблон) -> Home -> Macros -> Run Macro -> выбрать .bas -> Start (TD).
Основные параметры: Lin — глубина посадки цилиндра D16 от среза, Rtr/Ltr — ступенька на внутреннем конце,
Lp/L1/R1/Lc/Rt — наружная часть (цилиндр, конус у фланца, пологий конус), Lc0/Lt/Lr — длины участков волновода.""".format(
    nm=prj.stem, n=n))

# ---------------- 03 чертежи
pdf = PdfPages(D["03_Чертежи"] / "Чертежи_14.3GHz.pdf")
k = 2.0
S = dl.Sheet("A3", title="Стержень диэлектрический", code="ROD-143-01", material="ABS (εr 2,4; tgδ 0,0055)",
             scale="2:1", sheet="1", sheets="2", product="Антенна 14,3 ГГц, волновод 16×8")
X0, Y0 = 50, 190
rp.draw_rod_sheet(S, prof, X0, Y0, k,
                  dims_len=[(0, s1, -34, fm(P["Ltr"])), (s1, s3, -34, fm(P["Lin"] + P["Lp"])), (s3, s4, -34, fm(P["L1"])),
                            (s4, s5, -34, fm(P["Lc"])), (0, s5, -54, fm(LEN))],
                  dims_dia=[(s1 / 2, P["Rtr"], -14, "⌀" + fm(2 * P["Rtr"])), (s5, P["Rt"], 14, "⌀" + fm(2 * P["Rt"]))])
S.leader((X0 + (s1 + 12) * k, Y0 + 8 * k), (X0 + (s1 + 12) * k + 14, Y0 + 8 * k + 24), "⌀16 (плотная посадка в волновод)")
S.leader((X0 + s4 * k, Y0 + P["R1"] * k), (X0 + s4 * k + 14, Y0 + P["R1"] * k + 30), "⌀" + fm(2 * P["R1"]))
S.text(X0 + s2 * k, Y0 + 8 * k + 6, "срез волновода", size=0.8)
S.line((X0 + s2 * k, Y0 + 8 * k + 2), (X0 + s2 * k, Y0 - 8 * k - 2), dl.LW_THIN, ls="--")
S.notes(["Материал — ABS, сушка перед печатью; FDM, сопло 0,2 мм, заполнение 100 % концентрическое.",
         "Ось стержня при печати — вертикально, вершиной вверх; после печати — мелкая шлифовка.",
         "⌀16 — плотная посадка в круглый волновод, без зазора (подогнать по месту).",
         "Неуказанные предельные отклонения ±0,1 мм; ⌀16 и длина ступеньки — ±0,05 мм.",
         "Штриховая линия — плоскость среза круглого фланца (глубина посадки %s мм)." % fm(P["Lin"])], x=30, y=48, w=230)
rp.check_and_save(S, pdf, D["03_Чертежи"] / "Лист1_Стержень.png", log)

k = 1.0
S = dl.Sheet("A3", title="Установка стержня в волновод", code="ROD-143-00", material="", scale="1:1", sheet="2", sheets="2",
             product="Антенна 14,3 ГГц, волновод 16×8")
X0, Y0 = 205, 175
L0, Lt, Lr, t = P["Lc0"], P["Lt"], P["Lr"], 1.0
Q = lambda z, y: (X0 + z * k, Y0 + y * k)
# сечение плоскостью x = 0 (узкая стенка 8 мм видна как сужение): металл со штриховкой
for sg in (1, -1):
    inner = [(-(L0 + Lt + Lr), 4), (-(L0 + Lt), 4), (-L0, 8), (0, 8)]
    outer = [(z, y + t) for z, y in inner]
    S.poly([Q(z, sg * y) for z, y in inner] + [Q(z, sg * y) for z, y in reversed(outer)], dl.LW_MAIN, hatch="////")
    S.poly([Q(-4, sg * 9), Q(0, sg * 9), Q(0, sg * 18), Q(-4, sg * 18)], dl.LW_MAIN, hatch="////")              # круглый фланец
    S.poly([Q(-(L0 + Lt + Lr), sg * 5), Q(-(L0 + Lt + Lr) + 4, sg * 5), Q(-(L0 + Lt + Lr) + 4, sg * 17.5),
            Q(-(L0 + Lt + Lr), sg * 17.5)], dl.LW_MAIN, hatch="////")                                           # квадратный фланец
rp.draw_rod_sheet(S, [(s - s2, r) for s, r in prof], X0, Y0, k,
                  dims_len=[(-L0, 0, -30, fm(L0)), (-(L0 + Lt), -L0, -30, fm(Lt)), (-(L0 + Lt + Lr), -(L0 + Lt), -30, fm(Lr)),
                            (-(P["Lin"] + P["Ltr"]), 0, -44, fm(P["Lin"] + P["Ltr"]))],
                  dims_dia=[])
S.leader(Q(-L0 / 2, 9), (X0 - L0 / 2 * k + 4, Y0 + 30), "круглый ⌀16")
S.leader(Q(-(L0 + Lt / 2), 6.5), (X0 - (L0 + Lt / 2) * k + 4, Y0 + 42), "переход круг → 16×8")
S.leader(Q(-(L0 + Lt + Lr / 2), 5), (X0 - (L0 + Lt + Lr / 2) * k + 4, Y0 + 54), "прямоугольный 16×8")
S.leader(Q(60, 3.5), (X0 + 60 * k + 6, Y0 + 30), "стержень ABS (лист 1)")
S.text(X0 - (L0 + Lt + Lr) * k - 3, Y0, "вход TE10", ha="right", size=0.85)
S.notes(["Разрез плоскостью узкой стенки (x = 0): видно сужение 16 → 8 мм на переходе.",
         "Стержень вставляется цилиндром ⌀16 в круглый участок на глубину %s мм от среза фланца." % fm(P["Lin"]),
         "Ступенька ⌀%s×%s мм направлена к переходу; её торец — на %s мм от среза фланца." % (
             fm(2 * P["Rtr"]), fm(P["Ltr"]), fm(P["Lin"] + P["Ltr"])),
         "Длины участков волновода — по замерам изделия (круг %s, переход %s, прямоугольный %s мм с фланцем)." % (fm(L0), fm(Lt), fm(Lr))],
        x=30, y=48, w=250)
rp.check_and_save(S, pdf, D["03_Чертежи"] / "Лист2_Установка.png", log)
pdf.close()
rp.write_dxf_profile(D["03_Чертежи"] / "Стержень_14.3GHz_1-1.dxf", prof)

# ---------------- 04 характеристики
pl.plot_vswr(f, v, band, D["04_Характеристики"] / "КСВН.png", "КСВН стержневой антенны 14,3 ГГц (расчёт CST, сетка 25 шагов на волну)")
pl.plot_polar(R, FF, D["04_Характеристики"] / "ДН_полярные.png", "Реализованное усиление, дБи (потери ABS учтены), CST")
pl.plot_cart(R, 14.3, D["04_Характеристики"] / "ДН_14.3ГГц_нормированная.png", "Нормированная ДН на 14,3 ГГц")
pl.plot_gain(m, FF, D["04_Характеристики"] / "Усиление_КПД.png", "Усиление по оси и КПД излучения (CST, потери ABS учтены)")
for nm, src in (("Модель_перспектива.png", "model_persp.png"), ("Модель_сбоку.png", "model_side.png"), ("ДН_3D_14.3ГГц.png", "ff3d_14.3.png")):
    if (F / "img" / src).exists():
        shutil.copy2(F / "img" / src, D["04_Характеристики"] / nm)

# ---------------- паспорт
sel = (f >= band[0]) & (f <= band[1])
mins = [(a, b) for a, b in m.get("mins", [])]
tol = []
tl = Path(r"C:\WORK\rod143\sweep_sw6.log")
if tl.exists():
    names = {"eps": "ε ABS", "Lin": "посадка, мм", "Lc0": "круглый участок, мм", "Lt": "переход, мм"}
    for line in tl.read_text(encoding="utf-8").splitlines():
        mm = re.search(r"vswr=([\d.]+) G=([\d.]+) sll=(-?[\d.]+) (\{.*\})", line)
        if mm:
            d = json.loads(mm.group(4)); k_, val = list(d.items())[0]
            tol.append("  %-22s %-7s КСВН макс. %s, усиление %s дБи, вне гл. лепестка %s дБ" % (names.get(k_, k_), fm(val), ru("%.2f" % float(mm.group(1))),
                                                                     ru("%.1f" % float(mm.group(2))), ru("%.1f" % float(mm.group(3)))))
txt = """ПАСПОРТ
Диэлектрическая стержневая антенна 14,3 ГГц (ABS) для волновода 16×8 с переходом на круглый ⌀16.
Разработана по электродинамическому подобию антенны 34 ГГц (Русов и др.) с профилем Цукера и согласованием
под реальный волновод (замеры 07.10.2026). Расчёт CST Studio Suite 2026, архив {date}.

1. НАЗНАЧЕНИЕ И СОСТАВ
Стержень из ABS вставляется цилиндром ⌀16 в круглый регулярный участок волновода на глубину {lin} мм от среза
круглого фланца. Волновод (изделие пользователя): прямоугольный 16×8 ({lr} мм с фланцем) → переход круг/прямоугольник
{lt} мм → круглый ⌀16 ({l0} мм до среза, с фланцем ⌀36×4).
Стержень (лист 1): ступенька ⌀{dtr}×{ltr} — цилиндр ⌀16 длиной {lcyl} (из них {lp} над фланцем) — конус ⌀16→⌀{d1}
длиной {l1} — конус ⌀{d1}→⌀{dt} длиной {lc}; общая длина {L} мм, над фланцем {lout} мм.

2. ХАРАКТЕРИСТИКИ (расчёт CST, потери ABS εr 2,4, tgδ 0,0055 учтены)
КСВН в полосе 13,9–14,7 ГГц: не более {vmax}; по частотам: {vtab}
Минимумы КСВН в полосе: {mins} ГГц; рядом вне полосы: {mins_o} ГГц (КСВН < 1,1 от 13,6 до 15,35 ГГц)
Реализованное усиление по оси, дБи: {gtab}
Ширина луча по −3 дБ (E/H) на 14,3 ГГц: {bwE}° / {bwH}°
Уровень вне главного лепестка (|θ| ≥ 35°), худший по полосе: E {sllE} дБ, H {sllH} дБ
Излучательный КПД: {eff}

3. ЧУВСТВИТЕЛЬНОСТЬ (расчёт, по одному отклонению от номинала)
{tol}
Вывод: глубина посадки ±0,5 мм и длины участков волновода ±1…2 мм на согласование почти не влияют
(КСВН ≤ 1,12). Главный фактор — ε пластика: при ε 2,6 КСВН 1,14, но усиление 15,8 дБи и уровень вне главного
лепестка −17 дБ (профиль подобран под ε 2,4). Если измеренная ε партии ≥ 2,55 — пересчитать профиль.

4. ИЗГОТОВЛЕНИЕ И УСТАНОВКА
Печать FDM из ABS (сушка, сопло 0,2 мм, 100 % концентрическое заполнение, ось вертикально), шлифовка ⌀16 до плотной
посадки. Диэлектрическую проницаемость партии пластика желательно измерить: она сдвигает согласование (см. п. 3).
Глубину посадки фиксировать упором/меткой: торец ступеньки — на {ltip} мм от среза фланца.

5. ДОПУЩЕНИЯ МОДЕЛИ
Металл — идеальный проводник; наружная форма волновода упрощена (внутренние размеры — по замерам); длины участков
волновода измерены по фото и штангенциркулем (±1 мм). Порт — мода TE10 прямоугольного 16×8, согласованная нагрузка.

6. ФАЙЛЫ
01_STEP_STL — стержень STEP/STL (мм) для печати, модель волновода и сборки (справочно);
02_CST — проект CST 2026 с результатами и макрос для CST 2024;
03_Чертежи — PDF (лист 1 — стержень 2:1, лист 2 — установка в волновод 1:1) и DXF контура стержня 1:1;
04_Характеристики — КСВН, ДН (полярные и нормированная), усиление и КПД, виды модели.
""".format(date="07.10.2026", lin=fm(P["Lin"]), lr=fm(P["Lr"]), lt=fm(P["Lt"]), l0=fm(P["Lc0"]), dtr=fm(2 * P["Rtr"]),
           ltr=fm(P["Ltr"]), lcyl=fm(P["Lin"] + P["Lp"]), lp=fm(P["Lp"]), d1=fm(2 * P["R1"]), l1=fm(P["L1"]), dt=fm(2 * P["Rt"]),
           lc=fm(P["Lc"]), L=fm(LEN), lout=fm(P["Lp"] + P["L1"] + P["Lc"]), vmax=ru("%.2f" % v[sel].max()),
           vtab="; ".join("%s — %s" % (ru("%g" % x), ru("%.2f" % np.interp(x, f, v))) for x in FF),
           mins=", ".join(ru("%.2f" % a) for a, b in mins if band[0] <= a <= band[1]),
           mins_o=", ".join(ru("%.2f" % a) for a, b in mins if not band[0] <= a <= band[1]),
           gtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.1f" % m["G%g" % x])) for x in FF),
           bwE=ru("%.0f" % m["bwE14.3"]), bwH=ru("%.0f" % m["bwH14.3"]),
           sllE=ru("%.1f" % max(m["sllE%g" % x] for x in FF)), sllH=ru("%.1f" % max(m["sllH%g" % x] for x in FF)),
           eff=ru("%.2f–%.2f" % (min(m["eff"]["%g" % x][0] for x in FF), max(m["eff"]["%g" % x][0] for x in FF))),
           tol="\n".join(tol) if tol else "  (не рассчитывалась)", ltip=fm(P["Lin"] + P["Ltr"]))
(PK / "ПАСПОРТ.txt").write_text(txt, encoding="utf-8")
zp = Path(r"C:\WORK\rod143\out"); zp.mkdir(exist_ok=True)
shutil.make_archive(str(zp / NAME), "zip", PK.parent, NAME)
print("\n".join(log))
print("готово:", PK)
