import sys
import tempfile

import cst.interface as ci

de = ci.DesignEnvironment()
de.set_quiet_mode(True)
try:
    prj = de.open_project(sys.argv[1])
    out = tempfile.gettempdir() + "\\cst_tree.txt"
    prj.schematic.execute_vba_code('''Sub Main()
  Dim s As String, c As String
  Open "%s" For Output As #1
  s = Resulttree.GetFirstChildName("2D/3D Results")
  While s <> ""
    Print #1, s
    c = Resulttree.GetFirstChildName(s)
    While c <> ""
      Print #1, "   " & c
      c = Resulttree.GetNextItemName(c)
    Wend
    s = Resulttree.GetNextItemName(s)
  Wend
  Close #1
End Sub''' % out)
    print(open(out, encoding="cp1251", errors="ignore").read())
finally:
    de.close()
