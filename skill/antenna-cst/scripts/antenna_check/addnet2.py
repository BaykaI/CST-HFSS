p = r"C:\WORK\antenna_check\lcm.py"
s = open(p, encoding="utf-8").read()
s = s.replace('  StoreParameter "bev", "8"',
   '  StoreParameter "bev", "8"' + chr(10) +
   '  StoreParameter "ln1", "4.0"' + chr(10) +
   '  StoreParameter "ln2", "4.0"' + chr(10) +
   '  StoreParameter "wn", "0.3"' + chr(10) +
   '  StoreParameter "cf_w", "0.5"' + chr(10) +     # толщина пальца
   '  StoreParameter "cf_s", "0.3"' + chr(10) +     # зазор
   '  StoreParameter "cf_l", "6.5"' + chr(10) +     # длина пальца (горизонталь)
   '  StoreParameter "x_c", "8"' + chr(10) +        # где стоит конденсатор
   '  StoreParameter "z_net", "h_gap+ln1+ln2"')
s = s.replace('.Point "-Wb_t/2+bev", "h_gap"', '.Point "-Wb_t/2+bev", "z_net"')
s = s.replace('.LineTo "Wb_t/2-bev", "h_gap"',  '.LineTo "Wb_t/2-bev", "z_net"')
s = s.replace('.LineTo "Wb_t/2", "h_gap+bev"',  '.LineTo "Wb_t/2", "z_net+bev"')
s = s.replace('.LineTo "-Wb_t/2", "h_gap+bev"', '.LineTo "-Wb_t/2", "z_net+bev"')
NET = [
 '# последовательная индуктивность: узкая линия от порта к трапеции',
 'NETBLOCK = br("N1", "-wn/2", "wn/2", "h_gap", "z_net")',
 '# конденсатор: пальцы ГОРИЗОНТАЛЬНЫЕ, всё растёт ВВЕРХ от узла',
 'ZC = "h_gap+ln1"',
 'for _i in range(12):',
 '    _z = ZC + "+%d*(cf_w+cf_s)" % _i',
 '    if _i % 2 == 0:',
 '        NETBLOCK += chr(10) + br("NC%d" % _i, "x_c", "x_c+cf_l", _z, _z+"+cf_w")',
 '    else:',
 '        NETBLOCK += chr(10) + br("NC%d" % _i, "x_c+cf_w+cf_s", "x_c+cf_l+cf_w+cf_s", _z, _z+"+cf_w")',
 '# шина A (к узлу) слева, шина B (к земле) справа',
 'NETBLOCK += chr(10) + br("NBa", "x_c-cf_w", "x_c", ZC, ZC+"+12*(cf_w+cf_s)")',
 'NETBLOCK += chr(10) + br("NBb", "x_c+cf_l+cf_w+cf_s", "x_c+cf_l+2*cf_w+cf_s", ZC, ZC+"+12*(cf_w+cf_s)")',
 '# перемычка от узла к шине A и стойка от шины B на землю',
 'NETBLOCK += chr(10) + br("NLink", "wn/2", "x_c", ZC, ZC+"+cf_w")',
 'NETBLOCK += chr(10) + br("NG", "x_c+cf_l+cf_w+cf_s", "x_c+cf_l+2*cf_w+cf_s", "0", ZC)',
 'H("matching network", NETBLOCK)',
 'UN = [\'Solid.Add "L:Rad", "L:N1"\', \'Solid.Add "L:Rad", "L:NLink"\', \'Solid.Add "L:Rad", "L:NBa"\']',
 'UN += [\'Solid.Add "L:Rad", "L:NC%d"\' % i for i in range(0,12,2)]',
 'UN += [\'Solid.Add "L:Gnd", "L:NG"\', \'Solid.Add "L:Gnd", "L:NBb"\']',
 'UN += [\'Solid.Add "L:Gnd", "L:NC%d"\' % i for i in range(1,12,2)]',
 'H("net unite", chr(10).join(UN))',
]
s = s.replace('H("port", ', chr(10).join(NET) + chr(10) + 'H("port", ')
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s)
print("переделано, синтаксис ok")
