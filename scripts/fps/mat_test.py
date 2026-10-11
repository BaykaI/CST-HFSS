# -*- coding: utf-8 -*-
"""Проба синтаксиса гиротропного материала CST (модель Gyrotropic, единицы Гаусса)."""
import cst.interface as ci

log = r"C:\WORK\fps\mat_test.txt"
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
prj = de.new_mws()
V = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=300)
variants = {
    "A": '.DispCoeff4Mu "0", "0", "10"',
    "B": '.DispCoeff4Mu "10"\n.GyroMuDirection "0", "0", "1"',
    "C": '.SetDispCoeff4MuVector "0", "0", "10"',
}
res = []
for k, line in variants.items():
    code = ('  On Error Resume Next\n  Err.Clear\n  With Material\n.Reset\n.Name "fer%s"\n.FrqType "all"\n.Type "Normal"\n'
            '.Epsilon "13"\n.Mu "1"\n.DispModelMu "Gyrotropic"\n.UseSISystem "False"\n.DispCoeff1Mu "2"\n'
            '.DispCoeff2Mu "3000"\n.DispCoeff3Mu "200"\n%s\n.GyroMuFreq "14.25"\n.Create\nEnd With\n'
            '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Append As #h\n'
            '  Print #h, "%s: err=" & Err.Number & " " & Err.Description\n  Close #h' % (k, line, log, k))
    V(code)
V('  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Append As #h\n'
  '  Print #h, "exists A=" & Material.Exists("ferA") & " B=" & Material.Exists("ferB") & " C=" & Material.Exists("ferC")\n'
  '  Close #h' % log)
de.close()
print(open(log, encoding="cp1251", errors="replace").read())
