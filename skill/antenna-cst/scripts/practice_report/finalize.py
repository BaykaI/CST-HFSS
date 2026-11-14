# -*- coding: utf-8 -*-
"""Обновить поля (оглавление, номера страниц) через Word, сохранить, выгрузить PDF и картинки страниц."""
import sys
import time
import pythoncom
import win32com.client as w
import fitz

DOCX = r"C:\WORK\practice_report\Отчет_практика_Смирнов_РЛ1-104.docx"
PDF = r"C:\WORK\practice_report\Отчет_практика_Смирнов_РЛ1-104.pdf"

pythoncom.CoInitialize()
word = w.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
doc = word.Documents.Open(DOCX)
for _ in range(2):            # дважды: после первого обновления меняются номера страниц
    doc.Fields.Update()
    for toc in doc.TablesOfContents:
        toc.Update()
    doc.Repaginate()
# убрать гиперссылочное подчёркивание в оглавлении - оставить как есть
print("pages:", doc.ComputeStatistics(2))
doc.Save()
doc.ExportAsFixedFormat(PDF, 17)
doc.Close(False)
word.Quit()

pdf = fitz.open(PDF)
print("pdf pages:", pdf.page_count)
for i, page in enumerate(pdf):
    pix = page.get_pixmap(dpi=70)
    pix.save(r"C:\WORK\practice_report\pages\p%02d.png" % (i + 1))
print("done")
