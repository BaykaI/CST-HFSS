p = r"C:\WORK\antenna_check\pifa.py"
s = open(p, encoding="utf-8").read()
old_start = s.index('H("feed port"')
old_end   = s.index('H("boundaries"')
new = '''H("feed port", \'\'\'With DiscretePort
.Reset
.Type "SParameter"
.PortNumber "1"
.SetP1 "False", "x_f", "-cut/2", "0"
.SetP2 "False", "x_f", "-cut/2", "h_p"
.Impedance "50"
.Voltage "1"
.Current "1"
.Radius "0"
.Create
End With
With Brick
.Reset
.Name "FeedTab"
.Component "P"
.Material "PEC"
.Xrange "x_f-1", "x_f+1"
.Yrange "-cut", "0"
.Zrange "h_p", "h_p+t_p"
.Create
End With
Solid.Add "P:Plate", "P:FeedTab"\'\'\')
'''
s = s[:old_start] + new + s[old_end:]
s = s.replace('StoreParameter "x_f", "10"', 'StoreParameter "x_f", "11"')
open(p, "w", encoding="utf-8").write(s)
print("питание перенесено к закоротке:", '"x_f", "-cut/2"' in open(p, encoding="utf-8").read())
