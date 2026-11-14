# -*- coding: utf-8 -*-
"""Статья v8 (регулярный волновод ⌀6,2 в трубке ⌀7, пластина, 5 излучателей, шаги 7,2/8/9 мм, только фазы). Сборка статьи в Word на шаблоне примера (PIERE2026_full_paper_RU): стили, колонтитул, блок авторов и колонки — из примера.
  python build_docx.py <example.docx> <out.docx>"""
import json
import os
import re
import shutil
import struct
import sys
import zipfile

import numpy as np
from xml.sax.saxutils import escape

EX, OUTF = sys.argv[1], sys.argv[2]
BASE = r"C:\WORK\reshetca7"
FIG = os.path.join(BASE, "paper", "fig")
WORK = os.path.join(BASE, "paper", "_build")
shutil.rmtree(WORK, ignore_errors=True)
with zipfile.ZipFile(EX) as z:
    for n in z.namelist():                      # без символьных ссылок и путей вне архива
        if n.startswith("/") or ".." in n:
            continue
        z.extract(n, WORK)
doc = open(os.path.join(WORK, "word", "document.xml"), encoding="utf-8").read()
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
FR = ("33", "34", "35")


# ------------------------------------------------------------------ разметка текста
def runs(text, base_rpr=""):
    """Мини-разметка: *курсив*, **полужирный**, _{индекс}, ^{степень}."""
    out = []
    for tok in re.split(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\})", text):
        if not tok:
            continue
        rpr = base_rpr
        if tok.startswith("**"):
            tok, rpr = tok[2:-2], rpr + "<w:b/><w:bCs/>"
        elif tok.startswith("*"):
            tok, rpr = tok[1:-1], rpr + "<w:i/><w:iCs/>"
        elif tok.startswith("_{"):
            tok, rpr = tok[2:-1], rpr + '<w:vertAlign w:val="subscript"/>'
        elif tok.startswith("^{"):
            tok, rpr = tok[2:-1], rpr + '<w:vertAlign w:val="superscript"/>'
        out.append('<w:r><w:rPr>%s<w:lang w:val="ru-RU"/></w:rPr><w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(tok.replace("⌀", "Ø"))))
    return "".join(out)


def P(style, text="", ppr="", rpr=""):
    return '<w:p><w:pPr><w:pStyle w:val="%s"/>%s<w:rPr><w:lang w:val="ru-RU"/></w:rPr></w:pPr>%s</w:p>' % (style, ppr, runs(text, rpr))


body = []
H1 = lambda t: body.append(P("1", t))
H2 = lambda t: body.append(P("2", t))
T = lambda t: body.append(P("a3", t))

# ------------------------------------------------------------------ рисунки
rels = open(os.path.join(WORK, "word", "_rels", "document.xml.rels"), encoding="utf-8").read()
rels = re.sub(r'<Relationship Id="[^"]+" Type="[^"]+/image" Target="media/[^"]+"/>', "", rels)
for f in os.listdir(os.path.join(WORK, "word", "media")):
    os.unlink(os.path.join(WORK, "word", "media", f))
fig_n = [0]


def png_size(p):
    with open(p, "rb") as fh:
        h = fh.read(24)
    return struct.unpack(">II", h[16:24])


def FIGURE(fname, caption, width_cm=8.58):
    fig_n[0] += 1
    n = fig_n[0]
    rid = "rIdFig%d" % n
    shutil.copy2(os.path.join(FIG, fname), os.path.join(WORK, "word", "media", "fig%d.png" % n))
    global rels
    rels = rels.replace("</Relationships>", '<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                        'Target="media/fig%d.png"/></Relationships>' % (rid, n))
    w, h = png_size(os.path.join(FIG, fname))
    cx = int(width_cm / 2.54 * 914400)
    cy = int(cx * h / w)
    body.append('<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="0"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
                '<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
                '<wp:docPr id="%d" name="Рисунок %d"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
                '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="%d" name="fig%d.png"/><pic:cNvPicPr/></pic:nvPicPr>'
                '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
                % (cx, cy, 200 + n, n, 200 + n, n, rid, cx, cy))
    body.append('<w:p><w:pPr><w:pStyle w:val="figurecaption"/><w:rPr><w:lang w:val="ru-RU"/></w:rPr></w:pPr><w:r><w:tab/></w:r>%s</w:p>' % runs(caption))


_SECT = ('<w:p><w:pPr><w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="11906" w:h="16838" w:code="9"/>'
         '<w:pgMar w:top="1077" w:right="907" w:bottom="1440" w:left="907" w:header="720" w:footer="720" w:gutter="0"/>'
         '%s<w:docGrid w:linePitch="360"/></w:sectPr></w:pPr></w:p>')


def FIGURE_WIDE(fname, caption):
    """рисунок на ширину страницы: закрыть двухколоночный раздел, рисунок в одноколоночном, снова две колонки"""
    body.append(_SECT % '<w:cols w:num="2" w:space="360"/>')
    FIGURE(fname, caption, width_cm=17.4)
    body.append(_SECT % '<w:cols w:space="720"/>')


# ------------------------------------------------------------------ таблицы
BRD = ''.join('<w:%s w:val="single" w:sz="2" w:space="0" w:color="auto"/>' % s for s in ("top", "left", "bottom", "right"))


def TABLE(title, head, rows, widths, align=None, head0=None):
    body.append(P("tablehead", title, ppr="<w:keepNext/>"))
    tw = sum(widths)
    x = ['<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>%s<w:insideH w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
         '<w:insideV w:val="single" w:sz="2" w:space="0" w:color="auto"/></w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="45" w:type="dxa"/>'
         '<w:right w:w="45" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
         '</w:tblPr><w:tblGrid>%s</w:tblGrid>' % (tw, BRD, "".join('<w:gridCol w:w="%d"/>' % w for w in widths))]

    def cell(txt, w, style, jc, span=1, shade=False, keep=True):
        tcpr = '<w:tcW w:w="%d" w:type="dxa"/>%s<w:tcBorders>%s</w:tcBorders>%s<w:vAlign w:val="center"/>' % (
            w, '<w:gridSpan w:val="%d"/>' % span if span > 1 else "", BRD, '<w:shd w:val="clear" w:color="auto" w:fill="EDEDED"/>' if shade else "")
        return '<w:tc><w:tcPr>%s</w:tcPr><w:p><w:pPr><w:pStyle w:val="%s"/>%s<w:jc w:val="%s"/><w:rPr><w:lang w:val="ru-RU"/></w:rPr></w:pPr>%s</w:p></w:tc>' % (
            tcpr, style, "<w:keepNext/>" if keep else "", jc, runs(txt))
    if head0:                                                   # верхняя строка шапки: [(текст, число столбцов), ...]
        c0, k = [], 0
        for txt, sp in head0:
            c0.append(cell(txt, sum(widths[k:k + sp]), "tablecolsubhead", "center", sp))
            k += sp
        x.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>' + "".join(c0) + "</w:tr>")
    x.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>' +
             "".join(cell(h, w, "tablecolsubhead", "center") for h, w in zip(head, widths)) + "</w:tr>")
    for ri, r in enumerate(rows):
        last = ri == len(rows) - 1
        if isinstance(r, str):                                  # строка-разделитель группы
            x.append('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>%s</w:tr>' % cell(r, tw, "tablecopy", "left", len(widths), True))
            continue
        x.append('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>' +
                 "".join(cell(v, w, "tablecopy", (align[i] if align else ("left" if i == 0 else "center")), keep=not last) for i, (v, w) in enumerate(zip(r, widths))) + "</w:tr>")
    x.append("</w:tbl>")
    body.append("".join(x))
    body.append('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="160" w:lineRule="exact"/></w:pPr></w:p>')   # отбивка после таблицы


def NOTE(text):
    body.append(P("tablecopy", text, ppr='<w:spacing w:before="40" w:after="160"/><w:jc w:val="left"/>'))


def EQ(expr, num):
    body.append('<w:p><w:pPr><w:pStyle w:val="equation"/></w:pPr><w:r><w:tab/></w:r>%s<w:r><w:tab/></w:r>%s</w:p>' % (
        runs(expr, '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:i/>'),
        runs("(%d)" % num, '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>')))



