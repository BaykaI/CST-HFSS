# -*- coding: utf-8 -*-
"""Разбор всех расчётов: диагональные моды в зените, полосы, признаки геометрии. Итог: table.json"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(r"C:\WORK\patch24\meta\runs")
OUT = Path(r"C:\WORK\patch24\meta\panel_k\KB_")

def band(f, ok, fc=2.45):
    i0 = int(np.argmin(abs(f - fc)))
    if not ok[i0]:
        return None
    a = b = i0
    while a > 0 and ok[a - 1]: a -= 1
    while b < len(f) - 1 and ok[b + 1]: b += 1
    return float(f[a]), float(f[b])

def board(B):
    N = int(B.get("Nm", 1)); am = float(B.get("am", 0)); amy = float(B.get("amy") or am)
    Ny = int(B.get("Nmy") or N)
    if N == 1 and Ny == 1:
        ar = min(am, amy) / max(am, amy)
        typ = "петля" if ar < 0.6 else ("прямоуг" if ar < 0.99 else "кольцо")
    else:
        typ = "реш%dx%d" % (N, Ny)
    return dict(typ=typ, N=N, Ny=Ny, am=am, amy=amy, pm=float(B.get("pm", 0)), wm=float(B.get("wm", 0)), cm=float(B.get("cm") or 0),
                rot=float(B.get("rot") or 0), ccut=int(B.get("ccut") or 0), gm=float(B.get("gm", 0)), tm=float(B.get("tm", 0)),
                shape=int(B.get("ms_shape") or 0), side=int(B.get("ms_side") or 1), cscale=float(B.get("cscale") or 0), hcut=int(B.get("hcut") or 0))

def row(tag):
    d = ROOT / tag
    z = np.load(d / "data.npz", allow_pickle=True)
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    P = m.get("params", {})
    f, s11 = z["f"], z["s11"]
    g = np.abs(s11); k = (1 + g) / (1 - np.minimum(g, 0.999))
    fa, ax = z["probe_0_0_f"], z["probe_0_0_r"]
    b14, b20, be = band(f, k <= 1.4), band(f, k <= 2.0), band(fa, ax >= 0.7)
    sel = (f >= 2.4) & (f <= 2.5)
    th, ph = z["theta"], z["phi"]
    i = np.where(th == 0)[0]; j = i[np.argmin(np.abs(ph[i]))]; p0 = np.deg2rad(ph[j])
    Et, Ep = z["Et"][:, j], z["Ep"][:, j]
    Ex = Et * np.cos(p0) - Ep * np.sin(p0); Ey = Et * np.sin(p0) + Ep * np.cos(p0)
    E1, E2 = (Ex + Ey) / np.sqrt(2), (Ex - Ey) / np.sqrt(2)
    R = E2 / E1
    ffq = np.array(z["ff_freqs"], float)
    if ffq.max() > 100: ffq = ffq / 1e3
    grz = np.array(z["grz"], float)
    amp = np.sqrt(np.maximum(grz, 1e-12) / np.maximum(np.abs(E1) ** 2 + np.abs(E2) ** 2, 1e-30))  # нормировка к реализ. усилению
    r = dict(tag=tag, nwl=(m.get("mesh") or {}).get("nwl", 20), ms=int(P.get("ms", 1)),
             w14=(b14[1] - b14[0]) * 1e3 if b14 else 0.0, b14=b14, w20=(b20[1] - b20[0]) * 1e3 if b20 else 0.0, b20=b20,
             kmax=float(k[sel].max()), we=(be[1] - be[0]) * 1e3 if be else 0.0, be=be,
             e245=float(np.interp(2.45, fa, ax)), e240=float(np.interp(2.40, fa, ax)), e250=float(np.interp(2.50, fa, ax)),
             emax=float(ax.max()), femax=float(fa[int(np.argmax(ax))]),
             kfmin=float(f[(f > 2.2) & (f < 2.85)][int(np.argmin(k[(f > 2.2) & (f < 2.85)]))]),
             ffq=[float(v) for v in ffq])
    for q in (2.40, 2.45, 2.50):
        ii = int(np.argmin(abs(ffq - q)))
        if abs(ffq[ii] - q) < 0.003:
            r["rat%d" % round(q * 100)] = float(abs(R[ii])); r["ph%d" % round(q * 100)] = float(np.rad2deg(np.angle(R[ii])))
            r["a1_%d" % round(q * 100)] = float(abs(E1[ii]) * amp[ii]); r["a2_%d" % round(q * 100)] = float(abs(E2[ii]) * amp[ii])
    r["Rall"] = [[float(abs(v)), float(np.rad2deg(np.angle(v)))] for v in R]
    gr = m.get("grhcp_bs_dbi", {})
    r["G245"] = gr.get("2.450"); r["G240"] = gr.get("2.400"); r["G250"] = gr.get("2.500")
    bs = []
    if int(P.get("ms", 1)):
        for key in ("low", None, "top2"):
            if key is None:
                bs.append(board(P))
            elif P.get(key):
                Q = dict(P); Q.pop("low", None); Q.pop("top2", None)
                for kk in ("amy", "pmy", "cm", "rot", "ccut", "cscale", "hcut", "Nmy", "ms_shape"): Q[kk] = 0
                Q.update(P[key]); bs.append(board(Q))
        bs.sort(key=lambda b: b["gm"])
    r["boards"] = bs; r["nb"] = len(bs)
    r["extra"] = {kk: P[kk] for kk in P if kk in ("ff", "mesh_fine", "mesh_xf", "eps_m", "Sm")}
    return r

rows = []; bad = []
for dd in sorted(ROOT.iterdir()):
    if (dd / "data.npz").exists() and (dd / "metrics.json").exists():
        try:
            rows.append(row(dd.name))
        except Exception as e:
            bad.append((dd.name, repr(e)))
json.dump(rows, open(OUT / "table.json", "w", encoding="utf-8"), ensure_ascii=False)
print("всего", len(rows), "ошибок", len(bad)); print(bad[:10])
