"""Серия одиночных прогонов в одном проекте: python explore.py <k> <tag> <base.json|best:<runtag>> '<json list of overrides>'
Пишет runs/<tag>_explore.jsonl"""
import sys, os, json, cmath
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from opt import *

k = int(sys.argv[1]); tag = sys.argv[2]; base = sys.argv[3]
if base.startswith("best:"):
    L = [json.loads(l) for l in open(os.path.join(ROOT, "runs", base[5:] + ".jsonl"))]
    P = min(L, key=lambda r: r["c"])["P"]
else:
    P = base_params(k); P.update(json.load(open(base)))
variants = json.loads(sys.argv[4])
path = os.path.join(ROOT, f"clover_A{k}_{tag}.cst")
for pid in cst.interface.running_design_environments():
    d = cst.interface.DesignEnvironment.connect(pid)
    for p in d.list_open_projects():
        if os.path.normcase(p) == os.path.normcase(path):
            pr = d.get_open_project(p)
            try:
                pr.model3d.abort_solver()
            except Exception:
                pass
            pr.close()
            print("проект переоткрывается после остановки", flush=True)
if os.path.exists(path):
    de, prj = open_prj(path)
else:
    de, prj, path = new_project(k, P, tag='_' + tag, ff=False)
for v in variants:
    Q = dict(P); Q.update(v)
    Q = {a: round(float(b), 4) for a, b in Q.items()}
    m = evaluate(k, prj, path, Q)
    c = cost(k, m)
    f, s = read(path, S11, Q)
    zz = [50 * (1 + x) / (1 - x) for x in s]
    a = ANT[k]
    inb = [z for ff, z in zip(f, zz) if a["f1"] <= ff <= a["f2"]]
    print(json.dumps(v), f"c={c:.2f} КСВН макс {m['vswr_max']:.2f} ср {m['vswr_mean']:.2f} КЭ макс {m['ar_max']:.1f} "
          f"Z(полоса) {inb[0].real:.0f}{inb[0].imag:+.0f}j..{inb[-1].real:.0f}{inb[-1].imag:+.0f}j мин {m['minima']}", flush=True)
    with open(os.path.join(ROOT, "runs", tag + "_explore.jsonl"), "a") as fo:
        fo.write(json.dumps({"P": Q, "c": c, "m": {x: y for x, y in m.items() if not x.startswith("_")}}) + "\n")
prj.save()
try:   # закрыть своё окно CST, чтобы не копились
    prj.close(); de.close()
except Exception:
    pass
