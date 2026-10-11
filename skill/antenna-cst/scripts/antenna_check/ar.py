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

SRC = Path(r"C:\WORK\antenna_check\cst_run\lcb.cst")
OUT = Path(r"C:\WORK\antenna_check\cst_run\ar"); OUT.mkdir(parents=True, exist_ok=True)
FULL = dict(Wb_t=34.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
            h_gap=1.5, D_gnd=140.0, t_sub=0.8, bev=3.0,
            f_l=5.0, m_a=4.0, m_p=1.4)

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
    out["goal_2_4"] = out["objective"] <= 2.4
    out["goal_2_5"] = out["objective"] <= 2.5
    return out

def worker(wid, cases, results):
    try:
        with copy_lock:
            dst = SRC.parent / ("a7%d.cst" % wid)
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

# Скос 8 мм слил второй и третий резонансы: верхняя полоса КСВН<2 стала
# 1536-2006 (470 МГц), КСВН 1,95 - закрыта с запасом. Теперь узкое место -
# нижняя: центр 794 вместо 892, надо поднять на ~100 МГц (+12%). Рычаг - плечи:
# короче плечо, выше частота. Заодно проверяю, тянет ли скос дальше (10, 12).
B = dict(FULL); B["bev"] = 8.0
CASES = [("A_ref8", dict(B))]
for la in (24.0, 26.0, 27.0, 28.0):
    d = dict(B); d["L_a"] = la; CASES.append(("A_la%.0f" % la, d))
for ha in (20.0, 22.0, 24.0):
    d = dict(B); d["H_a"] = ha; CASES.append(("A_ha%.0f" % ha, d))
for la, ha in ((26.0, 22.0), (24.0, 22.0), (26.0, 24.0), (24.0, 20.0)):
    d = dict(B); d["L_a"] = la; d["H_a"] = ha
    CASES.append(("A_la%.0f_ha%.0f" % (la, ha), d))
# скос 6 тоже закрыл верх (1,99; 1709-2006) и низу двигаться меньше (+77 МГц)
B6 = dict(FULL); B6["bev"] = 6.0
CASES.append(("A6_ref", dict(B6)))
for la in (26.0, 27.0, 28.0):
    d = dict(B6); d["L_a"] = la; CASES.append(("A6_la%.0f" % la, d))
for la, ha in ((27.0, 24.0), (26.0, 22.0)):
    d = dict(B6); d["L_a"] = la; d["H_a"] = ha
    CASES.append(("A6_la%.0f_ha%.0f" % (la, ha), d))
for bv in (10.0, 12.0):
    d = dict(B); d["bev"] = bv; CASES.append(("A_bv%.0f" % bv, d))
    d2 = dict(B); d2["bev"] = bv; d2["L_a"] = 26.0; d2["H_a"] = 22.0
    CASES.append(("A_bv%.0f_la26_ha22" % bv, d2))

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
