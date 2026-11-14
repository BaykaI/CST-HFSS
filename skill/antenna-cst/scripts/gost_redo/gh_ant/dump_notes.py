# -*- coding: utf-8 -*-
"""Все тексты плагинов, попадающие на листы ЕСКД (ТТ, выноски размеров, позиции), — для проверки терминов/бреда."""
import sys
sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g  # noqa: E402

IDS = sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))
fix = getattr(g, "kd_fix", lambda s: s)
for aid in IDS:
    A = g.load_ant(aid)
    mod = A["mod"]
    inf = g.info(A)
    P = {k: v for k, _, v in inf["params"]}
    print("=====", aid, "|", fix(A.get("product_ru", "")))
    out = []
    if A["kind"] == "pcb":
        G = g.pcb_geometry(A)
        out += ["TT: " + s for s in getattr(mod, "notes_pcb", lambda P, G: [])(P, G)]
        dims = list(getattr(mod, "dims_pcb", lambda P, G: [])(P, G))
        if hasattr(mod, "detail_pcb"):
            dims += mod.detail_pcb(P, G).get("dims", [])
    else:
        out += ["TT: " + s for s in getattr(mod, "notes_metal", lambda P: [])(P)[:3]]
        out += ["TT2: " + s for s in getattr(mod, "notes_metal2", lambda P: [])(P)]
        out += ["TT3: " + s for s in getattr(mod, "tt_metal", lambda P: [])(P)]
        dims = list(getattr(mod, "dims_metal", lambda P: [])(P))
        out += ["PART: " + p["name"] + " / " + str(p.get("mat")) for p in g.metal_parts(A, inf, {})]
    for it in dims:
        if isinstance(it, dict) and "text" in it and isinstance(it["text"], str):
            out.append("LBL: " + it["text"])
        elif isinstance(it, dict) and "s" in it:
            out.append("LBL: " + it["s"])
        elif isinstance(it, tuple) and len(it) > 3 and isinstance(it[3], str):
            out.append("DIM: " + it[3])
    for s in out:
        print("  " + fix(s))
