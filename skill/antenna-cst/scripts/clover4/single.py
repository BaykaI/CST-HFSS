"""Один расчёт: python single.py <k> <tag> '{"Lx":36,...}' [ff=1]"""
import sys, json
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from opt import *
import opt as O

k = int(sys.argv[1]); tag = sys.argv[2]
P = base_params(k)
P.update(json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].startswith("{") else {})
ff = "ff=1" in sys.argv
path = os.path.join(ROOT, f"clover_A{k}_{tag}.cst")
if os.path.exists(path):
    de, prj = open_prj(path)
else:
    de, prj, path = new_project(k, P, tag="_" + tag, ff=ff)
m = evaluate(k, prj, path, P)
prj.save()
print("зонд:", O.PROBE_T, O.PROBE_P)
print({a: b for a, b in m.items() if not a.startswith("_")}, "стоимость", cost(k, m))
json.dump({"P": P, "m": m}, open(os.path.join(ROOT, f"single_A{k}_{tag}.json"), "w"))
