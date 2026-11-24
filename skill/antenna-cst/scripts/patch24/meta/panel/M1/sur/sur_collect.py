# -*- coding: utf-8 -*-
"""Суррогат МП-1, шаг 1: сбор данных по всем прогонам (только чтение runs/<тег>/data.npz и metrics.json).
  sur_collect.py            -> sur_data.json (параметры МП, моды u/v, Q, центр, Q*d/f, полосы, D_полн)
Моды: (1) общая Q (modes.analyse, как summary.py), (2) раздельные Qu, Qv (polan.fit_rho, как poldiag.py).
Полосы: K_стU<=1,4 вокруг 2,45; КЭ>=0,7 на оси (зонд) вокруг 2,45 и вокруг максимума КЭ; худшие в 2,40-2,50."""
import glob
import json
import os
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
sys.path.insert(0, r"C:\WORK\patch24\meta")
from modes import analyse  # noqa: E402
import polan  # noqa: E402

RUNS = r"C:\WORK\patch24\meta\runs"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sur_data.json")
MSK = ["ms", "Nm", "pm", "pmy", "am", "amy", "wm", "cm", "rot", "ccut", "cscale", "hcut", "tm", "gm", "Sm",
       "ms_shape", "ms_side", "eps_m", "tand_m"]


def band_around(x, ok, i0):
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(x) - 1 and ok[hi + 1]:
        hi += 1
    return [float(x[lo]), float(x[hi])]


def one(tag):
    dz = np.load(os.path.join(RUNS, tag, "data.npz"))
    m = json.load(open(os.path.join(RUNS, tag, "metrics.json"), encoding="utf-8"))
    P = m.get("params", {})
    r = dict(tag=tag, p={k: P.get(k) for k in MSK})
    f, s = dz["f"], dz["s11"]
    g = np.abs(s)
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    fa, ra = dz["probe_0_0_f"], dz["probe_0_0_r"]
    i45 = int(np.argmin(np.abs(f - 2.45)))
    j45 = int(np.argmin(np.abs(fa - 2.45)))
    sel = (fa >= 2.2) & (fa <= 2.75)
    im = int(np.argmax(np.where(sel, ra, -9)))
    sb = (fa >= 2.40 - 1e-9) & (fa <= 2.50 + 1e-9)
    sk = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)
    r.update(K14=band_around(f, k <= 1.4, i45), E07=band_around(fa, ra >= 0.7, j45),
             E07max=band_around(fa, ra >= 0.7, im), KEmax=float(ra[im]), fKEmax=float(fa[im]),
             Kmax_b=float(k[sk].max()), Emin_b=float(ra[sb].min()),
             K_at={"%.2f" % q: float(np.interp(q, f, k)) for q in np.arange(2.30, 2.601, 0.05)},
             E_at={"%.2f" % q: float(np.interp(q, fa, ra)) for q in np.arange(2.30, 2.601, 0.05)},
             ff=[float(v) for v in dz["ff_freqs"]])
    # общая Q (как summary.py)
    try:
        o = analyse(tag, verbose=False)
        rr = o["rho"]
        i = int(np.argmin(np.abs(o["ff"] - 2.45)))
        r.update(fu1=float(rr["fu"]), fv1=float(rr["fv"]), Q1=float(rr["Q"]), qs1=float(rr["qs"]),
                 a1=float(rr["a"]), ph1=float(rr["ph"]), cost1=float(rr["cost"]),
                 Dtot=float(o["D_tot"][i]), eta=float(o["eta_rad"][i]))
    except Exception as e:
        r["err1"] = repr(e)[:100]
    # раздельные Qu, Qv (как polan/poldiag)
    try:
        Eu, Ev = polan.axis_uv(dz)
        rho = Ev / Eu
        fq = dz["ff_freqs"]
        b = polan.fit_rho(fq, rho)
        a, ph, fu, qu, fv, qv = [float(v) for v in b.x]
        res = np.abs(polan.model(b.x, fq) - rho) / np.abs(rho)
        fk = fa[(fa >= 2.05) & (fa <= 2.90)][::6]
        kk = ra[(fa >= 2.05) & (fa <= 2.90)][::6]
        e2k = float(np.sqrt(np.mean((polan.ke_from_rho(polan.model(b.x, fk)) - kk) ** 2)))
        r.update(fu=fu, Qu=qu, fv=fv, Qv=qv, Ca=a, Cph=float(np.degrees(ph)), res2=float(res.max()), resKE=e2k)
        # полоса КЭ>=0,7 по модели (проверка цепочки модель -> полоса)
        x = np.linspace(2.1, 2.8, 1401)
        km = polan.ke_from_rho(polan.model(b.x, x))
        ix = int(np.argmin(np.abs(x - 2.45)))
        r["E07_model"] = band_around(x, km >= 0.7, ix)
        r["Emin_b_model"] = float(km[(x >= 2.4) & (x <= 2.5)].min())
    except Exception as e:
        r["err2"] = repr(e)[:100]
    return r


if __name__ == "__main__":
    tags = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RUNS, "*", "data.npz")))
    if len(sys.argv) > 1:
        tags = sys.argv[1:]
    old = {}
    if os.path.exists(OUT):
        old = {d["tag"]: d for d in json.load(open(OUT, encoding="utf-8"))}
    rows = []
    for t in tags:
        if t in old and os.path.getmtime(os.path.join(RUNS, t, "data.npz")) < os.path.getmtime(OUT):
            rows.append(old[t])
            continue
        try:
            rows.append(one(t))
            print("ok", t, flush=True)
        except Exception as e:
            print("ошибка", t, repr(e)[:120], flush=True)
    json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("записано", len(rows), OUT)
