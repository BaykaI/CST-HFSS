"""Read S-parameters of a given run id from a project and store them as {"<m>": {...}} json.
usage: python read_run.py <project.cst> <run_id> <out_json> <m_key> [all]"""
import sys, json, math
from cstlib import *

prj_path = os.path.join(ROOT, sys.argv[1])
rid, out, key = int(sys.argv[2]), os.path.join(ROOT, "results", sys.argv[3]), sys.argv[4]
names = ("S1,1", "S2,1", "S1,2", "S2,2") if len(sys.argv) > 5 else ("S1,1", "S2,1")
r = {}
for n in names:
    f, y = read_1d(prj_path, "1D Results\\S-Parameters\\" + n, run_id=rid)
    r["f"] = f
    r[n.replace(",", "").lower()] = [[z.real, z.imag] for z in y]
d = json.load(open(out)) if os.path.exists(out) else {}
d[key] = r
json.dump(d, open(out, "w"))
f = r["f"]; s11 = [complex(*z) for z in r["s11"]]; s21 = [complex(*z) for z in r["s21"]]
print(" ".join("%.2f:%.0f/%.1f" % (f[i], 20 * math.log10(abs(s11[i])), -20 * math.log10(abs(s21[i])))
               for i in range(0, len(f), 30)))
