# -*- coding: utf-8 -*-
"""Перебор положения штыря d и шага решётки p (зазор сохраняется) при патче из центровки: где провалы КСВН и минимум AR."""
from ms import *
P = D + r"\ms.cst"
B = dict(Lp=12.232, c=3.861, d=5.034, p=7.623, w=6.171)
for fl in glob.glob(D + r"\ms\**\*.lok", recursive=True):
    os.remove(fl)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
try:
    prj = de.open_project(P)
    for pp in (7.40, 7.623, 7.85):
        for d in (4.4, 4.7, 5.034, 5.35, 5.65):
            q = dict(B, d=d, p=pp, w=round(pp - (B["p"] - B["w"]), 3))
            r = run(prj, P, q, D + r"\scan_dp.jsonl")
            f, v, fp, ar = r["f"], r["vswr"], r["fp"], r["ar"]
            m = (f > 4.7) & (f < 5.6)
            dips = [(round(float(f[i]), 2), round(float(v[i]), 2)) for i in range(1, len(f) - 1) if m[i] and v[i] < v[i - 1] and v[i] <= v[i + 1]]
            ma = (fp > 4.8) & (fp < 5.4)
            print("p=%.2f d=%.2f | провалы КСВН %s | мин AR %.1f на %.3f | КСВН(4,9–5,3)≤%.2f | %s" % (
                pp, d, dips, ar[ma].min(), fp[ma][np.argmin(ar[ma])], r["vmax"], bands(r)), flush=True)
finally:
    de.close()
print("ГОТОВО", flush=True)
