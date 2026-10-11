src = open(r"C:\WORK\antenna_check\pcb_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\pcb_sweep", r"cst_run\pcb_tcu")
s = s.replace("w_tr=3.0, Wb=70.0, Hb=45.0, h_gap=1.5, D_gnd=140.0)",
              "w_tr=3.0, Wb=70.0, Hb=45.0, h_gap=1.5, D_gnd=140.0, t_cu=0.035)")
start = s.index('# длина пути'); end = s.index('for f in ci.running_design_environments():')
new = '''# Прямая дорожка 83 мм обязана резонировать около 900 МГц. Не резонирует ни при
# каких размерах - проверяю численную причину: фольга 35 мкм в тетра-сетке.
STRAIGHT = dict(H1=80.0, L1=3.0, H2=3.0, L2=3.0, H3=3.0, L3=3.0, Hb=90.0)
CASES = [("M_tcu0035", dict(STRAIGHT, t_cu=0.035)),
         ("M_tcu02",   dict(STRAIGHT, t_cu=0.2)),
         ("M_tcu05",   dict(STRAIGHT, t_cu=0.5)),
         ("M_tcu05_w8", dict(STRAIGHT, t_cu=0.5, w_tr=8.0))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\pcb_tcu.py", "w", encoding="utf-8").write(s)
print("ok")
