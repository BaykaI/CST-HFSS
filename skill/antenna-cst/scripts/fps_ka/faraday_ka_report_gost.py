# -*- coding: utf-8 -*-
"""Отчёт о НИР по ГОСТ 7.32-2017 (DOCX + PDF через Word): импульсное управление фазовращателем Фарадея Ka.
Данные: results_faraday_ka/pulse_dyn/maxwell_dyn.json (Maxwell: 4πM от длительности импульса),
        results_faraday_ka/unified/faza_ot_tp.json (HFSS: набег фазы и потери от длительности),
        рисунки results_faraday_ka/unified/*.png, ps_flange/izdelie_*.png.
Выход: results_faraday_ka/unified/Отчёт_ФВ_Фарадея_Ka_импульсное_управление.docx (+ .pdf)."""
import json
import os
import subprocess

import numpy as np
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt

ROOT = r"C:\Users\koste\HFSS\results_faraday_ka"
U = os.path.join(ROOT, "unified")
NAME = "Отчёт_ФВ_Фарадея_Ka_импульсное_управление"
ru = lambda x, nd=1: ("%.*f" % (nd, 0.0 if abs(x) < 0.5 * 10 ** -nd else x)).replace(".", ",").replace("-", "−")


class Rep:
    def __init__(self, tpl=None):
        self.d = Document(tpl) if tpl else Document()
        from docx.enum.style import WD_STYLE_TYPE
        for lvl in (1, 2):                                 # в бланках кафедры стилей заголовков может не быть
            nm = "Heading %d" % lvl
            if nm not in [s.name for s in self.d.styles]:
                hs = self.d.styles.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
                hs.base_style = self.d.styles["Normal"]
                ppr = hs.element.get_or_add_pPr()
                ol = OxmlElement("w:outlineLvl"); ol.set(qn("w:val"), str(lvl - 1)); ppr.append(ol)
                hs.font.name = "Times New Roman"
                rpr = hs.element.get_or_add_rPr(); rpr.get_or_add_rFonts()
        sec = self.d.sections[0]
        sec.page_height, sec.page_width = Mm(297), Mm(210)
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Mm(30), Mm(15), Mm(20), Mm(20)
        st = self.d.styles["Normal"]
        st.font.name = "Times New Roman"; st.font.size = Pt(14)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        pf = st.paragraph_format
        pf.line_spacing = 1.5; pf.first_line_indent = Cm(1.25); pf.space_after = Pt(0); pf.space_before = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for lvl, size in ((1, 14), (2, 14)):
            hs = self.d.styles["Heading %d" % lvl]
            hs.font.name = "Times New Roman"; hs.font.size = Pt(size); hs.font.bold = True; hs.font.color.rgb = None
            hs.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            hs.paragraph_format.first_line_indent = Cm(1.25); hs.paragraph_format.space_before = Pt(12)
            hs.paragraph_format.space_after = Pt(12); hs.paragraph_format.keep_with_next = True
        self.nfig = 0; self.ntab = 0
        self._page_numbers()

    def _page_numbers(self):
        sec = self.d.sections[0]
        sec.different_first_page_header_footer = True      # титульный лист без номера (ГОСТ 7.32)
        if "PAGE" in sec.footer._element.xml:               # в шаблоне номер страницы уже есть
            return
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
            if t:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._r.append(e)
            else:
                e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)

    def p(self, text, bold=False, center=False, indent=True, size=None, italic=False):
        par = self.d.add_paragraph()
        if center:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if not indent or center:
            par.paragraph_format.first_line_indent = Cm(0)
        r = par.add_run(text); r.bold = bold; r.italic = italic
        if size:
            r.font.size = Pt(size)
        return par

    def h_plain(self, text):
        """Заголовок структурного элемента, не входящий в содержание (реферат, содержание)."""
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        par = self.p(text, bold=True, center=True)
        par.paragraph_format.space_after = Pt(12)
        return par

    def h(self, text, lvl=1, center=False, newpage=True):
        if newpage and lvl == 1:
            self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        hd = self.d.add_heading(text, level=lvl)
        for run in hd.runs:                               # шрифт заголовка явно (иначе берётся тема Word)
            run.font.name = "Times New Roman"; run.font.size = Pt(14); run.font.bold = True
            run.font.color.rgb = None
            rf = run._element.get_or_add_rPr().get_or_add_rFonts()
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(a), "Times New Roman")
        if center:
            hd.alignment = WD_ALIGN_PARAGRAPH.CENTER
            hd.paragraph_format.first_line_indent = Cm(0)
        return hd

    def fig(self, path, caption, width_cm=16):
        self.nfig += 1
        par = self.d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.first_line_indent = Cm(0); par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(path, width=Cm(width_cm))
        self.p("Рисунок %d – %s" % (self.nfig, caption), center=True)
        return self.nfig

    def tab(self, title, head, rows, widths=None, size=12):
        self.ntab += 1
        t = self.p("Таблица %d – %s" % (self.ntab, title), indent=False)
        t.paragraph_format.keep_with_next = True
        tb = self.d.add_table(rows=1, cols=len(head)); tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, hh in enumerate(head):
            c = tb.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(hh); r.bold = True; r.font.size = Pt(size)
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER; c.paragraphs[0].paragraph_format.first_line_indent = Cm(0)
        for row in rows:
            cells = tb.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                cells[i].paragraphs[0].paragraph_format.first_line_indent = Cm(0)
                cells[i].paragraphs[0].paragraph_format.line_spacing = 1.0
        if widths:
            for row in tb.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(w)
        self.d.add_paragraph()
        return self.ntab

    def toc(self):
        par = self.d.add_paragraph(); par.paragraph_format.first_line_indent = Cm(0)
        r = par.add_run()
        for t, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), ("end", None)):
            if t:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._r.append(e)
            else:
                e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)

    def save(self):
        fn = os.path.join(U, NAME + ".docx")
        self.d.save(fn)
        return fn


def to_pdf(docx_path):
    pdf = docx_path[:-5] + ".pdf"
    ps = ("$w = New-Object -ComObject Word.Application; $w.Visible = $false; "
          "$d = $w.Documents.Open('%s'); $d.Fields.Update() | Out-Null; $d.TablesOfContents | ForEach-Object { $_.Update() }; "
          "$d.Save(); $d.SaveAs([ref]'%s', [ref]17); $d.Close(); $w.Quit()" % (docx_path, pdf))
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=False)
    return pdf
