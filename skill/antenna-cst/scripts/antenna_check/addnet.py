p = r"C:\WORK\antenna_check\lcm.py"
s = open(p, encoding="utf-8").read()
if "ln1" in s:
    print("уже пропатчен"); raise SystemExit
s = s.replace('  StoreParameter "bev", "8"',
   '  StoreParameter "bev", "8"' + chr(10) +
   '  StoreParameter "ln1", "4.0"' + chr(10) +
   '  StoreParameter "ln2", "4.0"' + chr(10) +
   '  StoreParameter "wn", "0.3"' + chr(10) +
   '  StoreParameter "cf_w", "0.5"' + chr(10) +
   '  StoreParameter "cf_s", "0.3"' + chr(10) +
   '  StoreParameter "cf_l", "6.5"' + chr(10) +
   '  StoreParameter "z_net", "h_gap+ln1+ln2"')
s = s.replace('.Point "-Wb_t/2+bev", "h_gap"', '.Point "-Wb_t/2+bev", "z_net"')
s = s.replace('.LineTo "Wb_t/2-bev", "h_gap"',  '.LineTo "Wb_t/2-bev", "z_net"')
s = s.replace('.LineTo "Wb_t/2", "h_gap+bev"',  '.LineTo "Wb_t/2", "z_net+bev"')
s = s.replace('.LineTo "-Wb_t/2", "h_gap+bev"', '.LineTo "-Wb_t/2", "z_net+bev"')
NET = [
 'NETBLOCK = br("N1", "-wn/2", "wn/2", "h_gap", "z_net")',
 'CX = "8"',
 'for _i in range(12):',
 '    _x = CX + "+%d*(cf_w+cf_s)" % _i',
 '    if _i % 2 == 0:',
 '        NETBLOCK += chr(10) + br("NC%d" % _i, _x, _x+"+cf_w", "h_gap+ln1", "h_gap+ln1+cf_l")',
 '    else:',
 '        NETBLOCK += chr(10) + br("NC%d" % _i, _x, _x+"+cf_w", "h_gap+ln1-cf_l", "h_gap+ln1")',
 'NETBLOCK += chr(10) + br("NBu", "wn/2", CX+"+12*(cf_w+cf_s)", "h_gap+ln1", "h_gap+ln1+cf_w")',
 'NETBLOCK += chr(10) + br("NBd", CX, CX+"+12*(cf_w+cf_s)", "h_gap+ln1-cf_l-cf_w", "h_gap+ln1-cf_l")',
 'NETBLOCK += chr(10) + br("NG", CX+"+12*(cf_w+cf_s)-2", CX+"+12*(cf_w+cf_s)", "0", "h_gap+ln1-cf_l")',
 'H("matching network", NETBLOCK)',
 'UN = [\'Solid.Add "L:Rad", "L:N1"\', \'Solid.Add "L:Rad", "L:NBu"\']',
 'UN += [\'Solid.Add "L:Rad", "L:NC%d"\' % i for i in range(0,12,2)]',
 'UN += [\'Solid.Add "L:Gnd", "L:NC%d"\' % i for i in range(1,12,2)]',
 'UN += [\'Solid.Add "L:Gnd", "L:NBd"\', \'Solid.Add "L:Gnd", "L:NG"\']',
 'H("net unite", chr(10).join(UN))',
]
s = s.replace('H("port", ', chr(10).join(NET) + chr(10) + 'H("port", ')
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s)
print("цепь добавлена, синтаксис ok")
