# -*- coding: utf-8 -*-
"""Пакеты «Антенны в продакшн» для четырёх излучателей ФАР Ka 34 ГГц (reshetca62): исходный, E1, S, S16.
  python make_pkg_ka.py [ключи] [--drawings]   (системный Python; CST не нужен - проекты уже посчитаны: work\\pk_*)
Структура пакета - по образцу Стержень_ABS_по_статье_Русова_34ГГц: 01_STEP_STL, 02_CST, 03_Чертежи, 04_Характеристики, ПАСПОРТ.txt."""
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
for p in (r"C:\WORK\reshetca62\pkg", r"C:\WORK\rod143", r"C:\WORK\gostlib"):
    sys.path.insert(0, p)
import pkglib as pl  # noqa: E402
import rodpkg as rp  # noqa: E402
import libpath  # noqa: E402
import ka_eskd  # noqa: E402
import ka_simple  # noqa: E402
from ka_def import RAD, geom, BASE, OUT  # noqa: E402

ru = pl.ru
fm = ka_eskd.fm
FF = [33.0, 33.5, 34.0, 34.5, 35.0]
BAND = (33.0, 35.0)
TH = np.arange(0, 181, 1.0)
PH = np.arange(0, 360, 3.0)
THr, PHr = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
LIBNOTE = {"orig": "Как одиночная антенна в отдельной гильзе (вершина ⌀2) излучатель согласован разработчиком: КСВН по измерению "
                   "1,04–1,14 (пакет Диэлектрические\\Стержень_ABS_по_статье_Русова_34ГГц). Здесь - излучатель решётки в гнезде "
                   "плиты с вершиной ⌀1, как в проекте решётки reshetca62; на плите КСВН растёт, поэтому для решётки подобран вариант ГП."}


def chars(key):
    """Характеристики из проекта work\\pk_<key> (одиночный излучатель на плите, как табл. I статьи)."""
    S = json.load(open(BASE / "work" / (RAD[key]["spec"] + "_out") / "summary.json", encoding="utf-8"))
    d = next(v for k, v in S["s"].items() if "S-Parameters" in k)
    f = np.array(d["x"])
    s11 = np.array([complex(*z) for z in d["y"]])
    eff = {}
    for k, v in S["s"].items():
        if "Efficienc" in k and isinstance(v, dict):
            for x, y in zip(v["x"], v["y"]):
                eff.setdefault("%g" % x, [np.nan, np.nan])["Rad" not in k and 1 or 0] = complex(*y).real
    R = {"th": TH}
    m = {"eff": eff}
    for key2, v in S["ff"].items():
        fr = float(key2.split("|")[0])
        a = np.loadtxt(v["file"])
        Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
        Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
        U = abs(Et) ** 2 + abs(Ep) ** 2
        G = 10 * np.log10(4 * np.pi * U / (2 * 376.73 * 0.5) + 1e-30)          # реализованное усиление, Pст = 0,5 Вт
        Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
        Dco = 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(THr)).sum() * np.radians(1) * np.radians(3)))
        for ph in (0, 90):
            R["p%s_%d" % (("%g" % fr).replace(".", "_"), ph)] = G[:, int(ph / 3)]
        m["G%g" % fr] = float(G[0, 0])
        m["D%g" % fr] = float(Dco[0, 0])
        for ph, nm in ((90, "E"), (0, "H")):
            c = np.r_[G[::-1, int((ph + 180) / 3)][:-1], G[:, int(ph / 3)]] - G[0, 0]
            x = np.r_[-TH[::-1][:-1], TH]
            inside = x[c >= -3]
            m["bw%s%g" % (nm, fr)] = float(inside.max() - inside.min())
            m["l45%s%g" % (nm, fr)] = float(c[x == 45][0])
    return f, s11, R, m


def build(key, only_drawings=False):
    rd, g = RAD[key], geom(key)
    PK = libpath.pkg_dir(rd["name"])
    D = {k: PK / k for k in ("01_STEP_STL", "02_CST", "03_Чертежи", "04_Характеристики")}
    log = []
    f, s11, R, m = chars(key)
    v = pl.vswr(s11)
    sel = (f >= BAND[0]) & (f <= BAND[1])
    mass_g = ka_eskd.RE.rod_volume(g["prof"]) * 1.04e-3
    prof = g["prof"]
    cyl = [(a[0], b[0], a[1]) for a, b in zip(prof[:-1], prof[1:]) if b[0] > a[0] + 1e-6 and abs(a[1] - b[1]) < 1e-6]
    main = max(cyl, key=lambda c: c[2])
    zc = g["zb"] + main[1]
    ztop = g["zb"] + prof[-1][0]
    ch = {"mass_g": ru("%.2f" % mass_g), "lines": [
        "Полоса 33–35 ГГц, вход - круглый волновод ⌀6,2 в плите (волна H11)",
        "КСВН в полосе не более %s (34 ГГц - %s)" % (ru("%.2f" % v[sel].max()), ru("%.2f" % np.interp(34, f, v))),
        "КНД по оси %s дБи; реализованное усиление %s дБи" % (ru("%.1f–%.1f" % (min(m["D%g" % x] for x in (33, 34, 35)), max(m["D%g" % x] for x in (33, 34, 35)))),
                                                              ru("%.1f–%.1f" % (min(m["G%g" % x] for x in FF), max(m["G%g" % x] for x in FF)))),
        "Ширина луча по −3 дБ на 34 ГГц: E %s°, H %s°" % (ru("%.0f" % m["bwE34"]), ru("%.0f" % m["bwH34"])),
        "КПД излучения %s (потери ABS)" % ru("%.2f–%.2f" % (min(m["eff"]["%g" % x][0] for x in FF), max(m["eff"]["%g" % x][0] for x in FF))),
    ], "notes": [
        "Характеристики - одиночного излучателя на металлической плите; в решётке их задаёт взаимное влияние "
        "(см. статью: КНД, УБЛ и активный КСВН решёток).",
        "Применение: %s." % rd["used"],
    ]}
    if only_drawings:
        n = ka_eskd.drawings(key, D["03_Чертежи"], log) + ka_simple.build(key, ch, D["03_Чертежи"])
        print(key, "перерисовано, замечаний", n)
        return n
    shutil.rmtree(PK, ignore_errors=True)
    for dd in D.values():
        dd.mkdir(parents=True)
    o = OUT / key
    sh = rd["code"]
    # ---------------- 01 STEP/STL
    shutil.copy2(o / "cad" / "assembly.step", D["01_STEP_STL"] / ("Сборка_ячейка_%s.stp" % sh))
    shutil.copy2(o / "cad" / "rod.step", D["01_STEP_STL"] / ("Стержень_%s.stp" % sh))
    shutil.copy2(o / "stl" / "rod.stl", D["01_STEP_STL"] / ("Стержень_%s.stl" % sh))
    rp.readme(D["01_STEP_STL"] / "README.txt", """
Сборка_ячейка_{s}.stp - стержень и ячейка плиты решётки {d}×{d}×{T} мм с каналом ⌀6,2{p} (STEP AP214, CadQuery).
Ось излучателя - Z, излучение в сторону +Z; торец плиты - z = 0, канал (вход, волна H11) - снизу.
Стержень_{s}.stp / .stl - стержень отдельно: STEP для CAD и двоичный STL в миллиметрах для печати.
Печать: ABS, предварительная сушка, сопло 0,2 мм, 100 % концентрическое заполнение, ось стержня вертикально;
после печати - мелкая шлифовка и контроль посадочного диаметра ⌀{dm} (посадка без зазора).""".format(
        s=sh, d=fm(g["d"]), T=fm(g["T"]), dm=fm(2 * main[2]), p=(" и гнездом ⌀%s глубиной %s" % (fm(2 * g["Rp"]), fm(-g["zp"]))) if g["Rp"] else ""))
    # ---------------- 02 CST
    nm = "Излучатель_%s_34GHz" % sh
    src = BASE / "work" / (rd["spec"] + ".cst")
    rp.copy_cst(src, D["02_CST"], nm)
    n = pl.make_bas(BASE / "work" / rd["spec"], D["02_CST"] / (nm + "_CST2024.bas"), [],
                    ["Radiator %s of Ka 34 GHz rod array (reshetca62): ABS rod in a metal plate cell, port H11 in the D6.2 waveguide" % sh,
                     "Run in CST 2024: new MWS project, Macros -> Run, then start TD solver (single port, default excitation)."],
                    skip=("distributed computing", "excitation"))
    rp.readme(D["02_CST"] / "README.txt", """
{nm}.cst - проект CST Studio Suite 2026 с результатами: излучатель {s} на металлической плите (как в табл. I статьи),
порт - волна H11 в волноводе ⌀6,2 (поляризация E ∥ y), ABS εr 2,4, tgδ 0,0055, сетка λ/12, симметрия x = 0 / y = 0;
мониторы дальнего поля 33; 33,5; 34; 34,5; 35 ГГц.
{nm}_CST2024.bas - макрос для CST 2024: строит модель с нуля ({n} пунктов истории). New Project -> MW & RF & Optical ->
Antennas, затем Home -> Macros -> Run Macro -> выбрать .bas и запустить решатель Time Domain (порт один - возбуждается по умолчанию).
Генератор модели: C:\\WORK\\reshetca62\\gen_ports.py specs\\{spec}.json.""".format(nm=nm, s=sh, n=n, spec=rd["spec"]))
    # ---------------- 03 чертежи
    nb = ka_eskd.drawings(key, D["03_Чертежи"], log)
    rp.write_dxf_profile(D["03_Чертежи"] / ("Стержень_%s_1-1.dxf" % sh), [(s, r) for s, r in g["prof"]])
    nb += ka_simple.build(key, ch, D["03_Чертежи"])
    # ---------------- 04 характеристики
    pl.plot_vswr(f, v, BAND, D["04_Характеристики"] / "КСВН.png", "КСВН излучателя %s (одиночный, на плите), CST 2026" % sh)
    cuts = ((90, "E-плоскость (yz)"), (0, "H-плоскость (xz)"))
    pl.plot_polar(R, FF, D["04_Характеристики"] / "ДН_полярные.png", "Реализованное усиление, дБи (θ от оси стержня), излучатель %s" % sh, cuts)
    pl.plot_cart(R, 34.0, D["04_Характеристики"] / "ДН_34ГГц_нормированная.png", "Нормированная ДН излучателя %s на 34 ГГц" % sh, cuts)
    pl.plot_gain(m, FF, D["04_Характеристики"] / "Усиление_КПД.png", "Усиление по оси и КПД излучения (CST 2026, потери ABS учтены)")
    for fn in ("Модель_перспектива.png", "Модель_разрез.png"):
        shutil.copy2(o / "img" / fn, D["04_Характеристики"] / fn)
    # ---------------- паспорт
    txt = """ПАСПОРТ
Излучатель стержневой {full} ({s}) фазированной антенной решётки Ka-диапазона 34 ГГц (стержень ABS в плите с волноводами ⌀6,2).
{descr}. Проект решётки reshetca62 (статья «Сравнение расстановок элементов малогабаритной ФАР на основе
диэлектрических стержневых излучателей»), пакет собран {dt}, расчёт CST Studio Suite 2026.

ОБОЗНАЧЕНИЯ КД (ГОСТ 2.201, код организации МГТУ - условный; блок 341–359 семейства reshetca62)
  {da}      Излучатель стержневой {full} (сборочная единица)
  {da}МЧ    Излучатель стержневой {full}. Монтажный чертёж (03_Чертежи, лист 2)
  {dr}      Стержень диэлектрический (03_Чертежи, лист 1)
  Наглядный чертёж (не ЕСКД): 03_Чертежи\\Наглядный_чертёж.pdf

1. НАЗНАЧЕНИЕ И СОСТАВ
Излучатель решётки: стержень из ABS (поз. 1) вставляется в волновод металлической плиты решётки; вход - круглый волновод ⌀6,2
(волна H11, поляризация E ∥ y), канал в плите длиной {T} мм (в модели - до порта). Применение: {used}.
Стержень: {prof_txt}; общая длина {L} мм, над плитой {ztop} мм, {zctxt}.
{seat}
Масса стержня {mg} г (ABS 1,04 г/см³).

2. ХАРАКТЕРИСТИКИ (одиночный излучатель на металлической плите - как в табл. I статьи)
КСВН:  {vtab}
КСВН, макс. в 33–35 ГГц: {vmax}
КНД по оси (основная поляризация), дБи: {dtab}
Реализованное усиление по оси, дБи: {gtab}
Ширина луча по −3 дБ на 34 ГГц: E-плоскость {bwE}°, H-плоскость {bwH}°
Уровень ДН под углом 45° на 35 ГГц: E {l45E} дБ, H {l45H} дБ (определяет дифракционный лепесток решётки с шагом 8 мм)
Излучательный КПД (потери ABS tgδ 0,0055): {eff}

3. ЗАМЕЧАНИЯ
- В решётке характеристики излучателя задаёт взаимное влияние; КНД, УБЛ при сканировании и активный КСВН решёток -
  в статье (C:\\WORK\\reshetca62\\paper\\Статья_расстановки_v3.pdf).
{extra}
4. ФАЙЛЫ
01_STEP_STL - сборка (стержень + ячейка плиты) STEP, стержень STEP и STL (мм) для печати;
02_CST - проект CST 2026 с результатами и макрос для CST 2024;
03_Чертежи - PDF ЕСКД (лист 1 - стержень {dr}, 4:1; лист 2 - монтажный чертёж {da}МЧ, 4:1), DXF листов,
   DXF контура стержня 1:1, наглядный чертёж;
04_Характеристики - КСВН, ДН (полярные и нормированная), усиление и КПД, виды модели (перспектива и разрез).
""".format(
        s=sh, full=rd["short"], descr=rd["descr"][0].upper() + rd["descr"][1:], dt=date.today().strftime("%d.%m.%Y"), da=rd["d_ant"], dr=rd["d_rod"],
        T=fm(g["T"]), used=rd["used"],
        prof_txt=(("ступенька ⌀%s×%s мм - цилиндр ⌀%s×%s мм - конус ⌀%s→⌀%s длиной %s мм" % (
            fm(2 * prof[0][1]), fm(prof[1][0]), fm(2 * main[2]), fm(main[1] - main[0]), fm(2 * main[2]), fm(2 * prof[-1][1]), fm(prof[-1][0] - main[1])))
            if g["Rp"] else ("внутренний конус ⌀0,1→⌀%s длиной %s мм - цилиндр ⌀%s×%s мм (в волноводе) - уступ - цилиндр ⌀5,8×%s мм - "
                             "конус ⌀5,8→⌀%s длиной %s мм" % (
                fm(2 * main[2]), fm(main[0]), fm(2 * main[2]), fm(main[1] - main[0]), fm(g["prof"][-2][0] - main[1]),
                fm(2 * prof[-1][1]), fm(prof[-1][0] - g["prof"][-2][0])))),
        L=fm(prof[-1][0]), ztop=fm(ztop), dm=fm(2 * main[2]), zc=fm(zc), zctxt=(("выступ цилиндра ⌀%s над плитой %s мм" % (fm(2 * main[2]), fm(zc))) if abs(zc) > 0.01 else "уступ ⌀%s/⌀5,8 - на торце плиты" % fm(2 * main[2])),
        seat=(("Посадка: цилиндр ⌀%s в гнезде ⌀%s плиты глубиной %s мм; ступенька к каналу. Упора нет - положение по выступу %s мм."
               % (fm(2 * main[2]), fm(2 * g["Rp"]), fm(-g["zp"]), fm(zc))) if g["Rp"] else
              ("Посадка: цилиндр ⌀%s прямо в волноводе ⌀%s плиты, внутренний конус - внутри волновода; стержень задвинуть до "
               "совмещения уступа ⌀%s/⌀5,8 с торцом плиты. Шаг решётки 8 мм (перемычка 1,8 мм); шаг 6,5 мм возможен, "
               "но перемычка между волноводами всего 0,3 мм." % (fm(2 * main[2]), fm(2 * g["Rc"]), fm(2 * main[2])))),
        mg=ru("%.2f" % mass_g),
        vtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.2f" % np.interp(x, f, v))) for x in FF), vmax=ru("%.2f" % v[sel].max()),
        dtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.1f" % m["D%g" % x])) for x in FF),
        gtab="; ".join("%s ГГц — %s" % (ru("%g" % x), ru("%.1f" % m["G%g" % x])) for x in FF),
        bwE=ru("%.0f" % m["bwE34"]), bwH=ru("%.0f" % m["bwH34"]), l45E=ru("%.1f" % m["l45E35"]), l45H=ru("%.1f" % m["l45H35"]),
        eff=ru("%.2f–%.2f" % (min(m["eff"]["%g" % x][0] for x in FF), max(m["eff"]["%g" % x][0] for x in FF))),
        extra=("- " + LIBNOTE[key] + "\n") if key in LIBNOTE else "")
    (PK / "ПАСПОРТ.txt").write_text(txt, encoding="utf-8")
    print("\n".join(log))
    print(key, "готово:", PK, "| замечаний чертежей:", nb)
    return nb


if __name__ == "__main__":
    keys = [a for a in sys.argv[1:] if not a.startswith("--")] or list(RAD)
    tot = sum(build(k, "--drawings" in sys.argv) for k in keys)
    print("ИТОГО замечаний check():", tot)
