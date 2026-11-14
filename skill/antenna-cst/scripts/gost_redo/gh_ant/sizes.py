# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g
IDS = sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))
for aid in IDS:
    A = g.load_ant(aid)
    if A["kind"] == "pcb":
        G = g.pcb_geometry(A)
        ol = G["outline"]
        print(aid, "pcb", round(ol[:,0].max()-ol[:,0].min(),3), round(ol[:,1].max()-ol[:,1].min(),3), len(ol), A.get("product_ru"))
    else:
        print(aid, "metal", A.get("product_ru"), [p.get("name") for p in A.get("parts_ru", [])] or list(A.get("solid_names", {}).values())[:8])
