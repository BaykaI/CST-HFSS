# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = s.replace(r"cst_run\lc.cst", r"cst_run\lcb.cst").replace(r"cst_run\lc2", r"cst_run\fb")
old_full = s[s.index("FULL = dict("):s.index("lock = threading.Lock()")]
B = ("FULL = dict(Wb_t=34.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,\n"
     "            h_gap=1.5, D_gnd=140.0, t_sub=0.8, bev=3.0,\n"
     "            f_l=5.0, m_a=4.0, m_p=1.4)\n\n")
s = s.replace(old_full, B)
start = s.index("# Печатная цепь") if "# Печатная цепь" in s else s.index("# Контур работает")
end = s.index("for f in ci.running_design_environments():")
new = '''# Согласование геометрией питающей области - так его и делают в статьях по
# печатным монополям. Зазор до земли h_gap ни разу не перебирался, а это
# сильнейший рычаг; скос bev - второй.
B = dict(FULL)
CASES = []
for hg in (0.5, 0.8, 1.0, 2.0, 2.5, 3.5):
    d = dict(B); d["h_gap"] = hg; CASES.append(("F_hg%.1f" % hg, d))
for bv in (1.5, 4.5, 6.0, 8.0):
    d = dict(B); d["bev"] = bv; CASES.append(("F_bv%.1f" % bv, d))
for hg in (0.8, 2.5):
    for bv in (1.5, 6.0):
        d = dict(B); d["h_gap"] = hg; d["bev"] = bv
        CASES.append(("F_hg%.1f_bv%.1f" % (hg, bv), d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fb.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fb.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("F_'))
