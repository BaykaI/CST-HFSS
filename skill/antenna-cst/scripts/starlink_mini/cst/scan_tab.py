# -*- coding: utf-8 -*-
"""Таблица скана ячейки с идеальной согласующей цепью: scan_tab.py prefix best.json [normal_tag]
Для каждого (θ, φ): полное K_стU на входе моста (приём R, передача L), минимальный коэффициент эллиптичности, потери.
Цепь берётся из best.json["net"] (одна и та же для всех углов, как в реальной плате)."""
import glob
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import post  # noqa: E402

pre, best = sys.argv[1], sys.argv[2]
js = json.load(open(best, encoding="utf-8"))
net = [tuple(x) for x in (js.get("net") or [])] or None
norm = sys.argv[3] if len(sys.argv) > 3 else js.get("tag")
runs = {}
for d in glob.glob(r"C:\WORK\starlink_mini\cst\runs\%s_t*" % pre):
    m = re.search(r"_t(\d+)_p(\d+)$", d)
    if m and os.path.exists(os.path.join(d, "metrics.json")):
        runs[(int(m.group(1)), int(m.group(2)))] = os.path.basename(d)
if norm:
    runs[(0, 0)] = norm
out = {}
print("θ   φ   | K приём  K передача | КЭ приём  КЭ передача | потери %  | без цепи K приём / передача | частота худшего K")
for (th, ph), tag in sorted(runs.items()):
    o, _ = post.analyze(tag, net=net)
    o0, _ = post.analyze(tag)
    f = o["f"]
    rx, tx = (f >= 10.7 - 1e-6) & (f <= 12.7 + 1e-6), (f >= 14.0 - 1e-6) & (f <= 14.5 + 1e-6)
    kR, kL = post.vs(o["eR"]), post.vs(o["eL"])
    r = dict(vR=float(kR[rx].max()), vL=float(kL[tx].max()), keR=float(o["KE_R"][rx].min()), keL=float(o["KE_L"][tx].min()),
             loss=float(100 * max(o["loss_R"][rx].max(), o["loss_L"][tx].max())),
             vR0=float(post.vs(o0["eR"])[rx].max()), vL0=float(post.vs(o0["eL"])[tx].max()),
             fR=float(f[rx][np.argmax(kR[rx])]), fL=float(f[tx][np.argmax(kL[tx])]), tag=tag)
    out["%d,%d" % (th, ph)] = r
    print("%-3d %-3d | %6.2f  %6.2f     | %5.2f     %5.2f       | %5.1f     | %5.2f / %5.2f              | %.2f / %.2f" % (
        th, ph, r["vR"], r["vL"], r["keR"], r["keL"], r["loss"], r["vR0"], r["vL0"], r["fR"], r["fL"]))
json.dump(out, open(r"C:\WORK\starlink_mini\cst\results\scan_%s.json" % pre, "w", encoding="utf-8"), indent=1)
