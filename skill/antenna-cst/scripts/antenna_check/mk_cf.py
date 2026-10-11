# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\lcb.py", encoding="utf-8").read()
s = s.replace(r"cst_run\lcb.cst", r"cst_run\cf.cst").replace("lcbchk.txt", "cfchk.txt").replace("lcb_S11.txt", "cf_S11.txt")
# параметры связанного питания
s = s.replace('  StoreParameter "z_a", "z_m+f_l+1.5"',
              '  StoreParameter "z_a", "z_m+f_l+1.5"\n'
              '  StoreParameter "w_f", "2.0"     \' ширина полоски питания\n'
              '  StoreParameter "L_f", "15.0"    \' длина полоски = перекрытие\n'
              '  StoreParameter "g_f", "0.8"     \' зазор связи')
# паз в основании трапеции
s = s.replace('.Point "-Wb_t/2+bev", "h_gap"\n.LineTo "Wb_t/2-bev", "h_gap"',
              '.Point "-Wb_t/2+bev", "h_gap"\n'
              '.LineTo "-(w_f/2+g_f)", "h_gap"\n'
              '.LineTo "-(w_f/2+g_f)", "h_gap+L_f+g_f"\n'
              '.LineTo "w_f/2+g_f", "h_gap+L_f+g_f"\n'
              '.LineTo "w_f/2+g_f", "h_gap"\n'
              '.LineTo "Wb_t/2-bev", "h_gap"')
# полоска питания - отдельное тело, на порту
s = s.replace('H("port", \'\'\'With DiscretePort',
              'H("feed strip", br("Feed", "-w_f/2", "w_f/2", "h_gap", "h_gap+L_f"))\n'
              'H("port", \'\'\'With DiscretePort')
assert s.count("w_f/2+g_f") == 4 and 'br("Feed"' in s
open(r"C:\WORK\antenna_check\cf.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("cf.py ok")
