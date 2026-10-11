p = r"C:\WORK\antenna_check\lcb.py"
s = open(p, encoding="utf-8").read()
s = s.replace('  StoreParameter "w_a", "10"',
              '  StoreParameter "bev", "8"' + chr(10) + '  StoreParameter "w_a", "10"')
# трапеция со скошенными нижними углами
old = '''.Point "-Wb_t/2", "h_gap"
.LineTo "Wb_t/2", "h_gap"
.LineTo "Wt_t/2", "z_m"
.LineTo "-Wt_t/2", "z_m"'''
new = '''.Point "-Wb_t/2+bev", "h_gap"
.LineTo "Wb_t/2-bev", "h_gap"
.LineTo "Wb_t/2", "h_gap+bev"
.LineTo "Wt_t/2", "z_m"
.LineTo "-Wt_t/2", "z_m"
.LineTo "-Wb_t/2", "h_gap+bev"'''
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s)
print("скос добавлен")
