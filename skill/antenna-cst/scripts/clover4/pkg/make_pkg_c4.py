# -*- coding: utf-8 -*-
"""Пакет «Антенны в продакшн»: четыре печатных скрещённых диполя-клевера с правой круговой поляризацией на одной плате
FR4 1,5 мм 200x200, розетка MMCX снизу в центре каждой антенны, без балуна. Семейство clover4, номера 461-479.
  01_Gerber_Rezonit  - фотошаблоны и сверловка платы + README
  02_CST             - 4 проекта CST 2026 (вся плата, по полосам) с результатами + макросы .bas для CST 2024
  03_Чертежи         - ЕСКД (СБ, плата 2 листа) + наглядный чертёж (draw_c4.py)
  04_Характеристики  - КСВН, КЭ, развязки, ДН
  ПАСПОРТ.txt
Запуск: python make_pkg_c4.py   (CST-проекты копируются как есть, макросы строятся из их истории)"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\prod\patch50")
import geom_c4 as G                                                # noqa: E402
import libpath                                                     # noqa: E402
from make_bas50 import make as make_bas                            # noqa: E402

W = G.W
NAME = "Диполь_скрещённый_клевер_RHCP_x4_MMCX_FR4_200x200_1.15-1.30_1.55-1.61_2.3-2.5_5.0-5.2ГГц"
OUT = libpath.pkg_dir(NAME)
ANT, BRD = "МГТУ.464656.461", "МГТУ.758756.462"
ANT_A = "MGTU.464656.461"
TAG = __import__("os").environ.get("C4_TAG", "mmcx2")
RES = json.load(open(W / "out_emb" / ("%s_итог.json" % TAG), encoding="utf-8"))


def f2s(v, nd=2):
    return ("%.*f" % (nd, v)).replace(".", ",")


def drop_gpu_step(bp):
    """Убрать из макроса шаг истории с ускорением на видеокарте (HardwareAcceleration)."""
    import re as _re
    L = bp.read_text(encoding="ascii").split("\r\n")
    out, blk = [], []
    for ln in L:
        if ln.strip() == 's = ""':
            blk = [ln]
            continue
        if blk:
            blk.append(ln)
            if ln.strip().startswith("AddToHistory"):
                if not any("HardwareAcceleration" in x or "gpu" in x.lower() for x in blk):
                    out += blk
                blk = []
            continue
        out.append(ln)
    n = sum(1 for x in out if x.strip().startswith("AddToHistory"))
    txt = _re.sub(r"(History List: \d+ parameters, )\d+( history steps)", lambda m: m.group(1) + str(n) + m.group(2), "\r\n".join(out))
    bp.write_bytes(txt.encode("ascii"))


def fm(v, nd=2):
    s = "%.*f" % (nd, v)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",")


# ======================================================================== 01 Gerber
def gbr_write(path, func, items, name):
    """items: [('region', pts, pol) | ('circle', x, y, d, pol)], мм от левого нижнего угла."""
    L = ["G04 %s, %s*" % (ANT_A, name), "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func, "G01*"]
    aps = {}
    for it in items:
        if it[0] == "circle" and it[3] not in aps:
            aps[it[3]] = 11 + len(aps)
    L += ["%ADD10C,0.100000*%"] + ["%%ADD%dC,%.6f*%%" % (n, d) for d, n in aps.items()]
    pol = None
    g = lambda v: "%d" % round(v * 1e6)
    for it in items:
        p = it[-1]
        if p != pol:
            L.append("%%LP%s*%%" % p)
            pol = p
        if it[0] == "region":
            pts = list(it[1])
            L += ["G36*", "X%sY%sD02*" % (g(pts[0][0]), g(pts[0][1]))]
            L += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:] + [pts[0]]]
            L.append("G37*")
        else:
            L += ["D%d*" % aps[it[3]], "X%sY%sD03*" % (g(it[1]), g(it[2]))]
    L.append("M02*")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def regions(geoms):
    """shapely -> тёмные контуры, затем светлые вырезы (вырезы только внутри своих контуров)."""
    dark, clear = [], []
    for g in geoms:
        for p in getattr(g, "geoms", [g]):
            ext = [tuple(q) for q in np.array(p.exterior.coords)[:-1]]
            dark.append(("region", ext, "D"))
            for h in p.interiors:
                clear.append(("region", [tuple(q) for q in np.array(h.coords)[:-1]], "C"))
    return dark + clear


def outline(path):
    g = lambda v: "%d" % round(v * 1e6)
    S = G.S
    pts = [(0, 0), (S, 0), (S, S), (0, S), (0, 0)]
    L = ["G04 %s, outline*" % ANT_A, "%FSLAX46Y46*%", "%MOMM*%", "%TF.FileFunction,Profile,NP*%", "%ADD10C,0.100000*%",
         "%LPD*%", "G01*", "D10*", "X%sY%sD02*" % (g(0), g(0))] + ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:]] + ["M02*"]
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def drill(path, holes, plated):
    tools = sorted({d for _, _, d in holes})
    L = ["M48", ";%s %s" % (ANT_A, "PLATED" if plated else "NON-PLATED"), "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, d) for i, d in enumerate(tools)] + ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (x, y) for x, y, dd in holes if dd == d]
    L.append("M30")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def make_gerber(gd, bd):
    gd.mkdir(parents=True)
    n = "CLOVER4"
    outline(gd / (n + "_Contour.gko"))
    gbr_write(gd / (n + "_Top.gtl"), "Copper,L1,Top", regions(bd["top"]), n)
    bot = regions(bd["bot"]) + [it for it in regions(bd["cpad"]) if it[2] == "D"]
    gbr_write(gd / (n + "_Bot.gbl"), "Copper,L2,Bot", bot, n)
    vias = [(bd["c"][k][0], bd["c"][k][1], G.VIA_D) for k in (1, 2, 3, 4)]
    drill(gd / (n + "_PTH.drl"), vias, True)
    drill(gd / (n + "_NPTH.drl"), [(x, y, G.MOUNT_D) for x, y in G.MOUNT], False)
    cs = "; ".join("%s (%s; %s)" % (G.NAMES[k], fm(bd["c"][k][0]), fm(bd["c"][k][1])) for k in (1, 2, 3, 4))
    (gd / "README.txt").write_text(
        "Плата печатная %s, 1 шт. на изделие %s (четыре антенны правой круговой поляризации).\n"
        "Файлы фотошаблонов RS-274X и сверловки Excellon, мм, координаты от левого нижнего угла, вид со стороны 1 (сверху).\n\n"
        "Материал FR4 Tg135 (Резонит), толщина 1,5 мм, фольга 35 мкм с двух сторон, без паяльной маски, без маркировки.\n"
        "Покрытие открытой меди - иммерсионное золото. Размер 200 x 200 мм, контур - %s_Contour.gko.\n"
        "Сторона 1 (Top, %s_Top.gtl): верхние лепестки, кольца задержки, полоски питания, площадки центрального контакта.\n"
        "Сторона 2 (Bot, %s_Bot.gbl): нижние лепестки, кольца, площадки земли под соединители MMCX (%s)\n"
        "с вырезом ⌀%s и площадкой центрального контакта ⌀%s в центре выреза.\n"
        "%s_PTH.drl - 4 металлизированных переходных отверстия ⌀%s (готовый) в центрах антенн: %s.\n"
        "%s_NPTH.drl - 5 неметаллизированных крепёжных отверстий ⌀%s (центр платы и середины сторон, 5 мм от края).\n\n"
        "Минимальная ширина меди %s мм (кольцо). Острые углы между лепестком, кольцом и полоской питания\n"
        "одного проводника сходятся в ноль, их допускается заливать медью. Класс точности 4.\n"
        % (BRD, ANT, n, n, n, "; ".join("%s %s" % (G.NAMES[k], G.gnd_txt(bd, k)) for k in (1, 2, 3, 4)),
           fm(2 * bd["P"][1]["ra"]), fm(G.CPAD_D), n, fm(G.VIA_D), cs, n, fm(G.MOUNT_D),
           fm(min(bd["P"][k]["wr"] for k in (1, 2, 3, 4)))),
        encoding="utf-8")


# ======================================================================== 02 CST
def make_cst(cd):
    cd.mkdir(parents=True)
    for k in (1, 2, 3, 4):
        src = W / ("clover_arr_%s_%d" % (TAG, k))
        assert src.exists(), src
        dst = "Plata_200x200_clover_x4_MMCX_band_A%d" % k
        shutil.copy2(str(src) + ".cst", cd / (dst + ".cst"))
        shutil.copytree(src, cd / dst, ignore=shutil.ignore_patterns("*.lok", "Temp", "*.dmp"))
        make_bas(src, cd / (dst + "_build_CST2024.bas"),
                 "%s: plate 200x200 with 4 RHCP clover antennas, MMCX at centre, band of antenna A%d (%d-%d MHz)"
                 % (ANT_A, k, *G.BAND[k]))
        bp = cd / (dst + "_build_CST2024.bas")
        drop_gpu_step(bp)
        bp.write_bytes(bp.read_bytes().replace(
            b"(materials, boards, patch with U-slots, feed line, pin, port, monitors, mesh, solver settings)",
            b"(materials, board, 4 clover antennas on both layers, MMCX connectors, ports, monitors, mesh, solver)"))
    (cd / "README.txt").write_text(
        "Четыре проекта CST Studio Suite 2026 - вся плата 200x200 с четырьмя антеннами, по одному на полосу:\n"
        "в проекте _A<k> возбуждается порт антенны k, остальные три порта нагружены на 50 Ом, частоты - полоса антенны k\n"
        "с запасом по краям (например 4,3...5,9 ГГц для А4). У каждой четверти платы своя проницаемость FR4 (учёт дисперсии).\n"
        "Расчёт шёл на видеокарте; шаг ускорения на видеокарте в макросы .bas не включён (на ПК без поддерживаемой\n"
        "видеокарты CST 2024 выдал бы ошибку), при необходимости включить в настройках решателя.\n"
        "Решатель временной (TD), сетка 30 шагов на волну. Порты волноводные на конце кабеля за розеткой MMCX (кабель\n"
        "уходит в открытую границу, как длинный кабель с потерями). Оси расчёта повёрнуты на 45 градусов к плате.\n"
        "Модель параметрическая, параметры с суффиксом _1.._4 относятся к антеннам А1..А4.\n\n"
        "Для CST 2024 (проекты 2026 в нём не открываются): новый пустой проект MW&RF&Optical, Home -> Macros ->\n"
        "Run VBA Macro -> *_build_CST2024.bas. Макрос строит всю модель с нуля, затем Simulation -> Start.\n", encoding="utf-8")


# ======================================================================== 04 Характеристики
def topology(path):
    """Рисунок платы в координатах от угла (как фотошаблоны), подписи антенн в свободном месте."""
    import draw_c4
    bd = G.board()
    fig, axs = plt.subplots(1, 2, figsize=(16, 8.2))
    for ax, lay, col, t in ((axs[0], "top", "#c8902a", "Сторона 1 (верх), вид сверху"),
                            (axs[1], "bot", "#2a6ec8", "Сторона 2 (низ), вид сверху сквозь плату")):
        ax.add_patch(plt.Rectangle((0, 0), 200, 200, fc="#cfe3c0", ec="k"))
        for i, k in enumerate((1, 2, 3, 4)):
            for p in getattr(bd[lay][i], "geoms", [bd[lay][i]]):
                x, y = p.exterior.xy
                ax.fill(x, y, fc=col, ec="k", lw=0.4)
                for h in p.interiors:
                    x, y = h.xy
                    ax.fill(x, y, fc="#cfe3c0", ec="k", lw=0.3)
            lx, ly = draw_c4.label_pos(bd[lay][i], *bd["c"][k])
            ax.text(lx, ly, "%s %d-%d МГц" % (G.NAMES[k], *G.BAND[k]), ha="center", va="center", fontsize=9,
                    bbox=dict(fc="white", ec="none", alpha=0.8))
            if lay == "bot":
                cx, cy = bd["c"][k]
                ax.add_patch(plt.Rectangle((cx - 1.725, cy - 1.725), 3.45, 3.45, fc="#909090", ec="k", lw=0.5, zorder=5))
        for x, y in G.MOUNT:
            ax.add_patch(plt.Circle((x, y), G.MOUNT_D / 2, fc="white", ec="k", lw=0.5))
        ax.set_xlim(-3, 203); ax.set_ylim(-3, 203); ax.set_aspect("equal"); ax.set_title(t); ax.set_xlabel("мм")
    fig.suptitle("Плата FR4 1,5 мм 200x200, координаты от левого нижнего угла; серый квадрат - соединитель MMCX снизу")
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)



def make_plots(rd):
    rd.mkdir(parents=True)
    names = {"КСВН": "КСВН_в_составе_платы", "КЭ": "Коэффициент_эллиптичности_в_зените",
             "Развязки": "Развязки_между_антеннами", "ДН": "ДН_нормированные_правая_и_левая"}
    for a, b in names.items():
        shutil.copy2(W / "out_emb" / ("%s_%s.png" % (TAG, a)), rd / (b + ".png"))
    topology(rd / "Топология_платы.png")
    rows = []
    for k in (1, 2, 3, 4):
        r = RES[str(k)]
        rows.append([G.NAMES[k], "%d-%d" % G.BAND[k], ("%.2f" % r["vswr"]).replace(".", ","), ("%s (%s)" % (f2s(r["vmin"]), fm(r["fmin"] * 1000, 0))) if r.get("min_in_band") else "нет в полосе",
                     "%s...%s" % (f2s(r["ke_min"]), f2s(r.get("ke_max", r["ke_mean"]))), f2s(r["ke_cone30_mean"]), f2s(r["g_zen"], 1),
                     ", ".join("%s %s" % (G.NAMES[int(j)], fm(v, 1)) for j, v in sorted(r["iso"].items()))])
    hdr = ["Антенна", "Полоса, МГц", "КСВН макс.", "Мин. КСВН (МГц)", "КЭ в зените мин...макс.", "КЭ в конусе 30° сред.",
           "Усиление RHCP в зените, дБи", "Развязки, дБ"]
    (rd / "Сводка.txt").write_text("\t".join(hdr) + "\n" + "\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
    return rows


def main():
    bd = G.board()
    ok, rep = G.drc(bd)
    gaps = [float(s.split("минимальный зазор ")[1].split(" ")[0]) for s in rep if "минимальный зазор" in s]
    bd["gap_min"] = min(gaps)
    assert ok, "\n".join(rep)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    make_gerber(OUT / "01_Gerber_Rezonit", bd)
    rows = make_plots(OUT / "04_Характеристики")
    if "--nocst" not in sys.argv:
        make_cst(OUT / "02_CST")
    import draw_c4
    sheets = draw_c4.make_all(OUT / "03_Чертежи", bd, RES, ANT, BRD)
    import passport_c4
    passport_c4.write(OUT, bd, RES, rows, ANT, BRD, rep, sheets)
    print("пакет:", OUT)
    print("\n".join(rep))


if __name__ == "__main__":
    main()
