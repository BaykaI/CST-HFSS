"""Влияние кабеля без балуна для итоговой геометрии: одиночная антенна, кабель Lc=75 в свободном пространстве,
порт на торце, оплётка удлиняется на xt = 0,6 / 40 / 80 мм. python cablechk.py <префикс файлов, напр. m14> [k ...]
-> final/cable_c4.json {k: [КСВН макс при трёх xt]}"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from opt import *
pfx = sys.argv[1]
ks = [int(a) for a in sys.argv[2:]] or [1, 2, 3, 4]
outp = os.path.join(ROOT, "final", "cable_c4.json")
res = json.load(open(outp)) if os.path.exists(outp) else {}
for k in ks:
    P = base_params(k); P.update(json.load(open(os.path.join(ROOT, f"{pfx}_A{k}.json"))))
    P.update(Lc=75.0, dport=1.0, xt=0.6)
    P.pop("sc_", None)
    de, prj, path = new_project(k, dict(P), tag=f"_cab_{pfx}", ff=False)
    vs = []
    for x in (0.6, 40.0, 80.0):
        Q = dict(P); Q["xt"] = x
        m = evaluate(k, prj, path, Q)
        vs.append(round(m["vswr_max"], 3))
        print(f"А{k} xt={x:g}: КСВН до {m['vswr_max']:.2f}, КЭ до {m.get('ar_max', 0):.1f} дБ", flush=True)
    res[str(k)] = vs
    json.dump(res, open(outp, "w"), indent=1)
    try:
        prj.close(); de.close()
    except Exception:
        pass
print("ГОТОВО")
