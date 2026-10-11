import json, glob
from pathlib import Path
rows=[]
for f in glob.glob(r"C:\WORK\antenna_check\cst_run\sweep*\sweep*_results.json"):
    for k,v in json.loads(Path(f).read_text(encoding="utf-8")).items():
        if "objective" in v: rows.append((k,v))
print("=== варианты, где менялся gap_cpw (зазор ЦПВ) ===")
seen=set()
for k,v in rows:
    g=v.get("params",{}).get("gap_cpw")
    if g is not None:
        print("  %-16s gap=%.2f  low=%.3f high=%.3f obj=%.3f  res=%s" % (k,g,v["low"]["worst_vswr"],v["high"]["worst_vswr"],v["objective"],[f for f,d in v["resonances"]]))
        seen.add(g)
print("\nзначения gap_cpw, которые пробовались:", sorted(seen), " (базовое 0.6)")
print("\n=== менялась ли ширина центральной жилы w_feed? ===")
wf=set()
for k,v in rows:
    p=v.get("params",{})
    if "w_feed" in p: wf.add(p["w_feed"])
print("w_feed варьировался:", sorted(wf) if wf else "НЕТ - ни разу, всегда 1.6 мм")
print("\n=== менялась ли ширина боковых полосков w_gnd? ===")
wg=set()
for k,v in rows:
    p=v.get("params",{})
    if "w_gnd" in p: wg.add(p["w_gnd"])
print("w_gnd варьировался:", sorted(wg) if wg else "НЕТ")
