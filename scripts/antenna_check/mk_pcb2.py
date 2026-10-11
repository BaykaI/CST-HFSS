src = open(r"C:\WORK\antenna_check\pcb_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\pcb_sweep", r"cst_run\pcb_ctrl")
start = s.index('# длина пути'); end = s.index('for f in ci.running_design_environments():')
new = '''# КОНТРОЛЬ: прямая вертикальная дорожка 80 мм без загибов.
# Если она даст резонанс около 900 МГц - модель исправна, и виновато складывание
# горизонтальных участков вблизи земли (их гасит зеркальное изображение).
CASES = [
    ("K_straight80", dict(H1=80.0, L1=3.0, H2=3.0, L2=3.0, H3=3.0, L3=3.0, Hb=90.0)),
    ("K_straight40", dict(H1=40.0, L1=3.0, H2=3.0, L2=3.0, H3=3.0, L3=3.0, Hb=50.0)),
    ("K_fold_high",  dict(H1=40.0, L1=28.0, H2=12.0, L2=26.0, H3=12.0, L3=22.0, Hb=70.0)),
]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\pcb_ctrl.py", "w", encoding="utf-8").write(s)
print("контрольных вариантов:", s.count('("K_'))
