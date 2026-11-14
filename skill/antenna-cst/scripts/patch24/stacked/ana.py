# -*- coding: utf-8 -*-
"""Сводка по журналу перебора: ana.py <метка> [подробно]"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core

rows = [json.loads(l) for l in open(core.W / (sys.argv[1] + ".jsonl"), encoding="utf-8")]
det = len(sys.argv) > 2
for r in rows:
    m = r["m"]
    if m is None:
        print(r["i"], r["job"], "СБОЙ")
        continue
    w = np.array(r["wide"]) if r["wide"] else None
    res = ""
    if w is not None:
        f = w[:, 0]
        s = w[:, 1] + 1j * w[:, 2]
        db = 20 * np.log10(np.abs(s))
        mins = [k for k in range(1, len(f) - 1) if db[k] < db[k - 1] and db[k] <= db[k + 1] and db[k] < -3]
        res = " минимумы S11: " + ", ".join("%.3f(%.0f)" % (f[k], db[k]) for k in mins)
    pf = m["per_f"]
    print("%2d %-28s VSWR %.2f/%.2f r_min %+.2f  r0: %s  G %.1f BW %.0f/%.0f cost %.2f%s" % (
        r["i"], " ".join("%s=%g" % kv for kv in r["job"].items()), m["vswr_max"], m["vswr50_max"], m["r_min"],
        " ".join("%+.2f" % pf[q]["r_broad"] for q in pf), pf["2.45"]["gR0"], pf["2.45"]["bw"]["0"],
        pf["2.45"]["bw"]["90"], r["cost"], res))
    if "probe" in m:
        pr = m["probe"]
        fp = np.array(pr["f"])
        r0 = np.array(pr["r0"])
        r45 = np.array(pr["r45"])
        sel = [k for k in range(len(fp)) if 2.2 <= fp[k] <= 2.75]
        print("    зонды r0/r45:", " ".join("%.2f:%+.2f/%+.2f" % (fp[k], r0[k], r45[k]) for k in sel[::2]),
              "| rp_min %.2f" % m["rp_min"])
    if det:
        print("    r_min по частотам:", " ".join("%+.2f" % pf[q]["r_min"] for q in pf),
              " worst", m["worst"])
