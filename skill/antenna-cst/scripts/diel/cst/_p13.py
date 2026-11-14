# -*- coding: utf-8 -*-
"""Втулка порта 2: один бурт (спереди), иначе не запрессовать; пружина - на торец порта 2, рабочая длина 68."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\stand5.py")
s = p.read_text(encoding="utf-8")
old_f2 = '''                cyl(nm + "f2", "06_Втулки", "Бронза", "z", "10", ("Li+Lb+Tp", "Li+Lb+Tp+2"), sx, "0"),
                'Solid.Add "06_Втулки:%s", "06_Втулки:%sf1"' % (nm, nm), 'Solid.Add "06_Втулки:%s", "06_Втулки:%sf2"' % (nm, nm),'''
new_f2 = '''                'Solid.Add "06_Втулки:%s", "06_Втулки:%sf1"' % (nm, nm),'''
n = s.count(old_f2)
assert n == 2, n
s = s.replace(old_f2, new_f2)
s = s.replace('("Li+Lb-2", "Li+Lb+Tp+2"), sx, "0"),\n                \'Solid.Subtract', '("Li+Lb-2", "Li+Lb+Tp"), sx, "0"),\n                \'Solid.Subtract')
s = s.replace('("-6.01", "6.01"), ("Li+Lb-2", "Li+Lb+Tp+2")),', '("-6.01", "6.01"), ("Li+Lb-2", "Li+Lb+Tp")),')
old_sp = '.Zcenter "Li+Lb+Tp+3.4+%d*(Lr-12-4.8)/%d"'
assert old_sp in s
s = s.replace(old_sp, '.Zcenter "Li+Lb+Tp+1.4+%d*(Lr-12-2.8)/%d"')
p.write_text(s, encoding="utf-8")
print("ok", s.count("f2"))
