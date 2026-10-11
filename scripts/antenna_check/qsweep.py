# -*- coding: utf-8 -*-
"""Scale and widen the plate monopole.

First run: VSWR<2 over 1769-2414 MHz (646 MHz) with no tuning at all - the broadband
behaviour is there. Two things needed: move the low edge from 1769 down to 824, and
widen the 1.36:1 matched ratio to the 2.42:1 the two bands span.
Levers: overall height (scaling), feed gap and base width (both widen the low end).
"""
import sys, json, shutil, threading, time
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import cst.interface as ci

SRC = Path(r"C:\WORK\antenna_check\cst_run\trapw.cst")
OUT = Path(r"C:\WORK\antenna_check\cst_run\qsweep"); OUT.mkdir(parents=True, exist_ok=True)
FULL = dict(Lb=95.0, Wb=40.0, Lg=10.0, w_f=1.2, w_s=3.0,
            w_hi=3.0, w_lo=3.0, s_gap=1.0,
            L_hi=28.0, L_lo=30.0, a_mea=3.5, p_mea=1.8, w_mea=0.8,
            g_f=1.0, D_gnd=140.0)
lock = threading.Lock(); copy_lock = threading.Lock()

def load(p):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: d.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return d
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))

def q_from_project(proj, f0=0.890, span=0.06):
    """Добротность из наклона реактивного сопротивления - она и задаёт полосу."""
    import math
    try:
        from cst.results import ProjectFile
        d = ProjectFile(str(proj), allow_interactive=True).get_3d()              .get_result_item(r"1D Results\S-Parameters\S1,1").get_data()
    except Exception:
        return None
    def Z(f):
        c = min(d, key=lambda t: abs(t[0]-f)); S = complex(c[1])
        return c[0], 50.0*(1+S)/(1-S)
    f1, Z1 = Z(f0*(1-span)); f2, Z2 = Z(f0*(1+span)); fc, Zc = Z(f0)
    if Zc.real <= 0: return None
    dXdf = (Z2.imag - Z1.imag)/((f2-f1)*1e9)
    return round((fc*1e9/(2*Zc.real))*abs(dXdf), 2)

def metrics(fn):
    d = load(fn)
    if len(d) < 500: return dict(error="export empty (%d points)" % len(d))
    out = {}
    for lo,hi,tag in ((0.824,0.960,"low"),(1.710,1.990,"high")):
        sel=[s for x,s in d if lo<=x<=hi]
        out[tag]=round(v(max(sel)),3)
    runs=[];cur=None
    for x,s in d:
        if v(s)<2.0:
            cur=[x,x] if cur is None else [cur[0],x]
        else:
            if cur: runs.append(cur); cur=None
    if cur: runs.append(cur)
    out["vswr2"]=[(round(a*1000),round(b*1000)) for a,b in runs if (b-a)*1000>20]
    out["objective"]=round(max(out["low"],out["high"]),3)
    out["goal_2_4"] = out["objective"] <= 2.4
    out["goal_2_5"] = out["objective"] <= 2.5
    return out

def worker(wid, cases, results):
    try:
        with copy_lock:
            dst = SRC.parent / ("tw%d.cst" % wid)
            for p in (dst, dst.with_suffix("")):
                if p.is_dir(): shutil.rmtree(p, ignore_errors=True)
                elif p.exists(): p.unlink()
            shutil.copy2(SRC, dst)
            if SRC.with_suffix("").is_dir():
                shutil.copytree(SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("*.lok","Temp","ModelCache","*.tmp"))
        de = ci.DesignEnvironment(); prj = de.open_project(str(dst))
    except Exception as e:
        with lock: print("[w%d] ЗАПУСК НЕ УДАЛСЯ: %s" % (wid, str(e)[:120]), flush=True)
        for n,_ in cases: results[n]=dict(error="startup failed")
        return
    for name, over in cases:
        t0=time.time(); p={**FULL, **over}
        try:
            lines=['  StoreParameter "%s", "%s"'%(k,repr(float(x))) for k,x in p.items()]
            prj.schematic.execute_vba_code("Sub Main()\n"+"\n".join(lines)+
                "\n  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
                "  RebuildOnParametricChange False, False\nEnd Sub\n", timeout=1800)
            prj.schematic.execute_vba_code('Sub Main()\n  Dim ok As Boolean\n  ok = FDSolver.Start\nEnd Sub\n', timeout=10800)
            fn = OUT / ("%s_S11.txt" % name)
            if fn.exists(): fn.unlink()
            prj.schematic.execute_vba_code(
                'Sub Main()\n  SelectTreeItem("1D Results\S-Parameters\S1,1")\n'
                '  With ASCIIExport\n    .Reset\n    .SetVersion "2010"\n'
                '    .FileName "%s"\n    .Execute\n  End With\nEnd Sub\n' % str(fn), timeout=900)
            m = metrics(fn); m["params"]=over
            m["Q"] = q_from_project(dst)
            if m.get("Q"): m["bw_pct"] = round(100*(2-1)/(m["Q"]*2**0.5), 1)
            results[name]=m
            with lock:
                if "error" in m: print("[w%d] %-14s НЕПРИГОДНО: %s"%(wid,name,m["error"]), flush=True)
                else: print("[w%d] %-16s Q=%-6s полоса=%-5s%% | низ %6.2f верх %6.2f (%.1f мин)"
                            %(wid,name,m.get("Q"),m.get("bw_pct"),m["low"],m["high"],(time.time()-t0)/60), flush=True)
        except Exception as e:
            with lock: print("[w%d] %-14s ОШИБКА: %s"%(wid,name,str(e).strip().splitlines()[-1][:100]), flush=True)
            results[name]=dict(error="exception")
        (OUT/"results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
    try: de.close()
    except Exception: pass

# ЦЕЛЬ СЕРИИ - добротность, а не КСВН. Q упала с 9.3 до 7.2 при расширении,
# нужно 4.7. Частоты подстроим длинами потом, они на полосу не влияют.
CASES = []
for wb, w in ((40, 6), (50, 10), (60, 14), (70, 18), (80, 24), (90, 30)):
    CASES.append(("Q_w%d" % w, dict(Wb=float(wb), w_lo=float(w), w_hi=float(w), s_gap=2.0)))
CASES += [("Q_w%d_g%d" % (w, g), dict(Wb=70.0, w_lo=float(w), w_hi=float(w), s_gap=float(g)))
          for w in (14, 18) for g in (1, 4)]
CASES += [("Q_lo%d_hi%d" % (a, b), dict(Wb=80.0, w_lo=float(a), w_hi=float(b), s_gap=2.0))
          for a, b in ((30, 10), (24, 16), (18, 24))]

for f in ci.running_design_environments():
    try: ci.DesignEnvironment.connect(f).close()
    except Exception: pass
time.sleep(3)
results={}; ch=[CASES[i::4] for i in range(4)]
ts=[threading.Thread(target=worker,args=(i,c,results)) for i,c in enumerate(ch) if c]
t0=time.time()
for t in ts: t.start()
for t in ts: t.join()
print("\nобщее время %.1f мин на %d вариантов"%((time.time()-t0)/60,len(CASES)), flush=True)
(OUT/"results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
