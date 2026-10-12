# -*- coding: utf-8 -*-
"""Общие функции плагинов решёток патчей 24 ГГц (arr_2x4_24_*, arr_4x4_24_*): размеры чертежей по телам меди
(габариты объектов из G['layers']) и тексты паспорта. Не плагин (имя начинается с «_»)."""
import numpy as np

# У автора S нормированы к волновому сопротивлению линии порта (AutoNormImpedance False). Разъём — 50 Ом: добавляем
# пункт истории с фиксированной нормировкой 50 Ом (геометрия не меняется) + z_ref=50 в ghpkg (для сетки HexTLM, где
# решатель нормировку не применяет; при FIT пересчёт к тем же 50 Ом ничего не меняет). Как у _patch24_common.
NORM50 = [("gh: S-parameters normalized to fixed 50 Ohm",
           'With Solver\n.AutoNormImpedance "True"\n.NormingImpedance "50"\nEnd With')]


def f2(x):
    return ("%.2f" % x).rstrip("0").rstrip(".").replace(".", ",")


# Пункт ТТ листа -01 (топология): точность травления узких элементов из заказа (ORDER); общий неуказанный допуск
# рисунка остаётся ±0,05 мм, как в исходных чертежах пакетов.
NOTE_TOL = "Линии питания и зазоры врезок — с отклонением не более ±0,02 мм (24 ГГц)."


def bb(G, name):
    """Габарит медного объекта (по имени тела CST) в координатах Gerber: (x1, y1, x2, y2)."""
    for lay in ("top", "bot"):
        for o in G["layers"][lay]:
            if o["name"] == name:
                P = np.vstack([L for L, d in o["loops"]])
                return float(P[:, 0].min()), float(P[:, 1].min()), float(P[:, 0].max()), float(P[:, 1].max())
    raise KeyError(name)


def board(G):
    ol = G["outline"]
    return float(ol[:, 0].max()), float(ol[:, 1].max())


def dims(G, TL, TR, BL, FEED, edge):
    """Размеры листа 2: патч (ширина, длина), шаги по x и y, отступы от кромок, вход (положение, ширина).
    TL — левый верхний патч, TR — сосед справа, BL — патч следующей строки под TL; edge — кромка входа: bottom/top/right."""
    Wb, Hb = board(G)
    a, b, c = bb(G, TL), bb(G, TR), bb(G, BL)
    fd = bb(G, FEED)
    # шаг по x: размерная линия на 20 мм листа над патчами, если до верхней кромки платы остаётся ≥ 8 мм листа; иначе —
    # над платой (8 мм над кромкой; над входом у верхней кромки — 20 мм, выше размеров входа). Масштаб — оценка как в
    # ghpkg.drawings_pcb (лист 2 с выносным элементом: поле 160 × 175 мм); крупнее масштаб — запас только больше.
    import eskd
    k = eskd.gost_scale(min(160.0 / Wb, 175.0 / Hb, 10.0))
    step_off = 20 if (Hb - a[3]) * k >= 28 else ("at", Hb, 20 if edge == "top" else 8)
    D = [
        ((a[0], a[3]), (a[2], a[3]), 10, None, "h"),                      # ширина патча
        ((a[0], a[3]), (b[0], b[3]), step_off, None, "h"),                # шаг по x
        ((0, a[3]), (a[0], a[3]), 10, None, "h"),                         # от левой кромки до патча
        # шаг строк по y и длина патча — цепочкой за левой кромкой платы (внутри платы число шага садилось на кромку)
        ((a[0], c[1]), (a[0], a[1]), ("at", 0, -8), None, "v"),
        ((a[0], a[1]), (a[0], a[3]), ("at", 0, -8), None, "v"),
    ]
    # от верхней кромки до патча — у правой кромки крайнего правого патча верхнего ряда (не у входной линии)
    row = [bb(G, o["name"]) for o in G["layers"]["top"]]
    row = [r for r in row if abs(r[1] - a[1]) < 1e-3 and abs(r[3] - a[3]) < 1e-3 and abs((r[2] - r[0]) - (a[2] - a[0])) < 1e-3]
    rr = max(row, key=lambda r: r[2])
    D.append(((rr[2], rr[3]), (rr[2], Hb), 10, None, "v"))
    if edge == "bottom":
        D += [((0, 0), (fd[0], 0), -10, None, "h"), ((fd[0], 0), (fd[2], 0), -10, None, "h")]
    elif edge == "top":
        D += [((0, Hb), (fd[0], Hb), 10, None, "h"), ((fd[0], Hb), (fd[2], Hb), 10, None, "h")]
    else:
        D += [((Wb, 0), (Wb, fd[1]), 10, None, "v"), ((Wb, fd[1]), (Wb, fd[3]), 10, None, "v")]
    return D


def notch(G, name):
    """Врезка патча (вырез у нижней кромки): (x_лев, x_прав, y_низ_патча, глубина) по вершинам контура."""
    x1, y1, x2, y2 = bb(G, name)
    for o in G["layers"]["top"]:
        if o["name"] == name:
            P = np.vstack([L for L, d in o["loops"]])
            ins = P[(P[:, 0] > x1 + 1e-3) & (P[:, 0] < x2 - 1e-3)]
            return float(ins[:, 0].min()), float(ins[:, 0].max()), y1, float(ins[:, 1].max() - y1)
    raise KeyError(name)


def detail(G, TL, BL, lw, scale, leaders=()):
    """Выносной элемент А: столбец TL/BL — врезка верхнего патча, линия питания столбца, узел подключения.
    lw — ширина линии в врезке; leaders — [(u, v, dx, dy, текст)] дополнительные выноски (координаты Gerber)."""
    a, c = bb(G, TL), bb(G, BL)
    xl, xr, yb, dep = notch(G, TL)
    cx = (xl + xr) / 2
    win = (a[0] - 0.3, c[3] - 1.0, a[2] + 0.3, yb + dep + 0.45)
    gp = (xr - xl - lw) / 2
    dims = [
        ((xr, yb), (xr, yb + dep), ("at", a[2] + 0.3, 8), None, "v"),         # глубина врезки (справа от окна)
        dict(leader=(xl + gp / 2, yb + dep * 0.3), dx=-((xl + gp / 2 - a[0] + 0.3) * scale[0] / scale[1] + 4), dy=10,
             text="вырез %s" % f2(xr - xl)),
        dict(leader=(cx, c[3] + 0.4), dx=-12, dy=-8, text="линия %s" % f2(lw)),
    ]
    for u, v, dx, dy, t in leaders:      # полка — за правой границей выносного элемента (не поверх волнистой линии)
        if dx > 0:
            dx = max(dx, (win[2] - u) * scale[0] / scale[1] + 3)
        dims.append(dict(leader=(u, v), dx=dx, dy=dy, text=t))
    return dict(label="А", scale=scale, win=win, dims=dims)


MAT = {
    "RO3006": dict(eps="6,15", tand="0,002", lib="Rogers RO3006 (lossy)",
                   real=("У Rogers для RO3006 εr «процесса» 6,15 ± 0,15, а рекомендуемая для расчёта (design Dk) — 6,5. "
                         "В модели 6,15. По расчёту (раздел 2, «Чувствительность», график КСВН_чувствительность.png) при "
                         "εr 6,5 полоса уходит вниз на ≈ 0,6 ГГц, и на 24 ГГц КСВН ≈ 3,2–3,5 — 24 ГГц ВЫПАДАЕТ из полосы. "
                         "Перед заказом уточнить у завода фактическую εr партии и обязательно сделать пробную плату; при "
                         "εr ≈ 6,5 топологию нужно пересчитать (ориентир — уменьшить все размеры меди на ≈ 2,7 %).")),
    "RT5880": dict(eps="2,2", tand="0,0009", lib="Rogers RT5880 (lossy)",
                   real=("RT/duroid 5880: εr 2,20 ± 0,02 (design Dk 2,20) — совпадает с моделью; разброс εr сдвигает "
                         "частоту не более чем на ≈ 0,5 %.")),
}


def zline_cst(aid):
    """Волновое сопротивление линии порта по результатам CST (Port Information\\Line Impedance) на ~24 ГГц, Ом."""
    try:
        import cst.results as cr
        path = r"C:\WORK\gh_ant\work\%s\calc" % aid
        import glob
        fn = glob.glob(path + r"\*.cst")[0]
        m3 = cr.ProjectFile(fn, allow_interactive=True).get_3d()
        t = sorted(x for x in m3.get_tree_items() if x.startswith("1D Results\\Port Information\\Line Impedance\\1"))[0]
        it = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
        x, y = np.array(it.get_xdata(), float), np.array([complex(z) for z in it.get_ydata()])
        return float(np.interp(24.0, x, y.real)) if len(x) > 1 else float(y[0].real)
    except Exception:
        return None


def passport_extra(P, st, mat, cu_name, nel, note_geom="", zline=None, aid=None, char_extra=""):
    m = MAT[mat]
    s2 = st["solve2"]
    M = s2["metrics"]
    k0 = "%g" % s2["f0"]
    m0 = M[k0]
    sllE, sllH = m0["E"]["sll"], m0["H"]["sll"]
    if zline is None and aid:
        zline = zline_cst(aid)
    fs = lambda x: ("нет" if x is None else ("%.1f дБ" % x).replace(".", ",").replace("-", "−"))
    f0d = lambda x: ("%.0f" % x).replace("-", "−")
    tilt = max(abs(m0["E"]["amax"]), abs(m0["H"]["amax"]))
    # вторая полоса и минимумы КСВН вне рабочей полосы — явно (требование: минимумы должны быть в полосе)
    ff = lambda x, n=2: ("%.*f" % (n, x)).rstrip("0").rstrip(".").replace(".", ",")
    other = [b for b in s2.get("bands", []) if b[:2] != s2["band"][:2]]
    outm = [x for x in s2.get("mins", []) if not x[2]]
    if other or outm:
        char_extra = ("ВНИМАНИЕ: кроме рабочей полосы %s–%s ГГц есть %s; минимум КСВН вне рабочей полосы: %s. Это побочный "
                      "резонанс схемы питания/решётки, к рабочей полосе 24 ГГц не относится; ДН и усиление там не "
                      "рассчитывались и не нормируются.\n" % (
                          ff(s2["band"][0]), ff(s2["band"][1]),
                          ("вторая полоса КСВН ≤ 2: " + "; ".join("%s–%s ГГц" % (ff(a), ff(b)) for a, b, _, _ in other))
                          if other else "отдельный провал КСВН",
                          "; ".join("%s ГГц (КСВН %s)" % (ff(a, 3), ff(b)) for a, b, _ in outm) or "нет")) + char_extra
    char = ("Решётка %d×%d (%d излучателей; %d по y в E-плоскости, %d по x в H-плоскости). На f0 = %s ГГц: усиление по "
            "оси %s дБи (максимум %s дБи), ширина луча по −3 дБ E %s° / H %s°, УБЛ E %s / H %s%s.\n%s" % (
                nel[1], nel[0], nel[0] * nel[1], nel[1], nel[0], f2(s2["f0"]), f2(m0["E"]["g0"]),
                f2(max(m0["E"]["gmax"], m0["H"]["gmax"])), f0d(m0["E"]["bw"]), f0d(m0["H"]["bw"]), fs(sllE), fs(sllH),
                ("; максимум луча отклонён в E-плоскости на θ = %s° (несимметричное питание столбцов)" % f0d(m0["E"]["amax"]))
                if tilt >= 2 else "", char_extra))
    assume = ("Подложка — %s из библиотеки CST: εr %s, tgδ %s, толщина 0,254 мм (0,01\"); медь %s 35 мкм с двух сторон, "
              "нижний слой — сплошная земля. Питание — волноводный порт на торце микрополоски 50 Ом; разъём (торцевой "
              "2,92 мм/2,4 мм) не моделировался. Паяльная маска, покрытие меди и шероховатость фольги не моделировались — "
              "на 24 ГГц они заметно влияют на потери и сдвигают частоту.%s\n"
              "Нормировка к 50 Ом: у автора S-параметры нормированы к волновому сопротивлению линии порта "
              "(AutoNormImpedance False); мы добавили пункт истории «gh: S-parameters normalized to fixed 50 Ohm» "
              "(геометрия не менялась), а S11, реализованное усиление и полный КПД дополнительно пересчитаны к 50 Ом по "
              "сопротивлению порта из результатов CST.%s"
              % (m["lib"], m["eps"], m["tand"], cu_name, note_geom,
                 (" Волновое сопротивление входной линии у порта по CST ≈ %s Ом — линия практически 50-омная, нормировка "
                  "почти ничего не меняет." % ("%.1f" % zline).replace(".", ",")) if zline else ""))
    fab = ("Печатная плата %s 0,254 мм (10 mil), фольга 35 мкм (1 oz) с двух сторон — Gerber в 01_Gerber, для завода с "
           "СВЧ-ламинатами (не Резонит). БЕЗ паяльной маски и маркировки; покрытие — иммерсионное золото (ENIG) или "
           "иммерсионное серебро; точность травления не хуже ±0,02 мм (ширины линий 0,2–0,3 мм).\n"
           "%s\n"
           "Разъём: торцевой (end launch) 2,92 мм (K) или 2,4 мм на микрополоску у кромки, корпус — к земле; SMA на 24 ГГц "
           "работает на пределе и не рекомендуется. Переход разъём–линия в модели не учтён — его КСВН добавится к расчётному."
           % (mat, m["real"]))
    return dict(char=char, assume=assume, fab=fab)


ORDER = """
Заказ платы: {prod}. Одна плата (папка {base}), 2 слоя, {W} × {H} мм.
{fab}
Материал {mat}, толщина {Tord}, фольга {cu} мкм с двух сторон, БЕЗ паяльной маски, без маркировки, переходных отверстий нет.
Покрытие — иммерсионное золото (ENIG) или иммерсионное серебро; HASL не применять (неровный слой припоя на 24 ГГц).
Точность травления ±0,02 мм (самые узкие линии 0,3–0,32 мм, зазоры врезок 0,2–0,4 мм) — указать заводу.
ВАЖНО: антенна рассчитана на εr подложки из ПАСПОРТ.txt; у реального материала εr может отличаться — см. раздел «Изготовление».
{edge}"""
