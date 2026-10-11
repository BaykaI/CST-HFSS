# -*- coding: utf-8 -*-
"""Пять идей согласования: по модели и серии на каждую.
1 stepped  - ступенчатая полоска питания + отдельный зазор сверху паза
2 gslot    - щели в земляном диске у питания (DGS)
3 slit     - прорези в трапеции
4 parasit  - паразитные полоски на плате
5 branch   - вторая ветвь питания (double-branch)
"""
import ast
from pathlib import Path

ROOT = Path(r"C:\WORK\antenna_check")
CF = (ROOT / "cf.py").read_text(encoding="utf-8")
SW = (ROOT / "cf6.py").read_text(encoding="utf-8")   # шаблон серии (4 экземпляра)

PARAM_ANCHOR = '  StoreParameter "g_f", "0.8"     \' зазор связи'
FEED_ANCHOR = 'H("feed strip", br("Feed", "-w_f/2", "w_f/2", "h_gap", "h_gap+L_f"))'
assert PARAM_ANCHOR in CF and FEED_ANCHOR in CF
BASE = "bev=8.0, w_f=6.0, L_f=33.0, g_f=0.5"


def model(name, params, extra_hist, replace=()):
    s = CF.replace(r"cst_run\cf.cst", r"cst_run\%s.cst" % name).replace("cfchk.txt", name + "chk.txt")
    s = s.replace("cf_S11.txt", name + "_S11.txt")
    s = s.replace(PARAM_ANCHOR, PARAM_ANCHOR + "\n" + "\n".join('  StoreParameter "%s", "%s"' % kv for kv in params))
    s = s.replace(FEED_ANCHOR, FEED_ANCHOR + "\n" + extra_hist)
    for a, b in replace:
        assert a in s, a
        s = s.replace(a, b)
    ast.parse(s)
    (ROOT / (name + ".py")).write_text(s, encoding="utf-8")


def sweep(name, params, cases, comment):
    t = SW.replace(r"cst_run\cf.cst", r"cst_run\%s.cst" % name).replace(r"cst_run\cf6", r"cst_run\%s_s" % name)
    t = t.replace('"c7%d.cst" % wid', '"%s%%d.cst" %% wid' % name[:2])
    t = t.replace("w_f=2.0, L_f=15.0, g_f=0.8)", "w_f=2.0, L_f=15.0, g_f=0.8, " + ", ".join("%s=%s" % kv for kv in params) + ")")
    start = t.index("# Геометрия трапеции после появления паза"); end = t.index("for f in ci.running_design_environments():")
    body = "# %s\nB = dict(FULL); B.update(%s)\nCASES = []\n" % (comment, BASE)
    for label, over in cases:
        body += 'd = dict(B); d.update(%r); CASES.append(("%s", d))\n' % (over, label)
    t = t[:start] + body + "\n" + t[end:]
    ast.parse(t)
    (ROOT / (name + "_s.py")).write_text(t, encoding="utf-8")


# 1. ступенчатая полоска + зазор сверху
model("i1step",
      [("w_f2", "6.0"), ("L_f1", "16.0"), ("g_t", "0.5")],
      'H("feed upper", br("Feed2", "-w_f2/2", "w_f2/2", "h_gap+L_f1", "h_gap+L_f"))\n'
      'H("unite feed", \'Solid.Add "L:Feed", "L:Feed2"\')',
      replace=[(FEED_ANCHOR, 'H("feed strip", br("Feed", "-w_f/2", "w_f/2", "h_gap", "h_gap+L_f1"))'),
               ('.LineTo "-(w_f/2+g_f)", "h_gap+L_f+g_f"', '.LineTo "-(w_f/2+g_f)", "h_gap+L_f+g_t"'),
               ('.LineTo "w_f/2+g_f", "h_gap+L_f+g_f"', '.LineTo "w_f/2+g_f", "h_gap+L_f+g_t"')])
sweep("i1step", [("w_f2", 6.0), ("L_f1", 16.0), ("g_t", 0.5)],
      [("1_w2_3_l12", dict(w_f2=3.0, L_f1=12.0)), ("1_w2_3_l20", dict(w_f2=3.0, L_f1=20.0)),
       ("1_w2_4.5_l12", dict(w_f2=4.5, L_f1=12.0)), ("1_w2_4.5_l20", dict(w_f2=4.5, L_f1=20.0)),
       ("1_gt1.0", dict(g_t=1.0)), ("1_gt2.0", dict(g_t=2.0))],
      "ступенчатая полоска (w_f2 вверху, L_f1 нижняя ступень) и зазор сверху g_t")

# 2. щели в диске: пара вдоль y на x = +-xg
model("i2gslot",
      [("xg", "8.0"), ("Lg", "25.0"), ("Wg", "2.0")],
      'H("ground slots", \'\'\'With Brick\n.Reset\n.Name "GS1"\n.Component "L"\n.Material "PEC"\n'
      '.Xrange "xg-Wg/2", "xg+Wg/2"\n.Yrange "-Lg/2", "Lg/2"\n.Zrange "-t_gnd", "0"\n.Create\nEnd With\n'
      'With Brick\n.Reset\n.Name "GS2"\n.Component "L"\n.Material "PEC"\n'
      '.Xrange "-xg-Wg/2", "-xg+Wg/2"\n.Yrange "-Lg/2", "Lg/2"\n.Zrange "-t_gnd", "0"\n.Create\nEnd With\n'
      'Solid.Subtract "L:Gnd", "L:GS1"\nSolid.Subtract "L:Gnd", "L:GS2"\'\'\')')
sweep("i2gslot", [("xg", 8.0), ("Lg", 25.0), ("Wg", 2.0)],
      [("2_x6_L20", dict(xg=6.0, Lg=20.0)), ("2_x6_L40", dict(xg=6.0, Lg=40.0)),
       ("2_x12_L20", dict(xg=12.0, Lg=20.0)), ("2_x12_L40", dict(xg=12.0, Lg=40.0)),
       ("2_x8_L30_W4", dict(xg=8.0, Lg=30.0, Wg=4.0))],
      "щели в диске (DGS) парой по обе стороны от питания")

# 3. прорези в трапеции, симметричная пара
model("i3slit",
      [("xsl", "12.0"), ("zsl", "20.0"), ("Lsl", "25.0"), ("wsl", "1.5")],
      'H("trapezoid slits", "\\n".join([br("SL1", "xsl-wsl/2", "xsl+wsl/2", "zsl", "zsl+Lsl"),\n'
      '    br("SL2", "-xsl-wsl/2", "-xsl+wsl/2", "zsl", "zsl+Lsl"),\n'
      '    \'Solid.Subtract "L:Rad", "L:SL1"\', \'Solid.Subtract "L:Rad", "L:SL2"\']))')
sweep("i3slit", [("xsl", 12.0), ("zsl", 20.0), ("Lsl", 25.0), ("wsl", 1.5)],
      [("3_x12_z20_L25", dict()), ("3_x12_z45_L25", dict(zsl=45.0)),
       ("3_x18_z20_L25", dict(xsl=18.0)), ("3_x18_z45_L25", dict(xsl=18.0, zsl=45.0)),
       ("3_x12_z20_L40", dict(Lsl=40.0))],
      "прорези в трапеции: пара вертикальных щелей")

# 4. паразитные полоски у боковых кромок платы (ни с чем не соединены)
model("i4par",
      [("xp", "27.0"), ("zp", "10.0"), ("Lp", "40.0"), ("wp", "2.0")],
      'H("parasitic strips", "\\n".join([br("PR", "xp-wp/2", "xp+wp/2", "zp", "zp+Lp"),\n'
      '    br("PL", "-xp-wp/2", "-xp+wp/2", "zp", "zp+Lp")]))')
sweep("i4par", [("xp", 27.0), ("zp", 10.0), ("Lp", 40.0), ("wp", 2.0)],
      [("4_L25", dict(Lp=25.0)), ("4_L40", dict()), ("4_L55", dict(Lp=55.0)),
       ("4_x24_L40", dict(xp=24.0)), ("4_z2_L40", dict(zp=2.0))],
      "паразитные полоски у кромок платы")

# 5. вторая ветвь питания в своём пазе, соединена с полоской перемычкой у основания
model("i5branch",
      [("xb", "8.0"), ("wb", "3.0"), ("Lb", "12.0"), ("gb", "0.5"), ("tb", "1.5")],
      'H("branch slot", "\\n".join([br("BS", "w_f/2+g_f", "xb+wb/2+gb", "h_gap", "h_gap+tb+gb"),\n'
      '    br("BS2", "xb-wb/2-gb", "xb+wb/2+gb", "h_gap", "h_gap+Lb+gb"),\n'
      '    \'Solid.Subtract "L:Rad", "L:BS"\', \'Solid.Subtract "L:Rad", "L:BS2"\']))\n'
      'H("branch", "\\n".join([br("BR", "w_f/2", "xb-wb/2", "h_gap", "h_gap+tb"),\n'
      '    br("BR2", "xb-wb/2", "xb+wb/2", "h_gap", "h_gap+Lb"),\n'
      '    \'Solid.Add "L:Feed", "L:BR"\', \'Solid.Add "L:Feed", "L:BR2"\']))')
sweep("i5branch", [("xb", 8.0), ("wb", 3.0), ("Lb", 12.0), ("gb", 0.5), ("tb", 1.5)],
      [("5_x8_L10", dict(Lb=10.0)), ("5_x8_L16", dict(Lb=16.0)), ("5_x8_L22", dict(Lb=22.0)),
       ("5_x11_L10", dict(xb=11.0, Lb=10.0)), ("5_x11_L16", dict(xb=11.0, Lb=16.0))],
      "вторая ветвь питания (double-branch)")

print("сгенерировано: i1step i2gslot i3slit i4par i5branch (+ *_s.py)")
