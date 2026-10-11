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

SRC = Path(r"C:\WORK\antenna_check\cst_run\pcb.cst")
OUT = Path(r"C:\WORK\antenna_check\cst_run\pcb_port"); OUT.mkdir(parents=True, exist_ok=True)
FULL = dict(H1=14.0, L1=28.0, H2=12.0, L2=26.0, H3=12.0, L3=22.0,
            w_tr=3.0, Wb=70.0, Hb=45.0, h_gap=1.5, D_gnd=140.0, t_cu=0.035, t_sub=0.8)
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
    out["goal_2_5"] = out["objective"] <= 2.5
    return out

def worker(wid, cases, results):
    try:
        with copy_lock:
            dst = SRC.parent / ("pb%d.cst" % wid)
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

# В работавшей пластинчатой модели проводник был симметричен относительно y=0 и порт
# шёл внутри него. Здесь дорожка смещена на t_sub/2 = 0.4 мм. Свожу подложку к нулю:
# если резонанс появится, дело в привязке порта к смещённому проводнику.
STRAIGHT = dict(H1=80.0, L1=3.0, H2=3.0, L2=3.0, H3=3.0, L3=3.0, Hb=90.0, Wb=70.0)
CASES = [("R_sub08",   dict(STRAIGHT, t_sub=0.8)),
         ("R_sub002",  dict(STRAIGHT, t_sub=0.02)),
         ("R_sub002_tcu04", dict(STRAIGHT, t_sub=0.02, t_cu=0.4)),
         ("R_sub002_w8",    dict(STRAIGHT, t_sub=0.02, t_cu=0.4, w_tr=8.0))]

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
