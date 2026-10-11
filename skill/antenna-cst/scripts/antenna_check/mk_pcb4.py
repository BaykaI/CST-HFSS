src = open(r"C:\WORK\antenna_check\pcb_tcu.py", encoding="utf-8").read()
s = src.replace(r"cst_run\pcb_tcu", r"cst_run\pcb_nb")
start = s.index('# Прямая дорожка'); end = s.index('for f in ci.running_design_environments():')
new = '''# Плата уменьшается до огрызка - дорожка фактически оказывается в воздухе.
# Если резонанс встанет на место, виноват стеклотекстолит; если нет - питание.
STRAIGHT = dict(H1=80.0, L1=3.0, H2=3.0, L2=3.0, H3=3.0, L3=3.0)
CASES = [("N_board_full", dict(STRAIGHT, Hb=90.0, Wb=70.0)),
         ("N_board_tiny", dict(STRAIGHT, Hb=6.0,  Wb=8.0)),
         ("N_tiny_w8",    dict(STRAIGHT, Hb=6.0,  Wb=8.0, w_tr=8.0)),
         ("N_tiny_gap05", dict(STRAIGHT, Hb=6.0,  Wb=8.0, h_gap=0.5))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\pcb_nb.py", "w", encoding="utf-8").write(s)
print("ok")
