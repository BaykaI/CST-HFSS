# -*- coding: utf-8 -*-
"""Разбор всех расчётов по полосе согласования: mine_kbw.py [N]. Полоса K_стU <= 1,4 и <= 2 вокруг 2,45 ГГц,
наибольший K в 2,40-2,50, полоса КЭ >= 0,7 на оси, КЭ и G_R на 2,45."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta")
import msobj  # noqa: E402

ROOT = Path(r"C:\WORK\patch24\meta\runs")


def band(f, y, thr, fc=2.45, below=True):
    ok = (y <= thr) if below else (y >= thr)
    i0 = int(np.argmin(abs(f - fc)))
    if not ok[i0]:
        return None
    a = b = i0
    while a > 0 and ok[a - 1]:
        a -= 1
    while b < len(f) - 1 and ok[b + 1]:
        b += 1
    return float(f[a]), float(f[b])


def row(tag):
    d = msobj.load(tag)
    f, k = d["f"], d["k"]
    b14, b20 = band(f, k, 1.4), band(f, k, 2.0)
    fa, ax = d["fa"], d["axis"]
    be = band(fa, ax, 0.7, below=False)
    sel = (f >= 2.4) & (f <= 2.5)
    P = d["m"].get("params", {})
    nb = 1 + bool(P.get("low")) + bool(P.get("top2"))
    return dict(tag=tag, w14=(b14[1] - b14[0]) * 1e3 if b14 else 0.0, b14=b14, w20=(b20[1] - b20[0]) * 1e3 if b20 else 0.0, b20=b20,
                kmax=float(k[sel].max()), we=(be[1] - be[0]) * 1e3 if be else 0.0, be=be,
                e245=float(np.interp(2.45, fa, ax)), nwl=(d["m"].get("mesh") or {}).get("nwl", 20), nb=nb, P=P)


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    rows = []
    for dd in sorted(ROOT.iterdir()):
        if (dd / "data.npz").exists() and (dd / "metrics.json").exists():
            try:
                rows.append(row(dd.name))
            except Exception as e:  # noqa: BLE001
                pass
    print("всего", len(rows))
    for name, key in (("по полосе K<=1,4", lambda r: -r["w14"]), ("по полосе K<=1,4 при полосе КЭ>=0,7 не уже 60 МГц", lambda r: -r["w14"] if r["we"] >= 60 else 0),
                      ("по полосе K<=2", lambda r: -r["w20"])):
        print("\n====", name)
        for r in sorted(rows, key=key)[:N]:
            fb = lambda b: ("%.3f-%.3f" % b) if b else "-"
            print("%-20s nwl%s плат %d | K1,4 %s (%3.0f) | K2 %s (%3.0f) | Kmax %.2f | КЭ0,7 %s (%3.0f) КЭ245 %.2f" % (
                r["tag"], r["nwl"], r["nb"], fb(r["b14"]), r["w14"], fb(r["b20"]), r["w20"], r["kmax"], fb(r["be"]), r["we"], r["e245"]))
            print("      ", json.dumps({k: v for k, v in r["P"].items() if k in ("Nm", "pm", "am", "amy", "wm", "cm", "rot", "gm", "ccut", "low", "top2", "ms")}, ensure_ascii=False)[:230])
