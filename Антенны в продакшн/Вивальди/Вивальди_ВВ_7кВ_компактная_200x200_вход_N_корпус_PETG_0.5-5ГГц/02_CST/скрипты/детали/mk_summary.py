# -*- coding: utf-8 -*-
"""Сводка варианта для листов/обложки: КСВН (макс, средний, доля <= 1,5), КПД рассогласования, rE, пробой по средам.
CST Python: python mk_summary.py <tag> -> parts/summary_<tag>.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
sys.stdout.reconfigure(encoding="utf-8")
import hvq  # noqa: E402

tag = sys.argv[1]
rd = Path(r"C:\WORK\viv7kv\runs") / tag
z = np.load(rd / "res.npz")
f, s = z["f"], np.abs(z["s50"])
b = (f >= 0.5) & (f <= 5.0)
v = (1 + s) / (1 - np.minimum(s, .999))
p = json.load(open(rd / "p7.json", encoding="utf-8"))
out = dict(tag=tag, vswr_max=float(v[b].max()), f_vswr_max=float(f[b][np.argmax(v[b])]), vswr_mean=float(v[b].mean()),
           frac15=float(np.mean(v[b] <= 1.5)), eta_min=float((1 - s[b] ** 2).min()), rE_kV=p["rE_pk_90_90"] / 1e3)
if (rd / "td7.json").exists():
    h = hvq.hv_classify(tag)
    out.update(air=h["air"][0], tri=h["tri"][0], pe=h["pe"][0])
    j = json.load(open(rd / "td7.json", encoding="utf-8"))
    if "U_плёнка_полухомут" in j["E"]:          # поле в диэлектрике полухомута (модельная толщина = физическая)
        out["U_bush"] = j["E"]["U_плёнка_полухомут"]["typ"]
o = Path(__file__).with_name("summary_%s.json" % tag)
o.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
