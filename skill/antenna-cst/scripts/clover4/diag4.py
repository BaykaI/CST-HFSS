"""Диагностика: А4 в решётке с одним соседом j (остальных нет). python diag4.py j [j2 ...]"""
import sys, os, json, math
os.environ["CST_HWACC_ALLOW_UNVERIFIED_HARDWARE"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crun import *
import array4

base = {1: "n3_A1.json", 2: "n3_A2.json", 3: "n3_A3.json", 4: "n3_A4.json"}
array4.MSW[4] = 30
array4.GPU[0] = True
for arg in sys.argv[1:]:
    rot4 = None
    if ":" in arg:
        parts = arg.split(":")
        arg, rot4 = parts[0], parts[1]
        array4.ROTK[4] = float(rot4)
        if len(parts) > 2:
            array4.POS45[4] = tuple(float(v) for v in parts[2].split(","))
    js = [int(c) for c in arg]
    array4.FILES.clear()
    array4.FILES.update({k: base[k] for k in [4] + js})
    path = os.path.join(ROOT, f"clover_diag4_{arg}_{rot4}_{array4.POS45[4][0]:g}_{array4.POS45[4][1]:g}.cst")
    de = cst.interface.DesignEnvironment.new(); de.set_quiet_mode(True)
    prj = array4.build(de, emb=4, path=path)
    prj.model3d.run_solver(); prj.save()
    pf = cst.results.ProjectFile(path, allow_interactive=True); m3 = pf.get_3d()
    items = m3.get_tree_items()
    th = [t for t in items if "Probes" in t and "Farfield" in t and "(Theta)" in t][0]
    ph = [t for t in items if "Probes" in t and "Farfield" in t and "(Phi)" in t][0]
    a = m3.get_result_item(th); b = m3.get_result_item(ph)
    ke = []
    for f, t, p in zip(a.get_xdata(), a.get_ydata(), b.get_ydata()):
        if 5.0 <= f <= 5.2:
            R = abs(complex(t) + 1j * complex(p)); L = abs(complex(t) - 1j * complex(p))
            ke.append((R - L) / (R + L))
    print(f"А4 (rot {array4.ROTK[4]:g}, центр {array4.POS45[4]}) + соседи {js}: КЭ в зените {min(ke):.2f}…{max(ke):.2f}", flush=True)
    try:
        prj.close(); de.close()
    except Exception:
        pass
