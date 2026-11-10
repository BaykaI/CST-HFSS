"""Диагностика А4 (MMCX, cab=6) в составе платы: какие соседи портят ДН/КЭ.
python diag5.py <набор> ...   набор: цифры соседей с медью, после 'b' - ячейки только с FR-4 (без меди).
Пример: 4b123 (А4 на голой плате 200x200), 41b23, 423b1"""
import sys, os, json, math
os.environ["CST_HWACC_ALLOW_UNVERIFIED_HARDWARE"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crun import *
import array4

base = {k: f"m12_A{k}.json" for k in (1, 2, 3, 4)}
array4.MSW[4] = 30
array4.GPU[0] = True
out = {}
for arg in sys.argv[1:]:
    cu, _, bo = arg.partition("b")
    ks = sorted({int(c) for c in cu + bo})
    array4.FILES.clear(); array4.FILES.update({k: base[k] for k in ks})
    array4.BOARD_ONLY.clear(); array4.BOARD_ONLY.update(int(c) for c in bo)
    path = os.path.join(ROOT, f"clover_d5_{arg}.cst")
    de = cst.interface.DesignEnvironment.new(); de.set_quiet_mode(True)
    prj = array4.build(de, emb=4, path=path)
    prj.model3d.run_solver(); prj.save()
    pf = cst.results.ProjectFile(path, allow_interactive=True); m3 = pf.get_3d()
    items = m3.get_tree_items()
    th = [t for t in items if "Probes" in t and "Farfield" in t and "(Theta)" in t][0]
    ph = [t for t in items if "Probes" in t and "Farfield" in t and "(Phi)" in t][0]
    a = m3.get_result_item(th); b = m3.get_result_item(ph)
    s11 = m3.get_result_item("1D Results\S-Parameters\S4,4")
    vs = [(1 + abs(complex(v))) / (1 - abs(complex(v))) for f, v in zip(s11.get_xdata(), s11.get_ydata()) if 5.0 <= f <= 5.2]
    ke, gr = [], []
    for f, t, p in zip(a.get_xdata(), a.get_ydata(), b.get_ydata()):
        if 5.0 <= f <= 5.2:
            R = abs(complex(t) + 1j * complex(p)); L = abs(complex(t) - 1j * complex(p))
            ke.append((R - L) / (R + L))
    print(f"{arg}: КЭ в зените {min(ke):.2f}...{max(ke):.2f}, КСВН до {max(vs):.2f}", flush=True)
    out[arg] = dict(ke=[min(ke), max(ke)], vs=max(vs))
    json.dump(out, open(os.path.join(ROOT, "final", "diag5.json"), "w"), indent=1)
    try:
        prj.close(); de.close()
    except Exception:
        pass
