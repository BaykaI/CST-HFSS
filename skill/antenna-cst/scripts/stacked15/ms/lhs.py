# -*- coding: utf-8 -*-
"""Широкий просмотр (латинский гиперкуб) модели с метаповерхностью: ищем, где вообще есть полоса круговой поляризации."""
from ms import *
P = D + r"\ms.cst"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 80
R = {"Lp": (9, 14), "c": (0.5, 4.0), "d": (1.5, 5.0), "p": (6.0, 9.0), "wr": (0.75, 0.95)}
rng = np.random.default_rng(7)
K = list(R)
U = np.array([rng.permutation(N) for _ in K]).T + rng.random((N, len(K)))
U /= N
for f in glob.glob(D + r"\ms\**\*.lok", recursive=True):
    os.remove(f)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
best = (1e9, None)
try:
    prj = de.open_project(P)
    for n in range(N):
        x = {k: float(round(R[k][0] + U[n, i] * (R[k][1] - R[k][0]), 3)) for i, k in enumerate(K)}
        p = dict(Lp=x["Lp"], c=x["c"], d=min(x["d"], x["Lp"] / 2 - 1.0), p=x["p"], w=float(round(x["p"] * x["wr"], 3)))
        try:
            r = run(prj, P, p, D + r"\lhs.jsonl")
        except Exception as e:
            print("#%d ошибка %s %s" % (n + 1, p, e), flush=True)
            continue
        m = (r["fp"] > 4.0) & (r["fp"] < 6.5)
        j = np.argmin(r["ar"][m])
        sc = r["armax"] + 3 * max(0, r["vmax"] - 1.5)
        if sc < best[0]:
            best = (sc, p)
        print("#%d %s | AR min %.1f на %.2f | %s | лучший %.1f" % (n + 1, " ".join("%s=%.2f" % kv for kv in p.items()),
              r["ar"][m][j], r["fp"][m][j], line(r), best[0]), flush=True)
finally:
    de.close()
print("ГОТОВО", best)
