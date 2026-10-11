# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
de, prj = get_project(Path(r"C:\WORK\antenna_check\cst_run\A34_W125_reference.cst"))
vba = r'''
Sub Main()
  Dim s As String, n As String, c As String
  Dim f As Integer
  n = ResultTree.GetFirstChildName("1D Results")
  While n <> ""
    s = s & n & vbCrLf
    c = ResultTree.GetFirstChildName(n)
    While c <> ""
      s = s & "    " & c & vbCrLf
      c = ResultTree.GetNextItemName(c)
    Wend
    n = ResultTree.GetNextItemName(n)
  Wend
  f = FreeFile
  Open "C:\WORK\antenna_check\cst_run\ref_tree.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
print(Path(r"C:\WORK\antenna_check\cst_run\ref_tree.txt").read_text(encoding="utf-8", errors="replace"))
