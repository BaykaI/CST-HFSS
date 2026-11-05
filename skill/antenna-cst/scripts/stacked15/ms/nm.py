# -*- coding: utf-8 -*-
"""Подгонка Нелдером–Мидом модели с метаповерхностью из нескольких стартов.
Цель: AR <= 3,1 дБ и КСВН <= 1,5 в 4,9–5,1 ГГц; дополнительно КСВН <= 1,5 до 5,3 ГГц (меньший вес)."""
from ms import *
from scipy.optimize import minimize
P = D + r"\ms.cst"
K = ["Lp", "c", "d", "p", "w"]
STARTS = json.loads(os.environ["NM_STARTS"]) if "NM_STARTS" in os.environ else {
    "s54": dict(Lp=11.89, c=2.88, d=4.41, p=6.42, w=4.88),
    "s57": dict(Lp=11.19, c=3.41, d=3.13, p=8.07, w=6.23),
    "s9x": dict(Lp=11.75, c=4.25, d=4.4, p=7.7, w=5.9),
}
STEP = np.array([float(s) for s in os.environ.get("NM_STEP", "0.4,0.3,0.4,0.4,0.3").split(",")])
NFEV = int(sys.argv[1]) if len(sys.argv) > 1 else 35


def J_of(r):
    f, v, fp, ar = r["f"], r["vswr"], r["fp"], r["ar"]
    b1 = (f >= 4.9) & (f <= 5.1)
    b2 = (f >= 4.9) & (f <= 5.3)
    a1 = (fp >= 4.9) & (fp <= 5.1)
    w2 = float(os.environ.get("NM_W53", "0.5"))                  # вес КСВН на 5,1–5,3 ГГц
    return (max(0, ar[a1].max() - 3.1) + 3 * max(0, v[b1].max() - 1.5) + w2 * max(0, v[b2].max() - 1.5)
            + 0.05 * ar[a1].mean() + 0.2 * (v[b1].mean() - 1))


for f in glob.glob(D + r"\ms\**\*.lok", recursive=True):
    os.remove(f)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
gbest = [1e9, None, None]
try:
    prj = de.open_project(P)
    for name, x0 in STARTS.items():
        n = [0]

        def J(x):
            p = {k: float(round(v, 3)) for k, v in zip(K, x)}
            p["c"] = max(0.3, min(p["c"], p["Lp"] / 2 - 0.5))
            p["d"] = max(0.8, min(p["d"], p["Lp"] / 2 - 1.0))
            p["w"] = max(1.0, min(p["w"], p["p"] - 0.25))
            try:
                r = run(prj, P, p, D + "\\%s.jsonl" % os.environ.get("NM_TAG", "nm"))
            except Exception as e:
                print("ошибка", p, e, flush=True)
                return 50.0
            j = J_of(r)
            n[0] += 1
            if j < gbest[0]:
                gbest[:] = [j, p, name]
                np.savez(D + "\\%s_best.npz" % os.environ.get("NM_TAG", "nm"),f=r["f"], vswr=r["vswr"], fp=r["fp"], ar=r["ar"], p=json.dumps(p))
            v51 = r["vswr"][(r["f"] >= 4.9) & (r["f"] <= 5.1)].max()
            print("%s #%d J=%.2f | КСВН(4,9–5,1)≤%.2f КСВН(4,9–5,3)≤%.2f AR(4,9–5,1)≤%.1f | %s | %s | лучший %.2f (%s)" % (
                name, n[0], j, v51, r["vmax"], r["armax"], " ".join("%s=%.2f" % kv for kv in p.items()), bands(r), gbest[0], gbest[2]), flush=True)
            return j
        X0 = np.array([x0[k] for k in K])
        sim = np.array([X0] + [X0 + np.eye(len(K))[i] * STEP for i in range(len(K))])
        minimize(J, X0, method="Nelder-Mead", options=dict(maxfev=NFEV, initial_simplex=sim, xatol=0.01, fatol=0.005))
finally:
    de.close()
print("ГОТОВО", gbest, flush=True)
