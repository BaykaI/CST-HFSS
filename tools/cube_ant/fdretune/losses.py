# -*- coding: utf-8 -*-
"""Баланс мощности расчёта FD (проект в fdcheck/<имя>, только чтение): принятая, излучённая, потери в металлах и
диэлектриках по материалам на частотах, где они есть.  python -B losses.py <имя FD>"""
import json
import sys
from pathlib import Path

import numpy as np

FD = Path(r"C:\WORK\cube_ant\fdcheck")


def main(name):
    info = json.load(open(FD / name / "info.json", encoding="utf-8"))
    import cst.results as cr
    m3 = cr.ProjectFile(info["project"], allow_interactive=True).get_3d()
    base = "1D Results\\Power\\Excitation [1]\\"
    keys = {"acc": "Power Accepted", "rad": "Power Radiated", "diel": "Loss in Dielectrics", "met": "Loss in Metals",
            "Al": "Loss per Material\\Metal loss in Al", "Cu": "Loss per Material\\Metal loss in Cu",
            "Diel1": "Loss per Material\\Volume loss in Diel1", "FR4": "Loss per Material\\Volume loss in FR4"}
    out = {}
    for k, tp in keys.items():
        try:
            it = m3.get_result_item(base + tp, run_id=max(m3.get_run_ids(base + tp)))
            out[k] = (np.array(it.get_xdata(), float), np.array([complex(z).real for z in it.get_ydata()]))
        except Exception as e:                                  # noqa: BLE001
            out[k] = None
            print("нет", tp, repr(e)[:120])
    f = out["acc"][0]
    rows = []
    for i, x in enumerate(f):
        r = {"f": round(float(x), 4)}
        for k in keys:
            if out[k] is not None:
                r[k] = float(np.interp(x, out[k][0], out[k][1]))
        acc = r["acc"]
        r["eff_rad"] = r["rad"] / acc if acc else None
        r["share"] = {k: r[k] / acc for k in ("Al", "Cu", "Diel1", "FR4") if k in r and acc}
        rows.append(r)
    for r in rows:
        print("%.4f ГГц: принята %.4f, излучена %.4f (КПД изл %.3f), потери: Al %.4f, Cu %.4f, платы ярусов %.4f, "
              "нижняя плата %.4f" % (r["f"], r["acc"], r["rad"], r["eff_rad"], r["share"].get("Al", 0),
                                     r["share"].get("Cu", 0), r["share"].get("Diel1", 0), r["share"].get("FR4", 0)))
    (FD / name / "power_balance.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
