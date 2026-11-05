# -*- coding: utf-8 -*-
"""При лучшем патче (#28) перебор шага решётки p и зазора g = p - w: ищем второй минимум эллиптичности (резонанс решётки)."""
from ms import *
P = D + r"\ms.cst"
BEST = dict(Lp=12.39, c=3.82, d=4.69)
for f in glob.glob(D + r"\ms\**\*.lok", recursive=True):
    os.remove(f)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
try:
    prj = de.open_project(P)
    for p in (7.3, 7.76, 8.2, 8.6):
        for g in (0.6, 1.0, 1.38, 1.8):
            q = dict(BEST, p=p, w=round(p - g, 3))
            r = run(prj, P, q, D + r"\scanms.jsonl")
            fp, ar = r["fp"], r["ar"]
            m = (fp > 4.3) & (fp < 7.0)
            mins = [(round(float(fp[i]), 2), round(float(ar[i]), 1)) for i in range(1, len(fp) - 1)
                    if m[i] and ar[i] < ar[i - 1] and ar[i] <= ar[i + 1] and ar[i] < 8]
            print("p=%.1f g=%.1f | минимумы AR (f, дБ): %s | %s" % (p, g, mins, line(r)), flush=True)
            np.savez(D + r"\scanms_%g_%g.npz" % (p, g), f=r["f"], vswr=r["vswr"], fp=fp, ar=ar)
finally:
    de.close()
print("ГОТОВО", flush=True)
