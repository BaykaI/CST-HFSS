def drawings_metal(G, A, P, d, logl, product):
    """Чертежи по ЕСКД (функции ghpkg: eskd-лист, раскладка, проверка наездов):
    GH-PATCHCPAIR-00 «Общий вид» — вид сверху 1:1, местные разрезы А–А (через штырь) и Б–Б (через стойку) 2:1,
    позиции и таблица составных частей (ГОСТ 2.109); -01 «Пластина земли», -02 «Пластина патча» — 1:1, ТТ.
    DXF 1:1 пластин для лазерной резки (при перерисовке, A['_redraw'], не трогаются)."""
    from matplotlib.backends.backend_pdf import PdfPages
    E, View, apply_dims, fm_ = G["E"], G["View"], G["apply_dims"], G["fm"]
    gnd, gh = _loops(G, A, C + "solid2")
    pat, ph = _loops(G, A, C + "patch")
    inf = G["info"](A)
    code = A["code"]
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    Lc = 2 * P["cut"]
    a = P["patch"] / 2
    fx = P["fixed"]
    yp = P["p"]
    mat_pl = "%s, лист 1 мм" % G["MAT_METAL"]
    vol = lambda names: sum(inf["solids"][n]["vol"] for n in names)
    m_gnd, m_pat = vol([C + "solid2"]) * G["RHO_METAL"], vol([C + "patch"]) * G["RHO_METAL"]
    abs_ = [n for n, s in inf["solids"].items() if s["mat"] == "ABS"]
    m_tot = m_gnd + m_pat + vol(abs_) * 1.05e-3 + vol([C + "solid3"]) * 8.5e-3
    sheets = []
    hatch = lambda mat: "////" if mat == "PEC" else "xx"          # металл — 45°, пластик — сетка (ГОСТ 2.306)

    def section(S, V, y, win, k):
        for n, mat, lp in _section(G, A, y, win):
            if G["_thin"](lp, k):
                V.poly(lp, E.LW_MAIN, fill="k")
            else:
                V.poly(lp, E.LW_MAIN, hatch=hatch(mat))

    def sect_item(y, win, lab, dims, pos):
        """Местный разрез плоскостью y в окне win = (x1, z1, x2, z2), 2:1: волнистая граница, размеры, позиции."""
        def fn(S, k, X0, Y0):
            k2 = 2.0
            V = View(S, k2, X0, Y0, win[0], win[1])
            n0 = G["_mark"](S)
            section(S, V, y, win, k2)
            full = [lp for _, _, lp in _section(G, A, y, (-1e3, -1e3, 1e3, 1e3))]
            G["_wavy_frame"](S, n0, X0, Y0, (win[2] - win[0]) * k2, (win[3] - win[1]) * k2,
                             lambda pt: any(G["inside"](((pt[0] - X0) / k2 + win[0], (pt[1] - Y0) / k2 + win[1]), L)
                                            for L in full))
            apply_dims(V, dims)
            for i, uv, dxy in pos:
                t = V.P(*uv)
                S.leader(t, (t[0] + dxy[0], t[1] + dxy[1]), str(i), ha="left" if dxy[0] >= 0 else "right",
                         size=E.S50, arrow=False, dot=True)
            bb = G["_bbox_since"](S, n0)
            E.view_label(S, X0 + (win[2] - win[0]) * k2 / 2, bb[3] + 6, lab, E.scale_str(k2))
        return fn

    # ---------------- -00: общий вид
    def top(S, k, X0, Y0):
        V = View(S, 1.0, X0 + 75, Y0 + 75)
        V.poly(gnd)
        V.poly(pat)
        for sx in (-1, 1):
            for sy in (-1, 1):
                S.circle(V.P(sx * fx, sy * fx), 3.5)
                S.circle(V.P(sx * fx, sy * fx), 2.0, lw=E.LW_THIN)
        S.circle(V.P(0, yp), 0.65)
        S.circle(V.P(0, yp), 1.5, lw=E.LW_THIN, ls=E.LS_HIDDEN, track=False)
        S.center(V.P(-80, 0), V.P(80, 0))
        S.center(V.P(0, -80), V.P(0, 80))
        for yy, lab in ((yp, "А"), (-fx, "Б")):          # секущие плоскости местных разрезов (ГОСТ 2.305)
            E.cutmark(S, V.P(-85, yy), (1, 0), lab, (0, 1))
            E.cutmark(S, V.P(85, yy), (-1, 0), lab, (0, 1))
        apply_dims(V, [
            ((-75, -75), (75, -75), -12, None, "h"),
            ((-75, -75), (-75, 75), -16, None, "v"),
            ((-a, a), (a, a), ("at", 75, 10), None, "h"),
            ((a, -a), (a, a), ("at", 75, 18), None, "v"),
            ((-fx, -fx), (fx, -fx), ("at", -a, -8), None, "h"),
            ((-fx, -fx), (-fx, fx), ("at", -a, -8), None, "v"),
            ((0, 0), (0, yp), ("at", 0, 26), None, "v"),
            dict(leader=(-a + Lc / 2 - 0.5, -a + Lc / 2 + 0.5), dx=12, dy=-21, text="2 среза %s × 45°" % fm_(Lc)),
            dict(leader=(fx + 2.5, -fx - 2.5), dx=14, dy=-12, text="4 стойки ⌀7"),
            dict(leader=(0.5, yp + 0.5), dx=12, dy=8, text="штырь ⌀%s" % fm_(P["d"])),
        ])
        for i, uv, dxy in ((1, (62, 62), (18, 22)), (2, (-25, 10), (-33, 50))):
            t = V.P(*uv)
            S.leader(t, (t[0] + dxy[0], t[1] + dxy[1]), str(i), ha="left" if dxy[0] >= 0 else "right",
                     size=E.S50, arrow=False, dot=True)

    secA = sect_item(yp, (-15, -10.5, 15, 8.0), "А–А", [
        ((-15, 0), (-15, 3.5), -10, None, "v"),
        ((-15, -1), (-15, 0), ("at", -15, -22), None, "v"),
        ((-0.65, -10), (0.65, -10), -7, "⌀%s", "h"),
        ((-1.5, -10), (1.5, -10), -15, "⌀%s", "h"),
        ((-2, -10), (2, -10), -23, "⌀%s", "h"),
        ((2, -10), (2, -1), 24, None, "v"),
    ], [(6, (0.0, 2.0), (16, 22)), (7, (1.75, -6.0), (36, -4))])
    secB = sect_item(-fx, (-25, -2.5, -5, 8.0), "Б–Б", [
        ((-fx - 3.5, 7.5), (-fx + 3.5, 7.5), 8, "⌀%s", "h"),
        ((-fx - 3.5, 4.5), (-fx - 3.5, 7.5), -10, None, "v"),
        ((-fx + 3.5, 0), (-fx + 3.5, 3.5), 16, None, "v"),
        ((-fx - 2, -2), (-fx + 2, -2), -8, "⌀%s", "h"),
        ((-fx - 3.5, -2), (-fx - 3.5, -1), ("at", -25, -10), None, "v"),
    ], [(3, (-fx - 2.75, 1.75), (-24, -16)), (4, (-fx + 0.5, -1.5), (14, -14)), (5, (-fx + 2.0, 6.0), (18, 12))])
    rows = [["1", code + "-01", "Пластина земли", "1", "%s; %s кг" % (mat_pl, G["mass_str"](m_gnd))],
            ["2", code + "-02", "Пластина патча", "1", "%s; %s кг" % (mat_pl, G["mass_str"](m_pat))],
            ["3", "", "Втулка ⌀7/⌀4 × 3,5", "4", "пластик (в модели ABS εr 2,3)"],
            ["4", "", "Штырь ⌀4 × 6,5 (винт М4)", "4", "пластик (нейлон)"],
            ["5", "", "Колпачок ⌀7 × 3 (гайка М4)", "4", "пластик (нейлон)"],
            ["6", "", "Штырь питания ⌀1,3", "1", "центральный контакт SMA"],
            ["7", "", "Розетка SMA фланцевая", "1", "покупное (в модели коаксиал 1,3/3)"]]
    table = dict(cols=["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], rows=rows,
                 widths=[11, 40, 56, 11, 67], title="Составные части")
    tt0 = ["Металл — пластины 1 мм (в модели PEC), стойки — пластик (в модели ABS εr 2,3).",
           "Коаксиал в модели воздушный 1,3/3 (50 Ом); реально — фланцевая розетка SMA снизу (см. ПАСПОРТ).",
           "Начало координат — центр патча на верхней плоскости земли; STEP/STL — 01_STEP_STL.",
           "Зазор между пластинами 3,5 (задаёт частоту) обеспечить втулками поз. 3; металлический крепёж в зоне "
           "патча не применять."]
    title0 = "%s\nОбщий вид" % product

    def build0(v):
        return G["_sheet_auto"](title0, code + "-00", "", G["mass_str"](m_tot), [top, secA, secB], tt0, [1.0],
                                table=table, ds=v["ds"])
    S, k, _ = G["_best_sheet"](build0, [dict(ds=E.S35), dict(ds=E.S25)])
    G["draw_check"](S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code + "-00", title0, "A3", "1:1; А–А, Б–Б 2:1"))

    # ---------------- -01, -02: пластины
    tt_pl = lambda dxf, extra: [
        "Пластина — лист %s толщиной 1 мм; допускается латунь Л63 или медь М1 толщиной 1 мм." % G["MAT_METAL"],
        "Контур и отверстия — лазерная (гидроабразивная) резка по DXF 1:1 (%s); допуск контура ±0,1." % dxf,
        "Размеры в мм по параметрам проекта CST.",
        "Неуказанные предельные отклонения размеров: отверстий H14, валов h14, остальных ±IT14/2.",
        "Отклонение от плоскостности — не более 0,2 (зазор 3,5 между пластинами задаёт частоту).",
        "Кромки после резки зачистить от грата."] + extra

    def plate_gnd(S, k, X0, Y0):
        V = View(S, 1.0, X0 + 75, Y0 + 75)
        V.poly(gnd)
        for l in gh:
            c, r = _circ(G, l)
            S.circle(V.P(*c), r)
            S.cross(V.P(*c), r, 2.0)
        S.center(V.P(-80, 0), V.P(80, 0))
        S.center(V.P(0, -80), V.P(0, 80))
        apply_dims(V, [
            ((-75, -75), (75, -75), -12, None, "h"),
            ((-75, -75), (-75, 75), -14, None, "v"),
            ((-fx, fx), (fx, fx), ("at", 75, 10), None, "h"),
            ((fx, -fx), (fx, fx), ("at", 75, 10), None, "v"),
            ((0, 0), (0, yp), ("at", 0, -40), None, "v"),
            dict(leader=(fx + 1.4, fx + 1.4), dx=26, dy=18, text="4 отв. ⌀4"),
            dict(leader=(1.0, yp + 1.1), dx=-30, dy=22, text="⌀%s (коаксиал)" % fm_(P["dg"])),
        ])

    def plate_pat(S, k, X0, Y0):
        V = View(S, 1.0, X0 + a, Y0 + a)
        V.poly(pat)
        for l in ph:
            c, r = _circ(G, l)
            S.circle(V.P(*c), r)
            S.cross(V.P(*c), r, 2.0)
        S.circle(V.P(0, yp), P["d"] / 2)
        S.center(V.P(-a - 5, 0), V.P(a + 5, 0))
        S.center(V.P(0, -a - 5), V.P(0, a + 5))
        apply_dims(V, [
            ((-a, -a), (a, -a), -12, None, "h"),
            ((a, -a), (a, a - Lc), 12, None, "v"),
            ((-a, -a + Lc), (-a, a), -12, None, "v"),
            ((a - Lc, a), (a, a), 10, None, "h"),
            ((-a, -a), (-a + Lc, -a), ("at", -a, -22), None, "h"),
            ((-fx, -fx), (fx, -fx), ("at", -a, -22), None, "h"),
            ((0, 0), (0, yp), ("at", 0, 30), None, "v"),
            dict(leader=(fx + 1.4, -fx - 1.4), dx=6, dy=-14, text="4 отв. ⌀4"),
            dict(leader=(-0.5, yp + 0.5), dx=-12, dy=14, text="⌀%s под штырь" % fm_(P["d"])),
        ])

    for nm, fn, cd, ttl, mass, tt in (
            ("Лист2_Пластина_земли", plate_gnd, "-01", "Пластина земли", m_gnd,
             tt_pl("Пластина_земля_1-1.dxf", ["Отверстие ⌀%s — под изолятор розетки SMA (поз. 7 документа %s-00); "
                                              "при изоляторе ⌀4,1 расширить." % (fm_(P["dg"]), code)])),
            ("Лист3_Пластина_патча", plate_pat, "-02", "Пластина патча", m_pat,
             tt_pl("Пластина_патч_1-1.dxf", [
                 "Срезы углов патча — у углов (+x +y) и (−x −y) при штыре на +y (задают направление вращения).",
                 "Отверстие ⌀%s в патче — под штырь SMA (в модели штырь припаян встык, отверстия нет)." % fm_(P["d"])]))):
        title = "%s\n%s" % (ttl, product)

        def build(v, fn=fn, cd=cd, title=title, mass=mass, tt=tt):
            S, k = G["_sheet_auto"](title, code + cd, mat_pl, G["mass_str"](mass), [fn], tt, [1.0], ds=v["ds"])
            if S is not None:
                G["gen_rough_none"](S)
            return S, k
        S, k, _ = G["_best_sheet"](build, [dict(ds=E.S35), dict(ds=E.S25)])
        G["draw_check"](S, pdf, d / (nm + ".png"), logl)
        sheets.append((nm, code + cd, title, "A3", "1:1"))
    pdf.close()
    if not A.get("_redraw"):             # DXF 1:1 пластин для лазерной резки
        import ezdxf
        for nm, outer, holes, extra in (("Пластина_земля_1-1.dxf", gnd, gh, []),
                                        ("Пластина_патч_1-1.dxf", pat, ph, [((0.0, yp), P["d"] / 2)])):
            doc = ezdxf.new("R2010")
            doc.layers.add("CUT", color=7)
            msp = doc.modelspace()
            msp.add_lwpolyline([tuple(p) for p in outer], close=True, dxfattribs={"layer": "CUT"})
            for l in holes:
                c, r = _circ(G, l)
                msp.add_circle(c, r, dxfattribs={"layer": "CUT"})
            for c, r in extra:
                msp.add_circle(c, r, dxfattribs={"layer": "CUT"})
            doc.saveas(str(d / nm))
    G["readme_drawings"](d, product, sheets, ", общий вид — ГОСТ 2.109/2.119", [
        "Пластина_земля_1-1.dxf, Пластина_патч_1-1.dxf — контуры пластин 1:1 (мм модели, слой CUT) для лазерной резки "
        "— не чертежи."])
    return sheets


