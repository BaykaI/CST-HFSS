"""проба печатного фидера: python t5.py k tag start.json [json-переопределения]"""
import sys, json, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from opt import *
import opt as O
k = int(sys.argv[1]); tag = sys.argv[2]
P = base_params(k); P.update(json.load(open(sys.argv[3])))
if len(sys.argv) > 4: P.update(json.loads(sys.argv[4]))
if os.environ.get("GPU") == "1":
    os.environ["CST_HWACC_ALLOW_UNVERIFIED_HARDWARE"] = "1"; P["gpu"] = 1.0
de, prj, path = new_project(k, P, tag="_" + tag, ff=False)
t0 = time.time()
m = evaluate(k, prj, path, P)
prj.save()
try:
    f, s11 = read(path, S11, P); i = len(f)//2
    print("S11 центр:", round(f[i],3), s11[i], "Zвх", 50*(1+s11[i])/(1-s11[i]), flush=True)
    for t in tree_items(path):
        if "Line Impedance" in t:
            fz, z = read(path, t, P); print("Z линии порта:", z[len(z)//2], flush=True)
except Exception as e:
    print("диагностика:", e)
print({a: b for a, b in m.items() if not a.startswith("_")}, "стоимость", round(cost(k, m), 3), f"{time.time()-t0:.0f} с", flush=True)
json.dump({"P": P, "m": m}, open(os.path.join(ROOT, "runs", f"t5_{tag}.json"), "w"))
prj.close(); de.close()
