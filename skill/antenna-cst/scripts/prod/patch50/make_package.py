# -*- coding: utf-8 -*-
"""Производственный архив патча с двумя U-щелями 5,0-6,0 ГГц (FR4 KB-6160, 2 платы 1,0 мм + воздух 3,0 мм).
Пересборка одной командой (после расчётов batch.py cases*.json и final_save.py):
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" C:\\WORK\\prod\\patch50\\make_package.py
Данные: runs/<tag> (s11.npz, ff.npz, metrics.json), pkgcst/ (проекты CST с результатами), img/ (снимки CST).
Результат: Desktop\\Антенны в продакшн\\Patch_Uslot_5.0-6.0GHz_KB6160\\ + C:\\WORK\\prod\\out\\Patch_Uslot_5.0-6.0GHz_KB6160.zip"""
import json
import shutil
import sys
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L
import p50extra as X
import geom50
import gerber50 as GB
import drawings50 as DR
import ffan
import make_bas50

NAME = "Patch_Uslot_5.0-6.0GHz_KB6160"
ORIGNAME = "Patch_Uslot_original_model"
import os
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702
OUT = (Path(os.environ["P50_OUT"]) / NAME) if os.environ.get("P50_OUT") else _libpath.pkg_dir(NAME)      # P50_OUT - для пробной сборки
ZIP = Path(os.environ.get("P50_ZIP", r"C:\WORK\prod\out")) / (NAME + ".zip")
REVIEW = L.ROOT / "review"
RUN_MAIN = os.environ.get("P50_MAIN", "prod_ffm")
RUN_ORIG, RUN_LOSSY = "orig", os.environ.get("P50_LOSSY", "lossy_ff")
BAND = (5.0, 6.0)
VREQ = 1.3
mm = DR.mm

# ------------------------------------------------------------------ параметры и геометрия (производственный вариант)
P = dict(L.P0); P["t"] = 0.035; P["t_"] = 0.035
XP = dict(X.EXTRA_PARAMS)
G = geom50.build(P, XP)
BX, BY = P["d_X"], P["d_Y"]
H = P["h1"] + P["h2"] + P["h3"]


def run(tag):
    d = L.RUNS / tag
    if not (d / "metrics.json").exists():
        return None
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    s = np.load(d / "s11.npz")
    f, s11 = s["f"], s["s11"]
    v = L.vswr(s11)
    m["f"], m["v"], m["s11"] = f, v, s11
    return m


def vmax(m, band=BAND):
    return L.band_max(m["f"], m["v"], band)


def fmins(m):
    f, v = m["f"], m["v"]
    return [float(f[i]) for i in range(1, len(v) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1] and 4.8 < f[i] < 6.2]


def band_le(m, lim=VREQ):
    f, v = m["f"], m["v"]
    ok = v <= lim
    i0 = int(np.argmin(np.abs(f - 5.5)))
    if not ok[i0]:
        return None
    i1 = i0
    while i1 > 0 and ok[i1 - 1]:
        i1 -= 1
    i2 = i0
    while i2 < len(f) - 1 and ok[i2 + 1]:
        i2 += 1
    return float(f[i1]), float(f[i2])


R = {t: run(t) for t in (RUN_MAIN, RUN_ORIG, RUN_LOSSY, "lossy_t035", "lossy_t035k", "kappa_test", "lossy_t035_pads", "so_nylon", "so_metal", "smapads", "smapads_g15", "smapads_g20", "smapads_w2",
                         "orig_fine", "prod_fine", "orig_port2", "prod_port2")}
missing = [t for t, m in R.items() if m is None]
print("нет расчётов:", missing)
MAIN, ORIG, LOSSY = R[RUN_MAIN], R[RUN_ORIG], R[RUN_LOSSY]
FO, RO = ffan.summary(RUN_ORIG)
FM, RM = ffan.summary(RUN_MAIN)
FL, RL = (ffan.summary(RUN_LOSSY) if (L.RUNS / RUN_LOSSY / "ff.npz").exists() else (None, None))


def rows_band(rows, key, band=BAND):
    v = [r[key] for r in rows if band[0] - 1e-6 <= r["f"] <= band[1] + 1e-6]
    return min(v), max(v)


def rng(a, b, n=1):
    sa, sb = mm(a, n), mm(b, n)
    return sa if sa == sb else "%s...%s" % (sa, sb)


def at(rows, fr, key):
    return [r[key] for r in rows if abs(r["f"] - fr) < 1e-6][0]


# ------------------------------------------------------------------ папки
if OUT.exists():
    shutil.rmtree(OUT)
d_g, d_c, d_d, d_r = (OUT / n for n in ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики"))
for d in (d_g, d_c, d_d, d_r):
    d.mkdir(parents=True)

# ================================================================== 1. Gerber + Excellon
MAT = ("Материал FR4 (Tg 135; в расчёте - Kingboard KB-6160, eps 4,45), толщина 1,0 мм, фольга 35 мкм, 2 слоя,\n"
       "металлизация отверстий, БЕЗ паяльной маски, без маркировки, покрытие HASL или иммерсионное золото (ENIG).\n"
       "Размер 35 x 35 мм, контур - файл *_Contour.gko (фрезеровка).\n"
       "Координаты в мм, начало - ЛЕВЫЙ НИЖНИЙ угол платы, вид сверху (оба слоя - со стороны Top).\n"
       "Центр платы - точка (17,5; 17,5); торец с разъёмом SMA - нижний край (Y = 0).\n")
holesA = G["A"]["pth"] + G["A"]["npth"]


def board_files(key, title, top_ops, bot_ops, pth, npth, readme):
    gd = d_g / key; gd.mkdir()
    GB.outline(gd / (key + "_Contour.gko"), title, BX, BY)
    GB.layer(gd / (key + "_Top.gtl"), title + " - TOP copper", "Copper,L1,Top", top_ops, BX, BY)
    GB.layer(gd / (key + "_Bot.gbl"), title + " - BOTTOM copper (view from top)", "Copper,L2,Bot", bot_ops, BX, BY)
    if pth:
        GB.excellon(gd / (key + "_PTH.drl"), title, pth, True, BX, BY)
    if npth:
        GB.excellon(gd / (key + "_NPTH.drl"), title, npth, False, BX, BY)
    (gd / "README.txt").write_text(readme, encoding="utf-8")
    return gd


A_top = [("D", "poly", poly) for _, poly in G["A"]["top"]] + [("D", "circ", c) for c in G["A"]["top_pads"]]
A_bot = [("D", "poly", G["A"]["bot"])] + [("C", "circ", c) for c in G["A"]["bot_clear"]] + [("D", "circ", c) for c in G["A"]["bot_pads"]]
B_top = [("D", "poly", G["patch"])] + [("C", "poly", s) for s in G["slots"]]
B_bot = [("D", "circ", c) for c in G["B"]["bot_pads"]]
sma = G["sma"]
NPTH_NOTE = ("Отверстие D1,6 под штырь - НЕметаллизированное, сверлится по меди: у платы А - через площадку D2,0 верхнего\n"
             "слоя (остаётся кольцо меди 0,2 мм, к нему паяется штырь), у платы Б - через медь патча. Металлизация и площадки\n"
             "снизу на этом отверстии НЕ нужны (в расчёте площадки снизу ухудшали КСВН).\n")
g_rA = board_files("A_FEED", "Patch U-slot 5-6 GHz, board A (feed), FR4 1.0 mm", A_top, A_bot, G["A"]["pth"], G["A"]["npth"],
                   "Плата А - ПИТАНИЕ (нижняя плата антенны), 1 шт. на антенну.\n" + MAT +
                   "A_FEED_Top.gtl     - верхний слой: микрополоска 50 Ом шириной %s от торца SMA до Y = %s, трансформатор шириной %s\n"
                   "                     длиной %s до центра платы, площадка D%s под штырь; 2 площадки %s x %s под верхние ножки SMA.\n"
                   "A_FEED_Bot.gbl     - нижний слой: сплошная земля (отступ 0,3 от контура), вырез D%s вокруг отверстия штыря,\n"
                   "                     вырезы D%s вокруг 4 отверстий стоек.\n"
                   "A_FEED_PTH.drl     - металлизированные: 4 x D%s (переходы площадок SMA на нижнюю землю).\n"
                   "A_FEED_NPTH.drl    - неметаллизированные: D1,6 под штырь (центр платы) + 4 x D%s под стойки М2,5\n"
                   "                     (центры +-%s мм от центра платы).\n"
                   % (mm(P["w0"]), mm(BY / 2 - P["L_T"]), mm(P["w_T"]), mm(P["L_T"]), mm(P["d_T"], 1), mm(XP["sma_w"], 1), mm(XP["sma_l"], 1),
                      mm(P["d4"]), mm(XP["so_d"] + 2 * XP["so_cl"], 1), mm(XP["sma_v"], 1), mm(XP["so_d"], 1), mm(XP["so_x"], 1))
                   + NPTH_NOTE +
                   "Линия отступает от торца на 0,25 мм; площадки SMA - от %s до %s мм от торца (как в расчётной модели).\n"
                   "Минимальный зазор в меди %s мм (линия - площадки SMA), минимальная дорожка %s мм (трансформатор).\n"
                   % (mm(XP["sma_e"], 1), mm(XP["sma_e"] + XP["sma_l"], 1), mm(XP["sma_g"], 1), mm(P["w_T"])))
g_rB = board_files("B_PATCH", "Patch U-slot 5-6 GHz, board B (patch), FR4 1.0 mm", B_top, B_bot, G["B"]["pth"], G["B"]["npth"],
                   "Плата Б - ПАТЧ (верхняя плата антенны), 1 шт. на антенну.\n" + MAT +
                   "B_PATCH_Top.gtl    - верхний слой: патч %s x %s мм (центр смещён на %s мм по +X от центра платы) с двумя U-щелями\n"
                   "                     (без меди, ширина %s и %s мм, углы прямые; координаты вершин - 03_Чертежи, лист 5).\n"
                   "B_PATCH_Bot.gbl    - нижний слой: БЕЗ МЕДИ (файл пустой - медь стравливается полностью; плату Б можно\n"
                   "                     заказать и односторонней).\n"
                   "B_PATCH_NPTH.drl   - неметаллизированные: D1,6 под штырь (центр платы) + 4 x D%s под стойки М2,5\n"
                   "                     (центры +-%s мм от центра платы). Металлизированных отверстий нет.\n"
                   % (mm(P["a"]), mm(P["b"]), mm(P["a0"]), mm(P["w1"]), mm(P["w2"]), mm(XP["so_d"], 1), mm(XP["so_x"], 1))
                   + NPTH_NOTE +
                   "Минимальная ширина щели %s мм, минимальная перемычка меди между щелями %s мм.\n"
                   % (mm(P["w1"]), mm(min(abs(p[1]) for p in G["slots"][1]) - max(p[1] for p in G["slots"][0]))))
(d_g / "ЗАКАЗ_README.txt").write_text(
    "Патч-антенна 5,0-6,0 ГГц с двумя U-щелями: ДВЕ платы FR4 1,0 мм на стойках (воздух 3,0 мм), 35 x 35 мм.\n"
    "Gerber RS-274X + Excellon, мм, начало координат - левый нижний угол платы, вид сверху.\n\n"
    "Состав заказа на 1 антенну: A_FEED x1 (питание, нижняя), B_PATCH x1 (патч, верхняя). Каждая плата - своя папка.\n"
    "Ключ заказа в Резоните (обе платы): FR4 Tg135, толщина 1,0 мм (стандарт), фольга 35 мкм, 2 слоя, металлизация отверстий\n"
    "(только 4 перехода D0,6 на плате А), БЕЗ паяльной маски, без маркировки, HASL или ENIG.\n"
    "Минимальный зазор в меди 0,71 мм (щель патча), минимальная дорожка 1,19 мм; отверстия: металлиз. 0,6 (4 на плате А),\n"
    "неметаллиз. 1,6 (по 1 на плату, сверлится по меди - см. README платы) и 2,7 (по 4 на плату). Класс точности стандартный;\n"
    "допуск травления +-0,03 мм на ширинах линии, трансформатора и щелей желателен.\n\n"
    "ВАЖНО: антенна рассчитана на FR4 с eps 4,45 (KB-6160) толщиной 1,0 мм; ориентиры по eps и толщине - ПАСПОРТ.txt п.2.\n"
    "Паяльная маска НЕ заказывается (сдвигает настройку); защита меди - HASL/ENIG или лак после пайки.\n", encoding="utf-8")
# превью по разобранным обратно файлам Gerber (проверка самих файлов)
fig, axs = plt.subplots(1, 4, figsize=(17, 4.8))
for ax, (key, lay, col, ttl) in zip(axs, (("A_FEED", "Top.gtl", DR.CU, "A_FEED: верх"), ("A_FEED", "Bot.gbl", DR.CUB, "A_FEED: низ (вид сверху)"),
                                          ("B_PATCH", "Top.gtl", DR.CU, "B_PATCH: верх"), ("B_PATCH", "Bot.gbl", DR.CUB, "B_PATCH: низ (вид сверху)"))):
    ax.add_patch(Rectangle((0, 0), BX, BY, fc=DR.FR4, ec="k", lw=1))
    for pol, kind, g in GB.parse_gerber(d_g / key / ("%s_%s" % (key, lay))):
        fc = col if pol == "D" else DR.FR4
        if kind == "poly":
            ax.add_patch(Polygon(g, fc=fc, ec="none"))
        else:
            ax.add_patch(Circle(g[:2], g[2] / 2, fc=fc, ec="none"))
    for fn in ("PTH", "NPTH"):
        if not (d_g / key / ("%s_%s.drl" % (key, fn))).exists():
            continue
        txt = (d_g / key / ("%s_%s.drl" % (key, fn))).read_text().splitlines()
        tools = {ln.split("C")[0]: float(ln.split("C")[1]) for ln in txt if ln.startswith("T") and "C" in ln}
        cur = None
        for ln in txt:
            if ln in tools:
                cur = tools[ln]
            elif ln.startswith("X") and cur:
                x = float(ln[1:ln.index("Y")]); y = float(ln[ln.index("Y") + 1:])
                ax.add_patch(Circle((x, y), cur / 2, fc="white", ec="k" if fn == "NPTH" else "#8a6d1a", lw=0.6))
    ax.set_xlim(-1.5, BX + 1.5); ax.set_ylim(-1.5, BY + 1.5); ax.set_aspect("equal"); ax.set_title(ttl, fontsize=10)
    ax.set_xlabel("X, мм"); ax.set_ylabel("Y, мм")
fig.suptitle("Превью Gerber/Excellon (файлы прочитаны обратно), начало координат - левый нижний угол, вид сверху", fontsize=11)
fig.tight_layout(); fig.savefig(d_g / "preview.png", dpi=110); plt.close(fig)
# сверка готовых Gerber/Excellon с моделью CST (тела меди - STL из проекта пакета, отверстия - габариты тел CST)
import gerber_check50
try:
    GC_TXT, GC = gerber_check50.check(d_g, RUN_MAIN, BX, BY)
except Exception as ex:
    GC_TXT, GC = "НЕ ВЫПОЛНЕНА: %r" % ex, {}
(REVIEW / "gerber_check.txt").write_text(GC_TXT, encoding="utf-8")
print(GC_TXT)

# ================================================================== 2. CST: проекты с результатами + макросы для CST 2024
PK = L.ROOT / "pkgcst"
bas_info = {}
for nm, title in ((NAME, "Patch antenna 5.0-6.0 GHz, two U-slots, 2 x FR4 KB-6160 1.0 mm + air 3.0 mm: PRODUCTION model "
                          "(original geometry + FR4 tanD 0.02, copper 5.8e7 S/m 35 um, nylon standoffs, SMA ground pads; pin holes without pads as in the original)"),
                  (ORIGNAME, "Patch antenna 5.0-6.0 GHz, two U-slots: ORIGINAL developer model as is (PEC 0.1 mm, lossless FR4 eps 4.45)")):
    if (PK / (nm + ".cst")).exists():
        shutil.copy2(PK / (nm + ".cst"), d_c / (nm + ".cst"))
        if (PK / nm).exists():
            shutil.copytree(PK / nm, d_c / nm)
        bas_info[nm] = make_bas50.make(PK / nm, d_c / (nm + "_build_CST2024.bas"), title)
print("bas:", bas_info)
chk = {}
for nm in (NAME, ORIGNAME):
    f = L.ROOT / "bascheck" / nm / "result.json"
    if f.exists():
        chk[nm] = json.load(open(f, encoding="utf-8"))
(d_c / "README_CST.txt").write_text(
    "02_CST - проекты CST Studio Suite 2026 с результатами расчёта и макросы для CST 2024.\n\n"
    "%s.cst (+ папка)  - ПРОИЗВОДСТВЕННАЯ модель: геометрия разработчика без изменений + потери FR4 (проводимость,\n"
    "    эквивалентная tg 0,02 на 5,5 ГГц), медь 5,8e7 См/м толщиной 35 мкм, 4 нейлоновые стойки с отверстиями, площадки земли\n"
    "    под ножки SMA с переходами; отверстия штыря без площадок (как у разработчика); дальнее поле 4,8-6,2 ГГц шаг 0,1.\n"
    "    Новые параметры: tdFR4, sigCu, so_*, eps_so, td_so, sma_*.\n"
    "%s.cst (+ папка) - ИСХОДНАЯ модель разработчика как есть (медь PEC 0,1 мм, FR4 без потерь eps 4,45) + мониторы\n"
    "    дальнего поля 4,8-6,2 ГГц; результат совпадает с отчётом разработчика.\n\n"
    "*_build_CST2024.bas - макрос: в CST 2024 создать пустой проект (MW & RF & Optical), Home -> Macros -> Run VBA Macro\n"
    "    (или открыть в редакторе VBA и Run). Макрос записывает все параметры (StoreParameter) и все пункты истории\n"
    "    (AddToHistory) - модель строится параметрической, затем Simulation -> Start (Time Domain).\n"
    "    Скрытый пункт 23 исходной истории (повторный сдвиг патча на a0, CST его не исполняет) в макрос не включён.\n"
    "Проверка макросов в пустом проекте CST 2026: %s\n"
    % (NAME, ORIGNAME, "; ".join("%s - тел %s, параметров %s, ошибок нет" % (k, v.get("n_shapes"), v.get("n_params")) for k, v in chk.items())
       if chk else "НЕ ВЫПОЛНЕНА"), encoding="utf-8")

# ================================================================== 3. Чертежи PDF + DXF (+ PNG листов в review/)
BASE_T = "lossy_t035k" if R.get("lossy_t035k") else "lossy_t035"
EFF = {k: vmax(R[t]) for k, t in (("base", BASE_T), ("nylon", "so_nylon"), ("metal", "so_metal"), ("sma10", "smapads")) if R.get(t)}
pdfp, nsh = DR.make_drawings(d_d, NAME, P, XP, G, REVIEW, nsheets=6, eff=EFF)
print("чертежи:", pdfp, nsh, "листов")
(d_d / "README_DXF.txt").write_text(
    "DXF по деталям, мм, вид сверху. Начало координат A_FEED.dxf и B_PATCH.dxf - ЛЕВЫЙ НИЖНИЙ угол платы (как в Gerber/Excellon);\n"
    "центр платы (ось штыря) - точка (17,5; 17,5).\n"
    "Слои: OUTLINE - контур платы 35 x 35; TOP - медь верхнего слоя (у A_FEED - линия 50 Ом с трансформатором одним контуром,\n"
    "окружность D2,0 - площадка штыря, 2 прямоугольника - площадки SMA; у B_PATCH - контур патча, внутренние замкнутые\n"
    "контуры - U-щели, там меди нет); BOTTOM - медь нижнего слоя (у A_FEED - прямоугольник земли с отступом 0,3,\n"
    "окружности внутри - вырезы меди D3,27 у штыря и D3,3 у стоек; у B_PATCH нижней меди нет);\n"
    "HOLES - отверстия, готовый диаметр (цвет 6 - металлизированные D0,6, цвет 3 - неметаллизированные D1,6 и D2,7).\n"
    "PIN.dxf - штырь: продольный контур D1,5 x %s мм и торец (материал и допуски - лист 6 PDF).\n"
    "Текстовых надписей в DXF нет - все пояснения в PDF-чертежах.\n" % mm(H + 2 * P["t"], 2), encoding="utf-8")

# ================================================================== 4. Графики
COLF = {5.0: "#2a6fdb", 5.5: "#2f9e44", 6.0: "#c0392b"}


def shade(a):
    a.axvspan(*BAND, color="#e3e3e3", lw=0, zorder=0)


# --- КСВН
fig, axs = plt.subplots(1, 2, figsize=(15, 5.6))
a = axs[0]
shade(a)
a.plot(ORIG["f"], ORIG["v"], lw=1.6, ls="--", color="#7a7a7a", label="исходная модель (PEC, без потерь) - макс. %s" % mm(vmax(ORIG)))
if LOSSY:
    a.plot(LOSSY["f"], LOSSY["v"], lw=1.4, ls=":", color="#2f9e44", label="с потерями (FR4 tg 0,02, медь 5,8e7 толщиной 0,1 мм) - макс. %s" % mm(vmax(LOSSY)))
a.plot(MAIN["f"], MAIN["v"], lw=2.4, color="#2a6fdb", label="производственная модель - макс. %s" % mm(vmax(MAIN)))
a.axhline(VREQ, color="#c0392b", ls="--", lw=1.2, label="требование КСВН <= 1,3")
a.set_xlim(4.8, 6.2); a.set_ylim(1.0, 2.0); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("КСВН")
a.set_title("КСВН (полоса 5,0-6,0 ГГц закрашена)"); a.legend(fontsize=8.5, loc="upper center")
a = axs[1]
shade(a)
for m, lab, st in ((ORIG, "исходная модель", dict(ls="--", color="#7a7a7a", lw=1.6)), (MAIN, "производственная", dict(color="#2a6fdb", lw=2.4))):
    a.plot(m["f"], 20 * np.log10(np.abs(m["s11"])), label=lab, **st)
a.axhline(20 * np.log10((VREQ - 1) / (VREQ + 1)), color="#c0392b", ls="--", lw=1.2, label="КСВН 1,3 = -17,7 дБ")
a.set_xlim(4.8, 6.2); a.set_ylim(-40, 0); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("|S11|, дБ")
a.set_title("Коэффициент отражения"); a.legend(fontsize=8.5, loc="lower center")
fig.suptitle("Патч 5,0-6,0 ГГц с двумя U-щелями: согласование (CST, Time Domain, волноводный порт на торце платы А)")
fig.tight_layout(); fig.savefig(d_r / "КСВН.png", dpi=120); plt.close(fig)

# --- усиление и КПД
fig, axs = plt.subplots(1, 2, figsize=(15, 5.6))
a = axs[0]; shade(a)
fr = [r["f"] for r in RM]
a.plot(fr, [r["gmax"] for r in RM], "o-", lw=2.2, ms=4, color="#2a6fdb", label="производств.: реализованное, максимум")
a.plot(fr, [r["gz"] for r in RM], "s--", lw=1.4, ms=3.5, color="#2a6fdb", label="производств.: реализованное, по нормали")
a.plot([r["f"] for r in RO], [r["gmax"] for r in RO], "o-", lw=1.4, ms=3.5, color="#8a8a8a", label="исходная: реализованное, максимум")
a.plot([r["f"] for r in RO], [r["gieee_max"] for r in RO], "^:", lw=1.2, ms=3.5, color="#555555", label="исходная: КУ (IEEE), максимум")
a.set_xlim(4.8, 6.2); a.set_ylim(3, 9); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("дБи")
a.set_title("Усиление"); a.legend(fontsize=8.5, loc="lower center")
a = axs[1]; shade(a)
a.plot(fr, [100 * r["rad"] for r in RM], "o-", lw=2.2, ms=4, color="#2f9e44", label="производств.: КПД излучения")
a.plot(fr, [100 * r["tot"] for r in RM], "s-", lw=2.2, ms=4, color="#2a6fdb", label="производств.: КПД полный (с рассогласованием)")
a.plot([r["f"] for r in RO], [100 * r["rad"] for r in RO], "o--", lw=1.2, ms=3, color="#8a8a8a", label="исходная (без потерь): КПД излучения")
a.set_xlim(4.8, 6.2); a.set_ylim(50, 100); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц (точки - частоты мониторов дальнего поля)")
a.set_ylabel("%"); a.set_title("КПД"); a.legend(fontsize=8.5, loc="lower center")
fig.suptitle("Патч 5,0-6,0 ГГц: усиление и КПД по частоте (CST)")
fig.tight_layout(); fig.savefig(d_r / "Усиление_КПД.png", dpi=120); plt.close(fig)

# --- ДН: сечения E (xz) и H (yz) на 5,0 / 5,5 / 6,0
co = "Gx" if FM["pol"] == "x" else "Gy"; cr = "Gy" if co == "Gx" else "Gx"
ep = 0 if FM["pol"] == "x" else 90; hp = 90 - ep
fig, axs = plt.subplots(1, 2, figsize=(14, 7.4), subplot_kw=dict(projection="polar"))
for a, (pl_, ttl) in zip(axs, ((ep, "E-плоскость (xz, phi = %d°)" % ep), (hp, "H-плоскость (yz, phi = %d°)" % hp))):
    for f0 in (5.0, 5.5, 6.0):
        c = FM["per"][f0]["cuts"][pl_]
        th = np.radians(c["theta"])
        a.plot(th, 10 * np.log10(np.maximum(c[co], 1e-6)), lw=2, color=COLF[f0], label="%s ГГц, основная" % mm(f0, 1))
        a.plot(th, 10 * np.log10(np.maximum(c[cr], 1e-6)), lw=1, ls="--", color=COLF[f0], label="%s ГГц, кросс" % mm(f0, 1))
    a.set_theta_zero_location("N"); a.set_theta_direction(-1); a.set_rlim(-30, 10); a.set_rticks([-20, -10, 0, 10])
    a.set_title(ttl + ", реализованное усиление, дБи\n(0° - нормаль к патчу, 180° - назад)", fontsize=10, pad=16)
h_, l_ = axs[0].get_legend_handles_labels(); fig.legend(h_, l_, loc="lower center", ncol=6, fontsize=8.5)
fig.suptitle("ДН производственной модели: основная (Людвиг-3, вдоль x) и кросс-поляризация")
fig.tight_layout(rect=(0, 0.06, 1, 0.95)); fig.savefig(d_r / "ДН_E_H.png", dpi=120); plt.close(fig)
# декартовы сечения
fig, axs = plt.subplots(1, 2, figsize=(15, 5.4))
for a, (pl_, ttl) in zip(axs, ((ep, "E-плоскость"), (hp, "H-плоскость"))):
    for f0 in (5.0, 5.5, 6.0):
        c = FM["per"][f0]["cuts"][pl_]
        bw, tmax = ffan.hpbw(c["theta"], c[co])
        a.plot(c["theta"], 10 * np.log10(np.maximum(c[co], 1e-6)), lw=2, color=COLF[f0], label="%s ГГц (ширина -3 дБ %d°)" % (mm(f0, 1), round(bw)))
        a.plot(c["theta"], 10 * np.log10(np.maximum(c[cr], 1e-6)), lw=1, ls="--", color=COLF[f0])
    a.set_xlim(-180, 180); a.set_ylim(-35, 10); a.set_xticks(range(-180, 181, 30)); a.grid(alpha=0.3)
    a.set_xlabel("theta, ° (0 - нормаль к патчу)"); a.set_ylabel("дБи"); a.set_title(ttl + " (пунктир - кросс-поляризация)")
    a.legend(fontsize=8.5, loc="lower center")
fig.suptitle("ДН производственной модели, реализованное усиление")
fig.tight_layout(); fig.savefig(d_r / "ДН_сечения.png", dpi=120); plt.close(fig)

# --- допуски: по указанию пользователя не рассчитываются и в пакет не входят (паспорт п.2 - только ориентиры)

# --- влияние конструкции и проверки модели
CH = json.load(open(L.ROOT / "final_choice.json", encoding="utf-8")) if (L.ROOT / "final_choice.json").exists() else {}
R_SMA_FINAL = CH.get("sma_tag")
fig, axs = plt.subplots(1, 3, figsize=(20, 6.0))


def curves(a, items, title):
    shade(a)
    for t, lab, st in items:
        if R.get(t):
            a.plot(R[t]["f"], R[t]["v"], label="%s (%s)" % (lab, mm(vmax(R[t]))), **st)
    a.axhline(VREQ, color="#c0392b", ls="--", lw=1.2); a.set_xlim(4.8, 6.2); a.set_ylim(1, 2); a.grid(alpha=0.3)
    a.set_xlabel("частота, ГГц"); a.set_ylabel("КСВН"); a.legend(fontsize=7.8, loc="upper center")
    a.set_title(title, fontsize=10)


curves(axs[0], [("orig", "исходная модель", dict(color="k", ls="--", lw=2.2)),
                (RUN_LOSSY, "+ потери (tg 0,02, медь 0,1 мм)", dict(color="#8c564b", lw=1.2)),
                ("lossy_t035", "+ медь 35 мкм = база", dict(color="#2ca02c", lw=1.4)),
                ("so_nylon", "база + стойки нейлон", dict(color="#9467bd", lw=1.2)),
                ("so_metal", "база + стойки металл", dict(color="#e377c2", lw=1.2)),
                (RUN_MAIN, "производственная (база + SMA + нейлон)", dict(color="#1f77b4", lw=2.4))],
       "От исходной модели к производственной\n(в скобках - макс. КСВН в 5,0-6,0 ГГц)")
curves(axs[1], [(BASE_T, "база (FR4 через проводимость)", dict(color="#2ca02c", lw=2.0)),
                ("lossy_t035_pads", "+ площадки D2,0 снизу на штыре (отказ)", dict(color="#7f7f7f", lw=1.2, ls=":")),
                ("smapads", "+ площадки SMA, зазор 1,0", dict(color="#d62728", lw=1.2)),
                ("smapads_g15", "+ площадки SMA, зазор 1,5", dict(color="#ff7f0e", lw=1.2)),
                ("smapads_g20", "+ площадки SMA, зазор 2,0", dict(color="#bcbd22", lw=1.2)),
                ("smapads_w2", "+ площадки SMA 2,0 x 2,5, зазор 1,5", dict(color="#17becf", lw=1.2))],
       "Площадки под SMA и под штырь\n(выбран вариант: %s)" % CH.get("sma_label", "-"))
curves(axs[2], [("orig", "исходная", dict(color="k", ls="--", lw=2.2)), ("orig_fine", "исходная, сетка мельче", dict(color="#7f7f7f", lw=1.3)),
                ("orig_port2", "исходная, порт 8,0 x 3,5", dict(color="#ff7f0e", lw=1.3)), (RUN_MAIN, "производственная", dict(color="#1f77b4", lw=2.2)),
                ("prod_fine", "производственная, сетка мельче", dict(color="#17becf", lw=1.3)),
                ("prod_port2", "производственная, порт 8,0 x 3,5", dict(color="#d62728", lw=1.3))],
       "Проверки модели: сходимость по сетке, размер порта")
fig.tight_layout(); fig.savefig(d_r / "Конструкция_и_проверки.png", dpi=110); plt.close(fig)

# --- сравнение с отчётом разработчика: рисунки отчёта и повторный расчёт в тех же осях
REP = L.ROOT / "report"
if (REP / "image2.png").exists() and (REP / "image3.png").exists():
    fig, axs = plt.subplots(2, 2, figsize=(17, 10.5), gridspec_kw=dict(width_ratios=[1.15, 1]))
    for a, im, ttl in ((axs[0, 0], "image2.png", "Отчёт разработчика, рис. 2 (КСВН исходной модели)"),
                       (axs[1, 0], "image3.png", "Отчёт разработчика, рис. 3 (КУ IEEE исходной модели, phi = 0, максимум)")):
        a.imshow(plt.imread(REP / im)); a.axis("off"); a.set_title(ttl, fontsize=11)
    a = axs[0, 1]; shade(a)
    a.plot(ORIG["f"], ORIG["v"], lw=2.2, color="#e8590c", label="повторный расчёт исходной модели (макс. %s)" % mm(vmax(ORIG)))
    a.plot(MAIN["f"], MAIN["v"], lw=1.6, ls="--", color="#2a6fdb", label="производственная модель (макс. %s)" % mm(vmax(MAIN)))
    a.axhline(VREQ, color="k", ls=":", lw=1.2, label="требование 1,3")
    a.set_xlim(4.8, 6.2); a.set_ylim(1, 2); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("КСВН")
    a.set_title("Повторный расчёт (CST 2026, те же оси)", fontsize=11); a.legend(fontsize=9, loc="upper center")
    a = axs[1, 1]; shade(a)
    a.plot([r["f"] for r in RO], [r["gieee_max"] for r in RO], "o-", lw=2.2, ms=4, color="#e8590c",
           label="исходная модель: КУ IEEE, максимум (%s дБи)" % rng(*rows_band(RO, "gieee_max")))
    a.plot([r["f"] for r in RM], [r["gieee_max"] for r in RM], "s--", lw=1.6, ms=3.5, color="#2a6fdb",
           label="производственная: КУ IEEE, максимум (%s дБи)" % rng(*rows_band(RM, "gieee_max")))
    a.plot([r["f"] for r in RM], [r["gmax"] for r in RM], "^:", lw=1.4, ms=3.5, color="#2f9e44",
           label="производственная: реализованное (%s дБи)" % rng(*rows_band(RM, "gmax")))
    a.set_xlim(4.8, 6.2); a.set_ylim(3.5, 7.5); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("дБи")
    a.set_title("Повторный расчёт (в скобках - диапазон в 5,0-6,0 ГГц)", fontsize=11); a.legend(fontsize=9, loc="lower left")
    fig.tight_layout(); fig.savefig(d_r / "Сравнение_с_отчётом.png", dpi=110); plt.close(fig)


def autocrop(p, pad=20):
    """Обрезать фон снимка CST (вертикальный градиент): отличие пикселя от края своей строки."""
    im = plt.imread(p)[..., :3]
    rowbg = np.median(im[:, :8], axis=1)
    diff = np.abs(im - rowbg[:, None, :]).max(axis=2) > 0.08
    diff[-140:, -160:] = False                                  # значок осей в правом нижнем углу
    ys, xs = np.nonzero(diff)
    if len(xs) == 0:
        return im
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad, im.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad, im.shape[1])
    return im[y0:y1, x0:x1]


# --- картинки модели
IMG = L.ROOT / "img"
for pref, suf, mtitle, wtitle in (("prod", "", "Модель CST (производственная)", "Каркас: линия на плате А, штырь, стойки"),
                                  ("orig", "_исходная", "Исходная модель разработчика", "Каркас исходной модели")):
    ims = [(IMG / ("%s_persp.png" % pref), mtitle), (IMG / ("%s_wire.png" % pref), wtitle),
           (IMG / ("%s_top.png" % pref), "Вид сверху (патч)"), (IMG / ("%s_bottom.png" % pref), "Вид снизу (земля платы А)")]
    ims = [(p, t) for p, t in ims if p.exists()]
    if ims:
        fig, axs = plt.subplots(1, len(ims), figsize=(5.0 * len(ims), 5.0))
        axs = np.atleast_1d(axs)
        for a, (p, t) in zip(axs, ims):
            a.imshow(autocrop(p)); a.axis("off"); a.set_title(t)
        fig.tight_layout(); fig.savefig(d_r / ("Модель%s.png" % (suf or "_CST")), dpi=110); plt.close(fig)
    ims = [(IMG / ("%s_ff3d_%g.png" % (pref, f0)), "%s ГГц" % mm(f0, 1)) for f0 in (5.0, 5.5, 6.0)]
    ims = [(p, t) for p, t in ims if p.exists()]
    if ims:
        fig, axs = plt.subplots(1, len(ims), figsize=(6.2 * len(ims), 5.2))
        axs = np.atleast_1d(axs)
        for a, (p, t) in zip(axs, ims):
            a.imshow(plt.imread(p)); a.axis("off"); a.set_title(t)
        fig.suptitle("3D ДН (реализованное усиление, CST), %s модель" % ("производственная" if pref == "prod" else "исходная"))
        fig.tight_layout(rect=(0, 0, 1, 0.92)); fig.savefig(d_r / ("ДН_3D%s.png" % suf), dpi=110); plt.close(fig)

# ================================================================== 5. Паспорт
exec(open(L.ROOT / "passport50.py", encoding="utf-8").read())

# ================================================================== 6. zip
ZIP.parent.mkdir(parents=True, exist_ok=True)
if ZIP.exists():
    ZIP.unlink()
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            z.write(p, Path(NAME) / p.relative_to(OUT))
print("ok", OUT, ZIP, "%.1f МБ" % (ZIP.stat().st_size / 1e6))
