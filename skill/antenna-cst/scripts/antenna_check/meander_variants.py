# -*- coding: utf-8 -*-
"""Варианты антенны по меандру (копия build_antenna.py, свой экземпляр CST, чужие не закрываются):
  conn - последний виток меандра доведён до рамки (замысел: параллельный LC-контур);
  none - меандра нет.
  meander_variants.py conn|none"""
import re
import sys
from pathlib import Path

var = sys.argv[1]
src = Path(r"C:\WORK\antenna_check\FINAL_antenna\build_antenna.py").read_text(encoding="utf-8")
# не закрывать чужие экземпляры CST
src = src.replace("""    for f in ci.running_design_environments():
        try:
            ci.DesignEnvironment.connect(f).close()
        except Exception:
            pass
    time.sleep(2)
""", "")
src = src.replace("    de = ci.DesignEnvironment()\n", "    de = ci.DesignEnvironment()\n    de.set_quiet_mode(True)\n")
out = Path(r"C:\WORK\antenna_check\var_%s" % var)
out.mkdir(exist_ok=True)
src = src.replace('PROJECT = Path(r"C:\\WORK\\antenna_check\\FINAL_antenna\\antenna_final.cst")',
                  'PROJECT = Path(r"%s")' % (out / ("antenna_%s.cst" % var)))
if var == "conn":
    src = src.replace('    mea.append(brick("MT", "x_m", "x_m+m_a", "z_a", "z_a+m_w"))',
                      '    mea.append(brick("MT", "x_m", "x_m+m_a", "z_a", "z_a+m_w"))\n'
                      '    mea.append(brick("MC", "x_m", "x_m+m_w", "z_m+%d*m_p+m_p", "z_a"))   # довод до рамки' % (3))
    src = src.replace("""    adds += ['Solid.Add "L:Rad", "L:MT"', 'Solid.Add "L:Rad", "L:BAR"']""",
                      """    adds += ['Solid.Add "L:Rad", "L:MT"', 'Solid.Add "L:Rad", "L:MC"', 'Solid.Add "L:Rad", "L:BAR"']""")
elif var == "none":
    src = src.replace('    H("meander inductor", "\\n".join(mea))', '    pass  # меандра нет')
    src = src.replace("""    adds += ['Solid.Add "L:Rad", "L:CBl"', 'Solid.Add "L:Rad", "L:MB"']""",
                      """    adds += ['Solid.Add "L:Rad", "L:CBl"']""")
    src = src.replace("""    adds += ['Solid.Add "L:Rad", "L:MH%d"' % i for i in range(NT)]
    adds += ['Solid.Add "L:Rad", "L:MV%d"' % i for i in range(NT)]
    adds += ['Solid.Add "L:Rad", "L:MT"', 'Solid.Add "L:Rad", "L:BAR"']""",
                      """    adds += ['Solid.Add "L:Rad", "L:BAR"']""")
(out / "build.py").write_text(src, encoding="utf-8")
exec(compile(src, str(out / "build.py"), "exec"), {"__name__": "__main__"})
