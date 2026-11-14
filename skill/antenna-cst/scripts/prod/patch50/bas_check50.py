# -*- coding: utf-8 -*-
"""Проверка макроса .bas: выполнить в ПУСТОМ проекте своего DE, сравнить число тел/параметров и габариты/объёмы тел
с исходным проектом (info.json расчёта).
  bas_check50.py <file.bas> <run_tag_эталона> <имя>   -> bascheck/<имя>/result.json"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L

bas_p, ref_tag, name = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
W = L.ROOT / "bascheck" / name
if W.exists():
    shutil.rmtree(W, ignore_errors=True)
W.mkdir(parents=True)
bas = bas_p.read_text(encoding="ascii")
ref = json.load(open(L.RUNS / ref_tag / "info.json", encoding="utf-8"))
de = L.start_de()
res = dict(bas=str(bas_p), ref=ref_tag)
try:
    prj = de.new_mws()
    prj.save(str(W / "bc.cst"), allow_overwrite=True)
    prj.schematic.execute_vba_code(bas, timeout=1800)
    prj.save()
    L.vba(prj, L.info_vba(W / "info.txt"), 300)
    inf = L.read_info(W / "info.txt")
    res.update(n_shapes=inf["n_shapes"], n_params=inf["n_params"], ref_shapes=ref["n_shapes"], ref_params=ref["n_params"])
    worst = 0.0
    diffs = []
    for n, s in ref["shapes"].items():
        if n not in inf["shapes"]:
            diffs.append("нет тела " + n); continue
        t = inf["shapes"][n]
        d = max(abs(a - b) for a, b in zip(s["bb"], t["bb"]))
        dv = abs(s["vol"] - t["vol"]) / max(s["vol"], 1e-9)
        worst = max(worst, d)
        if d > 1e-6 or dv > 1e-6 or s["mat"] != t["mat"]:
            diffs.append("%s: габарит %.2e, объём %.2e, материал %s/%s" % (n, d, dv, s["mat"], t["mat"]))
    res["max_bbox_diff_mm"] = worst
    res["diffs"] = diffs
    res["ok"] = (not diffs) and inf["n_shapes"] == ref["n_shapes"] and inf["n_params"] == ref["n_params"]
    prj.close()
except Exception as e:
    res["error"] = repr(e)[:800]
    res["ok"] = False
finally:
    de.close()
(W / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
