# -*- coding: utf-8 -*-
"""Модель: сочетания уже посчитанных нижних плат (сдвиги и добротности мод) с уже посчитанными кольцами (C, fr, Qr и
собственные сдвиги кольца). Сложение сдвигов предполагается (проверено на K1: расхождение до 15 МГц)."""
import json, re, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from cmt3 import fit_patch, fit_joint
from cmt2 import fit_q
from cmt import v
import cmt5
from cmt4 import line, band
pb, zp = cmt5.pb, cmt5.zp
F = cmt5.F[::2]
A = pb[4] * np.exp(1j * pb[5])
LAT = (-0.041, -0.039)

def perf(d1, d2, k1, k2, pars, z):
    add = sum(C / (1 + 1j * Qr * v(F, fr)) for C, fr, Qr in pars) if pars else 0
    D1 = 1 + 1j * pb[2] * k1 * v(F, pb[0] + d1) + add
    D2 = 1 + 1j * pb[3] * k2 * v(F, pb[1] + d2) + add
    Z = 1j * (z[2] + z[3] * (F - 2.45)) + z[0] / D1 + z[1] / D2
    g = np.abs((Z - 50) / (Z + 50)); k = (1 + g) / (1 - g)
    R = A * D1 / D2
    Ex = (1 + R) / np.sqrt(2); Ey = (1 - R) / np.sqrt(2)
    a = np.abs(Ex + 1j * Ey); b = np.abs(Ex - 1j * Ey); e = (a - b) / (a + b)
    w14, b14 = band(F, k <= 1.4); w2, b2 = band(F, k <= 2.0); wE, bE = band(F, e >= 0.7)
    sel = (F >= 2.4) & (F <= 2.5)
    return dict(w14=w14, b14=b14, w2=w2, wE=wE, bE=bE, kmax=k[sel].max(), e245=float(np.interp(2.45, F, e)), emin=float(e[(F >= 2.42) & (F <= 2.48)].min()))

rings = {}
for spec in sys.argv[1].split(","):
    tag, haslat = spec.split(":")
    q, z, eS, eR = fit_joint(pb, zp, tag)
    own = (q["d1"] - (LAT[0] if haslat == "L" else 0), q["d2"] - (LAT[1] if haslat == "L" else 0))
    rings[tag] = (q, z, own)
    print("кольцо %-16s |C| %.2f арг %4.0f° fr %.3f Qr %.1f собств. сдвиги %+.0f %+.0f" % (tag, abs(q["C"]), np.rad2deg(np.angle(q["C"])), q["fr"], q["Qr"], own[0] * 1e3, own[1] * 1e3))
rows = json.load(open("all.json", encoding="utf-8"))
lows = []
for r in rows:
    b = r["br"]
    if "low:" in b or "top2:" in b or not b.startswith("main:") or r["nwl"] != 20 or r["tag"].startswith("TOL"):
        continue
    g = float(re.search(r" g([\d.]+)", b).group(1))
    if g > 9:
        continue
    q, e, ff, R = fit_q(pb, r["tag"], ["d1", "d2", "k1", "k2"], [0, 0, 1, 1], [-0.4, -0.4, 0.3, 0.3], [0.3, 0.3, 3, 3])
    if e < 0.02:
        lows.append((r["tag"], q, b[6:]))
print("нижних плат с хорошей подгонкой:", len(lows))
out = []
for rt, (q, z, own) in rings.items():
    for lt, ql, lb in lows:
        p = perf(ql["d1"] + own[0], ql["d2"] + own[1], ql["k1"], ql["k2"], [(q["C"], q["fr"], q["Qr"])], (zp[0], zp[1], z[2], z[3]))
        out.append((p, rt, lt, lb, ql))
ok = [o for o in out if o[0]["e245"] >= 0.78 and o[0]["wE"] >= 65 and o[0]["kmax"] <= 1.36]
seen = set()
for p, rt, lt, lb, ql in sorted(ok, key=lambda o: -o[0]["w14"]):
    key = (rt, lb)
    if key in seen: continue
    seen.add(key)
    print("%-14s + %-18s (%+4.0f %+4.0f Qx%.2f/%.2f; %s): %s" % (rt, lt, ql["d1"] * 1e3, ql["d2"] * 1e3, ql["k1"], ql["k2"], lb, line(p)))
    if len(seen) > 25: break
