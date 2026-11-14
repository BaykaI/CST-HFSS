# -*- coding: utf-8 -*-
"""Наглядный («простой», не ГОСТ) чертёж пакетов семейства gh_ant (правила КД, п. 5) — C:\\WORK\\gostlib\\simple.py.

Один лист A3: цветной общий вид по материалам (плата: верхний и нижний слои + условный разрез; металл: разрез по оси
излучения; воздушный патч КП: вид сверху + разрез), главные размеры, таблица «№ – что – из чего – сколько», шаги
сборки/подключения, главные характеристики — только из ПАСПОРТ.txt пакета, образцы цветов материалов.
Геометрия — как в redraw.py: ghpkg.pcb_geometry / ghpkg._metal_geom из кэша work\\<id> (CST не нужен).
Файлы: 03_Чертежи\\Наглядный_чертёж.pdf + Наглядный_лист1.png.
  simple_sheet(aid, PK=None) -> число замечаний check() (0 — норма).
Запуск: python simple_draw.py [id ...] (python CST 2026, PYTHONIOENCODING=utf-8)."""
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gh_ant")
sys.path.insert(0, r"C:\WORK\gostlib")
import ghpkg as g  # noqa: E402
import libpath  # noqa: E402
import simple as sm  # noqa: E402
from simple import COLORS, fill, line, txt, lead, ball, hdim, vdim, block, table, swatch_grid, check  # noqa: E402

R0 = (10.0, 18.0, 262.0, 272.0)          # поле изображений (x0, y0, x1, y1), мм листа
XC = 268.0                               # левый край правой колонки
WC = 146.0                               # её ширина


def fm(v, n=2):
    s = ("%." + str(n) + "f") % v
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return s.replace(".", ",").replace("-", "−")


# ------------------------------------------------------------------------------------------------- паспорт
def passport(PK):
    t = (PK / "ПАСПОРТ.txt").read_text(encoding="utf-8")
    L = t.splitlines()
    sec = lambda n: re.search(r"(?ms)^%d\. [^\n]*\n(.*?)(?=^\d\. [А-ЯЁ]|\Z)" % n, t)
    ch = sec(2).group(1) if sec(2) else ""
    fab = (sec(4).group(1) if sec(4) else "")
    out = dict(desc=L[1].strip() if len(L) > 1 else "", lines=[], warn=[], conn="", cable="")
    m = re.search(r"Полоса по КСВН ≤ 2[^:]*:\s*([\d,]+)–([\d,]+) ГГц.*?, ширина ([^\n]*?\))\.", ch)
    if m:
        out["band"] = (m.group(1), m.group(2))
        out["lines"].append("Полоса по КСВН ≤ 2: %s–%s ГГц (ширина %s)" % (m.group(1), m.group(2), m.group(3)))
    m = re.search(r"КСВН на f1 / f0 / f2: ([^;\n]*)", ch)
    f0 = None
    m0 = re.search(r"номинал автора ([\d,]+) ГГц", ch)
    if m0:
        f0 = m0.group(1)
    if m:
        out["lines"].append("КСВН на краях / на %s ГГц / на краях: %s" % (f0 or "f0", m.group(1)))
    rows = re.findall(r"^\s+([\d,]+)\s+(−?[\d,]+) дБи\s+(−?[\d,]+) дБи \(θ=[^)]*\)\s+(\d+) / (\d+)\s+([\d,]+)\s+([\d,]+)",
                      ch, re.M)
    if rows:
        r = next((x for x in rows if f0 and x[0] == f0), rows[len(rows) // 2])
        gmin = min(float(x[1].replace(",", ".").replace("−", "-")) for x in rows)
        gmax = max(float(x[1].replace(",", ".").replace("−", "-")) for x in rows)
        out["lines"].append("Усиление по оси на %s ГГц: %s дБи (в полосе %s…%s дБи)" % (r[0], r[1], fm(gmin, 1),
                                                                                    fm(gmax, 1)))
        if int(r[4]) >= 300 or int(r[3]) >= 300:          # всенаправленная в одной из плоскостей (монополь)
            out["lines"].append("Ширина луча по −3 дБ на %s ГГц: E %s°, H %s" % (
                r[0], r[3] if int(r[3]) < 300 else "всенаправленная",
                (r[4] + "°") if int(r[4]) < 300 else "— всенаправленная"))
        else:
            out["lines"].append("Ширина луча по −3 дБ на %s ГГц: E %s°, H %s°" % (r[0], r[3], r[4]))
        out["lines"].append("Полный КПД на %s ГГц: %s" % (r[0], r[6]))
    m = re.search(r"Уровень боковых лепестков[^:]*: ([^;\n]*); отношение вперёд/назад на f0: ([^\n]*)", ch)
    sl = [float(x.replace(",", ".").replace("−", "-")) for x in re.findall(r"(−?[\d,]+) дБ", m.group(1))] if m else []
    if m and sl and max(sl) < -3:          # у широких/всенаправленных ДН «боковые лепестки» паспорта не имеют смысла
        out["lines"].append("Боковые лепестки: %s; вперёд/назад %s" % (m.group(1), m.group(2).rstrip(".")))
    m = re.search(r"Поляризация — КРУГОВАЯ, направление вращения (\w+)", ch)
    if m:
        out["lines"].append("Поляризация круговая, %s (RHCP)" % m.group(1) if "прав" in m.group(1) else
                            "Поляризация круговая, %s (LHCP)" % m.group(1))
        m2 = re.search(r"Полоса AR ≤ 3 дБ[^:]*: ([^(\n]*\([^)]*\))", ch)
        if m2:
            out["lines"].append("Полоса осевого отношения AR ≤ 3 дБ: " + m2.group(1).strip())
    else:
        out["lines"].append("Поляризация линейная")
    for x in re.findall(r"^ВНИМАНИЕ: ([^\n]*)", ch, re.M):
        s = re.split(r"\.\s+(?=[А-ЯЁA-Z«])", x)[0].rstrip(";.")
        s = re.sub(r"^полос КСВН ≤ 2 в диапазоне расчёта — (\d+):", r"полосы КСВН ≤ 2 во всём диапазоне расчёта (\1):", s)
        if len(s) > 230:
            s = s[:228].rsplit(" ", 1)[0] + " …"
        out["warn"].append(s)
    m = re.search(r"^Разъём[^\n]*", fab, re.M)
    if m:
        out["conn"] = re.split(r"(?<=\.)\s", m.group(0))[0]
    m = re.search(r"^Кабель[^\n]*", fab, re.M)
    if m:
        out["cable"] = re.split(r"(?<=\.)\s", m.group(0))[0]
    out["fab"] = fab
    return out


# ------------------------------------------------------------------------------------------------- общее
def interior(L):
    return tuple(g._interior(np.asarray(L, float)))


def balls(ax, tips, ytop, xmin=None, xmax=None, r=3.0):
    """tips = [(n, (x, y))] — кружки с номерами в ряд над изображением (y = ytop), без пересечений."""
    xs = -1e9
    out = []
    for n, t in sorted(tips, key=lambda a: a[1][0]):
        x = max(t[0], xs + 2 * r + 3)
        if xmin is not None:
            x = max(x, xmin)
        out.append((n, t, x))
        xs = x
    if xmax is not None and out and out[-1][2] > xmax:      # сдвинуть ряд влево
        d = out[-1][2] - xmax
        out = [(n, t, x - d) for n, t, x in out]
    for n, t, x in out:
        ball(ax, t, (x, ytop), n, r=r)


def right_column(ax, rows, steps, chars, warn, swatches, fs, code_line):
    """Правая колонка: состав, сборка, характеристики, цвета. -> нижняя координата (мм листа)."""
    y = 270.0
    txt(ax, XC, y, "Состав (" + code_line + ")", fs=fs + 1.5, weight="bold", va="top")
    y -= (fs + 1.5) * 0.3528 * 1.6
    y = table(ax, XC, y, [9, 52, 66, 19], [["№", "Что", "Из чего", "Кол."]] + rows, fs=fs - 0.5,
              aligns=["center", "left", "left", "center"])
    y -= 5
    y = block(ax, XC, y, steps, WC, fs=fs, title="Как собрать и подключить", num="1.", tfs=fs + 1.5)
    y -= 3
    y = block(ax, XC, y, chars, WC, fs=fs, title="Главные характеристики (расчёт CST, ПАСПОРТ.txt)", num="-",
              tfs=fs + 1.5)
    if warn:
        y = block(ax, XC, y - 1, warn, WC, fs=fs - 0.3, color=sm.HV, num="!")
    y -= 3
    txt(ax, XC, y, "Цвета материалов", fs=fs + 1.5, weight="bold", va="top")
    y -= (fs + 1.5) * 0.3528 * 1.6 + 2
    y = swatch_grid(ax, XC, y, swatches, fs=fs - 0.5, ncol=2, colw=73.0, dy=5.0)
    return y


def pcb_mat_color(A):
    mat = A.get("pcb_material_ru", "FR4")
    return COLORS["FR4"] if "FR4" in mat.upper() else COLORS["Rogers"]


# ------------------------------------------------------------------------------------------------- плата
def feed_point(G):
    """Точка питания: кратчайший участок меди на кромке платы (линия у торца) -> ('edge', слой, (x, y), сторона);
    иначе отверстие ⌀1…1,6 (штырь снизу) -> ('back', None, (x, y), None); иначе — середина нижней кромки."""
    ol = G["outline"]
    x0, y0 = ol.min(0)
    x1, y1 = ol.max(0)
    tol = 1e-3
    best = None
    for lay in ("top", "bot"):
        for o in G["layers"][lay]:
            for L, dd in o["loops"]:
                if dd % 2:
                    continue
                L = np.asarray(L, float)
                for side, j, v, elen in (("y0", 1, y0, x1 - x0), ("y1", 1, y1, x1 - x0), ("x0", 0, x0, y1 - y0),
                                         ("x1", 0, x1, y1 - y0)):
                    on = [(a, b) for a, b in zip(L, np.roll(L, -1, 0)) if abs(a[j] - v) < tol and abs(b[j] - v) < tol]
                    ln = sum(float(np.hypot(*(b - a))) for a, b in on)
                    if ln < 0.05 or ln > 0.45 * elen:
                        continue
                    pts = np.vstack([np.vstack([a, b]) for a, b in on])
                    c = tuple(pts.mean(0))
                    if best is None or ln < best[0]:
                        best = (ln, lay, c, side)
    if best:
        return ("edge", best[1], best[2], best[3])
    for x, y, dv in list(G["holes"]) + [(v[0], v[1], v[2]) for v in G["vias"]]:
        if 0.9 < dv < 1.7:
            return ("back", None, (x, y), None)
    return ("edge", "top", ((x0 + x1) / 2, y0), "y0")


def draw_pcb_view(ax, V, G, lay, sub_c, cu_c, mirror_w=None):
    tr = (lambda L: np.c_[mirror_w - L[:, 0], L[:, 1]]) if mirror_w is not None else (lambda L: L)
    fill(ax, V.pts(tr(G["outline"])), sub_c[0], sub_c[1], lw=0.7, z=2)
    for o in G["layers"][lay]:
        for L, dd in o["loops"]:
            if dd % 2 == 0:
                fill(ax, V.pts(tr(np.asarray(L, float))), cu_c[0], cu_c[1] if lay == "top" else cu_c[0], lw=0.35, z=3)
        for L, dd in o["loops"]:
            if dd % 2 == 1:
                fill(ax, V.pts(tr(np.asarray(L, float))), sub_c[0], cu_c[1], lw=0.35, z=4)
    t = np.linspace(0, 2 * np.pi, 25)[:-1]
    for x, y, dv, _ in G["vias"]:
        c = tr(np.c_[x + dv / 2 * np.cos(t), y + dv / 2 * np.sin(t)])
        fill(ax, V.pts(c), "#ffffff", "#555555", lw=0.3, z=5)


def sheet_pcb(A, PK, ps, fs):
    G = g.pcb_geometry(A)
    I = g._pcb_info(A, G)
    ol = G["outline"]
    x0, y0 = ol.min(0)
    Wb, Hb = float(ol[:, 0].max() - x0), float(ol[:, 1].max() - y0)
    sub_c, cu_c = pcb_mat_color(A), COLORS["медь"]
    has_bot = bool(G["layers"]["bot"])
    gnd_bot = True
    head = "%s — %s" % (g.kd_fix(A.get("product_ru", PK.name)), A["code"])
    S = sm.Simple(head, 1)
    foot = ("Размеры в мм. Начало координат — левый нижний угол платы (вид сверху). Полная КД — %s (03_Чертежи, Чертежи_%s.pdf), "
            "файлы для завода — 01_Gerber." % (A["code"], A["latin"]))
    fig, ax = S.new_sheet(1, "Общий вид, состав, подключение и характеристики", foot)
    fd = feed_point(G)
    dy0 = 17.0 if (fd[0] == "edge" and fd[3] == "y0") else 0.0      # соединитель у нижней кромки — размер ниже
    dx0 = 17.0 if (fd[0] == "edge" and fd[3] == "x0") else 0.0
    dyt = 17.0 if (fd[0] == "edge" and fd[3] == "y1") else 0.0
    # масштаб: два вида рядом (сверху/снизу) или один
    nv = 2 if has_bot else 1
    aw, ah = (R0[2] - R0[0] - 30 - 25 * (nv - 1)) / nv, R0[3] - R0[1] - 95 - dy0 - dyt
    k = min(aw / Wb, ah / Hb, 12.0)
    for kk in (12, 10, 8, 6, 5, 4, 3, 2.5, 2, 1.5, 1, 0.8, 0.5, 0.4, 0.25, 0.2):
        if kk <= k:
            k = kk
            break
    wv, hv = Wb * k, Hb * k
    gap = (R0[2] - R0[0] - nv * wv) / (nv + 1)
    yb = max(R0[1] + 50 + dy0, (R0[1] + R0[3]) / 2 - (hv - 20 + dyt - dy0) / 2)
    X1 = R0[0] + gap
    V1 = sm.View(X1 - x0 * k, yb - y0 * k, k)
    draw_pcb_view(ax, V1, G, "top", sub_c, cu_c)
    txt(ax, X1 + wv / 2, yb + hv + 22 + dyt, "Вид сверху — верхний слой меди (масштаб %s:1)" % fm(k, 2) if k >= 1 else
        "Вид сверху — верхний слой меди (масштаб 1:%s)" % fm(1 / k, 2), fs=fs + 1, ha="center", weight="bold")
    hdim(ax, X1, X1 + wv, yb - 9 - dy0, fm(Wb), yf=(yb, yb), fs=fs)
    vdim(ax, yb, yb + hv, X1 - 9 - dx0, fm(Hb), xf=(X1, X1), fs=fs)
    tips = []
    # основание и медь — выноски-позиции
    cu = [np.asarray(L, float) for o in G["layers"]["top"] for L, dd in o["loops"] if dd % 2 == 0]
    if cu:
        Lb = max(cu, key=lambda L: abs(g.parea(L)))
        tips.append((2, V1.p(*interior(Lb))))
    # точка основания без меди
    from matplotlib.path import Path as MPath
    paths = [MPath(L) for L in cu]
    pt_sub = None
    for fx, fy in ((0.06, 0.94), (0.94, 0.94), (0.06, 0.06), (0.94, 0.06), (0.5, 0.97), (0.03, 0.5)):
        p = (x0 + fx * Wb, y0 + fy * Hb)
        if not any(P.contains_point(p) for P in paths):
            pt_sub = p
            break
    if pt_sub:
        tips.append((1, V1.p(*pt_sub)))
    else:                                # медь на всю плату — позиция 1 на кромке платы
        tips.append((1, V1.p(x0, y0 + 0.75 * Hb)))
    # соединитель
    conn = "2,92 мм (K)" if (A["f0"] > 15 or "2,92" in ps["conn"]) else "SMA"
    if fd[0] == "edge":
        cx, cy = fd[2]
        side = fd[3]
        Vf = V1 if fd[1] == "top" or not has_bot else None
        if Vf is None:      # линия питания на нижнем слое — соединитель рисуем на виде снизу
            Vf = None
        P0 = V1.p(cx, cy)
        dirs = {"y0": (0, -1), "y1": (0, 1), "x0": (-1, 0), "x1": (1, 0)}[side]
        cw_, cl = 7.0, 9.0
        if dirs[1]:
            box = sm.rect(P0[0] - cw_ / 2, P0[1], P0[0] + cw_ / 2, P0[1] + dirs[1] * cl)
            pin = [(P0[0], P0[1] + dirs[1] * cl), (P0[0], P0[1] + dirs[1] * (cl + 6))]
        else:
            box = sm.rect(P0[0], P0[1] - cw_ / 2, P0[0] + dirs[0] * cl, P0[1] + cw_ / 2)
            pin = [(P0[0] + dirs[0] * cl, P0[1]), (P0[0] + dirs[0] * (cl + 6), P0[1])]
        fill(ax, box, COLORS["латунь"][0], COLORS["латунь"][1], lw=0.6, z=8)
        line(ax, pin, color=COLORS["кабель"][0], lw=2.2, z=7)
        tips.append((3, tuple(np.mean(box, 0))))
        conn_name = "Соединитель %s торцевой (end-launch)" % conn
        conn_where = "центр. контакт — на линию у кромки, корпус — к земле"
    else:
        cx, cy = fd[2]
        P0 = V1.p(cx, cy)
        ax.add_patch(sm.Circle(P0, max(1.2, 0.65 * k), fc=COLORS["латунь"][0], ec=COLORS["латунь"][1], lw=0.6,
                               zorder=8))
        tips.append((3, P0))
        conn_name = "Соединитель %s фланцевый (снизу)" % conn
        conn_where = "штырь через отверстие ⌀1,3 — пайка к патчу"
    # вид снизу
    if has_bot:
        X2 = X1 + wv + gap
        V2 = sm.View(X2 - x0 * k, yb - y0 * k, k)
        draw_pcb_view(ax, V2, G, "bot", sub_c, cu_c, mirror_w=2 * x0 + Wb)
        cub = [np.asarray(L, float) for o in G["layers"]["bot"] for L, dd in o["loops"] if dd % 2 == 0]
        gnd_bot = sum(abs(g.parea(L)) for L in cub) > 0.5 * Wb * Hb
        txt(ax, X2 + wv / 2, yb + hv + 22 + dyt, "Вид снизу — нижний слой меди (%s)" % ("земля" if gnd_bot else "линия питания"),
            fs=fs + 1, ha="center", weight="bold")
        if cub:
            Lb = max(cub, key=lambda L: abs(g.parea(L)))
            Lm = np.c_[2 * x0 + Wb - Lb[:, 0], Lb[:, 1]]
            tips.append((4, V2.p(*interior(Lm))))
        if fd[0] == "back":
            P2 = V2.p(2 * x0 + Wb - fd[2][0], fd[2][1])
            fill(ax, sm.rect(P2[0] - 6.4 * min(1, k / 2) - 0, P2[1] - 6.4 * min(1, k / 2),
                             P2[0] + 6.4 * min(1, k / 2), P2[1] + 6.4 * min(1, k / 2)),
                 COLORS["латунь"][0], COLORS["латунь"][1], lw=0.6, z=8)
            tips.append((5, P2))
    # условный разрез (толщина увеличена)
    ys = yb - 38 - dy0
    th = 3.0
    fill(ax, sm.rect(X1, ys, X1 + wv, ys + th), sub_c[0], sub_c[1], lw=0.6, z=3)
    fill(ax, sm.rect(X1, ys + th, X1 + wv, ys + th + 0.8), cu_c[0], cu_c[1], lw=0.3, z=4)
    if has_bot:
        fill(ax, sm.rect(X1, ys - 0.8, X1 + wv, ys), cu_c[0], cu_c[1], lw=0.3, z=4)
    txt(ax, X1, ys - 7, "Разрез платы (толщина условно увеличена): основание %s мм, медь %s мкм%s" % (
        fm(I["T"], 3), fm(I["tcu"] * 1000, 0), " с двух сторон" if has_bot else " сверху"), fs=fs)
    balls(ax, tips, yb + hv + 12 + dyt, xmin=R0[0] + 6, xmax=R0[2] - 6)
    # состав
    base = I["base"]
    rows = [["1", "Плата печатная %s × %s мм" % (fm(Wb), fm(Hb)), "%s %s мм, медь %s мкм" % (
        base, fm(I["T"], 3), fm(I["tcu"] * 1000, 0)), "1"],
            ["2", "Медь верхнего слоя (излучатель, линии)", "часть платы 1", "—"],
            ["3", conn_name, "покупной; %s" % conn_where, "1"]]
    if has_bot:
        rows.append(["4", "Медь нижнего слоя (%s)" % ("земля" if gnd_bot else "линия питания"), "часть платы 1", "—"])
    if fd[0] == "back" and has_bot:
        rows.append(["5", "Фланец соединителя", "к земле, 4 лапки — пайка/винты", "—"])
    rows.append(["", "Кабель коаксиальный 50 Ом", "покупной (к прибору/радиотракту)", "1"])
    coat = re.sub(r"^Покрытие открытой меди — ", "", I["coat"]).rstrip(".")
    band = ps.get("band")
    steps = ["Заказать плату по файлам 01_Gerber (ЗАКАЗ_README.txt): %s %s мм, медь %s мкм, без паяльной маски и "
             "маркировки; покрытие — %s." % (base, fm(I["T"], 3), fm(I["tcu"] * 1000, 0), coat),
             "Проверить плату по чертежу %s: габарит %s × %s мм, рисунок меди — лист 2." % (A["code"], fm(Wb), fm(Hb)),
             (ps["conn"] or ("Установить соединитель %s: %s; пропаять." % (conn, conn_where))),
             "Подключить кабель 50 Ом к прибору (анализатор цепей) или к радиотракту." +
             (" " + ps["cable"] if ps["cable"] else ""),
             ("Измерить КСВН: в полосе %s–%s ГГц он должен быть ≤ 2 (по расчёту). При сдвиге частоты — уточнить εr "
              "подложки и точность травления (ПАСПОРТ, раздел 4)." % band) if band else
             "Измерить КСВН и сравнить с ПАСПОРТ.txt."]
    sw = [(sub_c[0], sub_c[1], "основание: " + I["mat"]), (cu_c[0], cu_c[1], "медь"),
          (COLORS["латунь"][0], COLORS["латунь"][1], "соединитель (латунь, золото)"),
          (COLORS["кабель"][0], COLORS["кабель"][1], "кабель / центральный контакт")]
    if G["vias"]:
        sw.append(("#ffffff", "#555555", "металлизированные отверстия"))
    yend = right_column(ax, rows, steps, ps["lines"], ps["warn"], sw, fs, "плата " + A["code"])
    return fig, ax, S, yend


# ------------------------------------------------------------------------------------------------- металл
def sheet_metal(A, PK, ps, fs):
    inf, sol, loops, (umin, umax, vmin, vmax) = g._metal_geom(A)
    parts = g.metal_parts(A, inf, sol)
    code = A["code"] + "ВО"
    head = "%s — %s" % (g.kd_fix(A.get("product_ru", PK.name)), code)
    S = sm.Simple(head, 1)
    foot = ("Размеры в мм. Изображение — разрез плоскостью через ось излучения. Полная КД — %s (03_Чертежи, Чертежи_%s.pdf)"
            ", модель STEP — 01_STEP_STL." % (code, A["latin"]))
    fig, ax = S.new_sheet(1, "Общий вид, состав, подключение и характеристики", foot)
    W_, H_ = umax - umin, vmax - vmin
    k = min((R0[2] - R0[0] - 40) / W_, (R0[3] - R0[1] - 85) / H_)
    for kk in (10, 8, 6, 5, 4, 3, 2.5, 2, 1.5, 1, 0.8, 0.5, 0.4, 0.25, 0.2, 0.1):
        if kk <= k:
            k = kk
            break
    wv, hv = W_ * k, H_ * k
    X0 = R0[0] + (R0[2] - R0[0] - wv) / 2 + 8
    Y0 = R0[1] + 40 + (R0[3] - R0[1] - 85 - hv) / 2
    V = sm.View(X0 - umin * k, Y0 - vmin * k, k)
    metal_c, diel_c = COLORS["алюминий"], COLORS["Rexolite"]
    part_of = {}
    for i, p in enumerate(parts, 1):
        for n in p["solids"]:
            part_of[n] = i
    for n, L in loops:
        mt = parts[part_of[n] - 1]["mat"] if n in part_of else "metal"
        c = metal_c if mt == "metal" else diel_c
        fill(ax, V.pts(L), c[0], c[1], lw=0.9 if mt == "metal" else 0.6, z=3 if mt == "metal" else 2)
    cl_u = A.get("center_line", "v") == "u"
    if cl_u:
        sm.axis_line(ax, V.p(0, vmin - 6 / k), V.p(0, vmax + 6 / k))
    else:
        sm.axis_line(ax, V.p(umin - 6 / k, 0), V.p(umax + 6 / k, 0))
    hdim(ax, X0, X0 + wv, Y0 - 10, fm(W_) + " (габарит)", yf=(Y0, Y0), fs=fs)
    vdim(ax, Y0, Y0 + hv, X0 - 10, fm(H_) + " (габарит)", xf=(X0, X0), fs=fs)
    txt(ax, X0 + wv / 2, Y0 + hv + 24, "Разрез по оси излучения (масштаб %s)" % (
        ("%s:1" % fm(k, 2)) if k >= 1 else ("1:%s" % fm(1 / k, 2))), fs=fs + 1, ha="center", weight="bold")
    tips = []
    for i, p in enumerate(parts, 1):
        cand = [L for n, L in loops if n in p["solids"]]
        if not cand:
            continue
        L = max(cand, key=lambda L: (np.mean(L[:, 1]) > (vmin + vmax) / 2, abs(g.parea(L))))
        tips.append((i, V.p(*interior(L))))
    balls(ax, tips, Y0 + hv + 13, xmin=R0[0] + 6, xmax=R0[2] - 6)
    # вход
    inp = [p for p in parts if "олновод" in p["name"]]
    if not cl_u:
        a = V.p(umin, 0)
        lead(ax, (a[0], a[1]), (X0 - 2, Y0 - 22), "вход: волновод %s\n(фланец к тракту)" % (
            "14,5 × 14,5" if "14,5" in (inp[0]["name"] if inp else "") else "22,86 × 10,16"), fs=fs, ha="right")
    else:
        a = V.p(0, vmin)
        at, ha = ((X0 - 2, Y0 - 22), "right") if X0 > 62 else ((a[0] + 20, Y0 - 24), "left")
        lead(ax, a, at, "вход снизу: волновод 22,86 × 10,16\n(фланец к тракту)", fs=fs, ha=ha)
    rows = []
    for i, p in enumerate(parts, 1):
        mt = g.MAT_METAL if p["mat"] == "metal" else p["mat"]
        rows.append([str(i), g.kd_fix(p["name"]), mt, str(p.get("qty", 1))])
    rows.append(["", "Фланец/переход к тракту", "по присоединяемому тракту", "1"])
    band = ps.get("band")
    lens = any("Линза" in p["name"] for p in parts)
    steps = ["Изготовить детали по чертежу %s (лист 1 — общий вид и состав, лист 2 — размеры тракта); металл — %s "
             "(допускается Д16Т или латунь)." % (code, g.MAT_METAL),
             "Внутренний тракт — без ступенек и зазоров на стыках; шероховатость тракта Ra 1,6, остальное Ra 3,2.",
             ("Линзу (поз. %d) вставить в обойму до упора в корпус, согласующим слоем внутрь рупора." % (
                 [i for i, p in enumerate(parts, 1) if "Линза" in p["name"]][0])) if lens else
             "Собрать детали поз. 1…%d по общему виду (по оси, без перекосов)." % len(parts),
             "Подключить вход волновода к тракту (анализатор цепей через волноводно-коаксиальный переход).",
             ("Измерить КСВН: в полосе %s–%s ГГц он должен быть ≤ 2 (по расчёту)." % band) if band else
             "Измерить КСВН и сравнить с ПАСПОРТ.txt."]
    sw = [(metal_c[0], metal_c[1], "металл: " + g.MAT_METAL.split(" ГОСТ")[0])]
    if any(p["mat"] != "metal" for p in parts):
        sw.append((diel_c[0], diel_c[1], "диэлектрик линзы (εr 2,4)"))
    yend = right_column(ax, rows, steps, ps["lines"], ps["warn"], sw, fs, code)
    return fig, ax, S, yend


# ------------------------------------------------------------------------------------------------- воздушный патч КП
def sheet_cpair(A, PK, ps, fs):
    mod = A["mod"]
    inf = g.info(A)
    P = {k: v for k, _, v in inf["params"]}
    C = "component1:"
    code = A["code"] + "ВО"
    head = "%s — %s" % (A.get("product_ru", PK.name), code)
    S = sm.Simple(head, 1)
    foot = ("Размеры в мм. Начало координат — центр патча на верхней плоскости земли. Полная КД — %s, пластины — %s, %s "
            "(03_Чертежи); DXF пластин 1:1 — для лазерной резки." % (code, A["code_gnd"], A["code_pat"]))
    fig, ax = S.new_sheet(1, "Общий вид, состав, сборка и характеристики", foot)

    def loops_top(solid):
        L, _ = g.face_loops(g.stl_of(A, solid), "top")
        outer = [np.asarray(l, float) for l, d in L if d % 2 == 0]
        holes = [np.asarray(l, float) for l, d in L if d % 2 == 1]
        return max(outer, key=lambda l: abs(g.parea(l))), holes
    gnd, gh = loops_top(C + "solid2")
    pat, ph = loops_top(C + "patch")
    k = 1.0
    cx, cy = 92.0, 172.0
    V = sm.View(cx, cy, k)
    al, abs_c, cu = COLORS["алюминий"], COLORS["PLA/ABS"], COLORS["латунь"]
    fill(ax, V.pts(gnd), al[0], al[1], lw=0.7, z=2)
    fill(ax, V.pts(pat), "#dfe5ea", "#4f5b66", lw=0.7, z=3)
    fx, yp = P["fixed"], P["p"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(sm.Circle(V.p(sx * fx, sy * fx), 3.5, fc=abs_c[0], ec=abs_c[1], lw=0.6, zorder=5))
    ax.add_patch(sm.Circle(V.p(0, yp), 0.9, fc=cu[0], ec=cu[1], lw=0.6, zorder=6))
    txt(ax, cx, cy + 75 + 18, "Вид сверху (масштаб 1:1)", fs=fs + 1, ha="center", weight="bold")
    hdim(ax, cx - 75, cx + 75, cy - 75 - 9, "150", yf=(cy - 75, cy - 75), fs=fs)
    vdim(ax, cy - 75, cy + 75, cx - 75 - 9, "150", xf=(cx - 75, cx - 75), fs=fs)
    a = P["patch"] / 2
    hdim(ax, cx - a, cx + a, cy + 75 + 7, fm(P["patch"]) + " (патч)", yf=(cy + a, cy + a), fs=fs)
    lead(ax, V.p(0.5, yp + 0.6), (cx + 80, cy + 22), "штырь питания ⌀%s (%s от центра)" % (fm(P["d"]), fm(yp)), fs=fs)
    lead(ax, V.p(a - 3, a - 3), (cx + 80, cy + 48), "срезы углов %s × 45°\n(задают круговую поляризацию)" % fm(2 * P["cut"]),
         fs=fs, ha="left")
    # разрез (схематично, по параметрам): z — вверх, масштаб 2:1
    k2 = 2.0
    zx, zy = cx, 52.0
    Vz = sm.View(zx, zy, k2)
    T = P.get("T", 1.0)
    gap = P["thick"]
    xw = 30.0
    fill(ax, Vz.pts(sm.rect(-xw, -1, xw, 0)), al[0], al[1], lw=0.6)
    fill(ax, Vz.pts(sm.rect(-xw, gap, xw, gap + T)), "#dfe5ea", "#4f5b66", lw=0.6)
    for sx in (-1, 1):
        u = sx * fx
        fill(ax, Vz.pts(sm.rect(u - 3.5, 0, u + 3.5, gap)), abs_c[0], abs_c[1], lw=0.5)
        fill(ax, Vz.pts(sm.rect(u - 3.5, gap + T, u + 3.5, gap + T + 3)), "#ffffff", "#404040", lw=0.5)
        fill(ax, Vz.pts(sm.rect(u - 2, -2, u + 2, gap + T)), "#ffffff", "#404040", lw=0.4, z=3)
    # соединитель снизу и штырь (в плоскости разреза условно в x = 0)
    fill(ax, Vz.pts(sm.rect(-0.65, -1, 0.65, gap + T)), cu[0], cu[1], lw=0.4, z=4)
    fill(ax, Vz.pts(sm.rect(-6.4, -3, 6.4, -1)), cu[0], cu[1], lw=0.5, z=4)
    fill(ax, Vz.pts(sm.rect(-2.2, -9, 2.2, -3)), cu[0], cu[1], lw=0.5, z=4)
    txt(ax, zx, zy - 9 * k2 - 8, "Разрез через стойки и штырь (схематично, масштаб 2:1)", fs=fs + 1,
        ha="center", weight="bold")
    vdim(ax, zy, zy + gap * k2, zx - xw * k2 - 6, fm(gap) + " зазор", xf=(zx - xw * k2, zx - xw * k2), fs=fs)
    tips = [(1, V.p(-60, -60)), (2, V.p(-30, 30)), (3, Vz.p(fx + 2.75, gap / 2)), (4, Vz.p(-fx, -1.5)),
            (5, Vz.p(fx + 2.5, gap + T + 1.5)), (6, Vz.p(0, gap / 2)), (7, Vz.p(4, -2))]
    for n, t, c in ((1, tips[0][1], (cx - 92 + 8, cy - 40)), (2, tips[1][1], (cx - 92 + 8, cy + 40))):
        ball(ax, t, c, n)
    for n, t, c in ((3, tips[2][1], (zx + xw * k2 + 12, zy + 12)), (5, tips[4][1], (zx + xw * k2 + 12, zy + 26)),
                    (4, tips[3][1], (zx - xw * k2 - 12, zy - 12)), (6, tips[5][1], (zx - 16, zy + 28)),
                    (7, tips[6][1], (zx + 26, zy - 16))):
        ball(ax, t, c, n)
    rows = [["1", "Пластина земли 150 × 150 × 1 (%s)" % A["code_gnd"], "алюминий АМг6 (латунь Л63, медь М1), лазер по DXF", "1"],
            ["2", "Пластина патча %s × %s × 1 (%s)" % (fm(P["patch"]), fm(P["patch"]), A["code_pat"]),
             "то же", "1"],
            ["3", "Втулка ⌀7/⌀4 × %s" % fm(gap), "ABS-пластик или капролон", "4"],
            ["4", "Винт М4 (штырь стойки)", "полиамид (нейлон)", "4"],
            ["5", "Гайка-колпачок М4", "полиамид (нейлон)", "4"],
            ["6", "Штырь питания ⌀%s" % fm(P["d"]), "центральный контакт поз. 7", "1"],
            ["7", "Соединитель SMA фланцевый (розетка)", "покупной", "1"]]
    steps = ["Вырезать пластины 1 и 2 по DXF (03_Чертежи) из листа 1 мм; снять грат; плоскостность ≤ 0,2 мм.",
             "Установить снизу пластины 1 фланцевый SMA (поз. 7); удлинить центральный контакт до патча (поз. 6).",
             "Вставить в пластину 1 четыре винта М4 (поз. 4), надеть втулки %s мм (поз. 3) — они задают зазор." % fm(gap),
             "Положить пластину 2 так, чтобы штырь вошёл в отверстие ⌀%s; срезанные углы — как на виде сверху." % fm(P["d"]),
             "Закрепить колпачками М4 (поз. 5); пропаять штырь к патчу сверху; металлический крепёж у патча не ставить.",
             ("Подключить кабель 50 Ом; измерить КСВН (≤ 2 в %s–%s ГГц по расчёту) и осевое отношение." % ps["band"])
             if ps.get("band") else "Подключить кабель 50 Ом; измерить КСВН."]
    sw = [(al[0], al[1], "пластина земли (алюминий)"), ("#dfe5ea", "#4f5b66", "пластина патча (алюминий)"),
          (abs_c[0], abs_c[1], "втулки (ABS)"), ("#ffffff", "#404040", "винт, колпачок (нейлон)"),
          (cu[0], cu[1], "соединитель SMA, штырь")]
    yend = right_column(ax, rows, steps, ps["lines"], ps["warn"], sw, fs, code)
    return fig, ax, S, yend


# ------------------------------------------------------------------------------------------------- лист
def simple_sheet(aid, PK=None, log=print):
    A = g.load_ant(aid)
    A["_redraw"] = True
    if PK is None:
        st = g.load_state(A)
        PK = Path(st["package"]["path"])
        if not PK.is_dir():
            PK = libpath.pkg_dir(PK.name)
    d = PK / "03_Чертежи"
    ps = passport(PK)
    fn = sheet_cpair if aid == "patch_1p575_cp_air" else (sheet_pcb if A["kind"] == "pcb" else sheet_metal)
    for fs in (7.5, 7.0, 6.5, 6.0, 5.6):
        fig, ax, S, yend = fn(A, PK, ps, fs)
        if yend >= 15.5:
            break
        sm.plt.close(fig)
    bad = check(fig, ax, aid)
    if yend < 15.5:
        log("  [%s] правая колонка ниже рамки (%.1f мм)" % (aid, yend))
        bad += 1
    from matplotlib.backends.backend_pdf import PdfPages
    with PdfPages(d / "Наглядный_чертёж.pdf") as pdf:
        S.save(pdf, fig, d / "Наглядный_лист1.png")
    log("== %s: наглядный лист — %s (шрифт %s)" % (aid, "замечаний нет" if not bad else "ЗАМЕЧАНИЙ %d" % bad, fs))
    return bad


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))
    tot = 0
    for aid in ids:
        try:
            tot += simple_sheet(aid)
        except Exception:
            import traceback
            traceback.print_exc()
            tot += 1000
    print("итого замечаний:", tot)
