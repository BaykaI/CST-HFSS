# -*- coding: utf-8 -*-
"""Обновить оглавление в Word, сохранить docx и PDF, вывести число страниц. python word_finish.py <docx>"""
import os
import sys

import win32com.client as w

sys.stdout.reconfigure(encoding="utf-8")
src = os.path.abspath(sys.argv[1])
app = w.DispatchEx("Word.Application")
app.Visible = False
app.DisplayAlerts = 0
try:
    doc = app.Documents.Open(src, ReadOnly=False, AddToRecentFiles=False)
    doc.Repaginate()
    for i in range(1, doc.TablesOfContents.Count + 1):
        doc.TablesOfContents(i).Update()
    doc.Fields.Update()
    doc.Repaginate()
    print("страниц:", doc.ComputeStatistics(2), "оглавлений:", doc.TablesOfContents.Count)
    doc.Save()
    doc.ExportAsFixedFormat(src[:-5] + ".pdf", 17)
    doc.Close(False)
finally:
    app.Quit()
