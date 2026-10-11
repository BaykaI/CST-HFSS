# -*- coding: utf-8 -*-
"""Рукавный диполь B8+B3 125x60: первый пакет + сводка (резонансы, КСВН в полосах, КПД)."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11

FB = np.r_[np.arange(0.880, 0.9601, 0.005), np.arange(1.710, 1.8801, 0.005)]


def summary(t):
    f, s = s11(t); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999)); z = 50 * (1 + s) / (1 - s)
    vb = np.interp(FB, f, v)
    out = "B8 %.2f  B3 %.2f" % (vb[FB < 1.3].max(), vb[FB > 1.3].max())
    for lo, hi in ((0.7, 1.3), (1.4, 2.3)):
        m = (f >= lo) & (f <= hi); i = np.where(m)[0][np.argmin(v[m])]
        out += " | мин %.2f на %.0f (Z %.0f%+.0fj)" % (v[i], f[i] * 1e3, z[i].real, z[i].imag)
    mj = json.load(open(gl.ROOT / "runs" / t / "metrics.json", encoding="utf-8"))
    if "eff" in mj:
        out += " | КПД изл/полн: " + " ".join("%s:%.0f/%.0f" % (k[:4], 100 * a, 100 * b) for k, (a, b) in sorted(mj["eff"].items()))
    elif "eff_err" in mj:
        out += " | КПД: ошибка " + mj["eff_err"][:80]
    return out


if __name__ == "__main__":
    V = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [
        ["sl_base", {}], ["sl_cab200", {"Lcab": 200.0}], ["sl_L3_24", {"L3": 24.0}], ["sl_xn14", {"xn": 14.0}],
        ["sl_Lsl48", {"Lsl": 48.0}], ["sl_yn15", {"yn": 15.0}], ["sl_Lb130", {"Lb": 130.0}]]
    des = [(t, dict(gl.SLEEVE, **d)) for t, d in V]
    res = Pool(2).run(des, timeout=14400)
    for t, _ in des:
        print(t, summary(t) if res[t].get("ok") else ("ОТКАЗ " + str(res[t].get("err"))[:200]), flush=True)
    print("DONE")
