# -*- coding: utf-8 -*-
"""Правка ghpkg.drawings_metal: антенна — чертёж общего вида МГТУ.46465х.ННН ВО из 2 листов, ТТ только на листе 1;
readme_drawings — текст об обозначениях."""
p = r"C:\WORK\gh_ant\ghpkg.py"
s = open(p, encoding="utf-8").read()


def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a[:80], s.count(a))
    s = s.replace(a, b)


rep('''         "Каждый лист — отдельный документ со своим обозначением (форма 1, «Листов 1»). Графы «Разраб.», «Пров.», "
         "«Т.контр.», «Н.контр.», «Утв.», литера и организация не заполнены — заполняются при оформлении.", "",''',
    '''         "Обозначения — по ГОСТ 2.201: МГТУ.ХХХХХХ.ННН (МГТУ — условный код организации, ХХХХХХ — код "
         "классификационной характеристики по классификатору ЕСКД, ННН — регистрационный номер из блока 001–099 "
         "семейства). Листы одного документа имеют одно обозначение и одно наименование; основная надпись — форма 1 на "
         "всех листах («Листов N» — на листе 1); технические требования — на листе 1 (ГОСТ 2.316). Графы «Разраб.», "
         "«Пров.», «Т.контр.», «Н.контр.», «Утв.», литера и организация не заполнены — заполняются при оформлении.", "",''')
rep('''    L += ["", "Дополнение (наглядные изображения без рамки, не документы ЕСКД):"] + \\
         ["  " + x for x in (addition or ["04_Характеристики\\\\Модель_*.png — виды модели CST."])]''',
    '''    L += ["", "Дополнение (наглядные изображения, не документы ЕСКД):",
          "  Наглядный_чертёж.pdf, Наглядный_лист*.png — наглядный цветной чертёж: общий вид по материалам, главные "
          "размеры, состав, сборка и подключение, характеристики из ПАСПОРТ.txt."] + \\
         ["  " + x for x in (addition or ["04_Характеристики\\\\Модель_*.png — виды модели CST."])]''')

# ---- drawings_metal
rep('''    code = A.get("code", "GH-" + A["id"].upper()[:12])
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    pad = A.get("sheet_pad", (50, 60))''', '''    code = A["code"] + "ВО"              # МГТУ.46465х.ННН ВО — чертёж общего вида антенны (2 листа)
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    pad = A.get("sheet_pad", (50, 60))''')
rep('''    tt0 = ["* Размеры для справок."] + list(getattr(mod, "notes_metal", lambda P: [])(P)[:3]) + [
        A.get("hatch_note_ru", "Разрез плоскостью через ось излучения; металл — в модели идеальный проводник (PEC)."
              ).replace("точки", "сетка"),
        "Габариты в мм по модели CST; STEP/STL — папка 01_STEP_STL; размеры тракта — по документу %s-01." % code]
    rows = []''', '''    # ТТ — только на листе 1 (ГОСТ 2.316): общие указания + указания к разрезу с размерами (лист 2)
    tt0 = (["* Размеры для справок."] + list(getattr(mod, "notes_metal", lambda P: [])(P)[:3]) +
           ["Размеры тракта — см. лист 2. Модель (формат STEP) — папка 01_STEP_STL."] +
           list(getattr(mod, "notes_metal2", lambda P: [])(P)) +
           ["Внутренние размеры (тракт) — определяющие; толщина стенок — по технологии изготовления.",
            ("Допускается замена материала на %s." % MAT_METAL_ALT) if all_metal else
            ("Металлические детали допускается изготавливать из %s." % MAT_METAL_ALT),
            "Неуказанные предельные отклонения размеров: отверстий H14, валов h14, остальных ±IT14/2."] +
           list(getattr(mod, "tt_metal", lambda P: [])(P)))
    rows = []''')
rep('''    title0 = "%s\\nОбщий вид" % product

    def build0(v):
        return _sheet_auto(title0, code + "-00", "", mass_str(mtot), [main00], tt0, ks, table=table0,
                           ds=v["ds"])
    S, k, _ = _best_sheet(build0, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code + "-00", title0, "A3", E.scale_str(k), S.dsize))

    # ---- документ -01: разрез с размерами''', '''    title0 = "%s\\nЧертёж общего вида" % product

    def build0(v):
        return _sheet_auto(title0, code, "", mass_str(mtot), [main00], tt0, ks, table=table0,
                           ds=v["ds"], sheet="1", sheets="2")
    S, k, _ = _best_sheet(build0, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code + ", лист 1", title0, "A3", E.scale_str(k), S.dsize))

    # ---- лист 2 того же документа: разрез с размерами''')
rep('''    mats = "; ".join("%s — %s" % (p["name"], MAT_METAL if p["mat"] == "metal" else p["mat"]) for p in parts)
    tt1 = list(getattr(mod, "notes_metal2", lambda P: [])(P)) + [
        "Размеры в мм по параметрам и истории проекта CST.",
        "Внутренние размеры (тракт) — определяющие; толщина стенок — по технологии изготовления.",
        ("Допускается замена материала на %s." % MAT_METAL_ALT) if all_metal else
        ("Материал: %s; металл допускается заменить на %s." % (mats, MAT_METAL_ALT)),
        "Неуказанные предельные отклонения размеров: отверстий H14, валов h14, остальных ±IT14/2."] + \\
        list(getattr(mod, "tt_metal", lambda P: [])(P))
    title1 = "%s\\nРазрез с размерами" % product

    def build1(v):
        return _sheet_auto(title1, code + "-01", MAT_METAL if all_metal else "", mass_str(mtot) if all_metal else "",
                           [main01], tt1, ks, rough="Ra 3,2", ds=v["ds"])
    S, k, _ = _best_sheet(build1, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист2_Разрез.png", logl)
    sheets.append(("Лист2_Разрез", code + "-01", title1, "A3", E.scale_str(k), S.dsize))''',
    '''    title1 = title0                      # тот же документ — то же наименование

    def build1(v):
        return _sheet_auto(title1, code, "", mass_str(mtot), [main01], [], ks, rough="Ra 3,2", ds=v["ds"],
                           sheet="2", sheets="")
    S, k, _ = _best_sheet(build1, [dict(ds=E.S35), dict(ds=E.S25)])
    draw_check(S, pdf, d / "Лист2_Разрез.png", logl)
    sheets.append(("Лист2_Разрез", code + ", лист 2", title1, "A3", E.scale_str(k), S.dsize))''')
open(p, "w", encoding="utf-8").write(s)
print("ok")
