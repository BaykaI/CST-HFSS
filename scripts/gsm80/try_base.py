# -*- coding: utf-8 -*-
"""Пакет проб от базового набора параметров (json) через общий пул; сводка: КСВН, минимумы, КПД, наклон ДН.
  try_base.py base.json '[["tag", {overrides}], ...]'"""
import json
import sys

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool
from sleeve_try import summary

B = json.load(open(sys.argv[1], encoding="utf-8"))
V = json.loads(sys.argv[2])
des = [(t, dict(gl.SLEEVE, **dict(B, **d))) for t, d in V]
res = Pool(0).run(des, timeout=14400)
for t, _ in des:
    if not res[t].get("ok"):
        print(t, "ОТКАЗ", str(res[t].get("err"))[:200], flush=True); continue
    tl = json.load(open(gl.ROOT / "runs" / t / "metrics.json", encoding="utf-8")).get("tilt", {})
    print(t, summary(t), "| накл. B8 %+.1f B3 %+.1f/%+.1f/%+.1f дБ" % (
        tl.get("0.920", 0), tl.get("1.710", 0), tl.get("1.795", 0), tl.get("1.880", 0)), flush=True)
print("DONE")
