import json, glob
from pathlib import Path
rows=[]
for f in glob.glob(r"C:\WORK\antenna_check\cst_run\sweep*\sweep*_results.json"):
    for k,v in json.loads(Path(f).read_text(encoding="utf-8")).items():
        if "objective" in v: rows.append((k,v))
rows.sort(key=lambda r:r[1]["objective"])
print("total computed:", len(rows))
for k,v in rows[:6]:
    p=v.get("params",{})
    print("%-13s obj=%.3f low=%.3f high=%.3f  res=%s" % (k,v["objective"],v["low"]["worst_vswr"],v["high"]["worst_vswr"],[f for f,d in v["resonances"]]))
    print("              L_arm=%s w_arm=%s L_return=%s L_cross=%s gap=%s" % (p.get("L_arm"),p.get("w_arm"),p.get("L_return"),p.get("L_cross","8"),p.get("gap_cpw")))
print("\nbest LOW band:")
for k,v in sorted(rows,key=lambda r:r[1]["low"]["worst_vswr"])[:3]:
    print("  %-13s low=%.3f  L_arm=%s" % (k,v["low"]["worst_vswr"],v.get("params",{}).get("L_arm")))
print("best HIGH band:")
for k,v in sorted(rows,key=lambda r:r[1]["high"]["worst_vswr"])[:3]:
    print("  %-13s high=%.3f  w_arm=%s L_return=%s" % (k,v["high"]["worst_vswr"],v.get("params",{}).get("w_arm"),v.get("params",{}).get("L_return")))
