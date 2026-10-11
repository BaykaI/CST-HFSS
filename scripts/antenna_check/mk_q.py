src = open(r"C:\WORK\antenna_check\trapw_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trapw_sweep", r"cst_run\qsweep")
# добавляем измерение добротности прямо в метрики
s = s.replace("def metrics(fn):", '''def q_from_project(proj, f0=0.890, span=0.06):
    """Добротность из наклона реактивного сопротивления - она и задаёт полосу."""
    import math
    try:
        from cst.results import ProjectFile
        d = ProjectFile(str(proj), allow_interactive=True).get_3d()\
              .get_result_item(r"1D Results\S-Parameters\S1,1").get_data()
    except Exception:
        return None
    def Z(f):
        c = min(d, key=lambda t: abs(t[0]-f)); S = complex(c[1])
        return c[0], 50.0*(1+S)/(1-S)
    f1, Z1 = Z(f0*(1-span)); f2, Z2 = Z(f0*(1+span)); fc, Zc = Z(f0)
    if Zc.real <= 0: return None
    dXdf = (Z2.imag - Z1.imag)/((f2-f1)*1e9)
    return round((fc*1e9/(2*Zc.real))*abs(dXdf), 2)

def metrics(fn):''')
s = s.replace('m = metrics(fn); m["params"]=over; results[name]=m',
              'm = metrics(fn); m["params"]=over\n'
              '            m["Q"] = q_from_project(dst)\n'
              '            if m.get("Q"): m["bw_pct"] = round(100*(2-1)/(m["Q"]*2**0.5), 1)\n'
              '            results[name]=m')
s = s.replace('print("[w%d] %-14s низ %6.2f верх %6.2f | КСВН<2: %s (%.1f мин)"\n'
              '                            %(wid,name,m["low"],m["high"],m["vswr2"],(time.time()-t0)/60), flush=True)',
              'print("[w%d] %-16s Q=%-6s полоса=%-5s%% | низ %6.2f верх %6.2f (%.1f мин)"\n'
              '                            %(wid,name,m.get("Q"),m.get("bw_pct"),m["low"],m["high"],(time.time()-t0)/60), flush=True)')
start = s.index('# Ширины секций развязаны'); end = s.index('for f in ci.running_design_environments():')
new = '''# ЦЕЛЬ СЕРИИ - добротность, а не КСВН. Q упала с 9.3 до 7.2 при расширении,
# нужно 4.7. Частоты подстроим длинами потом, они на полосу не влияют.
CASES = []
for wb, w in ((40, 6), (50, 10), (60, 14), (70, 18), (80, 24), (90, 30)):
    CASES.append(("Q_w%d" % w, dict(Wb=float(wb), w_lo=float(w), w_hi=float(w), s_gap=2.0)))
CASES += [("Q_w%d_g%d" % (w, g), dict(Wb=70.0, w_lo=float(w), w_hi=float(w), s_gap=float(g)))
          for w in (14, 18) for g in (1, 4)]
CASES += [("Q_lo%d_hi%d" % (a, b), dict(Wb=80.0, w_lo=float(a), w_hi=float(b), s_gap=2.0))
          for a, b in ((30, 10), (24, 16), (18, 24))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\qsweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("Q_'), "| измерение Q встроено:", "q_from_project" in s)
