# -*- coding: utf-8 -*-
"""Сводка по подобранным излучателям: КСВН (максимум в 33–35, где минимумы), КНД, ширина ДН −3 дБ в E/H, уровень под 45/60°.
  python rad_report.py [типы]  -> итог/radiators.json"""
import json
import sys

import numpy as np

TH = np.arange(0, 181, 1.0)
PH = np.arange(0, 360, 3.0)
FAMS = sys.argv[1:] or ["step2", "cone", "prof", "dome"]


def best_name(fam):
    d = json.load(open(r"work\opt_%s.json" % fam, encoding="utf-8"))
    i = int(np.argmin([h[1] for h in d["hist"]]))
    return "r_%s_%03d" % (fam, i), d["hist"][i][0]


def pattern(name, f):
    S = json.load(open(r"work\%s_out\summary.json" % name, encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)


def cut(D, iph):                       # сечение −90…90°: φ и φ+180
    j2 = (iph + len(PH) // 2) % len(PH)
    return np.concatenate([D[:91, j2][::-1], D[1:91, iph]])


def width(c):
    x = np.arange(-90, 91)
    pk = c.max()
    i0 = int(np.argmax(c))
    lo = i0
    while lo > 0 and c[lo] > pk - 3:
        lo -= 1
    hi = i0
    while hi < len(c) - 1 and c[hi] > pk - 3:
        hi += 1
    return float(x[hi] - x[lo])


out = {}
for fam in (FAMS if __name__ == "__main__" else []):
    n, x = best_name(fam)
    S = json.load(open(r"work\%s_out\summary.json" % n, encoding="utf-8"))
    for it, d in S["s"].items():
        if "S-Parameters" in it and isinstance(d, dict):
            f = np.array(d["x"])
            g = np.abs([complex(*z) for z in d["y"]])
    v = (1 + g) / (1 - g)
    band = (f >= 33) & (f <= 35)
    mins = [float(f[i]) for i in range(1, len(f) - 1) if v[i] < v[i - 1] and v[i] < v[i + 1]]
    rec = {"name": n, "x": x, "vswr_max": float(v[band].max()), "minima": mins, "f": f.tolist(), "vswr": v.tolist(), "pat": {}}
    for fr in ("33", "34", "35"):
        D = pattern(n, fr)
        E, H = cut(D, 30), cut(D, 0)          # φ = 90° (E ∥ y) и φ = 0°
        rec["pat"][fr] = {"D": float(D[0, 0]), "wE": width(E), "wH": width(H),
                          "E45": float(E[90 + 45] - D[0, 0]), "H45": float(H[90 + 45] - D[0, 0]),
                          "E60": float(E[90 + 60] - D[0, 0]), "H60": float(H[90 + 60] - D[0, 0]),
                          "cutE": E.round(2).tolist(), "cutH": H.round(2).tolist()}
    out[fam] = rec
    p = rec["pat"]["34"]
    print("%-6s %s КСВН ≤ %.3f минимумы %s | 34 ГГц: КНД %.1f дБи, ширина E %.0f° H %.0f°, под 45°: E %.1f H %.1f дБ, под 60°: E %.1f H %.1f"
          % (fam, n, rec["vswr_max"], mins, p["D"], p["wE"], p["wH"], p["E45"], p["H45"], p["E60"], p["H60"]))
if __name__ == "__main__":
    json.dump(out, open(r"итог\radiators.json", "w", encoding="utf-8"), ensure_ascii=False)
