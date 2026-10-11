src = open(r"C:\WORK\antenna_check\tee_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\tee_sweep", r"cst_run\tee2_sweep")
start = s.index('# габарит'); end = s.index('for f in ci.running_design_environments():')
new = '''# широкая стойка дала низ (1.43), высокая перекладина дала верх (2.00) - скрестить
CASES = []
for ws in (50, 70, 90):
    for hb in (40, 60):
        for hs in (60, 85):
            if 1.5 + hs + hb <= 150:
                CASES.append(("C_ws%d_hb%d_hs%d" % (ws, hb, hs),
                              dict(W_stem=float(ws), H_bar=float(hb), H_stem=float(hs))))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\tee2_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('C_ws') and 12)
