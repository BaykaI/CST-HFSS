# -*- coding: utf-8 -*-
"""Двухполюсная подгонка (раздельные Qu, Qv, комплексное C) по всем прогонам + параметры МП.
Только чтение runs/*/data.npz и metrics.json. Результат: M1/fit_all.json и таблица в stdout.
  fit_all.py [теги]"""
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from polan import axis_uv, fit_rho, model, ke_from_rho  # noqa: E402

RUNS = r"C:\WORK\patch24\meta\runs"
OUT = r"C:\WORK\patch24\meta\panel\M1\fit_all.json"
KEYS = ["Nm", "pm", "pmy", "am", "amy", "wm", "cm", "rot", "ccut", "cscale", "tm", "gm", "Sm", "ms_shape", "ms_side",
        "eps_m", "ms"]


def band(x, ok, i0):
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(x) - 1 and ok[hi + 1]:
        hi += 1
    return float(x[lo]), float(x[hi])


def one(tag):
    d = np.load(os.path.join(RUNS, tag, "data.npz"))
    m = json.load(open(os.path.join(RUNS, tag, "metrics.json"), encoding="utf-8"))
    P = {k: m["params"].get(k) for k in KEYS}
    fq = d["ff_freqs"]
    Eu, Ev = axis_uv(d)
    rho = Ev / Eu
    b = fit_rho(fq, rho)
    a, ph, fu, qu, fv, qv = b.x
    res = float((np.abs(model(b.x, fq) - rho) / np.abs(rho)).max())
    ff = np.linspace(2.0, 2.9, 901)
    km = ke_from_rho(model(b.x, ff))
    i = int(np.argmax(km))
    bb = band(ff, km >= 0.7, i)
    # зонд на оси
    fp, rp = d["probe_0_0_f"], d["probe_0_0_r"]
    ip = int(np.argmax(np.where((fp > 2.1) & (fp < 2.8), rp, -9)))
    pb = band(fp, rp >= 0.7, ip)
    f, s = d["f"], d["s11"]
    g = np.abs(s)
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    i45 = int(np.argmin(np.abs(f - 2.45)))
    kb = band(f, k <= 1.4, i45)
    j = int(np.argmin(np.abs(fq - 2.45)))
    Dt = float(10 * np.log10(d["grz"][j] / d["tot"][j]))
    sel = (fp >= 2.4 - 1e-9) & (fp <= 2.5 + 1e-9)
    sk = (f >= 2.4 - 1e-9) & (f <= 2.5 + 1e-9)
    return dict(tag=tag, P=P, fu=float(fu), qu=float(qu), fv=float(fv), qv=float(qv), C=float(a),
                argC=float(np.degrees(ph)), res=res, nff=int(len(fq)), ffmin=float(fq.min()), ffmax=float(fq.max()),
                kemax=float(km[i]), fkemax=float(ff[i]), band_model=bb, kemax_probe=float(rp[ip]),
                fkemax_probe=float(fp[ip]), band_probe=pb, K14=kb, Kmax_band=float(k[sk].max()),
                KEmin_band=float(rp[sel].min()), Dt=Dt)


def main(tags):
    out = {}
    if os.path.exists(OUT):
        out = json.load(open(OUT, encoding="utf-8"))
    for t in tags:
        try:
            out[t] = one(t)
        except Exception as e:
            print(t, "ошибка", repr(e)[:100])
            continue
        o = out[t]
        Q = np.sqrt(o["qu"] * o["qv"])
        fc = np.sqrt(o["fu"] * o["fv"])
        print("%-18s fu %.3f Qu %5.1f fv %.3f Qv %5.1f d %4.0f Qg %5.1f Qd/f %.2f fc %.3f C %.2f/%+4.0f нев %.3f | "
              "КЭmax %.2f@%.3f (зонд %.2f@%.3f) | ff %d %.2f-%.2f" % (
                  t, o["fu"], o["qu"], o["fv"], o["qv"], 1000 * (o["fv"] - o["fu"]), Q, Q * (o["fv"] - o["fu"]) / fc,
                  fc, o["C"], o["argC"], o["res"], o["kemax"], o["fkemax"], o["kemax_probe"], o["fkemax_probe"],
                  o["nff"], o["ffmin"], o["ffmax"]))
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    tags = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(p))
                                  for p in glob.glob(os.path.join(RUNS, "*", "data.npz")))
    main(tags)
