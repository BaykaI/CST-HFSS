p = r"C:\WORK\antenna_check\trap.py"
s = open(p, encoding="utf-8").read()
s = s.replace('StoreParameter "w_s", "3.0"',
              'StoreParameter "w_s", "3.0"\n  StoreParameter "w_hi", "3.0"   \' ширина ближних вибраторов\n  StoreParameter "w_lo", "3.0"   \' ширина дальних вибраторов')
# ближние вибраторы -> w_hi
s = s.replace('cu("A3", "w_f/2+s_gap", "w_f/2+s_gap+w_s", "Lg+g_f", "Lg+g_f+L_hi")',
              'cu("A3", "w_f/2+s_gap", "w_f/2+s_gap+w_hi", "Lg+g_f", "Lg+g_f+L_hi")')
s = s.replace('cu("A4", "-(w_f/2+s_gap+w_s)", "-(w_f/2+s_gap)", "Lg+g_f", "Lg+g_f+L_hi")',
              'cu("A4", "-(w_f/2+s_gap+w_hi)", "-(w_f/2+s_gap)", "Lg+g_f", "Lg+g_f+L_hi")')
s = s.replace('cu("Tie", "-(w_f/2+s_gap+w_s)", "w_f/2+s_gap+w_s", "Lg+g_f", "Lg+g_f+w_s")',
              'cu("Tie", "-(w_f/2+s_gap+w_hi)", "w_f/2+s_gap+w_hi", "Lg+g_f", "Lg+g_f+w_hi")')
# дальние вибраторы -> w_lo
s = s.replace('cu("A1", "w_f/2+s_gap", "w_f/2+s_gap+w_s", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+L_lo")',
              'cu("A1", "w_f/2+s_gap", "w_f/2+s_gap+w_lo", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+L_lo")')
s = s.replace('cu("A2", "-(w_f/2+s_gap+w_s)", "-(w_f/2+s_gap)", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+L_lo")',
              'cu("A2", "-(w_f/2+s_gap+w_lo)", "-(w_f/2+s_gap)", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+L_lo")')
s = s.replace('cu("Tie2", "-(w_f/2+s_gap+w_s)", "w_f/2+s_gap+w_s", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+w_s")',
              'cu("Tie2", "-(w_f/2+s_gap+w_lo)", "w_f/2+s_gap+w_lo", "Lg+g_f+L_hi+n_mea*p_mea", "Lg+g_f+L_hi+n_mea*p_mea+w_lo")')
s = s.replace(r'cst_run\trap.cst', r'cst_run\trapw.cst')
s = s.replace(r'cst_run\trapchk.txt', r'cst_run\trapwchk.txt')
s = s.replace(r'export\trap_S11.txt', r'export\trapw_S11.txt')
s = s.replace('StoreParameter "Wb", "12"', 'StoreParameter "Wb", "40"')
open(r"C:\WORK\antenna_check\trapw.py", "w", encoding="utf-8").write(s)
print("w_hi/w_lo разделены:", s.count("w_hi") >= 4 and s.count("w_lo") >= 4)
