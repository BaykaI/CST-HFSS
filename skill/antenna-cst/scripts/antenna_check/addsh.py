p = r"C:\WORK\antenna_check\lcf.py"
s = open(p, encoding="utf-8").read()
if "x_sh" not in s:
    s = s.replace('StoreParameter "w_a", "10"',
                  'StoreParameter "x_sh", "8"\n  StoreParameter "w_sh", "2"\n  StoreParameter "w_a", "10"')
    s = s.replace('H("port", ',
                  'H("shorting strip", br("Sh", "x_sh", "x_sh+w_sh", "0", "h_gap+2") + \'\nSolid.Add "L:Gnd", "L:Sh"\')\n'
                  'H("port", ')
    open(p, "w", encoding="utf-8").write(s)
t = open(p, encoding="utf-8").read()
print("x_sh:", t.count("x_sh"), "| shorting strip:", "shorting strip" in t)
