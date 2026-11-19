# -*- coding: utf-8 -*-
"""Отчёт ГОСТ 7.32 по печатной ЛПА X-диапазона на титуле примера (как отчёт по билету 24).
  lpda_report.py final_tag   (python 3.12)"""
import json
import os
import re
import sys
from pathlib import Path

import docx
import numpy as np
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

sys.path.insert(0, r"C:\Users\koste\HFSS\scripts")
sys.path.insert(0, str(Path(__file__).parent))
from omml import E, val, r, p, seq, frac, sub, sup, rad, par, func, equation  # noqa: E402
import lpda_calc as LC  # noqa: E402
from lpda_post import load, span  # noqa: E402

TAG = sys.argv[1] if len(sys.argv) > 1 else "final"
ROOT = Path(r"C:\Users\koste\HFSS\LPDA_X")
FIG = ROOT / "fig" / TAG
FW = FIG / "word"
SRC = r"C:\Users\koste\HFSS\report\example.docx"
OUT = ROOT / "report" / "Отчет_ЛПА_X_РЛ1-114_Соломонов.docx"
OUT.parent.mkdir(exist_ok=True)
S = json.load(open(FIG / "summary.json", encoding="utf-8"))
VAR = {k: float(v) for k, v in S["vars"].items()}
NN = int(S["N"])
mm = lambda k: VAR[k] * 1e3


def c(v, n=2):
    return ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")


d = docx.Document(SRC)
body = d.element.body
P = d.paragraphs


def set_runs(pp, text, bold=None, size=None):
    for rr in pp.runs[1:]:
        rr._element.getparent().remove(rr._element)
    if not pp.runs:
        pp.add_run("")
    rr = pp.runs[0]; rr.text = text
    if bold is not None:
        rr.bold = bold
    if size is not None:
        rr.font.size = Pt(size)


def add_rich(pp, text, size=None, bold=None, italic=None):
    """Мини-разметка: _{нижний}, ^{верхний}, *курсив*."""
    for part in re.split(r"(_\{[^}]*\}|\^\{[^}]*\}|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("_{"):
            rr = pp.add_run(part[2:-1]); rr.font.subscript = True
        elif part.startswith("^{"):
            rr = pp.add_run(part[2:-1]); rr.font.superscript = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            rr = pp.add_run(part[1:-1]); rr.italic = True
        else:
            rr = pp.add_run(part)
        if size:
            rr.font.size = Pt(size)
        if bold is not None:
            rr.bold = bold
        if italic:
            rr.italic = True
    return pp


set_runs(P[8], "ПО ДОМАШНЕМУ ЗАДАНИЮ", bold=True)
set_runs(P[9], "по дисциплине «Проектирование ФАР и АФАР»", bold=False)
P[9].alignment = WD_ALIGN_PARAGRAPH.CENTER
set_runs(P[10], "ПРОЕКТИРОВАНИЕ ПЕЧАТНОЙ ЛОГОПЕРИОДИЧЕСКОЙ АНТЕННЫ ДИАПАЗОНА X", bold=True)
set_runs(P[11], "", bold=True)
add_rich(P[11], "(f_{0} = 10 ГГц, Δf/f_{0} = 25 %, КСВН ≤ 1,4)", bold=True)
for rr in P[22].runs:
    if rr.text == "1-91":
        rr.text = "1-114"
for fp in d.sections[0].first_page_footer.paragraphs:
    for rr in fp.runs:
        if "2025" in rr.text:
            rr.text = rr.text.replace("2025", "2026")
anchor = P[30]._element
sib = anchor.getnext()
while sib is not None:
    nxt = sib.getnext()
    if sib.tag != qn("w:sectPr"):
        body.remove(sib)
    sib = nxt

TEXT_STYLE = "Параграф"
fig_no = [0]; tab_no = [0]; eq_no = [0]


def para(text, style=TEXT_STYLE, align=None, indent=True, keep_next=False):
    pp = d.add_paragraph(style=style)
    add_rich(pp, text)
    pf = pp.paragraph_format
    if align is not None:
        pp.alignment = align
    if not indent:
        pf.first_line_indent = Cm(0)
    pf.space_after = Pt(0); pf.space_before = Pt(0)
    if keep_next:
        pf.keep_with_next = True
    return pp


def bullet(text):
    return para("– " + text)


def heading(text, level=1, structural=False, new_page=True):
    pp = d.add_paragraph(style="Heading %d" % level)
    rr = pp.add_run(text); rr.bold = True; rr.font.size = Pt(14)
    pf = pp.paragraph_format
    pf.space_before = Pt(0); pf.space_after = Pt(12); pf.keep_with_next = True; pf.line_spacing = 1.5
    if structural:
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pf.first_line_indent = Cm(0)
    else:
        pp.alignment = WD_ALIGN_PARAGRAPH.LEFT; pf.first_line_indent = Cm(1.25)
    if level == 2:
        pf.space_before = Pt(12)
    if new_page and level == 1:
        pf.page_break_before = True
    return pp


def figure(path, caption, width_cm=16.0):
    fig_no[0] += 1
    pp = d.add_paragraph(style="Normal")
    pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = pp.paragraph_format
    pf.first_line_indent = Cm(0); pf.keep_with_next = True; pf.space_before = Pt(6); pf.line_spacing = 1.0
    pp.add_run().add_picture(str(path), width=Cm(width_cm))
    cp = d.add_paragraph(style="Normal")
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER; cp.paragraph_format.first_line_indent = Cm(0)
    cp.paragraph_format.space_after = Pt(12)
    add_rich(cp, "Рисунок %d – %s" % (fig_no[0], caption))
    return fig_no[0]


def set_cell_border(cell):
    tcPr = cell._element.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement("w:%s" % edge)
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); e.set(qn("w:color"), "000000")
        b.append(e)
    tcPr.append(b)


def table(caption, header, rows, widths_cm, align_first_left=True, size=12):
    tab_no[0] += 1
    cp = d.add_paragraph(style="Normal")
    cp.paragraph_format.first_line_indent = Cm(0); cp.paragraph_format.keep_with_next = True
    cp.paragraph_format.space_before = Pt(6)
    add_rich(cp, "Таблица %d – %s" % (tab_no[0], caption))
    t = d.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    for ri, row in enumerate([header] + rows):
        for ci, v in enumerate(row):
            cell = t.cell(ri, ci); cell.width = Cm(widths_cm[ci]); set_cell_border(cell)
            cpp = cell.paragraphs[0]
            cpp.paragraph_format.first_line_indent = Cm(0); cpp.paragraph_format.line_spacing = 1.0
            cpp.paragraph_format.space_after = Pt(0)
            cpp.alignment = WD_ALIGN_PARAGRAPH.LEFT if (ci == 0 and align_first_left and ri > 0) else WD_ALIGN_PARAGRAPH.CENTER
            add_rich(cpp, str(v), size=size, bold=(ri == 0))
            if ri == 0:
                trPr = t.rows[0]._tr.get_or_add_trPr(); hh = OxmlElement("w:tblHeader"); trPr.append(hh)
    sp = d.add_paragraph(style="Normal"); sp.paragraph_format.space_after = Pt(0)
    return tab_no[0]


def eq(items):
    eq_no[0] += 1
    equation(d, items, eq_no[0])
    return eq_no[0]


def field_run(pp, instr, placeholder=""):
    rr = pp.add_run(); fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin"); rr._r.append(fc)
    rr = pp.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; rr._r.append(it)
    rr = pp.add_run(); fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "separate"); rr._r.append(fc)
    pp.add_run(placeholder)
    rr = pp.add_run(); fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end"); rr._r.append(fc)


# ------------------------------------------------------------------ данные
j, f, s, v = load(TAG)
sel = (f >= 8.75) & (f <= 11.25)
win = (f >= 8.75 - 0.3) & (f <= 11.25 + 0.3)
i0 = int(np.argmin(np.where(win, v, 99)))
F0, VMIN = float(f[i0]), float(v[i0])                 # центральная частота = минимум КСВН (правило пользователя)
lo = hi = i0
while lo > 0 and v[lo - 1] <= 1.4:
    lo -= 1
while hi < len(f) - 1 and v[hi + 1] <= 1.4:
    hi += 1
FL, FH = float(f[lo]), float(f[hi])
FL_TXT, FH_TXT = c(FL, 2), c(FH, 2)
BWREL = 100 * (FH - FL) / F0
EDGE = lo == 0 or hi == len(f) - 1
BW_TXT = ("не менее " if EDGE else "") + c(BWREL, 0)
EDGE_NOTE = (" Граница %s ГГц совпадает с краем расчёта, фактическая полоса шире." % (FL_TXT if lo == 0 else FH_TXT)) if EDGE else ""
VMAXB = float(v[sel].max())
FF = S["ff"]
G = S["gain"]
D0 = LC.design(0.90, 0.16)                             # исходный расчёт
DF = LC.design(VAR["tau"], VAR["sig"])                 # итоговые tau, sigma
Zps = LC.z_ps(mm("wb"))

# ------------------------------------------------------------------ РЕФЕРАТ
heading("РЕФЕРАТ", structural=True)
pp = para("Отчёт ")
field_run(pp, " NUMPAGES ", "-")
add_rich(pp, " с., %d рис., %d табл., 8 источн.")
REF_PARA = pp
para("ЛОГОПЕРИОДИЧЕСКАЯ АНТЕННА, ПЕЧАТНАЯ АНТЕННА, ДИАПАЗОН X, ДВУХПРОВОДНЫЙ ФИДЕР, КСВН, "
     "ДИАГРАММА НАПРАВЛЕННОСТИ, КОЭФФИЦИЕНТ УСИЛЕНИЯ, HFSS")
para("Объект исследования – печатная логопериодическая антенна (ЛПА) диапазона X.")
para("Цель работы – получить относительную ширину полосы не менее 25 % около частоты 10 ГГц при КСВН не "
     "более 1,4 и определить характеристики направленности.")
para("Размеры антенны найдены инженерным методом Кэррела и уточнены моделированием методом конечных "
     "элементов в пакете Ansys HFSS 2024 R2. Рассчитано шесть вариантов конструкции.")
para("Итоговая антенна выполнена на плате RO4003C толщиной 0,508 мм и содержит %d диполей. Во всей полосе "
     "8,75-11,25 ГГц КСВН не превышает %s. Минимум КСВН %s находится на частоте %s ГГц. Полоса по уровню КСВН 1,4 "
     "составляет %s-%s ГГц, или %s %% от этой частоты. Коэффициент усиления в рабочей полосе %s-%s дБи." %
     (NN, c(VMAXB), c(VMIN), c(F0), FL_TXT, FH_TXT, BW_TXT, c(min(G["G"]), 1), c(max(G["G"]), 1)))

heading("СОДЕРЖАНИЕ", structural=True)
pp = d.add_paragraph(style="Normal"); pp.paragraph_format.first_line_indent = Cm(0)
field_run(pp, ' TOC \\o "1-2" \\h \\z \\u ', "Для построения содержания обновите поле (F9).")

# ------------------------------------------------------------------ ВВЕДЕНИЕ
heading("ВВЕДЕНИЕ", structural=True)
para("Задание: спроектировать печатную логопериодическую антенну (printed log-periodic antenna) диапазона X "
     "с относительной шириной полосы 25 % и КСВН не более 1,4. Работа включает три части:")
bullet("основной принцип работы и способы возбуждения;")
bullet("расчёт и моделирование с использованием пакетов прикладных программ;")
bullet("оформление результатов по ГОСТ.")
para("Центральная частота в задании не указана. Принята частота 10 ГГц, середина диапазона X. Тогда полоса "
     "25 % составляет 8,75-11,25 ГГц. Требования сведены в таблицу 1.", keep_next=True)
table("Требования к антенне", ["Параметр", "Значение"],
      [["Диапазон частот", "X (8-12 ГГц)"],
       ["Центральная частота f_{0}", "10 ГГц"],
       ["Относительная ширина полосы Δf/f_{0}", "25 %"],
       ["Рабочая полоса f_{н}-f_{в}", "8,75-11,25 ГГц"],
       ["Допустимый КСВН в полосе", "не более 1,4"],
       ["Волновое сопротивление тракта", "50 Ом"],
       ["Исполнение", "печатная плата"]], [9.5, 6.5])
para("Расчёт выполнен в пакете Ansys HFSS 2024 R2. Отчёт оформлен по ГОСТ 7.32.")

# ------------------------------------------------------------------ 1
heading("1 Принцип работы и способы возбуждения")
heading("1.1 Логопериодическая антенна", level=2, new_page=False)
para("Логопериодическая антенна относится к частотно-независимым антеннам. Её размеры подчиняются "
     "геометрической прогрессии. Длины диполей L_{n} и их расстояния R_{n} до вершины антенны связаны "
     "периодом структуры τ [1, 2, 7]:", keep_next=True)
eq(seq(r("τ"), p(" = "), frac(sub(r("L"), seq(r("n"), p("+1"))), sub(r("L"), r("n"))), p(" = "),
       frac(sub(r("R"), seq(r("n"), p("+1"))), sub(r("R"), r("n")))))
para("Вторым параметром служит относительное расстояние между диполями σ:", keep_next=True)
eq(seq(r("σ"), p(" = "), frac(sub(r("d"), r("n")), seq(p("2"), sub(r("L"), r("n"))))))
para("где d_{n} – расстояние между диполями n и n + 1. Параметры τ и σ задают угол раскрыва антенны 2α:",
     keep_next=True)
eq(seq(func("tg", r("α")), p(" = "), frac(seq(p("1 − "), r("τ")), seq(p("4"), r("σ")))))
para("Если частоту увеличить в 1/τ раз, антенна совпадёт сама с собой после сдвига на один диполь. "
     "Поэтому входное сопротивление и ДН периодически повторяются по логарифму частоты с периодом ln(1/τ). "
     "При τ, близком к единице, изменения внутри периода малы. Тогда характеристики почти не зависят от частоты.")
para("Диполи соединены двухпроводным фидером с перекрещиванием между соседними диполями. Антенну возбуждают "
     "со стороны коротких диполей. На каждой частоте излучает в основном активная область. Это 2-4 диполя "
     "с длиной около половины длины волны. Короткие диполи перед активной областью имеют ёмкостный характер "
     "и излучают слабо. Они служат продолжением фидера. До длинных диполей за активной областью энергия "
     "почти не доходит. Перекрещивание фидера создаёт сдвиг фаз 180° между соседними диполями. Вместе с "
     "запаздыванием в фидере это даёт волну, бегущую к вершине. Поэтому максимум излучения направлен в сторону "
     "коротких диполей. С ростом частоты активная область смещается к вершине.")
para("Рабочая полоса ограничена длиной самого длинного диполя снизу и самого короткого сверху. Активная "
     "область занимает конечный участок, поэтому размеры берут с запасом. Ширина активной области B_{ар} "
     "по Кэррелу [3]:", keep_next=True)
eq(seq(sub(r("B"), p("ар")), p(" = 1,1 + 7,7"), sup(par(seq(p("1 − "), r("τ"))), p("2")), func("ctg", r("α"))))
para("Полоса структуры B_{s} и число диполей N:", keep_next=True)
eq(seq(sub(r("B"), r("s")), p(" = "), r("B"), p("·"), sub(r("B"), p("ар")), p(",    "), r("N"), p(" = 1 + "),
       frac(func("ln", sub(r("B"), r("s"))), func("ln", par(frac(p("1"), r("τ")))))))
para("где B = f_{в}/f_{н} – требуемое отношение граничных частот.")
para("Входное сопротивление ЛПА почти активное. Оно определяется волновым сопротивлением фидера Z_{0} и "
     "средним волновым сопротивлением диполей Z_{a} [3]:", keep_next=True)
eq(seq(sub(r("R"), p("вх")), p(" = "), frac(sub(r("Z"), p("0")), rad(seq(p("1 + "), frac(sub(r("Z"), p("0")),
       seq(p("4"), r("σ"), p("′"), sub(r("Z"), r("a"))))))), p(",    "), r("σ"), p("′ = "), frac(r("σ"), rad(r("τ")))))
eq(seq(sub(r("Z"), r("a")), p(" = 120"), par(seq(func("ln", frac(r("L"), r("d"))), p(" − 2,25")))))
para("где d – эквивалентный диаметр проводника диполя. Для плоской полоски шириной w принимают d = w/2.")
heading("1.2 Печатная ЛПА", level=2, new_page=False)
para("В печатной ЛПА [4] фидер образован двумя одинаковыми полосками (штангами) на разных сторонах платы. "
     "Полоски лежат одна над другой и образуют двухпроводную полосковую линию. Каждый диполь состоит из двух "
     "плеч. Одно плечо соединено с верхней штангой, другое с нижней. У соседних диполей плечи переходят на "
     "противоположные стороны. Так без перемычек выполняется перекрещивание фидера. Конструкция технологична "
     "и повторяема, её изготавливают обычным травлением двусторонней платы.")
heading("1.3 Способы возбуждения", level=2, new_page=False)
para("Фидер ЛПА симметричный, а тракт обычно коаксиальный. Поэтому возбуждение должно включать "
     "симметрирование. Применяют следующие способы [2, 4]:", keep_next=True)
bullet("коаксиальный кабель, уложенный вдоль штанги от заднего конца антенны («бесконечный» симметрирующий "
       "трансформатор). Оплётка припаяна к одной штанге, центральный проводник у вершины проходит через "
       "плату к другой штанге. Ток по наружной поверхности оплётки не возникает, так как кабель лежит "
       "внутри конструкции, где поле фидера мало;")
bullet("коаксиальный разъём у вершины антенны (торцевой SMA). Корпус соединяют с одной штангой, центральный "
       "вывод с другой. Способ прост, но кабель проходит в направлении излучения и немного искажает ДН;")
bullet("микрополосковая линия с плавным переходом. Земляной слой линии постепенно сужается до ширины штанги "
       "и превращается в двухпроводную линию. Переход одновременно выполняет симметрирование и трансформацию "
       "сопротивления;")
bullet("копланарная или щелевая линия с переходом на двухпроводную линию.")
para("Сопротивление 50 Ом получают выбором волнового сопротивления фидера Z_{0} по формуле (6). "
     "Задний конец фидера замыкают перемычкой на расстоянии около λ_{max}/8 за самым длинным диполем [3]. "
     "Короткозамкнутый шлейф ослабляет отражение от конца фидера на нижних частотах.")
para("В модели антенна возбуждается сосредоточенным портом 50 Ом между штангами у вершины. Это соответствует "
     "первым двум способам без учёта кабеля.")

# ------------------------------------------------------------------ 2
heading("2 Расчёт и моделирование")
heading("2.1 Инженерный расчёт", level=2, new_page=False)
para("Для умеренного усиления около 8-9 дБи выбраны τ = 0,90 и σ = 0,16. Значение σ близко к оптимальному "
     "σ_{опт} = 0,243τ − 0,051 = %s [1]. По формулам (3)-(5) получены α = %s°, B_{ар} = %s, B_{s} = %s, "
     "N = %s. Принято N = %d." % (c(0.243 * 0.9 - 0.051, 3), c(D0["alpha_deg"]), c(D0["Bar"]), c(D0["Bs"]),
                                  c(D0["N"]), D0["Nint"]))
para("Плата выбрана из материала RO4003C (ε_{r} = 3,55, tg δ = 0,0027) толщиной 0,508 мм [5]. Диполь лежит на "
     "тонкой плате, и большая часть его поля проходит в воздухе. Поэтому эффективная проницаемость для диполя "
     "близка к единице. В начальном расчёте принято ε_{эфф} = %s. Длина самого длинного диполя рассчитана "
     "с запасом √B_{ар} по нижней частоте:" % c(D0["eps_d"]), keep_next=True)
eq(seq(sub(r("L"), p("1")), p(" = "), frac(seq(sub(r("λ"), p("н")), rad(sub(r("B"), p("ар")))),
       seq(p("2"), rad(sub(r("ε"), p("эфф"))))), p(" = %s мм" % c(D0["L"][0]))))
para("Среднее волновое сопротивление диполей шириной 0,8 мм по формуле (7) около %s Ом. Для R_{вх} = 50 Ом "
     "по формуле (6) нужно Z_{0} ≈ %s Ом." % (c(json.load(open(ROOT / "design.json"))["Za"], 0),
                                              c(json.load(open(ROOT / "design.json"))["Z0"], 0)))
para("Волновое сопротивление двухпроводной полосковой линии из полосок шириной w на плате толщиной h равно "
     "удвоенному сопротивлению микрополосковой линии той же ширины на плате толщиной h/2. Расчёт по "
     "формулам Хаммерстада [6] дал ширину штанги около 1,1 мм (%s Ом). Начальные размеры приведены в "
     "таблице 2." % c(LC.z_ps(1.1), 0), keep_next=True)
table("Начальные размеры диполей (τ = 0,90, σ = 0,16)", ["n", "L_{n}, мм", "R_{n}, мм"],
      [[str(k + 1), c(D0["L"][k]), c(D0["R"][k])] for k in range(D0["Nint"])], [2.0, 4.0, 4.0], align_first_left=False)

heading("2.2 Модель в HFSS", level=2, new_page=False)
para("Модель построена в пакете Ansys HFSS 2024 R2 [8] параметрически. Все размеры выражены через τ, σ, L_{1}, ширину первого диполя w_{1} "
     "и ширину штанги w_{ш}. Длины диполей L_{n} = L_{1}τ^{n−1}, ширины w_{n} = w_{1}τ^{n−1}, но не меньше "
     "0,35 мм. Самый короткий диполь находится в начале координат. Ось антенны совпадает с осью z, максимум "
     "излучения направлен в +z. Диполи параллельны оси x, плата лежит в плоскости xz.")
para("Медь задана идеальным проводником на обеих сторонах платы. Антенна помещена в воздушный параллелепипед. "
     "Его грани удалены от платы на 12 мм, это больше четверти длины волны на нижней частоте расчёта 7,5 ГГц "
     "(10 мм). На гранях задано условие излучения. Порт сосредоточенный, 50 Ом, расположен на торце платы "
     "у вершины между верхней и нижней штангами.")
para("Сетка строилась адаптивно сразу на трёх частотах 8,75, 10 и 11,25 ГГц до сходимости ΔS ≤ 0,02. "
     "Адаптация на одной верхней частоте даёт грубую сетку на длинных диполях. Для итогового варианта сходимость "
     "достигнута за 20 проходов, сетка содержит 281 тыс. тетраэдров, ΔS = 0,006. Частотные характеристики "
     "рассчитаны интерполяционным методом в полосе 7,5-12,5 ГГц с шагом 25 МГц. ДН рассчитаны в отдельных "
     "точках 8,75, 9,375, 10, 10,625 и 11,25 ГГц.")
if (FW / "model_iso.png").exists() or (FIG / "model_iso.png").exists():
    figure(FIG / "model_iso.png", "Модель антенны в HFSS", 14.0)

heading("2.3 Подбор параметров", level=2, new_page=False)
VARS = [("v0", "исходный расчёт"), ("v1", "уменьшены диполи, N = 9"), ("v2", "τ = 0,92, N = 11"),
        ("v3", "масштаб 1,05, N = 12"), ("v4", "v2 + перемычка фидера"), ("v5", "масштаб 1,06, N = 12, перемычка")]
rows = []
for tg, desc in VARS:
    pth = ROOT / "res" / tg / "s11.json"
    if not pth.exists():
        continue
    jj, ff_, ss, vv = load(tg)
    sl = (ff_ >= 8.75) & (ff_ <= 11.25)
    b = span(ff_, vv, 1.4)
    fj = json.load(open(ROOT / "res" / tg / "ff.json"))
    gg = [max(max(x["phi0"]), max(x["phi90"])) for x in fj.values()]
    vrs = jj["vars"]
    rows.append([tg[1:], desc, c(float(vrs["tau"])), str(jj["N"]), c(float(vrs["L1"]) * 1e3, 1), c(vv[sl].max()),
                 "нет" if not b else "%s-%s" % (c(b[0], 2), c(b[1], 2)), "%s-%s" % (c(min(gg), 1), c(max(gg), 1))])
para("Результаты расчёта вариантов сведены в таблицу 3. Полоса по КСВН 1,4 указана в пределах расчёта "
     "7,5-12,5 ГГц.", keep_next=True)
table("Варианты конструкции", ["№", "Изменение", "τ", "N", "L_{1}, мм", "КСВН_{max} в 8,75-11,25 ГГц",
                               "КСВН ≤ 1,4, ГГц", "КУ, дБи"], rows, [0.8, 4.0, 1.1, 0.9, 1.4, 2.4, 2.6, 1.9], size=11)
para("Исходный вариант (№ 0) оказался смещён вниз по частоте. Фактическая эффективная проницаемость "
     "для диполей больше принятой. После уменьшения диполей (№ 1) КСВН в полосе снизился до 1,45, но "
     "входное сопротивление колебалось от 38 до 66 Ом. Размах колебаний уменьшен увеличением τ до 0,92 "
     "(№ 2). На частотных зависимостях вариантов без перемычки видны узкие выбросы КСВН и провалы КУ. Это "
     "резонансы открытого заднего конца фидера. Перемычка между штангами за самым длинным диполем (№ 4, 5) "
     "их устранила. Вариант № 5 должен был сдвинуть минимум КСВН к 10 ГГц, но согласование ухудшилось "
     "(КСВН до 1,77). Итоговым принят вариант № 4.")
para("Центральной частотой f_{0} считается частота минимума КСВН. Варианты подбирались так, чтобы "
     "минимум КСВН находился внутри рабочей полосы, а КСВН не превышал 1,4 во всей полосе.")

heading("2.4 Характеристики итогового варианта", level=2, new_page=False)
para("Эскиз итоговой антенны приведён на рисунке %d. Тёмным показан верхний слой меди, светлым нижний. "
     "Размеры всех диполей даны в разделе 3." % (fig_no[0] + 1), keep_next=True)
figure(FIG / "sketch.png", "Эскиз печатной ЛПА (вид сверху, размеры в мм)", 16.5)
para("Частотная зависимость КСВН приведена на рисунке %d. Во всей полосе 8,75-11,25 ГГц КСВН не превышает "
     "%s. На границах полосы КСВН равен %s и %s, на частоте 10 ГГц %s. Минимум КСВН %s находится на частоте "
     "f_{0} = %s ГГц. КСВН не превышает 1,4 в полосе %s-%s ГГц. Это %s %% от f_{0}, требование 25 %% выполнено "
     "с запасом.%s" % (fig_no[0] + 1, c(VMAXB), c(S["vswr_at"]["8.75"]), c(S["vswr_at"]["11.25"]), c(S["vswr_at"]["10"]),
                     c(VMIN), c(F0), FL_TXT, FH_TXT, BW_TXT, EDGE_NOTE), keep_next=True)
figure(FW / ("Рис%d_КСВН.png" % 1), "Частотная зависимость КСВН (серым показана полоса 8,75-11,25 ГГц, "
       "красная линия КСВН = 1,4)")
para("Входное сопротивление (рисунок %d) колеблется около 50 Ом. Реактивная часть мала во всей полосе. "
     "Так проявляется частотная независимость ЛПА." % (fig_no[0] + 1), keep_next=True)
figure(FW / "Рис2_Zвх.png", "Входное сопротивление антенны: 1 – активная часть; 2 – реактивная часть")
E10, H10 = FF["10"]["E"], FF["10"]["H"]
para("Нормированные ДН в плоскостях E и H приведены на рисунках %d и %d. Плоскость E (φ = 0°) совпадает с "
     "плоскостью диполей, плоскость H (φ = 90°) перпендикулярна плате. Угол θ отсчитывается от оси антенны. "
     "Максимум излучения на всех частотах направлен вдоль оси в сторону коротких диполей. На частоте 10 ГГц "
     "ширина главного лепестка по уровню −3 дБ составляет %s° в плоскости E и %s° в плоскости H. Отношение "
     "излучения вперёд и назад %s дБ. Форма ДН мало меняется в рабочей полосе." %
     (fig_no[0] + 1, fig_no[0] + 2, c(E10["bw"], 0), c(H10["bw"], 0), c(E10["fb"], 0)), keep_next=True)
figure(FW / "Рис3_ДН_плоскость_E.png", "Нормированная ДН в плоскости E: 1 – 8,75 ГГц; 2 – 10 ГГц; 3 – 11,25 ГГц")
figure(FW / "Рис4_ДН_плоскость_H.png", "Нормированная ДН в плоскости H: 1 – 8,75 ГГц; 2 – 10 ГГц; 3 – 11,25 ГГц")
para("Коэффициент усиления в направлении максимума показан на рисунке %d. В рабочей полосе он составляет "
     "%s-%s дБи." % (fig_no[0] + 1, c(min(G["G"]), 1), c(max(G["G"]), 1)), keep_next=True)
figure(FW / "Рис5_КУ.png", "Коэффициент усиления в направлении максимума")
if (FIG / "ff3d.png").exists():
    para("Объёмная ДН на частоте 10 ГГц приведена на рисунке %d." % (fig_no[0] + 1), keep_next=True)
    figure(FIG / "ff3d.png", "Объёмная ДН (КУ, дБи) на частоте 10 ГГц", 13.0)
rows = []
for fq in sorted(FF, key=float):
    e_, h_ = FF[fq]["E"], FF[fq]["H"]
    rows.append([c(float(fq), 2), c(float(np.interp(float(fq), f, v))), c(max(e_["G"], h_["G"]), 1),
                 c(e_["bw"], 0), c(h_["bw"], 0), c(e_["fb"], 0)])
para("Основные характеристики сведены в таблицу %d." % (tab_no[0] + 1), keep_next=True)
table("Характеристики антенны", ["f, ГГц", "КСВН", "КУ, дБи", "2θ_{0,5} E, град", "2θ_{0,5} H, град",
                                 "Вперёд/назад, дБ"], rows, [2.2, 2.0, 2.2, 3.0, 3.0, 3.2], align_first_left=False)

# ------------------------------------------------------------------ 3
heading("3 Конструкция антенны")
para("Антенна выполнена на двусторонней плате RO4003C толщиной 0,508 мм с медью 35 мкм. Размер платы "
     "%s × %s мм. Параметры структуры τ = %s, σ = %s, угол раскрыва 2α = %s°. Ширина штанг %s мм, их "
     "волновое сопротивление около %s Ом. Задний конец фидера замкнут металлизированным отверстием "
     "диаметром 0,4 мм. Перед самым коротким диполем штанги выступают на %s мм, на их торце подключается "
     "кабель." % (c(mm("L1") + 2 * mm("mx"), 1), c(mm("dfront") - (mm("zd1") - mm("w1") / 2 - mm("dback")), 1),
                  c(VAR["tau"]), c(VAR["sig"], 3), c(2 * DF["alpha_deg"], 1), c(mm("wb"), 1), c(Zps, 0),
                  c(mm("dfront"), 1)))
para("Размеры диполей приведены в таблице %d. Координата z отсчитывается от самого короткого диполя "
     "в сторону длинных. Нечётные диполи имеют плечо верхнего слоя в сторону +x, чётные в сторону −x." %
     (tab_no[0] + 1), keep_next=True)
table("Размеры диполей итоговой антенны", ["n", "L_{n}, мм", "w_{n}, мм", "z_{n}, мм"],
      [[str(k), c(mm("Ld%d" % k)), c(mm("wd%d" % k)), c(-mm("zd%d" % k))] for k in range(1, NN + 1)],
      [2.0, 3.5, 3.5, 3.5], align_first_left=False)
para("Рекомендуемое возбуждение – полужёсткий кабель 50 Ом диаметром 2,2 мм, уложенный вдоль нижней штанги "
     "от заднего конца. Оплётка кабеля припаивается к нижней штанге по всей длине. Центральный проводник у "
     "вершины проходит через отверстие в плате и припаивается к верхней штанге. Для этого ширину нижней "
     "штанги допустимо увеличить до диаметра кабеля, сохранив ширину верхней.")

# ------------------------------------------------------------------ ЗАКЛЮЧЕНИЕ
heading("ЗАКЛЮЧЕНИЕ", structural=True)
para("Рассмотрен принцип работы логопериодической антенны и способы её возбуждения. Для печатного "
     "исполнения удобен двухпроводный фидер из штанг на двух сторонах платы с поочерёдным подключением "
     "плеч диполей.")
para("Начальные размеры найдены методом Кэррела. Моделирование в HFSS показало, что эффективная "
     "проницаемость для печатных диполей выше принятой, а открытый конец фидера даёт узкие резонансные "
     "выбросы. Размеры уточнены, конец фидера замкнут перемычкой.")
para("Итоговая антенна содержит %d диполей на плате RO4003C 0,508 мм размером %s × %s мм. Во всей полосе "
     "8,75-11,25 ГГц КСВН не превышает %s при допустимом 1,4. Минимум КСВН %s находится на частоте %s ГГц. "
     "Полоса по уровню КСВН 1,4 составляет %s %% от этой частоты при требуемых 25 %%. Коэффициент усиления "
     "%s-%s дБи, ширина ДН на частоте 10 ГГц %s° в плоскости E и %s° в плоскости H. Требования задания "
     "выполнены." % (NN, c(mm("L1") + 2 * mm("mx"), 1), c(mm("dfront") - (mm("zd1") - mm("w1") / 2 - mm("dback")), 1),
                     c(VMAXB), c(VMIN), c(F0), BW_TXT, c(min(G["G"]), 1), c(max(G["G"]), 1), c(E10["bw"], 0),
                     c(H10["bw"], 0)))

heading("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", structural=True)
refs = ["Balanis C. A. Antenna Theory: Analysis and Design. 4th ed. Hoboken : Wiley, 2016. 1072 p.",
        "Айзенберг Г. З., Ямпольский В. Г., Терёшин О. Н. Антенны УКВ. В 2 ч. Ч. 2. М. : Связь, 1977. 288 с.",
        "Carrel R. L. The design of log-periodic dipole antennas // IRE International Convention Record. 1961. "
        "Vol. 9, pt. 1. P. 61-75.",
        "Campbell C. K., Traboulay I., Suthers M. S., Kneve H. Design of a stripline log-periodic dipole antenna // "
        "IEEE Transactions on Antennas and Propagation. 1977. Vol. 25, no. 5. P. 718-721.",
        "RO4000 Series High Frequency Circuit Materials. Data Sheet. Chandler : Rogers Corporation, 2022.",
        "Hammerstad E., Jensen O. Accurate models for microstrip computer-aided design // IEEE MTT-S International "
        "Microwave Symposium Digest. 1980. P. 407-409.",
        "Isbell D. E. Log periodic dipole arrays // IRE Transactions on Antennas and Propagation. 1960. Vol. 8, "
        "no. 3. P. 260-267.",
        "Ansys Electronics Desktop 2024 R2. HFSS User's Guide. Canonsburg : ANSYS Inc., 2024."]
for i, rf in enumerate(refs, 1):
    para("%d %s" % (i, rf))

# реферат: числа рисунков и таблиц
for rr in REF_PARA.runs:
    if "%d рис." in rr.text:
        rr.text = rr.text % (fig_no[0], tab_no[0])
st = d.settings.element
uf = OxmlElement("w:updateFields"); uf.set(qn("w:val"), "true")
for tg in ("w:hdrShapeDefaults", "w:footnotePr", "w:endnotePr", "w:compat", "w:docVars", "w:rsids"):
    el = st.find(qn(tg))
    if el is not None:
        el.addprevious(uf); break
else:
    st.append(uf)
d.save(OUT)
print("SAVED", OUT, "рис", fig_no[0], "табл", tab_no[0], "формул", eq_no[0])
