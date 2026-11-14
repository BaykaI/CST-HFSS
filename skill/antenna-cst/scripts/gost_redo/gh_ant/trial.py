# -*- coding: utf-8 -*-
"""Пробная перерисовка листов gh_ant в черновую папку (НЕ в пакеты): для просмотра и отладки.
  python trial.py [<id> ...]      -> <scratch>\\trial\\<id>\\*.png, сводка замечаний check_sheet."""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g  # noqa: E402

OUT = Path(os.environ.get("GH_TRIAL", r"C:\WORK\gost_redo\gh_ant\_trial"))
IDS = sorted(p.stem for p in (g.ROOT / "ants").glob("*.py") if not p.stem.startswith("_"))

if __name__ == "__main__":
    t = time.time()
    for aid in sys.argv[1:] or IDS:
        A = g.load_ant(aid)
        A["_redraw"] = True
        d = OUT / aid
        d.mkdir(parents=True, exist_ok=True)
        inf = g.info(A)
        P = {k: v for k, _, v in inf["params"]}
        st = g.load_state(A)
        name = Path(st["package"]["path"]).name
        product = (A.get("product_ru") or A.get("title_ru") or name.replace("_", " "))[:34]
        logl = []
        try:
            if A["kind"] == "pcb":
                g.drawings_pcb(A, g.pcb_geometry(A), P, d, logl, product)
            else:
                g.drawings_metal(A, P, d, logl, product)
        except Exception as e:
            import traceback
            traceback.print_exc()
            logl.append("ОШИБКА %r" % e)
        print("== %s" % aid)
        print("\n".join("   " + x for x in logl), flush=True)
    print("готово за %.1f мин" % ((time.time() - t) / 60))
