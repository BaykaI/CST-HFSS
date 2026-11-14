# -*- coding: utf-8 -*-
"""Сборка отчёта по ФАР (вторая редакция) из шаблона Otchet_FAR_испр.docx: стили шаблона, текст и таблицы из content.py.
python build.py -> Otchet_FAR_v2.docx (рядом), затем word_finish.py обновляет оглавление."""
import copy
import json
import os
import re
import sys

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "Otchet_FAR_испр.docx")
OUT = os.path.join(HERE, "Otchet_FAR_v2.docx")
FIG = os.path.join(HERE, "fig")
TW = 165.0                                      # ширина текста, мм

d = docx.Document(SRC)
body = d.element.body
OLDP = list(d.paragraphs)
OLDT = list(d.tables)
TOC = [copy.deepcopy(p._p) for p in OLDP[1:31]]
EQS = {n: copy.deepcopy(OLDP[i]._p) for n, i in ((1, 55), (2, 65), (3, 73), (4, 93))}
ABBR = copy.deepcopy(OLDT[0]._tbl)
TBLPR = copy.deepcopy(OLDT[2]._tbl.tblPr)


def tmat(i):
    """тексты старой таблицы построчно"""
    return [[c.text.strip() for c in r.cells] for r in OLDT[i].rows]


for el in list(body):
    if el.tag != qn("w:sectPr"):
        body.remove(el)
sec = d.sections[0]
sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Mm(30), Mm(15), Mm(20), Mm(20)
st = d.styles
st["ВКРС Таблица графа"].font.bold = False
if "ВКРС Примечание" not in [s.name for s in st]:
    ns = st.add_style("ВКРС Примечание", 1)
    ns.base_style = st["ВКРС Абзац"]
    ns.font.size = Pt(12)
st["ВКРС Рисунок-подпись"].paragraph_format.line_spacing = 1.0
st["ВКРС Таблица заголовок"].paragraph_format.line_spacing = 1.0
for _n in ("toc 1", "toc 2"):
    st[_n].paragraph_format.line_spacing = 1.3
st["ВКРС Таблица заголовок"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

# ---------------------------------------------------------------- разметка текста
CITES = []
TOK = re.compile(r"(_\{[^}]*\}|\^\{[^}]*\}|\*[^*]+\*|\[@[^\]]+\])")


def cite(keys):
    nums = []
    for k in keys:
        if k not in CITES:
            CITES.append(k)
        nums.append(CITES.index(k) + 1)
    nums.sort()
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            out.append("[%d]–[%d]" % (nums[i], nums[j]))
        else:
            out += ["[%d]" % n for n in nums[i:j + 1]]
        i = j + 1
    return ", ".join(out)


def fill(p, text):
    text = text.replace("~", " ")
    for t in TOK.split(text):
        if not t:
            continue
        if t.startswith("[@"):
            p.add_run(cite([k.strip().lstrip("@") for k in t[1:-1].split(";")]))
        elif t.startswith("*"):
            p.add_run(t[1:-1]).italic = True
        elif t.startswith("_{") or t.startswith("^{"):
            inner = t[2:-1]
            it = inner.startswith("*") and inner.endswith("*")
            r = p.add_run(inner.strip("*"))
            if it:
                r.italic = True
            if t[0] == "_":
                r.font.subscript = True
            else:
                r.font.superscript = True
        else:
            p.add_run(t)
    return p


def para(text, style="ВКРС Абзац"):
    return fill(d.add_paragraph(style=style), text)


def blank():
    return d.add_paragraph(style="ВКРС Абзац")


def H0(text):
    para(text.upper(), "ВКРС 0 Структурный элемент")


def H1(text):
    para(text, "ВКРС 1 Раздел")


def H2(text):
    para(text, "ВКРС 1.1 Подраздел")


def T(text):
    para(text)


def FIGURE(fname, caption, sub=None):
    from PIL import Image
    im = Image.open(os.path.join(FIG, fname))
    wmm = min(im.width / 300 * 25.4, TW - 1)
    blank()
    p = d.add_paragraph(style="ВКРС Рисунок")
    p.add_run().add_picture(os.path.join(FIG, fname), width=Mm(wmm))
    if sub:
        q = para(sub, "ВКРС Рисунок-подпись")
        q.paragraph_format.keep_with_next = True
        for r in q.runs:
            r.font.size = Pt(12)
    para(caption, "ВКРС Рисунок-подпись")
    blank()


def EQ(n):
    blank()
    body.find(qn("w:sectPr")).addprevious(copy.deepcopy(EQS[n]))


def WHERE(lines):
    for i, ln in enumerate(lines):
        para(("где\t" if i == 0 else "\t") + ln + (";" if i < len(lines) - 1 else "."), "ВКРС Формула пояснения")
    blank()


def _cellset(cell, text, style, keep=True):
    p = cell.paragraphs[0]
    p.style = st[style]
    fill(p, text)
    p.paragraph_format.keep_with_next = keep
    cell.vertical_alignment = 1


def TABLE(caption, head, rows, w0=None, notes=None, widths=None):
    """head: список строк головки, ячейка = текст или (текст, colspan, rowspan); rows: строки данных"""
    ncol = len(rows[0])
    blank()
    c = para(caption, "ВКРС Таблица заголовок")
    c.paragraph_format.keep_with_next = True
    t = d.add_table(rows=len(head) + len(rows), cols=ncol)
    t._tbl.remove(t._tbl.tblPr)
    t._tbl.insert(0, copy.deepcopy(TBLPR))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    if widths is None:
        w0 = w0 or TW / ncol
        widths = [w0] + [(TW - w0) / (ncol - 1)] * (ncol - 1)
    pr = t._tbl.tblPr
    for tag in ("w:tblW", "w:tblLayout"):
        for e in pr.findall(qn(tag)):
            pr.remove(e)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(int(TW / 25.4 * 1440)))
    tw.set(qn("w:type"), "dxa")
    pr.append(tw)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    pr.append(lay)
    used = set()
    for r, hr in enumerate(head):
        cidx = 0
        for cell in hr:
            while (r, cidx) in used:
                cidx += 1
            txt, cs, rs = (cell, 1, 1) if isinstance(cell, str) else cell
            a = t.cell(r, cidx)
            if cs > 1 or rs > 1:
                a = a.merge(t.cell(r + rs - 1, cidx + cs - 1))
            _cellset(a, txt, "ВКРС Таблица графа")
            for rr in range(r, r + rs):
                for cc in range(cidx, cidx + cs):
                    used.add((rr, cc))
            cidx += cs
    for r, row in enumerate(rows):
        last = r == len(rows) - 1
        for cidx, txt in enumerate(row):
            _cellset(t.cell(len(head) + r, cidx), txt.replace("-", "−") if re.fullmatch(r"-[\d,]+", txt) else txt,
                     "ВКРС Таблица строки" if cidx == 0 else "ВКРС Таблица наполнение", keep=not last or bool(notes))
    grid = t._tbl.tblGrid.findall(qn("w:gridCol"))
    for g, wv in zip(grid, widths):
        g.set(qn("w:w"), str(int(wv / 25.4 * 1440)))
    for row in t.rows:
        for cidx, tc in enumerate(row._tr.findall(qn("w:tc"))):
            pass
    for r_ in range(len(t.rows)):
        for cidx in range(ncol):
            c_ = t.cell(r_, cidx)
            sp_ = c_._tc.grid_span
            c_.width = Mm(sum(widths[cidx:cidx + sp_]))
        trpr = row._tr.get_or_add_trPr()
        cs_ = OxmlElement("w:cantSplit")
        trpr.append(cs_)
    for i in range(len(head)):
        th = OxmlElement("w:tblHeader")
        t.rows[i]._tr.get_or_add_trPr().append(th)
    if notes:
        if len(notes) == 1:
            para("Примечание – " + notes[0], "ВКРС Примечание")
        else:
            para("Примечания", "ВКРС Примечание").paragraph_format.keep_with_next = True
            for i, n in enumerate(notes, 1):
                para("%d~%s" % (i, n), "ВКРС Примечание")
    blank()
    return t


exec(open(os.path.join(HERE, "content.py"), encoding="utf-8").read())

d.save(OUT)
print("сохранено", OUT, "источников", len(CITES))
