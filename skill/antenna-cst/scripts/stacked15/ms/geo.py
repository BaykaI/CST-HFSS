from ms import *
P = D + r"\ms.cst"
for f in glob.glob(D + r"\ms\**\*.lok", recursive=True):
    os.remove(f)
de = ci.DesignEnvironment.new()
try:
    prj = de.open_project(P)
    out = D + r"\geo.txt"
    code = ('Sub Main()\nDim h As Integer, i As Long, n As String\nh = FreeFile\nOpen "%s" For Output As #h\n'
            'For i = 0 To Solid.GetNumberOfShapes - 1\nn = Solid.GetNameOfShapeFromIndex(i)\n'
            'Print #h, n & " vol=" & Solid.GetVolume(n) & " mat=" & Solid.GetMaterialNameForShape(n)\nNext i\n'
                        'Close #h\nEnd Sub\n') % out
    prj.schematic.execute_vba_code(code, timeout=300)
    print(open(out, encoding="cp1251", errors="replace").read())
    prj.model3d.add_to_history("x", "")  if False else None
finally:
    de.close()
