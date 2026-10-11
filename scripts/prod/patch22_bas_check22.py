# -*- coding: utf-8 -*-
"""Проверка макроса .bas: выполнить в ПУСТОМ проекте своего DE, сравнить тела (имя, материал, габарит, объём) и параметры
с рассчитанным проектом.   bas_check22.py <file.bas> <tag эталона (runs/<tag>)>   -> runs/bascheck/report.json"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\prod\patch22")
import p22lib as L

bas = Path(sys.argv[1]).read_text(encoding="ascii")
ref = sys.argv[2]
d = L.RUNS / "bascheck"
if d.exists():
    import shutil
    shutil.rmtree(d, ignore_errors=True)
d.mkdir(parents=True)
de = L.start_de()
prj = de.new_mws()
rep = {}
try:
    prj.save(str(d / "bascheck.cst"), allow_overwrite=True)
    prj.schematic.execute_vba_code(bas, timeout=1800)
    prj.save()
    s_new = L.solids_info(prj, str(d / "solids.txt"))
    p_new = L.params(prj, str(d / "params.txt"))
finally:
    prj.close(); de.close()


def read_solids(fn):
    out = {}
    for ln in Path(fn).read_text(errors="replace").splitlines():
        a = ln.split(";")
        if len(a) >= 9:
            out[a[0]] = (a[1], [float(v.replace(",", ".")) for v in a[2:9]])
    return out


s_ref = read_solids(L.RUNS / ref / "solids.txt")
s_n = {x["name"]: (x["mat"], x["bb"] + [x["vol"]]) for x in s_new}
p_ref = {ln.split("=")[0]: float(ln.split("=")[-1].replace(",", ".")) for ln in (L.RUNS / ref / "params.txt").read_text(errors="replace").splitlines() if "=" in ln}
diff = []
for n in sorted(set(s_ref) | set(s_n)):
    if n not in s_ref or n not in s_n:
        diff.append("тело %s только в %s" % (n, "макросе" if n in s_n else "эталоне")); continue
    if s_ref[n][0] != s_n[n][0]:
        diff.append("%s: материал %s / %s" % (n, s_ref[n][0], s_n[n][0]))
    dv = max(abs(a - b) for a, b in zip(s_ref[n][1], s_n[n][1]))
    if dv > 1e-6 * max(1.0, abs(s_ref[n][1][-1])):
        diff.append("%s: габарит/объём отличаются на %.3g" % (n, dv))
pd = [k for k in p_ref if k not in p_new or abs(p_ref[k] - p_new[k][1]) > 1e-9 * max(1, abs(p_ref[k]))]
rep = dict(solids_ref=len(s_ref), solids_bas=len(s_n), params_ref=len(p_ref), params_bas=len(p_new), solid_diffs=diff, param_diffs=pd)
(d / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(rep, ensure_ascii=False, indent=1))
