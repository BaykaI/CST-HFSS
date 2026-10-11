# -*- coding: utf-8 -*-
"""Досчитать КПД и ДН по углу места для уже посчитанного проекта (результаты в проекте сохранены) -> metrics.json.
  ff_metrics.py tag"""
import json
import sys

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

tag = sys.argv[1]
d = gl.ROOT / "runs" / tag
de = gl.start_de(); prj = de.open_project(str(d / (tag + ".cst")))
try:
    eff, pat, tilt = gl.sleeve_ff(prj, d)
finally:
    prj.close(); de.close()
f, s = gl.read_s11(d / (tag + ".cst"))
mj = d / "metrics.json"
m = json.load(open(mj, encoding="utf-8")) if mj.exists() else dict(gl.metrics(f, s))
m.update(eff=eff, pat=pat, tilt=tilt, el=gl.EL_FF)
mj.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
print(tag, {k: tilt[k] for k in tilt})
