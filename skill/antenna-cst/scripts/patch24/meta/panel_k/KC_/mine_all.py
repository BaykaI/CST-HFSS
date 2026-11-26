# -*- coding: utf-8 -*-
"""Сводка всех расчётов: полосы, КЭ, фаза диагональных мод на 2,45, краткие параметры. Вывод в all.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta")
import msobj, mine_kbw
ROOT = Path(r"C:\WORK\patch24\meta\runs")

def uv(tag):
    d = np.load(ROOT / tag / "data.npz", allow_pickle=True)
    th, ph = d["theta"], d["phi"]
    i = np.where(th == 0)[0]; j = i[np.argmin(np.abs(ph[i]))]; p0 = np.deg2rad(ph[j])
    Et, Ep = d["Et"][:, j], d["Ep"][:, j]
    Ex = Et*np.cos(p0) - Ep*np.sin(p0); Ey = Et*np.sin(p0) + Ep*np.cos(p0)
    E1, E2 = (Ex+Ey)/np.sqrt(2), (Ex-Ey)/np.sqrt(2)
    return np.asarray(d["ff_freqs"], float), E1, E2

def brief(P):
    def b(Q):
        if not Q: return None
        s = "N%d a%g" % (Q.get("Nm", 0), Q.get("am", 0))
        if Q.get("amy"): s += "x%g" % Q["amy"]
        s += " w%g g%g" % (Q.get("wm", 0), Q.get("gm", 0))
        if Q.get("Nm", 1) > 1: s += " p%g" % Q.get("pm", 0)
        for k in ("cm", "rot", "ccut", "cscale", "ms_shape", "hcut", "Nmy", "pmy"):
            if Q.get(k): s += " %s%g" % (k, Q[k])
        if Q.get("ms_side", 1) < 0: s += " низ"
        if abs(Q.get("tm", 0.8) - 0.8) > 1e-6: s += " t%g" % Q["tm"]
        if abs(Q.get("Sm", 60) - 60) > 1e-6: s += " S%g" % Q["Sm"]
        return s
    if not P.get("ms", 1): return "без МП"
    return " | ".join(x for x in (("low: " + b(P.get("low"))) if P.get("low") else None, "main: " + b(P), ("top2: " + b(P.get("top2"))) if P.get("top2") else None) if x)

rows = []
for dd in sorted(ROOT.iterdir()):
    if not ((dd/"data.npz").exists() and (dd/"metrics.json").exists()): continue
    try:
        r = mine_kbw.row(dd.name)
        ff, E1, E2 = uv(dd.name)
        R = E2/E1
        if abs(ff - 2.45).min() > 1e-3: 
            ph = am = None
        else:
            i = int(np.argmin(abs(ff-2.45))); ph = float(np.rad2deg(np.angle(R[i]))); am = float(abs(R[i]))
        m = json.load(open(dd/"metrics.json", encoding="utf-8"))
        g = m.get("grhcp_bs_dbi", {})
        r.update(ph=ph, ra=am, G=g.get("2.450") or g.get("2.45"), br=brief(r["P"]))
        r.pop("P"); rows.append(r)
    except Exception as e:
        print("!", dd.name, e)
json.dump(rows, open(Path(__file__).with_name("all.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(rows))
