# -*- coding: utf-8 -*-
"""Сводная таблица лучей решётки из post.json и map_*.json -> results/array_beams.md, array_beams.json"""
import json
from pathlib import Path

R = Path(r"C:\WORK\starlink_mini\cst\arr")
OUT = Path(r"C:\WORK\starlink_mini\cst\results")
c = lambda x, n=2: ("%.*f" % (n, x)).replace(".", ",")
rows = []
for d in sorted(R.iterdir()):
    t = d.name
    if not (d / "post.json").exists() or not (d / ("map_%s.json" % t)).exists() or not t[0] in "BC":
        continue
    P = json.load(open(d / "post.json", encoding="utf-8"))
    M = json.load(open(d / ("map_%s.json" % t), encoding="utf-8"))
    A = P["A"]
    cut = next(iter(P.get("cuts", {}).values()), None)
    if cut is None or "peak" not in cut:
        continue
    elem = "новый (обтекатель 1,0)" if t.startswith("C") else "исходный (обтекатель 1,5)"
    ks = sorted(M, key=float)
    rows.append(dict(tag=t, elem=elem, band="приём" if A["fref"] < 13 else "передача", pol=A["pol"], th0=A["th0"], ph0=A["ph0"],
                     fref=A["fref"], G=cut["peak"]["G_dBi"], th=cut["peak"]["th"], AR=cut["peak"]["AR_dB"], rad=cut["rad"],
                     tot=cut["tot"], K={k: (M[k]["K_full_median"], M[k]["K_full_p90"], M[k]["K_full_max"]) for k in ks}))
rows.sort(key=lambda r: (r["elem"], r["band"], r["th0"], r["ph0"]))
L = ["| Элемент | Луч | КУ, дБи | θ макс., ° | AR, дБ | КПД изл. / полн. | K_стU полное на входах мостов: медиана (90 % элементов) по частотам, ГГц |",
     "|---|---|---|---|---|---|---|"]
for r in rows:
    k = "; ".join("%s: %s (%s)" % (c(float(f), 2), c(v[0]), c(v[1])) for f, v in r["K"].items())
    L.append("| %s | %s %sHCP, θ₀ %g°, φ₀ %g° | %s | %s | %s | %s / %s | %s |" % (
        r["elem"], r["band"], r["pol"], r["th0"], r["ph0"], c(r["G"], 1), c(r["th"], 1), c(r["AR"], 1), c(r["rad"]), c(r["tot"]), k))
(OUT / "array_beams.md").write_text("\n".join(L) + "\n", encoding="utf-8")
(OUT / "array_beams.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
print("\n".join(L))
