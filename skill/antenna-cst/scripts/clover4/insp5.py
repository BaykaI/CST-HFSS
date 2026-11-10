import sys, os, cmath
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clover import *
pf = cst.results.ProjectFile(sys.argv[1], allow_interactive=True)
m3 = pf.get_3d()
for t in m3.get_tree_items():
    if "Port" in t and ("Impedance" in t or "Line" in t) or "S1,1" in t:
        print(t)
        try:
            it = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
            x, y = it.get_xdata(), it.get_ydata()
            for i in (0, len(x)//2, len(x)-1):
                print("   ", round(x[i],3), complex(y[i]), abs(complex(y[i])), round(cmath.phase(complex(y[i]))*57.3,1))
        except Exception as e:
            print("   ", e)
