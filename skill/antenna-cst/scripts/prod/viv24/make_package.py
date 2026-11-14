# -*- coding: utf-8 -*-
"""Производственный архив антенны Вивальди 2,4 ГГц (антиподная, печатная, одна плата FR4 2,0 мм, торцевой SMA)
по фирменному шаблону: 01_Gerber_Rezonit, 02_CST (проект CST 2026 с результатами + DXF + макрос для CST 2024),
03_Чертежи (PDF + DXF), 04_Характеристики (графики, измерения), ПАСПОРТ.txt, zip.
Пересборка одной командой (данные уже посчитаны):
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" make_package.py
Источники данных: in\\DXF_corr (медь), run\\nom (расчёт CST 2026: проект + data.npz), run\\tol_* (допуски),
res\\meas.npz/json (измерение s1p), res\\orig_fd.npz (результат разработчика CST 2020), in\\meas (снимки экрана)."""
import json
import math
import shutil
import sys
import zipfile
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

sys.path.insert(0, r"C:\WORK\prod\viv24")
import dxfgeom as dg
import make_bas
import pkg_geom as pg
from meas import band_around, bands
import sys as _s; _s.path.insert(0, r"C:\WORK\gostlib"); import libpath as _libpath  # noqa: E402,E702

ROOT = Path(r"C:\WORK\prod\viv24")
NAME = "Vivaldi_2.4GHz_91x171"
BOARD = "ANT_VIV24"
DEST = _libpath.pkg_dir(NAME)     # итоговая папка пакета
OUT = ROOT / "pkg" / NAME          # сборка идёт в рабочую папку, затем zip и синхронизация в DEST (файл в DEST может быть открыт)
ZIP = Path(r"C:\WORK\prod\out") / (NAME + ".zip")
REVIEW = ROOT / "review"
RUN = ROOT / "run" / "nom"
CU, CUB, FR4 = "#c8792e", "#1f5fbf", "#e3edd3"
BAND = (2.3, 2.5)                       # рабочая полоса по проекту CST разработчика
FC = (2.3, 2.4, 2.5)                    # ДН на краях и в центре полосы
H_DIEL, H_CU, EPS, TAND = 1.93, 0.035, 4.3, 0.025


def mm(v, n=2):
    s = ("%." + str(n) + "f") % v
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace(".", ",")


def vswr(s):
    g = np.abs(s); return (1 + g) / (1 - np.minimum(g, 0.9999))


def ghz(v, n=3):
    return mm(v, n)


# ================================================================== данные
G = pg.build()
X0, X1, Y0, Y1, BW, BL = G["x0"], G["x1"], G["y0"], G["y1"], G["W"], G["L"]
TOPP, BOTP = G["top"]["dark"], G["bot"]["dark"]
VIAS = G["vias"]
GAP_TOP = pg.min_gap(TOPP)[0]
WMIN_TOP = pg.min_width_scan(TOPP, 0.01, BL - 0.51)[0]
WMIN_BOT = pg.min_width_scan(BOTP, 0.01, BL - 0.51)
CLR_TOP, CLR_BOT = pg.edge_clearance(G, TOPP), pg.edge_clearance(G, BOTP)
_a = np.vstack([np.array(p) for p in TOPP])
Y_EDGE = float(_a[np.abs(_a[:, 0]) >= 45.0][:, 1].min())      # с этой высоты плечо идёт вдоль боковой кромки
D = dict(np.load(RUN / "data.npz"))
RJ = json.load(open(RUN / "run.json", encoding="utf-8"))
MEAS = dict(np.load(ROOT / "res" / "meas.npz")); MJ = json.load(open(ROOT / "res" / "meas.json", encoding="utf-8"))
ORIG = dict(np.load(ROOT / "res" / "orig_fd.npz"))
fs, s11 = D["f_s11"], D["s11"]; vs = vswr(s11)
fm, vm = MEAS["f"], MEAS["vswr"]
fo, vo = ORIG["s11_f"], vswr(ORIG["s11"])
FF = [float(x) for x in D["ff"]]
fe, erad, etot = D["f_erad"], D["erad"].real, D["etot"].real


def ff_key(f):
    return "%g" % f


def ring_E(f):
    """E-плоскость (плоскость платы, вид сверху): угол psi от оси +y (0 - к раскрыву), +90 - к +x (вправо) -> (psi, G)"""
    pts = D["pts_E"]; g = D["rg_E_" + ff_key(f)]
    psi = (90.0 - pts[:, 1] + 180.0) % 360.0 - 180.0
    o = np.argsort(psi); return psi[o], g[o]


def ring_H(f):
    """H-плоскость (YZ, перпендикулярно плате): psi от оси +y, +90 - нормаль +z (сторона Top)."""
    pts = D["pts_H"]; g = D["rg_H_" + ff_key(f)]
    th, ph = pts[:, 0], pts[:, 1]
    psi = np.where(ph < 180, 90.0 - th, 90.0 + th)
    psi = (psi + 180.0) % 360.0 - 180.0
    psi, idx = np.unique(np.round(psi, 6), return_index=True)
    return psi, g[idx]


def hpbw(psi, g):
    """Ширина луча по -3 дБ вокруг максимума вперёд (|psi| <= 60)."""
    m = np.abs(psi) <= 60
    i0 = np.where(m)[0][np.argmax(g[m])]; gm = g[i0]; n = len(g)
    def walk(step):
        i = i0; k = 0
        while k < n:
            j = (i + step) % n
            if g[j] < gm - 3:
                fr = (g[i] - (gm - 3)) / (g[i] - g[j]); a1, a2 = psi[i], psi[j]
                if abs(a2 - a1) > 180:
                    a2 += 360 * np.sign(a1 - a2)
                return a1 + fr * (a2 - a1)
            i = j; k += 1
        return np.nan
    return abs(walk(1) - walk(-1)), psi[i0], gm


def at(psi, g, p0):
    return float(np.interp(p0, psi, g, period=360))


FFD = {}
for f in FF:
    pe, ge = ring_E(f); ph, gh = ring_H(f)
    grid = D["rg_grid_" + ff_key(f)]; dgrid = D["dir_grid_" + ff_key(f)]
    bwE, pkE, gmE = hpbw(pe, ge); bwH, pkH, gmH = hpbw(ph, gh)
    FFD[f] = dict(axis=at(pe, ge, 0.0), back=at(pe, ge, 180.0), gmax=float(max(grid.max(), ge.max(), gh.max())),
                  dmax=float(dgrid.max()), bwE=bwE, bwH=bwH, pkE=pkE, pkH=pkH,
                  sideE=float(ge[np.abs(pe) >= 60].max()), sideH=float(gh[np.abs(ph) >= 60].max()))
I_FE = {round(float(f), 3): i for i, f in enumerate(fe)}


def eff(f):
    i = I_FE[round(f, 3)]; return erad[i], etot[i]


def band_max(fx, vx, b):
    m = (fx >= b[0] - 1e-9) & (fx <= b[1] + 1e-9); return float(vx[m].max()), float(vx[m].min())


CB2, CB15 = band_around(fs, vs, 2.0), band_around(fs, vs, 1.5)
MB2, MB15 = band_around(fm, vm, 2.0), band_around(fm, vm, 1.5)
CVB, MVB, OVB = band_max(fs, vs, BAND), band_max(fm, vm, BAND), band_max(fo, vo, BAND)
TOL = []
for tag, lab in (("tol_e42", "eps 4,2"), ("tol_e46", "eps 4,6"), ("tol_h143", "плата 1,5 мм (FR4 1,43)"), ("tol_fine", "сетка мельче (dS 0,01)")):
    p = ROOT / "run" / tag / "data.npz"
    if p.exists():
        z = dict(np.load(p)); vv = vswr(z["s11"])
        TOL.append(dict(tag=tag, lab=lab, f=z["f_s11"], v=vv, vb=band_max(z["f_s11"], vv, BAND),
                        b2=band_around(z["f_s11"], vv, 2.0), b15=band_around(z["f_s11"], vv, 1.5),
                        erad=z.get("erad"), fe=z.get("f_erad")))
print("расчёт: КСВН в полосе %.3f..%.3f, <=2 %s, <=1,5 %s" % (CVB[1], CVB[0], CB2, CB15))
print("измерение: КСВН в полосе %.3f..%.3f, <=2 %s, <=1,5 %s" % (MVB[1], MVB[0], MB2, MB15))
for t in TOL:
    print("  допуск", t["lab"], "КСВН в полосе %.3f" % t["vb"][0], "<=2", t["b2"], "<=1,5", t["b15"])

# ================================================================== каталоги
QUICK = "quick" in sys.argv[1:]          # быстрая проверка чертежей/графиков: во временную папку, без копии CST и zip
if QUICK:
    OUT = ROOT / "tmp" / ("quick_" + NAME)
if OUT.exists():
    shutil.rmtree(OUT)
d_g, d_c, d_d, d_r = (OUT / n for n in ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики"))
for d in (d_g, d_c, d_d, d_r):
    d.mkdir(parents=True)
REVIEW.mkdir(exist_ok=True)
for p in REVIEW.glob("*.png"):
    p.unlink()


# ================================================================== Gerber RS-274X + Excellon
def gx(x):
    return x - X0


def gy(y):
    return y - Y0


def gc(v):
    return "%d" % round(v * 1e6)


def gerber(path, func, dark=(), clear=(), outline=False):
    L = ["G04 Vivaldi 2.4 GHz antipodal, board %s x %s mm, %s*" % (("%.2f" % BW), ("%.2f" % BL), func),
         "G04 origin = lower left board corner, view from Top, units mm*",
         "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func, "%TF.Part,Single*%", "%ADD10C,0.100000*%", "G01*"]

    def region(poly):
        out = ["G36*", "X%sY%sD02*" % (gc(gx(poly[0][0])), gc(gy(poly[0][1])))]
        out += ["X%sY%sD01*" % (gc(gx(x)), gc(gy(y))) for x, y in list(poly[1:]) + [poly[0]]]
        out.append("G37*")
        return out
    if dark:
        L.append("%LPD*%")
        for p in dark:
            L += region(p)
    if clear:
        L.append("%LPC*%")                      # вырезы в меди - отрицательная полярность поверх тёмных регионов
        for p in clear:
            L += region(p)
    if outline:
        L += ["%LPD*%", "D10*"]
        pts = G["outline"]
        L.append("X%sY%sD02*" % (gc(gx(pts[0][0])), gc(gy(pts[0][1]))))
        L += ["X%sY%sD01*" % (gc(gx(x)), gc(gy(y))) for x, y in pts[1:] + pts[:1]]
    L.append("M02*")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def excellon(path, holes, plated=True):
    tools = sorted({round(dd, 3) for _, _, dd in holes})
    L = ["M48", "; Vivaldi 2.4 GHz - %s, mm, origin = lower left board corner, view from Top" % ("PLATED THROUGH HOLES" if plated else "NON-PLATED"),
         "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, dd) for i, dd in enumerate(tools)] + ["%", "G90", "G05"]
    for i, dd in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (gx(x), gy(y)) for x, y, d2 in holes if round(d2, 3) == dd]
    L.append("M30")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


gdir = d_g / BOARD; gdir.mkdir()
gerber(gdir / (BOARD + "_Contour.gko"), "Profile,NP", outline=True)
gerber(gdir / (BOARD + "_Top.gtl"), "Copper,L1,Top", TOPP, G["top"]["clear"])
gerber(gdir / (BOARD + "_Bot.gbl"), "Copper,L2,Bot", BOTP, G["bot"]["clear"])
excellon(gdir / (BOARD + "_PTH.drl"), VIAS, True)
T_TOT = H_DIEL + 2 * H_CU
_h = [t for t in TOL if t["tag"] == "tol_h143"][0]
ALT15 = ("Запасной вариант - стандартный FR4 1,5 мм (те же Gerber; образец 1,5 мм не измерялся):\n"
         "расчёт КСВН в 2,3-2,5 ГГц <= %s (номинал 2,0 мм - %s), КСВН <= 1,5 в %s; SMA - под плату 1,5-1,6 мм"
         % (mm(_h["vb"][0]), mm(CVB[0]), "%s-%s ГГц" % (ghz(_h["b15"][0]), ghz(_h["b15"][1]))))
THK_NOTE = ("ТОЛЩИНА 2,0 мм - НЕСТАНДАРТНАЯ для нашего заказа в Резоните (стандарт FR4 Tg135 - 1,0 и 1,5 мм):\n"
            "наличие FR4 2,0 мм и срок уточнить у завода до заказа.\n" + ALT15 + ".\n")
MAT = ("Материал FR4 (Tg 135), толщина платы %s мм (диэлектрик %s мм + медь 2 x 35 мкм - как в модели CST и у измеренного\n"
       "образца), фольга 35 мкм, 2 слоя, металлизация отверстий, БЕЗ паяльной маски, без маркировки, HASL или иммерсионное золото.\n"
       % (mm(T_TOT, 1), mm(H_DIEL))) + THK_NOTE + (
       "Размер %s x %s мм, контур - файл *_Contour.gko (фрезеровка).\n"
       "Координаты Gerber в мм, начало - левый нижний угол платы, вид сверху (оба слоя - со стороны Top).\n"
       "В чертежах и в модели CST начало - середина торца разъёма: X_Gerber = x + %s, Y_Gerber = y.\n"
       % (mm(BW), mm(BL), mm(-X0, 1)))
(gdir / "README.txt").write_text(
    "Плата антенны Вивальди 2,4 ГГц (антиподная), 1 шт. на антенну.\n" + MAT +
    "%s_Top.gtl  - верхний слой: левое плечо Вивальди с микрополоской питания (ширина %s у торца, далее %s)\n"
    "                  + 2 площадки %s x %s мм под ножки земли SMA (по бокам микрополоски).\n"
    "%s_Bot.gbl  - нижний слой: правое плечо + земля микрополоски (у торца %s мм, сужается к точке пересечения плеч).\n"
    "%s_PTH.drl  - %d металлизированных отверстий D%s (2 группы 3 x 3, шаг 1,6 мм): площадки сверху - земля снизу.\n"
    "Медь отстоит от боковых кромок на %s мм и от верхнего торца на %s мм.\n"
    "ИСКЛЮЧЕНИЕ - торец разъёма (Y=0): медь (микрополоска, 2 площадки SMA, земля снизу) выходит на кромку НАМЕРЕННО -\n"
    "торцевой SMA паяется вплотную к кромке, так сделаны исходные DXF, модель CST (порт на торце) и измеренный образец.\n"
    "Общее правило отступа 0,25-0,3 мм здесь не применяется - при заказе указать «медь до края на торце Y=0»\n"
    "(фрезеровка контура по меди). Если завод не допускает - отвод меди от этого торца на 0,25 мм допустим\n"
    "(0,4 %% длины волны в линии, по оценке не влияет на КСВН; расчётом не проверялось), но разъём тогда паять на\n"
    "площадки с зазором 0,25 мм от торца.\n"
    "Минимальный зазор в топологии %s мм (микрополоска - площадка), минимальная ширина меди %s мм (микрополоска у торца).\n"
    "Вырезов внутри меди нет (отверстия сверлятся и металлизируются, в слоях меди не вырезаны).\n"
    "Геометрия: кромки плеч в исходных DXF_corr - ломаная из отрезков длиной 0,2-1,9 мм (дуг на кромках нет);\n"
    "в Gerber (регионы G36/G37), в DXF чертежа и в модели CST - та же ломаная без изменений. Дуги в DXF_corr - только\n"
    "окружности переходов D1,0: в слоях меди Gerber их нет, сверловка - файл Excellon.\n"
    % (BOARD, mm(2.4), mm(2.75), mm(5.0), mm(5.38), BOARD, mm(40.0, 1), BOARD, len(VIAS), mm(pg.VIA_D, 1),
       mm(min(CLR_TOP["left"], CLR_BOT["right"]), 3), mm(min(CLR_TOP["top"], CLR_BOT["top"])), mm(GAP_TOP, 3), mm(WMIN_TOP)),
    encoding="utf-8")
(d_g / "ЗАКАЗ_README.txt").write_text(
    ("Антенна Вивальди 2,4 ГГц (антиподная, печатная), одна плата %s x %s x %s мм, торцевой SMA.\n"
     "Gerber RS-274X + Excellon, мм. Одна плата (папка %s), 2 слоя.\n\n"
     "Ключ заказа в Резоните: FR4 Tg135, толщина %s мм (как у измеренного образца и в модели CST), фольга 35 мкм,\n"
     "2 слоя, металлизация отверстий, без маски, без маркировки, HASL или ENIG.\n"
     "Минимальный зазор в топологии %s мм, минимальная дорожка %s мм, отверстия D%s металлиз. - %d шт.\n"
     "(стандартный класс точности).\n\n"
     "ВАЖНО 1 - " % (mm(BW), mm(BL), mm(T_TOT, 1), BOARD, mm(T_TOT, 1), mm(GAP_TOP, 3), mm(WMIN_TOP), mm(pg.VIA_D, 1), len(VIAS)))
    + THK_NOTE + "\n"
    "ВАЖНО 2 - у торца разъёма (нижний торец, Y=0) медь обоих слоёв выходит на кромку платы НАМЕРЕННО (торцевой SMA,\n"
    "так сделан измеренный образец): указать при заказе «медь до края на торце Y=0, фрезеровка контура по меди».\n"
    "Остальные кромки - медь отступает на 0,5 мм. Если завод требует отступ - допустим отвод 0,25 мм только у этого\n"
    "торца (см. README платы).\n\n"
    "Паяльная маска НЕ заказывается (сдвигает настройку); защита меди - HASL/ENIG или лак после пайки.\n"
    "Разъём (покупной, в заказ плат не входит) - требования в ПАСПОРТ.txt п.3.\n",
    encoding="utf-8")
# превью
fig, axs = plt.subplots(1, 2, figsize=(11, 9.5))
for ax, key, col, ttl in ((axs[0], "top", CU, "Top (верхний слой)"), (axs[1], "bot", CUB, "Bot (нижний слой, вид сверху)")):
    ax.add_patch(Rectangle((0, 0), BW, BL, fc=FR4, ec="k", lw=1))
    for p in G[key]["dark"]:
        ax.add_patch(Polygon([(gx(x), gy(y)) for x, y in p], closed=True, fc=col, ec="none"))
    for p in G[key]["clear"]:
        ax.add_patch(Polygon([(gx(x), gy(y)) for x, y in p], closed=True, fc=FR4, ec="none"))
    for x, y, dd in VIAS:
        ax.add_patch(Circle((gx(x), gy(y)), dd / 2, fc="white", ec="k", lw=0.3))
    ax.set_xlim(-4, BW + 4); ax.set_ylim(-4, BL + 4); ax.set_aspect("equal"); ax.set_title(ttl, fontsize=11)
    ax.set_xlabel("X, мм (Gerber)"); ax.set_ylabel("Y, мм (Gerber)"); ax.grid(alpha=0.25)
fig.suptitle("%s: Gerber, вид сверху; %d отв. D%s (белые)" % (BOARD, len(VIAS), mm(pg.VIA_D, 1)))
fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(d_g / "preview.png", dpi=110); plt.close(fig)

# ================================================================== CST: проект с результатами, DXF, макрос
if not QUICK:
    # SolCoef*.scf - коэффициенты решения FD (24 x 8,8 МБ) не нужны: S-параметры, КПД и дальнее поле хранятся отдельно
    # (проверено: проект без них открывается в CST 2026, S11 и ДН читаются - tmp\solcoef_test.py)
    shutil.copy2(RUN / (NAME + ".cst"), d_c / (NAME + ".cst"))
    shutil.copytree(RUN / NAME, d_c / NAME, ignore=shutil.ignore_patterns("*.lok", "SolCoef*.scf"))
(d_c / "DXF").mkdir()
for n in ("KeepOut.dxf", "Top.dxf", "Bottom.dxf"):
    shutil.copy2(ROOT / "in" / "DXF_corr" / n, d_c / "DXF" / n)
BAS = d_c / (NAME + "_build_CST2024.bas")
n_hist, n_par, imps = make_bas.build(
    RUN / NAME / "Model" / "3D" / "ModelHistory.json", BAS, [["h_diel", "1.93"], ["h", "0.035"]],
    ["Vivaldi 2.4 GHz antipodal (printed), FR4 board 91 x 170.88 mm, dielectric h_diel=1.93 mm + copper h=0.035 mm.",
     "Full model history of %s.cst (CST 2020 author's model + frequency range 1.4-3.4 GHz and" % NAME,
     "farfield monitors 1.4...3.4 GHz step 0.1 added in CST 2026). The model is built by DXF import.",
     "Usage (CST 2024 and newer):",
     "  1) File -> New project (MW&RF&OPTICAL, any template), File -> Save As into the folder 02_CST of the package",
     "     (so that the folder 02_CST\\DXF with KeepOut.dxf, Top.dxf, Bottom.dxf lies next to the .cst file);",
     "  2) Home -> Macros -> Run VBA macro -> this file. If DXF folder is not found, a dialog asks for Top.dxf.",
     "  3) Simulation -> Start (Frequency Domain solver, tetrahedral mesh with adaptation, as in the author's project).",
     "DXF files are copied into the project (Model\\3D\\<name>_<Id>.dxf) and imported as in the original project.",
     "WARNING: the author's history selects faces/edges of the imported DXF shapes BY NUMBER (Pick.PickFaceFromId /",
     "  PickEdgeFromId, Port .AddPotentialEdgePicked): via extrusions (18 cylinders D1.0) and the potentials of port 1",
     "  (microstrip = +, SMA pads and ground = -). Verified in CST 2026 (23 solids, identical volumes). If another CST version",
     "  numbers the DXF faces differently, the macro may stop with an error or build wrong vias/port. At the end the macro",
     "  counts solids (23) and vias (18) and shows a message ONLY if they differ; then check port 1 and the vias manually",
     "  (or use the CST 2026 project from this folder)."],
    check=(23, len(VIAS), "1.93"))
print("макрос: пунктов истории %d, параметров %d" % (n_hist, n_par))
(d_c / "README.txt").write_text(
    ("%s.cst + папка %s - проект CST Studio Suite 2026 С РЕЗУЛЬТАТАМИ.\n"
     "Основа - проект разработчика Vivaldi_freq (CST 2020.1, 08.12.2022), сконвертирован в CST 2026 без изменения модели.\n"
     "Добавлено в историю: диапазон 1,4-3,4 ГГц (как у измерения s1p) и мониторы дальнего поля 1,4...3,4 ГГц шаг 0,1.\n"
     "Решатель - Frequency Domain, тетраэдры, адаптация сетки (настройки разработчика); расчёт 05.10.2026.\n"
     "Результаты: S1,1 / КСВН 1,4-3,4 ГГц, КПД (Efficiencies) и ДН (Farfields) на 21 частоте.\n"
     "Файлы коэффициентов решения (Result\\SolCoef*.scf, ~210 МБ) удалены для объёма архива. Проверено 05.10.2026 на копии\n"
     "проекта из этой папки (свой экземпляр CST 2026): проект открывается, S1,1, КПД и мощности читаются, дальнее поле\n"
     "считается на всех мониторах (например, 2,4 ГГц: реализованное усиление по оси +y 3,70 дБи - как в паспорте).\n"
     "Без SolCoef недоступны только постобработки, требующие решения в объёме (поля E/H - их мониторов в проекте нет),\n"
     "и повторный запуск с изменёнными портами - для этого нужен пересчёт (Simulation -> Start, на этом ПК 2,5-4 мин).\n"
     "Оси ДН в настройках проекта разработчика - пользовательские: theta отсчитывается от оси платы +y (Ludwig-2 Az/El).\n\n"
     "Модель: плата FR4 (lossy, eps 4,3, tg 0,025) %s x %s мм, диэлектрик h_diel = %s мм, медь h = 0,035 мм (отожжённая),\n"
     "медь Top/Bot - импорт DXF (DXF\\Top.dxf, DXF\\Bottom.dxf), контур - DXF\\KeepOut.dxf, переходы D1,0 - выдавливание\n"
     "кругов из DXF. Внимание: компонент \"copper (annealed)_top\" в модели разработчика - это НИЖНИЙ слой (Bottom.dxf, z < 0),\n"
     "компонент \"copper (annealed)\" - верхний слой (Top.dxf) и переходы. Порт 1 - волноводный (3 моды, по потенциалам:\n"
     "микрополоска против земли) на торце платы y = 0, нормировка 50 Ом. Разъём SMA не моделировался.\n\n"
     "%s_build_CST2024.bas - макрос для CST 2024: полная история модели (%d пунктов) + параметры h_diel, h.\n"
     "  1) новый проект MW&RF&OPTICAL -> сохранить в эту папку (02_CST), рядом с папкой DXF;\n"
     "  2) Home -> Macros -> Run VBA macro -> файл .bas (если папка DXF не найдена - откроется выбор Top.dxf);\n"
     "  3) Simulation -> Start. Проверено в CST 2026 в пустом проекте: 23 тела, 2 параметра, 1 порт, 21 монитор -\n"
     "     совпадает с проектом (габариты и объёмы всех тел). В CST 2024 не проверялось (на этом ПК его нет).\n"
     "Пункты истории, которые CST 2026 добавил при конвертации проекта 2020 (for backward compatibility), в макрос не включены.\n"
     "ВНИМАНИЕ: история разработчика выбирает грани/рёбра импортированных DXF-тел ПО НОМЕРАМ (Pick...FromId,\n"
     "AddPotentialEdgePicked): выдавливание 18 переходов D1,0 и потенциалы порта 1 (микрополоска +, площадки и земля -).\n"
     "Заменять эти пункты на построение без номеров не стали - это изменило бы историю модели, по которой посчитаны\n"
     "результаты. В CST 2026 номера совпадают (проверено). Если в другой версии CST импорт DXF пронумерует грани иначе,\n"
     "макрос может остановиться с ошибкой или построить переходы/порт неверно: в конце он сам считает тела (23) и\n"
     "переходы (18) и выдаёт сообщение ТОЛЬКО при несовпадении - тогда перевыбрать грани переходов и потенциалы порта\n"
     "вручную (или работать с проектом CST 2026 из этой папки).\n")
    % (NAME, NAME, mm(BW), mm(BL), mm(H_DIEL), NAME, n_hist), encoding="utf-8")
(d_c / "Сверка_DXF_модель.txt").write_text(
    "Сверка меди из DXF_corr (полигоны для Gerber/чертежей) с телами модели CST (габариты и объёмы тел, h = 0,035 мм).\n"
    "Координаты модели, мм. Скрипт: C:\\WORK\\prod\\viv24\\geom_vs_cst.py\n\n"
    + (ROOT / "res" / "geom_check.txt").read_text(encoding="utf-8"), encoding="utf-8")

# ================================================================== чертежи
SNAP = [0]


def snap(fig):
    SNAP[0] += 1
    fig.savefig(REVIEW / ("sheet_%d.png" % SNAP[0]), dpi=110)


NSHEETS = 4


def frame(fig, title, sheet):
    fig.text(0.02, 0.975, "Антенна Вивальди 2,4 ГГц (антиподная), плата FR4 %s x %s x %s мм" % (mm(BW, 0), mm(BL), mm(T_TOT, 1)),
             fontsize=9, va="top")
    fig.text(0.5, 0.945, title, fontsize=12, ha="center", va="top", weight="bold")
    fig.text(0.98, 0.975, "Лист %d из %d" % (sheet, NSHEETS), fontsize=9, ha="right", va="top")
    fig.text(0.02, 0.012, "Размеры в мм. Начало координат - середина торца разъёма (x поперёк платы, y вдоль, к раскрыву), "
             "вид сверху (со стороны Top). В Gerber: X = x + %s, Y = y." % mm(-X0, 1), fontsize=8)
    fig.add_artist(Rectangle((0.008, 0.006), 0.984, 0.988, transform=fig.transFigure, fill=False, lw=0.8, ec="k"))


def hdim(ax, x1, y1, x2, y2, ylev, text, fs=7.5, pad=0.6, tpos=0.5, ha="center"):
    ax.annotate("", (x1, ylev), (x2, ylev), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
    ax.plot([x1, x1], [y1, ylev], "k-", lw=0.35); ax.plot([x2, x2], [y2, ylev], "k-", lw=0.35)
    up = ylev >= max(y1, y2)
    ax.text(x1 + (x2 - x1) * tpos, ylev + (pad if up else -pad), text, ha=ha, va="bottom" if up else "top", fontsize=fs)


def vdim(ax, x1, y1, x2, y2, xlev, text, fs=7.5, pad=0.6, tpos=0.5):
    ax.annotate("", (xlev, y1), (xlev, y2), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
    ax.plot([x1, xlev], [y1, y1], "k-", lw=0.35); ax.plot([x2, xlev], [y2, y2], "k-", lw=0.35)
    right = xlev >= max(x1, x2)
    ax.text(xlev + (pad if right else -pad), y1 + (y2 - y1) * tpos, text, rotation=90, va="center",
            ha="left" if right else "right", fontsize=fs)


def draw_board(ax, top=True, bot="outline", vias=True, alpha_top=1.0):
    ax.add_patch(Rectangle((X0, Y0), BW, BL, fc=FR4, ec="k", lw=1.0, zorder=0))
    if bot == "fill":
        for p in BOTP:
            ax.add_patch(Polygon(p, closed=True, fc=CUB, ec="none", alpha=0.9, zorder=1))
    if top:
        for p in TOPP:
            ax.add_patch(Polygon(p, closed=True, fc=CU, ec="none", alpha=alpha_top, zorder=2))
    if bot == "outline":
        for p in BOTP:
            a = np.array(p + p[:1]); ax.plot(a[:, 0], a[:, 1], "--", color=CUB, lw=0.8, zorder=3)
    if vias:
        for x, y, dd in VIAS:
            ax.add_patch(Circle((x, y), dd / 2, fc="white", ec="k", lw=0.4, zorder=4))


def sma(ax, z=5):
    ax.add_patch(Rectangle((-3.2, -9.5), 6.4, 9.5, fc="#bbbbbb", ec="k", lw=0.6, zorder=z))
    ax.add_patch(Rectangle((-4.75, -1.6), 9.5, 1.6, fc="#999999", ec="k", lw=0.5, zorder=z))


with PdfPages(d_d / ("Чертежи_%s.pdf" % NAME)) as pdf:
    # ---------------- лист 1: общий вид, разрез, установка
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Общий вид, разрез у разъёма, установка", 1)
    ax = fig.add_axes([0.02, 0.05, 0.40, 0.87])
    draw_board(ax)
    sma(ax)
    ax.set_xlim(-68, 64); ax.set_ylim(-26, 196); ax.set_aspect("equal"); ax.axis("off")
    hdim(ax, X0, Y0, X1, Y0, -16, mm(BW), pad=1.2)
    vdim(ax, X1, Y0, X1, Y1, X1 + 7, mm(BL), pad=1.2)
    ax.annotate("", (0, 192), (0, 176), arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#c0392b"))
    ax.text(3, 186, "максимум излучения\n(ось y, от разъёма к раскрыву)", fontsize=7.5, va="center", color="#c0392b")
    ax.text(-25, 135, "ВЕРХНЕЕ\nПЛЕЧО\n(Top)", ha="center", va="center", fontsize=8.5, weight="bold")
    ax.text(25, 135, "НИЖНЕЕ\nПЛЕЧО\n(Bot)", ha="center", va="center", fontsize=8.5, weight="bold", color=CUB)
    ax.annotate("микрополоска\nпитания (Top)", (-0.9, 22), (-30, 32), fontsize=7.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("земля\nмикрополоски\n(Bot, пунктир)", (5.6, 14), (25, 33), fontsize=7.5, ha="center", va="center", color=CUB,
                arrowprops=dict(arrowstyle="->", lw=0.5, color=CUB))
    ax.annotate("SMA-розетка\nторцевая", (-3.3, -6), (-48, -6), fontsize=7.5, ha="right", va="center",
                arrowprops=dict(arrowstyle="->", lw=0.5, shrinkA=2, shrinkB=0))
    ax.plot([-14, 14], [2.6, 2.6], "-.", color="#c0392b", lw=0.8, zorder=6)
    ax.text(-15.5, 2.6, "А", color="#c0392b", fontsize=9, ha="right", va="center", weight="bold")
    ax.text(15.5, 2.6, "А", color="#c0392b", fontsize=9, ha="left", va="center", weight="bold")
    # разрез А-А
    asx = fig.add_axes([0.45, 0.52, 0.53, 0.37])
    asx.set_title("Разрез А-А (y = 2,6 мм, через ряд переходов), увеличено; толщина меди показана условно", fontsize=9)
    TV = 0.12                                              # условная толщина меди на рисунке
    hz = H_DIEL / 2
    asx.add_patch(Rectangle((-11, -hz), 22, H_DIEL, fc=FR4, ec="k", lw=0.8))
    for a, b in pg.spans(TOPP, 2.6):
        asx.add_patch(Rectangle((max(a, -11), hz), min(b, 11) - max(a, -11), TV, fc=CU, ec="k", lw=0.4))
    for a, b in pg.spans(BOTP, 2.6):
        asx.add_patch(Rectangle((max(a, -11), -hz - TV), min(b, 11) - max(a, -11), TV, fc=CUB, ec="k", lw=0.4))
    for x, y, dd in VIAS:
        if abs(y - 2.6) < 0.01:
            asx.add_patch(Rectangle((x - dd / 2, -hz), dd, H_DIEL, fc="white", ec="k", lw=0.5, hatch="////"))
            asx.add_patch(Rectangle((x - dd / 2 - 0.05, -hz), 0.1, H_DIEL, fc=CU, ec="none"))
            asx.add_patch(Rectangle((x + dd / 2 - 0.05, -hz), 0.1, H_DIEL, fc=CU, ec="none"))
    # условные ножки SMA и центральный контакт
    asx.add_patch(Rectangle((-0.4, hz + TV), 0.8, 0.35, fc="#999999", ec="k", lw=0.4))
    asx.add_patch(Rectangle((-7.0, hz + TV), 4.4, 0.35, fc="#cccccc", ec="k", lw=0.4, ls="--"))
    asx.add_patch(Rectangle((2.6, hz + TV), 4.4, 0.35, fc="#cccccc", ec="k", lw=0.4, ls="--"))
    asx.add_patch(Rectangle((-7.0, -hz - TV - 0.35), 4.4, 0.35, fc="#cccccc", ec="k", lw=0.4, ls="--"))
    asx.add_patch(Rectangle((2.6, -hz - TV - 0.35), 4.4, 0.35, fc="#cccccc", ec="k", lw=0.4, ls="--"))
    asx.set_xlim(-14.5, 14.5); asx.set_ylim(-5.7, 4.4); asx.set_aspect("equal"); asx.axis("off")
    vdim(asx, 11, -hz, 11, hz, 12.4, "FR4 " + mm(H_DIEL), fs=7.5, pad=0.15)
    vdim(asx, -11, -hz - TV, -11, hz + TV, -12.4, "плата " + mm(T_TOT, 1), fs=7.5, pad=0.15)
    hdim(asx, -1.2, hz + TV, 1.2, hz + TV, 2.0, mm(2.4), fs=7, pad=0.1)
    hdim(asx, 2.3, hz + TV, 7.3, hz + TV, 2.0, mm(5.0), fs=7, pad=0.1)
    hdim(asx, -7.3, hz + TV, -2.3, hz + TV, 2.0, mm(5.0), fs=7, pad=0.1)
    hdim(asx, -2.3, hz + TV, -1.2, hz + TV, 3.1, mm(1.1), fs=7, pad=0.1)
    hdim(asx, -6.4, -hz, -4.8, -hz, -2.7, "шаг " + mm(1.6, 1), fs=7, pad=0.1)
    hdim(asx, 4.3, -hz, 5.3, -hz, -2.7, "D" + mm(1.0, 1), fs=7, pad=0.1)
    asx.text(0, -4.35, "Медь: Top (оранж.) - микрополоска и 2 площадки земли SMA; Bot (синий) - земля. Штриховка - металлизированные",
             ha="center", fontsize=7)
    asx.text(0, -5.0, "переходы D1,0. Тёмно-серый - центральный контакт SMA, светло-серые пунктирные - ножки земли SMA (условно).",
             ha="center", fontsize=7)
    txt = ("Состав: плата FR4 %s мм, 2 слоя, металлизация отверстий, без маски\n"
           "(Gerber - 01_Gerber_Rezonit); SMA-розетка торцевая (edge mount) 50 Ом\n"
           "под плату %s мм - 1 шт.\n"
           "Пайка SMA: центральный контакт - на микрополоску сверху у торца;\n"
           "ножки земли сверху - на 2 площадки %s x %s мм (в каждой 9 переходов D1,0\n"
           "на землю снизу); ножки снизу - на землю нижнего слоя (Bot).\n"
           "Антенна торцевая: максимум излучения вдоль платы, от разъёма к раскрыву.\n"
           "Поляризация линейная: вектор E в плоскости платы, поперёк её оси (вдоль x).\n"
           "Перед раскрывом и в плоскости платы - без металла ближе 12-25 см.\n"
           "Кожух/обтекатель - только диэлектрический; после установки проверить КСВН." % (mm(T_TOT, 1), mm(T_TOT, 1), mm(5.0), mm(5.38)))
    fig.text(0.45, 0.07, txt, fontsize=8.5, va="bottom", linespacing=1.5)
    pdf.savefig(fig); snap(fig); plt.close(fig)

    # ---------------- лист 2: верхний слой
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Верхний слой (Top): размеры меди", 2)
    ax = fig.add_axes([0.02, 0.05, 0.40, 0.87])
    draw_board(ax, bot=None)
    ax.set_xlim(-68, 64); ax.set_ylim(-26, 196); ax.set_aspect("equal"); ax.axis("off")
    hdim(ax, X0, Y0, X1, Y0, -16, mm(BW), pad=1.2)
    vdim(ax, X1, Y0, X1, Y1, X1 + 7, mm(BL), pad=1.2)
    hdim(ax, -36, 170.38, -32, 170.38, 188, mm(4.0), pad=1.0)
    hdim(ax, X0, Y1, -36, 170.38, 181, mm(9.5), pad=1.0)
    hdim(ax, -24.995, 170.38, 0, Y1, 181, mm(24.995, 3), pad=1.0)
    vdim(ax, -36, 157.38, -36, 170.38, X0 - 4, mm(13.0), pad=1.0)
    ax.plot([0, 0], [Y1, 186], "k-.", lw=0.35)
    vdim(ax, -1.875, 45.38, -1.875, 0, -10, mm(45.38), pad=1.0)
    vdim(ax, X0, Y_EDGE, X0, 0, X0 - 7, mm(Y_EDGE), pad=1.0, tpos=0.6)
    ax.annotate("узел А", (-9, 9), (-30, 20), fontsize=8, color="#c0392b", ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.6, color="#c0392b"))
    ax.add_patch(Rectangle((-9, -1), 18, 12, fc="none", ec="#c0392b", lw=0.8, ls="--", zorder=6))
    ax.text(25, 80, "профиль кромок -\nпо DXF/Gerber,\nсечения - лист 4", fontsize=7.5, ha="center", va="center")
    az = fig.add_axes([0.44, 0.40, 0.54, 0.50])
    draw_board(az, bot=None)
    az.set_xlim(-11, 11); az.set_ylim(-3.5, 10.5); az.set_aspect("equal"); az.axis("off")
    az.set_title("Узел А: микрополоска и площадки под SMA (увеличено)", fontsize=9, color="#c0392b")
    k = dict(fs=7.5, pad=0.12)
    hdim(az, -1.2, 0, 1.2, 0, -1.2, mm(2.4), tpos=0.25, **k)
    hdim(az, 2.3, 0, 7.3, 0, -1.2, mm(5.0), **k)
    hdim(az, -7.3, 0, -2.3, 0, -1.2, mm(5.0), **k)
    hdim(az, -2.3, 0, -1.2, 0, -2.6, mm(1.1), tpos=-0.15, ha="right", **k)
    hdim(az, -1.2, 0, 0, 0, -2.6, mm(1.2), tpos=0.45, **k)
    hdim(az, 0, 0, 2.3, 0, -2.6, mm(2.3), **k)
    hdim(az, -1.375, 5.38, 1.375, 5.38, 7.0, mm(2.75), tpos=0.25, **k)
    vdim(az, 7.3, 0, 7.3, 5.38, 8.3, mm(5.38), **k)
    az.plot([0, 0], [-3.0, 10.3], "k-.", lw=0.35)
    az.text(-6.0, 9.4, "выше: ширина %s до y = 29,38,\nдалее плавно до %s при y = 45,38" % (mm(2.75), mm(3.75)), fontsize=7,
            ha="center", va="center")
    az.annotate("зазор %s (угол площадки -\nступенька микрополоски)" % mm(GAP_TOP, 3), (1.84, 5.38), (6.2, 8.9), fontsize=7,
                ha="center", va="center", arrowprops=dict(arrowstyle="->", lw=0.5))
    az.annotate("9 переходов D1,0, шаг 1,6\n(x = ±3,2/±4,8/±6,4; y = 1,0/2,6/4,2)", (-6.4, 4.45), (-6.0, 7.1), fontsize=7,
                ha="center", va="center", arrowprops=dict(arrowstyle="->", lw=0.5))
    rows = [["Элемент (Top)", "x", "y", "Примечание"],
            ["микрополоска у торца", "±1,20", "0 ... 5,38", "под центр. контакт SMA"],
            ["микрополоска", "±1,375", "5,38 ... 29,38", "далее расширяется"],
            ["пересечение плеч", "±1,875", "45,38", "конец линии, начало раскрыва"],
            ["площадки земли SMA", "±2,30 ... ±7,30", "0 ... 5,38", "9 переходов D1,0 в каждой"],
            ["плечо (левое)", "-45,005 ... 1,875", "до 170,38", "отступ 0,495 / 0,50 от кромок"],
            ["прорезь в плече", "-36,00 ... -32,00", "157,38 ... 170,38", "ширина 4,0, глубина 13,0"],
            ["кромка раскрыва у торца", "-24,995", "170,38", "вершина внутренней кромки"]]
    at_ = fig.add_axes([0.45, 0.06, 0.52, 0.29]); at_.axis("off")
    tb = at_.table(cellText=rows[1:], colLabels=rows[0], loc="upper center", cellLoc="center", colWidths=[0.30, 0.22, 0.22, 0.30])
    tb.auto_set_font_size(False); tb.set_fontsize(7.5); tb.scale(1, 1.3)
    at_.set_title("Медь верхнего слоя (координаты модели, мм)", fontsize=9)
    pdf.savefig(fig); snap(fig); plt.close(fig)

    # ---------------- лист 3: нижний слой и сверловка
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Нижний слой (Bot, вид сверху сквозь плату) и сверловка", 3)
    ax = fig.add_axes([0.02, 0.05, 0.40, 0.87])
    draw_board(ax, top=False, bot="fill")
    ax.set_xlim(-68, 64); ax.set_ylim(-26, 196); ax.set_aspect("equal"); ax.axis("off")
    hdim(ax, X0, Y0, X1, Y0, -16, mm(BW), pad=1.2)
    vdim(ax, X0, Y0, X0, Y1, X0 - 7, mm(BL), pad=1.2)
    hdim(ax, -20, 0, 20, 0, -8, mm(40.0), pad=1.0)
    hdim(ax, 32, 170.38, 36, 170.38, 188, mm(4.0), pad=1.0)
    hdim(ax, 36, 170.38, X1, Y1, 181, mm(9.5), pad=1.0)
    hdim(ax, 0, Y1, 24.995, 170.38, 181, mm(24.995, 3), pad=1.0)
    vdim(ax, 36, 157.38, 36, 170.38, X1 + 4, mm(13.0), pad=1.0)
    ax.plot([0, 0], [Y1, 186], "k-.", lw=0.35)
    vdim(ax, 20, 0, 20, 5.38, 27, "", pad=1.0)
    ax.text(28.2, 2.69, mm(5.38), fontsize=7.5, ha="left", va="center")          # горизонтально: по высоте влезает в 5,38
    vdim(ax, 1.875, 0, 1.875, 45.38, 12, mm(45.38), pad=1.0)
    ax.annotate("узел Б", (-9, 9), (-30, 20), fontsize=8, color="#c0392b", ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.6, color="#c0392b"))
    ax.add_patch(Rectangle((-9, -1), 18, 12, fc="none", ec="#c0392b", lw=0.8, ls="--", zorder=6))
    ax.annotate("сужение земли %s\n(y = 45,38)" % mm(WMIN_BOT[0]), (-1.95, 45.4), (-24, 62), fontsize=7.5, ha="center",
                va="center", arrowprops=dict(arrowstyle="->", lw=0.5, shrinkA=3, shrinkB=0))
    az = fig.add_axes([0.44, 0.47, 0.36, 0.43])
    draw_board(az, top=False, bot="fill")
    for p in TOPP:
        a = np.array(p + p[:1]); az.plot(a[:, 0], a[:, 1], ":", color=CU, lw=0.9)
    az.set_xlim(-9.5, 9.5); az.set_ylim(-2.8, 11.5); az.set_aspect("equal"); az.axis("off")
    az.set_title("Узел Б (увеличено); точками - контур меди Top", fontsize=9, color="#c0392b")
    k = dict(fs=7, pad=0.12)
    hdim(az, 3.2, 1.0, 4.8, 1.0, -0.9, mm(1.6, 1), **k)
    hdim(az, 4.8, 1.0, 6.4, 1.0, -0.9, mm(1.6, 1), **k)
    hdim(az, 0, 0, 3.2, 1.0, -2.1, mm(3.2, 1), **k)
    vdim(az, 6.4, 1.0, 6.4, 2.6, 7.7, mm(1.6, 1), **k)
    vdim(az, 6.4, 2.6, 6.4, 4.2, 7.7, mm(1.6, 1), **k)
    vdim(az, 6.4, 0, 6.4, 1.0, 8.9, mm(1.0, 1), tpos=1.0, **k)
    az.plot([0, 0], [-2.4, 11], "k-.", lw=0.35)
    rows = [["N", "x", "y", "X Gerber"]]
    for i, (x, y, dd) in enumerate(VIAS):
        rows.append([str(i + 1), mm(x), mm(y), mm(gx(x))])
    at_ = fig.add_axes([0.815, 0.47, 0.17, 0.43]); at_.axis("off")
    tb = at_.table(cellText=rows[1:], colLabels=rows[0], loc="upper center", cellLoc="center", colWidths=[0.14, 0.27, 0.25, 0.34])
    tb.auto_set_font_size(False); tb.set_fontsize(7); tb.scale(1, 1.08)
    at_.set_title("Отверстия: %d x D%s, металлиз." % (len(VIAS), mm(pg.VIA_D, 1)), fontsize=8.5)
    fig.text(0.45, 0.40, ("Сверловка: %d отверстий D%s мм (готовое), металлизированные, файл %s_PTH.drl.\n"
                          "Две группы 3 x 3 под площадками земли SMA, шаг 1,6 мм;\n"
                          "соединяют площадки Top с землёй Bot.\n"
                          "Медь вокруг отверстий сплошная на обоих слоях (без вырезов).\n\n"
                          "Нижний слой (Bot): правое плечо Вивальди и земля микрополоски - одним контуром.\n"
                          "У торца разъёма - полоса земли 40,00 x 5,38 мм (под ножки SMA снизу), далее земля\n"
                          "сужается к точке пересечения плеч (y = 45,38, ширина %s) и переходит в плечо.\n"
                          "Плечи Top и Bot зеркальны относительно оси платы (x = 0).\n"
                          "Медь у торца разъёма выходит на кромку, у остальных кромок отступ 0,495-0,50 мм.\n"
                          "Допуск травления ±0,05 мм; толщина платы %s ± 10 %%.")
             % (len(VIAS), mm(pg.VIA_D, 1), BOARD, mm(WMIN_BOT[0]), mm(T_TOT, 1)), fontsize=8.5, va="top", linespacing=1.55)
    pdf.savefig(fig); snap(fig); plt.close(fig)

    # ---------------- лист 4: контрольные сечения профиля
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Контрольные сечения меди (профиль раскрыва Вивальди)", 4)
    ax = fig.add_axes([0.02, 0.05, 0.40, 0.87])
    draw_board(ax, bot="fill", vias=False, alpha_top=0.85)
    YS = [5.0, 20.0, 35.0, 45.38, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 140.0, 150.0, 160.0, 168.0]
    for y in YS:
        ax.plot([X0 - 2, X1 + 2], [y, y], "-", color="#555555", lw=0.35, zorder=7)
        ax.text(X1 + 3, y, mm(y, 2), fontsize=6.5, va="center", ha="left")
    ax.set_xlim(-60, 64); ax.set_ylim(-12, 186); ax.set_aspect("equal"); ax.axis("off")
    ax.text(X1 + 3, 176, "y, мм", fontsize=7, ha="left")
    rows = [["y", "Top: медь по x (от ... до)", "Bot: медь по x (от ... до)"]]
    for y in YS:
        st = "; ".join("%s ... %s" % (mm(a), mm(b)) for a, b in pg.spans(TOPP, y))
        sb = "; ".join("%s ... %s" % (mm(a), mm(b)) for a, b in pg.spans(BOTP, y))
        rows.append([mm(y, 2), st, sb])
    at_ = fig.add_axes([0.45, 0.20, 0.52, 0.70]); at_.axis("off")
    tb = at_.table(cellText=rows[1:], colLabels=rows[0], loc="upper center", cellLoc="center", colWidths=[0.12, 0.44, 0.44])
    tb.auto_set_font_size(False); tb.set_fontsize(7.5); tb.scale(1, 1.32)
    at_.set_title("Сечения y = const: интервалы меди (координаты модели, мм)", fontsize=9)
    fig.text(0.45, 0.17, ("Кромки плеч в исходных DXF_corr - ломаная из отрезков 0,2-1,9 мм (дуг нет);\n"
                          "Gerber, DXF чертежа и модель CST - та же ломаная без изменений.\n"
                          "Таблица - для контроля изготовленной платы (допуск ±0,1 мм). Плечи зеркальны: x_Bot = -x_Top.\n"
                          "Узкие места: микрополоска %s мм у торца; земля Bot %s мм при y = 45,38.\n"
                          "На рисунке (вид сверху): медь Top - оранжевая, медь Bot - синяя."
                          ) % (mm(WMIN_TOP), mm(WMIN_BOT[0])), fontsize=8.5, va="top", linespacing=1.55)
    pdf.savefig(fig); snap(fig); plt.close(fig)

# DXF чертежа: слои TOP, BOTTOM, OUTLINE, HOLES; кромки - та же ломаная, что в DXF_corr (дуг в контурах меди нет), координаты модели
doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
for n, col in (("OUTLINE", 7), ("TOP", 1), ("BOTTOM", 5), ("HOLES", 6)):
    doc.layers.add(n, color=col)
msp = doc.modelspace()
msp.add_lwpolyline(G["outline"], close=True, dxfattribs={"layer": "OUTLINE"})
for key, lay in (("top", "TOP"), ("bot", "BOTTOM")):
    for s in G[key]["segs"]:
        msp.add_lwpolyline([(x, y, 0, 0, b) for (x, y), b in zip(s.pts, s.bul)], format="xyseb", close=True,
                           dxfattribs={"layer": lay})
for x, y, dd in VIAS:
    msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "HOLES"})
doc.saveas(d_d / ("%s.dxf" % BOARD))

# ================================================================== графики
B2s = lambda b: "%s-%s ГГц" % (ghz(b[0]), ghz(b[1])) if b else "нет"
fig, axs = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw=dict(width_ratios=[1.6, 1]))
for a, (xl, yl) in zip(axs, (((1.4, 3.4), (1, 4)), ((2.15, 2.65), (1, 1.6)))):
    a.axvspan(*BAND, color="#dddddd", lw=0, label="рабочая полоса %s-%s ГГц" % (mm(BAND[0], 1), mm(BAND[1], 1)))
    a.plot(fm, vm, lw=1.2, color="#d35400", label="измерение (образец, 17.09.2026)")
    a.plot(fs, vs, lw=2.0, color="#2a6fdb", label="расчёт CST 2026 (модель разработчика)")
    a.plot(fo, vo, lw=1.6, ls=":", color="k", label="расчёт разработчика CST 2020 (2,3-2,5 ГГц)")
    a.axhline(2.0, color="#c0392b", ls="--", lw=1); a.axhline(1.5, color="#c0392b", ls=":", lw=1)
    a.set_xlim(*xl); a.set_ylim(*yl); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("КСВН")
axs[0].text(1.42, 2.04, "КСВН 2", color="#c0392b", ha="left", va="bottom", fontsize=8)
axs[0].text(1.42, 1.54, "КСВН 1,5", color="#c0392b", ha="left", va="bottom", fontsize=8)
axs[0].legend(fontsize=8.5, loc="upper center")
axs[0].set_title("КСВН ≤ 2: расчёт %s, измерение %s" % (B2s(CB2), B2s(MB2)), fontsize=10)
axs[1].set_title("Рабочая полоса: макс. КСВН расчёт %s, измерение %s" % (mm(CVB[0]), mm(MVB[0])), fontsize=10)
fig.suptitle("Вивальди 2,4 ГГц: расчёт и измерение КСВН (КСВН ≤ 1,5: расчёт %s, измерение %s)" % (B2s(CB15), B2s(MB15)))
fig.tight_layout(); fig.savefig(d_r / "КСВН_расчёт_измерение.png", dpi=120); plt.close(fig)

fz = np.array(FF)
gax = np.array([FFD[f]["axis"] for f in FF]); gmx = np.array([FFD[f]["gmax"] for f in FF])
dmx = np.array([FFD[f]["dmax"] for f in FF])
fig, axs = plt.subplots(1, 2, figsize=(14, 5.5))
a = axs[0]
a.axvspan(*BAND, color="#dddddd", lw=0)
a.plot(fe, 100 * erad, "o-", color="#2f9e44", lw=1.6, ms=5, label="излучательный")
a.plot(fe, 100 * etot, "s-", color="#2a6fdb", lw=1.8, ms=5, label="полный (с рассогласованием)")
a.set_ylim(40, 100); a.set_xlim(1.35, 3.45); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц (точки - мониторы дальнего поля)")
a.set_ylabel("%"); a.legend(fontsize=9, loc="lower center")
e24 = eff(2.4)
a.set_title("КПД (расчёт): 2,4 ГГц - излучательный %d %%, полный %d %%" % (round(100 * e24[0]), round(100 * e24[1])), fontsize=10)
a = axs[1]
a.axvspan(*BAND, color="#dddddd", lw=0)
a.plot(fz, dmx, "^-", color="#7f8c8d", lw=1.2, ms=4, label="КНД, макс.")
a.plot(fz, gmx, "o-", color="#c0392b", lw=1.6, ms=5, label="реализованное усиление, макс.")
a.plot(fz, gax, "s-", color="#2a6fdb", lw=1.8, ms=5, label="реализованное усиление по оси (+y)")
a.set_xlim(1.35, 3.45); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("дБи"); a.legend(fontsize=9, loc="upper left")
a.set_ylim(min(-2, np.floor(gax.min()) - 1), np.ceil(dmx.max()) + 1)
a.set_title("Усиление (расчёт): 2,4 ГГц - по оси %s дБи, макс. %s дБи" % (mm(FFD[2.4]["axis"], 1), mm(FFD[2.4]["gmax"], 1)), fontsize=10)
fig.suptitle("Вивальди 2,4 ГГц: КПД и усиление по частоте (CST 2026, FR4 eps 4,3, tg 0,025, медь 35 мкм)")
fig.tight_layout(); fig.savefig(d_r / "КПД_усиление.png", dpi=120); plt.close(fig)

COLS = {2.3: "#7aa6e8", 2.4: "#c0392b", 2.5: "#123f8a"}
fig, axs = plt.subplots(1, 2, figsize=(13, 7), subplot_kw=dict(projection="polar"))
for a, (fun, ttl) in zip(axs, ((ring_E, "E-плоскость (плоскость платы)\nвид сверху: 0° - ось (к раскрыву), 90° - вправо (+x)"),
                              (ring_H, "H-плоскость (перпендикулярно плате)\n0° - ось, к раскрыву; 90° - нормаль со стороны Top"))):
    for f in FC:
        p, g = fun(f)
        a.plot(np.radians(np.r_[p, p[0] + 360]), np.r_[g, g[0]], lw=2.0 if f == 2.4 else 1.3, color=COLS[f],
               label="%s ГГц" % mm(f, 1))
    a.set_theta_zero_location("N"); a.set_theta_direction(-1)
    a.set_ylim(-25, 8); a.set_yticks([-20, -15, -10, -5, 0, 5]); a.set_title(ttl, fontsize=9.5, pad=16)
    # подписи колец убраны с поля графика (иначе их пересекают кривые) - шкала дана текстом, кольцо 0 дБи выделено
    a.set_yticklabels([])
    tt = np.linspace(0, 2 * np.pi, 361); a.plot(tt, np.zeros_like(tt), color="k", lw=0.8, ls="--")
    a.tick_params(labelsize=8)
h_, l_ = axs[0].get_legend_handles_labels(); fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=10)
f4 = FFD[2.4]
fig.suptitle("ДН, реализованное усиление, дБи (расчёт). 2,4 ГГц: по оси %s дБи, ширина -3 дБ: E %d°, H %d°, назад %s дБи\n"
             "Кольца: -20, -15, -10, -5, 0 (пунктир), +5 дБи; центр -25 дБи, край +8 дБи"
             % (mm(f4["axis"], 1), round(f4["bwE"]), round(f4["bwH"]), mm(f4["back"], 1)), fontsize=11)
fig.tight_layout(rect=(0, 0.05, 1, 0.93)); fig.savefig(d_r / "ДН_E_H.png", dpi=120); plt.close(fig)
# ДН по всей полосе измерения: E/H в декартовых координатах
fig, axs = plt.subplots(1, 2, figsize=(14, 5.5))
for a, (fun, ttl) in zip(axs, ((ring_E, "E-плоскость (плоскость платы)"), (ring_H, "H-плоскость (перпендикулярно плате)"))):
    for f, c in zip((2.0, 2.4, 2.9), ("#2f9e44", "#c0392b", "#8e44ad")):
        p, g = fun(f); a.plot(p, g, lw=1.8 if f == 2.4 else 1.3, color=c, label="%s ГГц" % mm(f, 1))
    a.set_xlim(-180, 180); a.set_xticks(range(-180, 181, 30)); a.set_ylim(-25, 8); a.grid(alpha=0.3)
    a.set_xlabel("угол от оси платы (0° - к раскрыву), °"); a.set_ylabel("дБи"); a.set_title(ttl, fontsize=10); a.legend(fontsize=9, loc="lower center", ncol=3)
fig.suptitle("ДН у краёв измеренной полосы КСВН ≤ 1,5 (2,06-2,94 ГГц): 2,0 и 2,9 ГГц, и в центре (2,4 ГГц), реализованное усиление (расчёт)")
fig.tight_layout(); fig.savefig(d_r / "ДН_широкая_полоса.png", dpi=120); plt.close(fig)

if TOL:
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.8), gridspec_kw=dict(width_ratios=[1.6, 1]))
    for a, (xl, yl) in zip(axs, (((1.4, 3.4), (1, 4)), ((2.15, 2.65), (1, 1.6)))):
        a.axvspan(*BAND, color="#dddddd", lw=0)
        a.plot(fs, vs, lw=2.4, color="k", label="номинал (КСВН в полосе ≤ %s)" % mm(CVB[0]))
        for t in TOL:
            a.plot(t["f"], t["v"], lw=1.2, label="%s (≤ %s)" % (t["lab"], mm(t["vb"][0])))
        a.plot(fm, vm, lw=1.0, color="#d35400", alpha=0.6, label="измерение (≤ %s)" % mm(MVB[0]))
        a.axhline(2.0, color="#c0392b", ls="--", lw=1); a.axhline(1.5, color="#c0392b", ls=":", lw=1)
        a.set_xlim(*xl); a.set_ylim(*yl); a.grid(alpha=0.3); a.set_xlabel("частота, ГГц"); a.set_ylabel("КСВН")
    axs[0].legend(fontsize=8, loc="upper center"); axs[0].set_title("КСВН: разброс FR4, толщины, проверка сетки", fontsize=10)
    axs[1].set_title("Рабочая полоса 2,3-2,5 ГГц (в скобках - макс. КСВН в ней)", fontsize=10)
    fig.tight_layout(); fig.savefig(d_r / "Допуски.png", dpi=120); plt.close(fig)

img = RUN / "img"                      # снимки окна CST (extract.py img=1), обрезка до платы
views = [(img / "model_persp.png", "Модель CST: плата FR4, медь (жёлтая), порт (красный)", (690, 180, 1120, 900)),
         (img / "model_top.png", "Вид со стороны Top (+z)", (650, 150, 1150, 960)),
         (img / "model_bottom.png", "Вид со стороны Bot (-z, зеркально)", (650, 150, 1150, 960))]
if all(p.exists() for p, _, _ in views):
    fig, axs = plt.subplots(1, 3, figsize=(15, 8.5))
    for a, (p, ttl, (c0, r0, c1, r1)) in zip(axs, views):
        a.imshow(plt.imread(p)[r0:r1, c0:c1]); a.axis("off"); a.set_title(ttl, fontsize=11)
    fig.suptitle("Модель CST %s (импорт DXF_corr; разъём не моделировался, порт на торце платы)" % NAME)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(d_r / "Модель_CST.png", dpi=100); plt.close(fig)
# 3D ДН по сетке 5° (реализованное усиление), плата - в плоскости XY, ось излучения +y
from matplotlib import cm
from matplotlib.colors import Normalize
fig = plt.figure(figsize=(18, 7.2))
pgd = D["pts_grid"]; TH = np.unique(pgd[:, 0]); PH = np.unique(pgd[:, 1])
norm = Normalize(-20, 5)
for i, f in enumerate(FC):
    a = fig.add_axes([0.01 + 0.30 * i, 0.04, 0.30, 0.84], projection="3d")
    Gd = D["rg_grid_" + ff_key(f)].reshape(len(TH), len(PH))
    Gd = np.c_[Gd, Gd[:, :1]]; ph = np.radians(np.r_[PH, 360.0]); th = np.radians(TH)
    T_, P_ = np.meshgrid(th, ph, indexing="ij")
    r = np.maximum(Gd + 20, 0)
    a.plot_surface(r * np.sin(T_) * np.cos(P_), r * np.sin(T_) * np.sin(P_), r * np.cos(T_), facecolors=cm.jet(norm(Gd)),
                   rstride=1, cstride=1, linewidth=0.15, edgecolor="#555555", alpha=0.8, shade=False)
    for v, lab in (((32, 0, 0), "x"), ((0, 32, 0), "y (к раскрыву)"), ((0, 0, 30), "z (нормаль, Top)")):
        a.plot([0, v[0]], [0, v[1]], [0, v[2]], color="k", lw=1.8)
        a.text(v[0] * 1.06, v[1] * 1.06, v[2] * 1.06, lab, fontsize=9)
    a.set_xlim(-24, 24); a.set_ylim(-24, 24); a.set_zlim(-24, 24); a.set_box_aspect((1, 1, 1))
    a.set_axis_off(); a.view_init(elev=24, azim=-50)
    a.set_title("%s ГГц: макс. %s дБи" % (mm(f, 1), mm(FFD[f]["gmax"], 1)), fontsize=11)
cax = fig.add_axes([0.925, 0.2, 0.012, 0.55])
sm = cm.ScalarMappable(norm=norm, cmap="jet"); sm.set_array([])
fig.colorbar(sm, cax=cax, label="реализованное усиление, дБи")
fig.suptitle("3D ДН (расчёт CST 2026), радиус = G + 20 дБ. Плата в плоскости XY, разъём при y < 0, раскрыв - по +y")
fig.savefig(d_r / "ДН_3D.png", dpi=100); plt.close(fig)
dm = d_r / "Измерения_17.09.2026"; dm.mkdir()
for p in (ROOT / "in" / "meas").iterdir():
    shutil.copy2(p, dm / p.name)
(dm / "README.txt").write_text(
    "Измерение образца антенны, векторный анализатор Планар S50444 (N23301048), 17.09.2026.\n"
    "2.4ГГц.s1p   - S11 (дБ/угол), 1,4-3,4 ГГц, 4001 точка, 50 Ом (основа сравнения с расчётом).\n"
    "Trace01.csv  - тот же диапазон в формате КСВН (совпадает с s1p до 0,03 по КСВН - разные моменты записи).\n"
    "КСВ.png, КСВ2.png, КСВ3.png - снимки экрана 1,4-3,4 ГГц (КСВ3 - маркеры границ КСВН 1,5: 2,059 и 2,937 ГГц).\n"
    "1.png, 2.png, 3.png - снимки экрана 1,8-5,8 ГГц (три записи, данных в цифре нет).\n", encoding="utf-8")


# ================================================================== паспорт
def pct(x):
    return "%d" % round(100 * x)


def rng(vals, n=1):
    a, b = mm(min(vals), n), mm(max(vals), n)
    return a if a == b else "%s...%s" % (a, b)


def peak(fx, vx, a, b):
    m = (fx >= a) & (fx <= b); i = np.argmax(vx[m]); return float(fx[m][i]), float(vx[m][i])


fb = {f: FFD[f]["axis"] - FFD[f]["back"] for f in FFD}
Eb = [eff(f) for f in FC]
WB = [f for f in FF if 2.0 - 1e-9 <= f <= 2.9 + 1e-9]
# участок от 1,9 ГГц, где максимум ДН у оси (отклонение <= 15° в обеих плоскостях)
WA = []
for f in FF:
    if f < 1.9 - 1e-9:
        continue
    if abs(FFD[f]["pkE"]) <= 15 and abs(FFD[f]["pkH"]) <= 15:
        WA.append(f)
    else:
        break
SQ = [f for f in FF if WA[-1] + 1e-9 < f <= 3.0 + 1e-9]
CPK, MPK = peak(fs, vs, 2.85, 3.3), peak(fm, vm, 2.85, 3.3)
C_LO, M_LO = band_max(fs, vs, (1.6, 1.9)), band_max(fm, vm, (1.6, 1.9))
C_21, M_21 = band_max(fs, vs, (2.0, 2.2)), band_max(fm, vm, (2.0, 2.2))
k_ = int(round(0.1 / (fm[1] - fm[0])))                                  # окно 100 МГц
sm_ = np.convolve(vm, np.ones(k_) / k_, mode="same")
mr = (fm >= 2.0) & (fm <= 2.9)
RIP = float(np.max(np.abs(vm - sm_)[mr]))
CB15ALL = bands(fs, vs, 1.5)
M2ALL = bands(fm, vm, 2.0)
CB2ALL = bands(fs, vs, 2.0)
i24 = I_FE[2.4]
PD, PM, PA = D["pdiel"].real, D["pmet"].real, D["pacc"].real
fpd = D["f_pdiel"]; j24 = int(np.argmin(abs(fpd - 2.4)))
LOSS_D, LOSS_M = PD[j24] / PA[j24], PM[j24] / PA[j24]
pe24, ge24 = ring_E(2.4); iE = int(np.argmax(ge24))
_dn = np.loadtxt(ROOT / "in" / "VivaldiDN.txt", skiprows=2)
DN_MAX, DN_AZ = float(_dn[:, 2].max()), float(_dn[np.argmax(_dn[:, 2]), 0])
DN_MEAN = float(np.sum(10 ** (_dn[:, 2] / 10) * np.cos(np.radians(_dn[:, 1]))) / np.sum(np.cos(np.radians(_dn[:, 1]))))
TOLV = [t["vb"][0] for t in TOL if t["tag"] != "tol_fine"]
H143 = [t for t in TOL if t["tag"] == "tol_h143"]
tol_lines = ""
for t in TOL:
    if t["tag"] == "tol_fine":
        continue
    pk_ = peak(t["f"], t["v"], 2.85, 3.3)
    tol_lines += ("   %-26s КСВН в 2,3-2,5 ГГц <= %s; КСВН <= 1,5: %s; пик выше полосы %s на %s ГГц\n"
                  % (t["lab"], mm(t["vb"][0]), B2s(t["b15"]), mm(pk_[1]), ghz(pk_[0], 2)))
fine = [t for t in TOL if t["tag"] == "tol_fine"]
fine_line = ("   Проверка сходимости (адаптация сетки до dS 0,01, мин. 4 прохода, 178 тыс. тетраэдров против 84 тыс.):\n"
             "   КСВН в 2,3-2,5 ГГц <= %s (номинал %s), КСВН <= 1,5: %s - расчёт сошёлся.\n"
             % (mm(fine[0]["vb"][0]), mm(CVB[0]), B2s(fine[0]["b15"]))) if fine else ""
segs15 = "; ".join("%s-%s ГГц" % (ghz(a), ghz(b)) for a, b, _, _ in CB15ALL)
segs2 = "; ".join("%s-%s ГГц%s" % (ghz(a), ghz(b), " (до конца расчёта)" if e2 else "") for a, b, _, e2 in CB2ALL)
THK_P = THK_NOTE.strip().replace(chr(10), chr(10) + "   ")
PASS = f"""АНТЕННА ВИВАЛЬДИ 2,4 ГГц (АНТИПОДНАЯ, ПЕЧАТНАЯ), ОДНА ПЛАТА FR4 {mm(BW, 0)} x {mm(BL)} x {mm(T_TOT, 1)} мм, ТОРЦЕВОЙ SMA
Исходные данные: проект CST 2020 разработчика (Vivaldi_freq, 08.12.2022; модель - импорт DXF), исправленные DXF
(DXF_corr), измерение КСВН образца (Планар S50444, 17.09.2026). Повторный расчёт: CST Studio Suite 2026, 05.10.2026
(та же модель, Frequency Domain, тетраэдры с адаптацией; диапазон расширен до 1,4-3,4 ГГц, как у измерения).
Рабочая полоса - 2,3-2,5 ГГц (диапазон расчёта в проекте разработчика; отдельного ТЗ в исходных данных нет).

1. ХАРАКТЕРИСТИКИ
 1.1 ИЗМЕРЕНИЕ (образец; файл 2.4ГГц.s1p, 1,4-3,4 ГГц, 4001 точка)
   Полоса по КСВН <= 2             {B2s(MB2)} (ширина {round((MB2[1] - MB2[0]) * 1000)} МГц)
   Полоса по КСВН <= 1,5           {B2s(MB15)} (ширина {round((MB15[1] - MB15[0]) * 1000)} МГц)
   КСВН в рабочей полосе 2,3-2,5   {mm(MVB[1])}...{mm(MVB[0])} (2,3 / 2,4 / 2,5 ГГц: {' / '.join(mm(float(np.interp(f, fm, vm))) for f in FC)})
   Минимум КСВН                    {mm(MJ['vmin'])} на {ghz(MJ['fvmin'])} ГГц
   Выше полосы                     пик КСВН {mm(MPK[1])} на {ghz(MPK[0], 2)} ГГц; КСВН > 2 в {ghz(MB2[1], 2)}-{ghz(M2ALL[1][0], 2) if len(M2ALL) > 1 else '-'} ГГц
   Ниже полосы                     КСВН > 2 ниже {ghz(MB2[0], 2)} ГГц ({mm(M_LO[1])}...{mm(M_LO[0])} в 1,6-1,9 ГГц)
   Снимки 1,8-5,8 ГГц (1.png-3.png - три другие записи 10:30-10:31, цифровых данных нет; оцифровка кривой с экрана):
   в 3,0-3,3 ГГц КСВН выше 1,9 (за шкалой), 3,4-3,6 ГГц - 1,65...1,9, в 3,7-5,8 ГГц - 1,1...1,7.
   В рабочей полосе 2,3-2,5 ГГц эти записи дают 1,07...1,21 (s1p - 1,13...1,20): разброс между записями
   около ±0,05 по КСВН (вероятно, положение кабеля/окружения); все записи ниже 1,25.
 1.2 РАСЧЁТ (CST 2026; FR4 eps {mm(EPS, 1)}, tg {mm(TAND, 3)}, диэлектрик {mm(H_DIEL)} мм, медь 35 мкм с потерями)
   Полоса по КСВН <= 2             {segs2}
   Полоса по КСВН <= 1,5           {segs15} (между ними КСВН до {mm(C_21[0])})
   КСВН в рабочей полосе 2,3-2,5   {mm(CVB[1])}...{mm(CVB[0])} (2,3 / 2,4 / 2,5 ГГц: {' / '.join(mm(float(np.interp(f, fs, vs))) for f in FC)})
   КПД излучательный 2,3/2,4/2,5   {' / '.join(pct(e[0]) for e in Eb)} % (на 2,4 ГГц потери: в FR4 {pct(LOSS_D)} %, в меди {pct(LOSS_M)} % принятой мощности)
   КПД полный (с рассогласованием) {' / '.join(pct(e[1]) for e in Eb)} %
   Усиление реализованное по оси   {' / '.join(mm(FFD[f]['axis'], 1) for f in FC)} дБи (2,3 / 2,4 / 2,5 ГГц); максимум {rng([FFD[f]['gmax'] for f in FC])} дБи
   КНД макс.                       {rng([FFD[f]['dmax'] for f in FC])} дБи
   Ширина ДН по -3 дБ (2,4 ГГц)    E-плоскость (плоскость платы) {round(FFD[2.4]['bwE'])}°, H-плоскость (поперёк платы) {round(FFD[2.4]['bwH'])}°
   Отношение вперёд/назад          {rng([fb[f] for f in FC])} дБ (2,3-2,5 ГГц)
   По частоте (КПД_усиление.png)   {mm(WA[0], 1)}-{mm(WA[-1], 1)} ГГц: максимум ДН у оси (до {mm(max(abs(FFD[f]['pkE']) for f in WA), 0)}°), усиление по оси
                                   {rng([FFD[f]['axis'] for f in WA])} дБи, КПД полный {pct(min(eff(f)[1] for f in WA))}-{pct(max(eff(f)[1] for f in WA))} %. Выше {mm(WA[-1], 1)} ГГц луч
                                   в плоскости платы уходит от оси ({', '.join('%s ГГц - %s°' % (mm(f, 1), mm(abs(FFD[f]['pkE']), 0)) for f in SQ)}),
                                   усиление по оси падает до {mm(min(FFD[f]['axis'] for f in SQ), 1)} дБи: широкая полоса согласования образца
                                   (до {ghz(MB15[1], 2)} ГГц) по ДН пригодна примерно до {mm(WA[-1], 1)} ГГц
   Направление максимума           вдоль платы, от разъёма к раскрыву (торцевое излучение); на 2,4 ГГц максимум
                                   в плоскости платы на {mm(abs(pe24[iE]), 0)}° от оси
   Поляризация                     линейная, вектор E в плоскости платы, поперёк её оси
   Входное сопротивление           50 Ом, разъём SMA-розетка торцевая (edge mount)
   Габарит                         {mm(BW)} x {mm(BL)} x {mm(T_TOT, 1)} мм (+ разъём SMA на торце)
 1.3 РАСЧЁТ И ИЗМЕРЕНИЕ (04_Характеристики/КСВН_расчёт_измерение.png)
   Рабочая полоса 2,3-2,5 ГГц: расчёт {mm(CVB[1])}...{mm(CVB[0])}, измерение {mm(MVB[1])}...{mm(MVB[0])} - обе кривые с запасом ниже 1,5.
   Общий вид кривых одинаков: согласование ~2-3 ГГц и провал согласования выше 3 ГГц. Расхождения:
   - пик выше полосы: расчёт {mm(CPK[1])} на {ghz(CPK[0], 2)} ГГц, измерение {mm(MPK[1])} на {ghz(MPK[0], 2)} ГГц;
   - нижняя граница КСВН <= 2: расчёт {ghz(CB2[0], 2)}, измерение {ghz(MB2[0], 2)} ГГц; в 1,6-1,9 ГГц расчёт {mm(C_LO[1])}...{mm(C_LO[0])},
     измерение {mm(M_LO[1])}...{mm(M_LO[0])};
   - в 2,0-2,2 ГГц расчёт до {mm(C_21[0])}, измерение до {mm(M_21[0])}; непрерывная полоса КСВН <= 1,5: образец {B2s(MB15)},
     расчёт {B2s(CB15)} (в расчёте ниже есть ещё участок {ghz(CB15ALL[0][0], 2)}-{ghz(CB15ALL[0][1], 2)} ГГц);
   - на измерении мелкая рябь ±{mm(RIP, 2)} по КСВН.
   Возможные причины: разъём SMA, пайка и кабель в модели не учтены (порт - волноводный на торце платы);
   eps, tg и толщина реального FR4 образца неизвестны (модель: 4,3 / 0,025 / 1,93 мм) - в расчёте с FR4 1,43 мм
   пик выше полосы сдвигается на {ghz(peak(H143[0]['f'], H143[0]['v'], 2.85, 3.3)[0], 2) if H143 else '-'} ГГц, ближе к измерению; рябь - вероятно, переотражения в тракте
   или от окружения (условия измерения неизвестны). КПД, усиление и ДН - только расчёт: ДН образца не измерялась.
   Расчёт разработчика (CST 2020, только 2,3-2,5 ГГц): КСВН {mm(OVB[1])}...{mm(OVB[0])}, КПД излуч. на 2,4 ГГц {pct(ORIG['erad'][0].real)} %;
   его экспорт ДН 2,4 ГГц (VivaldiDN.txt) - макс. {mm(DN_MAX, 2)} дБи на {mm(abs(DN_AZ), 0)}° от оси в плоскости платы
   (в сторону -x, как и в повторном расчёте), усреднённое по сфере реализованное усиление {mm(DN_MEAN, 2)}
   (т.е. полный КПД около {pct(DN_MEAN)} %). Повторный расчёт CST 2026: КСВН {mm(CVB[1])}...{mm(CVB[0])}, КПД излуч. {pct(e24[0])} %, макс. {mm(float(ge24.max()), 2)} дБи на
   {mm(abs(pe24[iE]), 0)}° - близко (разница {mm(DN_MAX - float(ge24.max()), 1)} дБ, вероятно, от сетки: адаптация теперь на 3,4 ГГц, 84 тыс. тетраэдров
   против 39 тыс. у разработчика; проверка сходимости - п.2).
   Папка python\\ разработчика (main.py, AntennaRP.py, Signal.py, data\\RP.txt, RP45deg.txt) - модель двухантенного
   фазового пеленгатора по расчётной ДН из CST (Abs(Grlz), Cross/Copol по Az/El), а не обработка измерений ДН;
   RP*.txt - экспорт ДН другого варианта антенны (макс. 5,5 дБи), в пакет не включены.

2. ДОПУСКИ (расчёт; 04_Характеристики/Допуски.png)
{tol_lines}{fine_line}   Вывод: в рабочей полосе 2,3-2,5 ГГц КСВН <= {mm(max(TOLV + [CVB[0]]))} во всех вариантах (eps FR4 4,2-4,6, плата 1,5 мм вместо 2,0) -
   полоса в середине широкой полосы Вивальди; края полосы и пик выше 3 ГГц смещаются заметнее.

3. СОСТАВ И СБОРКА
   Плата FR4 Tg135 {mm(T_TOT, 1)} мм, 2 слоя, металлизация отверстий, БЕЗ маски (Gerber: 01_Gerber_Rezonit, чертежи: 03_Чертежи).
   SMA-розетка торцевая (edge mount) 50 Ом под плату {mm(T_TOT, 1)} мм - 1 шт. Центральный контакт - на микрополоску сверху у торца
   (ширина 2,40 мм); ножки земли сверху - на 2 площадки 5,00 x 5,38 мм (в каждой 9 металлизированных переходов D1,0
   на землю снизу), ножки снизу - на землю нижнего слоя. Конкретный тип разъёма в исходных данных не указан
   (в модели разъём не учтён). Требования к разъёму (покупной):
   - SMA-розетка (jack, female) торцевая (end launch / edge mount), 50 Ом, КСВН разъёма не хуже 1,2 до 3,5 ГГц;
   - под толщину платы {mm(T_TOT, 1)} мм (зазор между верхними и нижними лапками 2,0 мм; для запасной платы 1,5 мм -
     разъём под 1,5-1,6 мм);
   - центральный контакт плоский, ширина не более 2,4 мм (микрополоска у торца 2,40 мм, зазор до площадок 1,10 мм);
   - лапки земли: 2 сверху на площадки x = ±2,30...±7,30 мм, y = 0...5,38 мм (внутренний разнос лапок не менее
     4,6 мм, наружный не более 14,6 мм, длина лапки не более 5,4 мм) и 2 снизу - на сплошную землю (полоса 40 x 5,38 мм);
   - перед заказом плат сверить посадочное место выбранного разъёма с листом 2 чертежей (узел А).
   Установка: максимум излучения - вдоль платы от разъёма к раскрыву; поляризация - в плоскости платы. Металл перед
   раскрывом и в плоскости платы - не ближе 12-25 см (1-2 длины волны). Кожух - только диэлектрический, после
   установки проверить КСВН.

4. ПОДГОНКА
   Не требуется: измеренный КСВН в 2,3-2,5 ГГц {mm(MVB[1])}...{mm(MVB[0])} - с запасом до 1,5 (п.1.1); допуски FR4 и толщины в рабочей
   полосе влияют слабо (п.2). Расширение полосы вниз (< 2 ГГц) - только увеличением платы (раскрыва), новая разработка.
   Первый заказ - 3-5 плат: измерить КСВН и сравнить с 04_Характеристики/КСВН_расчёт_измерение.png.

5. ЗАКАЗ В РЕЗОНИТЕ
   FR4 Tg135 {mm(T_TOT, 1)} мм (как у образца и в модели), 2 слоя, металлизация отверстий, фольга 35 мкм,
   без маски, без маркировки, HASL или иммерсионное золото. Минимальный зазор {mm(GAP_TOP, 3)} мм, дорожка {mm(WMIN_TOP)} мм,
   отверстия D1,0 металлиз. - {len(VIAS)} шт.
   {THK_P}
   Медь у торца разъёма (Y=0) выходит на кромку НАМЕРЕННО (торцевой SMA; так у образца и в модели) - исключение из
   правила отступа 0,25-0,3 мм; указать при заказе «медь до края на торце Y=0». Остальные кромки - отступ 0,5 мм.
   Подробно - 01_Gerber_Rezonit/ЗАКАЗ_README.txt.

6. ФАЙЛЫ
   01_Gerber_Rezonit   - RS-274X + Excellon (ЗАКАЗ_README.txt, README в папке платы {BOARD}, preview.png)
   02_CST              - проект CST 2026 с результатами ({NAME}.cst + папка): S11 1,4-3,4 ГГц, КПД и ДН 1,4...3,4 ГГц шаг 0,1;
                         DXF\\ (KeepOut, Top, Bottom - исходные DXF_corr, из них строится модель); README.txt;
                         Сверка_DXF_модель.txt; {NAME}_build_CST2024.bas - макрос для CST 2024: полная история модели
                         ({n_hist} пунктов) и параметры h_diel, h; новый проект сохранить в 02_CST, затем Macros -> Run VBA.
                         Внимание: история выбирает грани/рёбра DXF-тел по номерам (переходы, потенциалы порта) -
                         в CST 2026 проверено; в конце макрос сам сверяет число тел (23) и переходов (18), подробно -
                         02_CST/README.txt. Файлы SolCoef*.scf удалены для объёма; проверено: проект открывается,
                         S11, КПД и ДН считываются без пересчёта
   03_Чертежи          - PDF (4 листа: общий вид и разрез у разъёма, верхний слой, нижний слой и сверловка, контрольные
                         сечения профиля) и {BOARD}.dxf (слои TOP, BOTTOM, OUTLINE, HOLES; координаты модели)
   04_Характеристики   - КСВН расчёт/измерение, КПД и усиление по частоте, ДН E/H (2,3/2,4/2,5 ГГц и 2,0/2,4/2,9 ГГц),
                         3D ДН, допуски, модель CST; Измерения_17.09.2026 - исходные файлы измерения (s1p, csv, снимки)
   Геометрия Gerber/чертежей - из DXF_corr (те же файлы, что импортированы в модель CST): габариты всех тел модели
   совпадают с DXF, площади меди - до 0,03 % (Сверка_DXF_модель.txt). Кромки плеч в DXF_corr - ломаная из отрезков
   0,2-1,9 мм (дуг нет); Gerber, DXF чертежа и модель CST используют её без изменений. Дуги в DXF_corr - только
   окружности переходов D1,0 (в DXF чертежа - окружности слоя HOLES, в Gerber - файл сверловки).

ДОПУЩЕНИЯ МОДЕЛИ: порт - волноводный (3 моды, возбуждение по потенциалам: микрополоска против земли) на торце платы y=0,
нормировка 50 Ом; разъём SMA, кабель и пайка не моделировались; FR4 - eps 4,3, tg 0,025 (на 10 ГГц, постоянный),
медь - отожжённая 5,8e7 См/м, 35 мкм; переходы - медные цилиндры D1,0; открытые границы. Диэлектрик 1,93 мм.
"""
(OUT / "ПАСПОРТ.txt").write_text(PASS, encoding="utf-8")

# ================================================================== zip
if QUICK:
    print("quick:", OUT); sys.exit(0)
ZIP.parent.mkdir(parents=True, exist_ok=True)
if ZIP.exists():
    ZIP.unlink()
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            z.write(p, Path(NAME) / p.relative_to(OUT))
print("zip", ZIP, "%.1f МБ" % (ZIP.stat().st_size / 1e6))


def sync(src, dst):
    """Копия src -> dst: лишние файлы в dst удаляются, остальные перезаписываются; занятые файлы - в список."""
    busy = []
    dst.mkdir(parents=True, exist_ok=True)
    want = {p.relative_to(src) for p in src.rglob("*")}
    for p in sorted(dst.rglob("*"), key=lambda q: -len(q.parts)):
        if p.relative_to(dst) not in want:
            try:
                p.unlink() if p.is_file() else p.rmdir()
            except OSError:
                busy.append(str(p))
    for p in sorted(src.rglob("*")):
        q = dst / p.relative_to(src)
        if p.is_dir():
            q.mkdir(parents=True, exist_ok=True)
            continue
        try:
            if q.exists() and q.stat().st_size == p.stat().st_size and abs(q.stat().st_mtime - p.stat().st_mtime) < 2:
                continue
            shutil.copy2(p, q)
        except OSError:
            busy.append(str(q))
    return busy


busy = sync(OUT, DEST)
print("ok", DEST, "- занятые файлы (не обновлены):", busy if busy else "нет")
