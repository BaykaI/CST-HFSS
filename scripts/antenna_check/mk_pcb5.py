src = open(r"C:\WORK\antenna_check\pcb_nb.py", encoding="utf-8").read()
s = src.replace(r"cst_run\pcb_nb", r"cst_run\pcb_port")
s = s.replace("h_gap=1.5, D_gnd=140.0, t_cu=0.035)", "h_gap=1.5, D_gnd=140.0, t_cu=0.035, t_sub=0.8)")
start = s.index('# Плата уменьшается'); end = s.index('for f in ci.running_design_environments():')
new = '''# В работавшей пластинчатой модели проводник был симметричен относительно y=0 и порт
# шёл внутри него. Здесь дорожка смещена на t_sub/2 = 0.4 мм. Свожу подложку к нулю:
# если резонанс появится, дело в привязке порта к смещённому проводнику.
STRAIGHT = dict(H1=80.0, L1=3.0, H2=3.0, L2=3.0, H3=3.0, L3=3.0, Hb=90.0, Wb=70.0)
CASES = [("R_sub08",   dict(STRAIGHT, t_sub=0.8)),
         ("R_sub002",  dict(STRAIGHT, t_sub=0.02)),
         ("R_sub002_tcu04", dict(STRAIGHT, t_sub=0.02, t_cu=0.4)),
         ("R_sub002_w8",    dict(STRAIGHT, t_sub=0.02, t_cu=0.4, w_tr=8.0))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\pcb_port.py", "w", encoding="utf-8").write(s)
print("ok")
