p = r"C:\WORK\antenna_check\lcf.py"
s = open(p, encoding="utf-8").read()
s = s.replace('  StoreParameter "w_a", "10"',
              '  StoreParameter "x_sh", "8"\n  StoreParameter "w_sh", "2"\n  StoreParameter "w_a", "10"')
ins = 'SH = br("Sh", "x_sh", "x_sh+w_sh", "0", "h_gap+2") + "\n" + \'Solid.Add "L:Gnd", "L:Sh"\'\nH("shorting strip", SH)\n'
s = s.replace('H("port", ', ins + 'H("port", ')
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s)
print("ok, x_sh:", s.count("x_sh"))
