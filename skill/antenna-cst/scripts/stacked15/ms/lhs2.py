# -*- coding: utf-8 -*-
"""Модель с кольцевой метаповерхностью, щелью и язычком: построение и широкий просмотр (латинский гиперкуб)."""
from ms2 import *
P = D + r"\ms2.cst"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
R = {"Lp": (11.0, 13.5), "c": (2.5, 4.5), "ls": (2.0, 8.0), "ws_": (0.3, 1.0), "wF": (1.5, 3.0), "wl": (1.0, 4.0),
     "p": (6.5, 8.5), "g": (0.4, 1.5), "sr": (0.15, 0.45)}             # sr — доля ширины кольца от полуразмера ячейки
rng = np.random.default_rng(11)
K = list(R)
U = (np.array([rng.permutation(N) for _ in K]).T + rng.random((N, len(K)))) / N
for fl in glob.glob(D + r"\ms2\**\*.lok", recursive=True):
    os.remove(fl)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
best = (1e9, None)
try:
    if os.path.exists(P):
        prj = de.open_project(P)
    else:
        prj = de.new_mws()
        prj.save(P)
        build2(prj)
        prj.save()
    for n in range(-1, N):
        if n < 0:
            p = {}
        else:
            x = {k: float(round(R[k][0] + U[n, i] * (R[k][1] - R[k][0]), 3)) for i, k in enumerate(K)}
            half = (x["p"] - x["g"]) / 2
            p = {k: x[k] for k in ("Lp", "c", "ls", "ws_", "wF", "wl", "p", "g")}
            p["s"] = float(round(max(0.3, x["sr"] * half), 3))
            p["c"] = min(p["c"], p["Lp"] / 2 - p["wF"] / 2 - 0.3)
            p["ls"] = min(p["ls"], (p["Lp"] - 1.0) * 1.41 - 2 * p["c"])
        try:
            r = run(prj, P, p, D + r"\lhs2.jsonl")
        except Exception as e:
            print("#%d ошибка %s %s" % (n + 1, p, str(e)[-300:]), flush=True)
            continue
        f, v, fp, ar = r["f"], r["vswr"], r["fp"], r["ar"]
        m = (fp > 4.3) & (fp < 6.5)
        mins = [(round(float(fp[i]), 2), round(float(ar[i]), 1)) for i in range(1, len(fp) - 1)
                if m[i] and ar[i] < ar[i - 1] and ar[i] <= ar[i + 1] and ar[i] < 6]
        sc = r["armax"] + 3 * max(0, r["vmax"] - 1.5)
        if sc < best[0]:
            best = (sc, p)
        print("#%d %s | минимумы AR %s | %s | лучший %.1f" % (n + 1, " ".join("%s=%.2f" % kv for kv in p.items()), mins, line(r), best[0]), flush=True)
finally:
    de.close()
print("ГОТОВО", best, flush=True)
