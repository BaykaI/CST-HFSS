# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
from lib_cst import get_project
out = Path(r"C:\WORK\antenna_check\cst_run\export"); out.mkdir(parents=True, exist_ok=True)
de, prj = get_project()
vba = r'''
Sub Main()
  Dim s As String, n As String, c As String, f As Integer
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
  Open "C:\WORK\antenna_check\cst_run\tree.txt" For Output As #f
  Print #f, s
  Close #f
End Sub
'''
prj.schematic.execute_vba_code(vba, timeout=600)
tree = Path(r"C:\WORK\antenna_check\cst_run\tree.txt").read_text(encoding="utf-8", errors="replace")
print(tree)

items = [l.strip() for l in tree.splitlines() if l.strip()]
want = [i for i in items if ("S-Parameters\\" in i or "VSWR\\" in i) and i.count("\\") >= 2]
print("exporting:", want)
for it in want:
    fn = out / (it.split("\\")[-1].replace(",", "_").replace("(", "").replace(")", "") + ".txt")
    code = ('Sub Main()\n'
            '  SelectTreeItem("%s")\n'
            '  With ASCIIExport\n'
            '    .Reset\n'
            '    .SetVersion "2010"\n'
            '    .FileName "%s"\n'
            '    .Execute\n'
            '  End With\n'
            'End Sub\n') % (it.replace('"', '""'), str(fn).replace("\\", "\\"))
    try:
        prj.schematic.execute_vba_code(code, timeout=600)
        print("  ok:", fn.name)
    except Exception as e:
        print("  FAILED:", it, str(e)[:200])
