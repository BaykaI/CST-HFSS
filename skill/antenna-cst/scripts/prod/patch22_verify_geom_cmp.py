# -*- coding: utf-8 -*-
import json
r = json.load(open("cst_check.json", encoding="utf-8"))
def parse(t):
    S, P, M, F = {}, {}, [], None
    for l in t.splitlines():
        a = l.split("|")
        if a[0] == "S": S[a[1]] = (a[2], [float(v.replace(",", ".")) for v in a[3:10]])
        elif a[0] == "P": P[a[1]] = (float(a[2].replace(",", ".")), a[3])
        elif a[0] == "M": M.append(a[1:])
        elif a[0] == "F": F = a[1:]
    return S, P, M, F
pr, pa, pb = parse(r["prod"]), parse(r["asis"]), parse(r["bas"])
for nm, x in (("prod", pr), ("asis", pa), ("bas", pb)):
    print(nm, "solids", len(x[0]), "params", len(x[1]), "monitors", len(x[2]), "F", x[3])
print("prod monitors", pr[2][:3], "...", len(pr[2]))
print("bas monitors", pb[2][:3], "...", len(pb[2]))
for n in sorted(set(pr[0]) | set(pb[0])):
    a, b = pr[0].get(n), pb[0].get(n)
    if not a or not b: print("ONLY", n, bool(a), bool(b)); continue
    d = max(abs(u - v) for u, v in zip(a[1], b[1]))
    if a[0] != b[0] or d > 1e-6: print("DIFF", n, a, b)
for k in sorted(set(pr[1]) | set(pb[1])):
    a, b = pr[1].get(k), pb[1].get(k)
    if not a or not b or abs(a[0] - b[0]) > 1e-9 * max(1, abs(a[0])): print("PDIFF", k, a, b)
print("--- solids prod")
for n, (m, v) in sorted(pr[0].items()): print("  %-28s %-16s bb x[%.3f %.3f] y[%.3f %.3f] z[%.3f %.3f] V=%.4f" % (n, m, *v))
s2 = pr[0]["component1:solid2"]; print("patch area V/t =", s2[1][6] / 0.1)
print("--- asis solids"); 
for n, (m, v) in sorted(pa[0].items()): print("  %-28s %-16s bb x[%.3f %.3f] y[%.3f %.3f] z[%.3f %.3f] V=%.4f" % (n, m, *v))
print("asis params:", {k: v[0] for k, v in pa[1].items()} == {k: v[0] for k, v in pr[1].items() if k in pa[1]}, len(pa[1]))
