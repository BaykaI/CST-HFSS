# -*- coding: utf-8 -*-
"""Обзор 31 пакета gh_ant: путь пакета, тип, код, геометрия (из кэша work, без CST)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g  # noqa: E402

IDS = sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))
for aid in IDS:
    A = g.load_ant(aid)
    st = g.load_state(A)
    pk = Path(st.get("package", {}).get("path", "?"))
    print("=" * 100)
    print(aid, A["kind"], A.get("code"), "|", A.get("product_ru"), "| exists:", pk.exists(), pk.name)
    inf = g.info(A)
    if A["kind"] == "pcb":
        G = g.pcb_geometry(A)
        ol = G["outline"]
        print("  board %.3f x %.3f  T=%.4f tcu=%s  mat=%s tol=%s" % (ol[:, 0].max(), ol[:, 1].max(), G["T"], G["tcu"],
                                                                    A.get("pcb_material_ru"), A.get("tol_ru")))
        print("  outline pts", len(ol), " top objs", len(G["layers"]["top"]), " bot objs", len(G["layers"]["bot"]),
              " vias", len(G["vias"]), [round(v[2], 3) for v in G["vias"]][:6], " holes", [tuple(round(x, 3) for x in h) for h in G["holes"]][:6])
        mod = A["mod"]
        if hasattr(mod, "detail_pcb"):
            d = mod.detail_pcb(g.info(A) and {k: v for k, _, v in inf["params"]}, G)
            print("  detail", d.get("scale"), d.get("win"), d.get("label"))
        print("  old scale", g.pick_scale(2 * ol[:, 0].max(), ol[:, 1].max(), 300, 150)[1],
              g.pick_scale(ol[:, 0].max(), ol[:, 1].max(), (220 if hasattr(mod, "detail_pcb") else 330) - 60, 175)[1])
    else:
        for n, s in inf["solids"].items():
            if n in A.get("skip_solids", ()):
                continue
            bb = s["bb"]
            print("  %-40s %-22s vol=%9.1f  bb=%s" % (n, s["mat"], s["vol"], [round(x, 2) for x in bb]))
        print("  section", A.get("section"), "metal_mat", A.get("metal_material_ru"), "groups", list(A.get("groups", {})))
