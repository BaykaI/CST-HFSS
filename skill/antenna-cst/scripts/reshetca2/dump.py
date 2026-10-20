import sys, json, os
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci, cst.results as cr
P = r"C:\Users\koste\HFSS\reshetca2_review\reshetca2.cst"
pf = cr.ProjectFile(P, allow_interactive=True); m3 = pf.get_3d()
items = m3.get_tree_items()
json.dump(items, open("tree.json", "w"), ensure_ascii=False, indent=0)
print(len(items)); print("\n".join(i for i in items if not i.startswith("2D/3D"))[:6000])
