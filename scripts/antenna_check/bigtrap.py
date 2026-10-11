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
OUT = Path(r"C:\WORK\antenna_check\cst_run\bigtrap"); OUT.mkdir(parents=True, exist_ok=True)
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
            m = metrics(fn); m["params"]=over; results[name]=m
            with lock:
                if "error" in m: print("[w%d] %-14s НЕПРИГОДНО: %s"%(wid,name,m["error"]), flush=True)
                else: print("[w%d] %-14s низ %6.2f верх %6.2f | КСВН<2: %s (%.1f мин)"
                            %(wid,name,m["low"],m["high"],m["vswr2"],(time.time()-t0)/60), flush=True)
        except Exception as e:
            with lock: print("[w%d] %-14s ОШИБКА: %s"%(wid,name,str(e).strip().splitlines()[-1][:100]), flush=True)
            results[name]=dict(error="exception")
        (OUT/"results.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
    try: de.close()
    except Exception: pass

# Габарит разрешён до 140 x 150, а плата была 95 x 12..40 - треть площади.
# Полоса пропорциональна объёму, добротность надо снизить вдвое. Расту в размер,
# сохраняя пропорции: плата, ширины вибраторов и зазоры масштабируются вместе.
def big(Wb, wl, wh, sg, Lhi, Llo):
    return dict(Wb=float(Wb), w_lo=float(wl), w_hi=float(wh), s_gap=float(sg),
                L_hi=float(Lhi), L_lo=float(Llo))
CASES = [
    ("B_ref",    big(40, 3, 3, 1, 28, 30)),
    ("B_w60",    big(60, 10, 10, 2, 28, 30)),
    ("B_w80",    big(80, 16, 16, 3, 26, 28)),
    ("B_w100",   big(100, 22, 22, 4, 24, 26)),
    ("B_w120",   big(120, 30, 30, 5, 22, 24)),
    ("B_w130",   big(130, 36, 36, 6, 20, 22)),
    # длины под уточнение: широкие проводники тянут резонанс вниз
    ("B_w100_L30", big(100, 22, 22, 4, 30, 32)),
    ("B_w100_L20", big(100, 22, 22, 4, 20, 22)),
    ("B_w120_L28", big(120, 30, 30, 5, 28, 30)),
    ("B_w120_L18", big(120, 30, 30, 5, 18, 20)),
    # несимметрично: широкая нижняя секция, умеренная верхняя
    ("B_lo30_hi10", big(100, 30, 10, 3, 26, 28)),
    ("B_lo36_hi16", big(120, 36, 16, 4, 24, 26)),
]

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
