# -*- coding: utf-8 -*-
"""Сканирование при равномерных амплитудах по покомпонентному расчёту (ДН излучателей в составе решётки + S).
  python scan_study.py <pp> [<pp> ...]
Узкий луч: линейный набег фазы (задержка на 34 ГГц), θ0 = 0…60° шагом 2° в E-, H- и диагональной плоскостях; худший УБЛ
  по 33/34/35 ГГц вне бассейна главного лепестка, КНД, отклонение максимума, активный КСВН; сектор — наибольший θ0, до
  которого включительно УБЛ ≤ −10 дБ и КСВН ≤ 1,5 на всех углах.
Широкий луч: к фазам расширения (итог/wphase_<pp>_*.json — квадратичный, полином, подбор с запасом, робастный) добавляется
  тот же линейный набег; критерии в плоскости сканирования: ширина по −3 дБ вокруг направления θ0 (луч не раздваивается —
  в θ0 нет провала глубже 3 дБ, пульсации ≤ 3 дБ), УБЛ ≤ −10 дБ вне связной области выше −10 дБ, содержащей θ0, КСВН ≤ 1,5.
-> итог/scan_<pp>.json"""
import glob
import json
import os
import sys

import numpy as np
from scipy import ndimage

from synth import Array, FR, steer, TH, PH
from scan_sweep_lib import beam_at
from wide_lib import pattern, cut, X

PLANES = {"E": (90.0, 30), "H": (0.0, 0), "D": (45.0, 15)}       # φ0, индекс сечения
ANG = list(range(0, 61, 2))


def sector(rows, key="ok"):
    s = 0
    for r in rows:
        if not r[key]:
            break
        s = r["th0"]
    return s


def wide_metrics(D, th0, ph0, ip):
    """широкий луч, отклонённый в плоскости φ0: (ширина, УБЛ, провал, пульсации, КНД в θ0)"""
    up = TH <= 90
    Du = D[up]
    pk = Du.max()
    i0, j0 = int(round(th0)), int(round(ph0 / 3)) % len(PH)
    y = cut(D, ip)
    c = 180 + int(round(th0))
    if y[c] < pk - 3:
        return 0.0, 0.0, float(pk - 3 - y[c]), 0.0, float(D[i0, j0])
    lev = pk - 3
    j = c
    while j > 0 and y[j - 1] >= lev:
        j -= 1
    k = c
    while k < len(y) - 1 and y[k + 1] >= lev:
        k += 1
    w = float(X[k] - X[j] + 1)
    rip = 0.0
    for i in range(j + 1, k):
        if y[i] < y[i - 1] and y[i] < y[i + 1]:
            rip = max(rip, float(pk - y[i]))
    mask = Du >= pk - 10
    npp = Du.shape[1]
    lab, _ = ndimage.label(np.concatenate([mask, mask, mask], axis=1))
    kk = lab[i0, npp + j0]
    if kk == 0:
        return w, 0.0, 0.0, rip, float(D[i0, j0])
    seen = (lab[:, :npp] == kk) | (lab[:, npp:2 * npp] == kk) | (lab[:, 2 * npp:] == kk)
    if i0 == 0 or seen[0].any():
        seen[0, :] = seen[0].any() or seen[0, j0]
    sll = float(np.where(seen, -99.0, Du).max() - pk)
    return w, sll, 0.0, rip, float(D[i0, j0])


for pp in (sys.argv[1:] if __name__ == "__main__" else []):
    A = Array(pp)
    out = {"pp": pp, "N": A.N, "pos": A.pos.tolist(), "narrow": {}, "wide": {}}
    a0 = np.ones(A.N)
    for pl, (ph0, ip) in PLANES.items():
        rows = []
        for th0 in ANG:
            a = steer(A.pos, a0, float(th0), ph0)
            m = {f: beam_at(pattern(A, a, f)[TH <= 90], th0, ph0) for f in FR}
            r = {"th0": th0, "D": {f: m[f]["D"] for f in FR}, "th": {f: m[f]["th"] for f in FR},
                 "worst": max(m[f]["sll"] for f in FR), "vswr": A.vswr(a)}
            r["ok"] = r["worst"] <= -10.0 and r["vswr"] <= 1.5
            rows.append(r)
        out["narrow"][pl] = {"rows": rows, "sector": sector(rows)}
    print(pp, "узкий луч: КНД %.1f дБи, сектор E %d° H %d° D %d°" % (
        np.mean([out["narrow"]["E"]["rows"][0]["D"][f] for f in FR]),
        out["narrow"]["E"]["sector"], out["narrow"]["H"]["sector"], out["narrow"]["D"]["sector"]), flush=True)
    sols = {}
    for fn in sorted(glob.glob(os.path.join("итог", "wphase_%s_*.json" % pp))):
        d = json.load(open(fn, encoding="utf-8"))
        if "fam" in d:
            for nm in ("квадр. r²", "полином r²+r⁴"):
                if nm in d["fam"] and d["fam"][nm]["ok"]:
                    sols[nm] = d["fam"][nm]
        elif d.get("best", {}).get("ok"):
            sols[{"freem": "подбор с запасом", "freer": "робастный подбор", "free": "подбор"}[d["mode"]]] = d["best"]
    for nm, s in sols.items():
        aw = np.exp(1j * np.radians(s["ph"]))
        rec = {"W0": s["W"], "D0": s["D0"]}
        for pl, (ph0, ip) in PLANES.items():
            rows = []
            for th0 in ANG[:21]:
                a = steer(A.pos, aw, float(th0), ph0)
                ws, sl, dp, rp, dd = [], [], [], [], []
                for f in FR:
                    w, s_, d_, r_, D_ = wide_metrics(pattern(A, a, f), th0, ph0, ip)
                    ws.append(w), sl.append(s_), dp.append(d_), rp.append(r_), dd.append(D_)
                r = {"th0": th0, "W": min(ws), "sll": max(sl), "dip": max(dp), "ripple": max(rp), "D": float(np.mean(dd)),
                     "vswr": A.vswr(a)}
                r["ok"] = r["W"] > 0 and r["dip"] == 0 and r["ripple"] <= 3.0 and r["sll"] <= -9.95 and r["vswr"] <= 1.5
                rows.append(r)
            rec[pl] = {"rows": rows, "sector": sector(rows)}
        out["wide"][nm] = rec
        print("   широкий «%s» W %.0f° КНД %.1f: сектор E %d° H %d° D %d°" % (nm, s["W"], s["D0"], rec["E"]["sector"],
                                                                         rec["H"]["sector"], rec["D"]["sector"]), flush=True)
    json.dump(out, open(os.path.join("итог", "scan_%s.json" % pp), "w", encoding="utf-8"), ensure_ascii=False)
