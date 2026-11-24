# -*- coding: utf-8 -*-
"""Обзор всех прогонов: пассивность, выбросы, знак sR. Только чтение."""
import os, sys, json, glob, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post

R = r"C:\WORK\starlink_mini\cst\runs"
pat = sys.argv[1] if len(sys.argv) > 1 else "*"
rows = []
nneg = 0
for d in sorted(glob.glob(os.path.join(R, pat))):
    tag = os.path.basename(d)
    if not (os.path.exists(os.path.join(d, "data.npz")) and os.path.exists(os.path.join(d, "metrics.json"))):
        print("%-16s нет data.npz или metrics.json" % tag)
        continue
    try:
        z, m = post.load(tag)
        f = z["f"]; n = post.nports(z)
        S = np.array([[post.g(z, i + 1, j + 1) for j in range(n)] for i in range(n)]).transpose(2, 0, 1)
        try:
            T = np.array([[post.fl(z, mm, j + 1) for j in range(n)] for mm in (1, 2)]).transpose(2, 0, 1)
        except KeyError:
            print("%-16s нет мод Флоке, ключи %s" % (tag, [k for k in z.keys() if "Z" in k][:4]))
            continue
        p = m["params"]
        M = np.concatenate([S, T], axis=1)
        L = np.eye(n)[None] - np.matmul(M.conj().transpose(0, 2, 1), M)
        ev = np.linalg.eigvalsh(L)
        bands = ((f >= 10.7) & (f <= 12.7)) | ((f >= 14.0) & (f <= 14.5))
        o, _ = post.analyze(tag)
        # выбросы: одиночный отсчёт, отклоняющийся от среднего соседей
        spikes = []
        for nm in ("eR", "eL"):
            e = o[nm]
            dev = np.abs(e[1:-1] - 0.5 * (e[:-2] + e[2:]))
            # типичная кривизна
            thr = max(8 * np.median(dev), 0.004)
            idx = np.where(dev > thr)[0] + 1
            for i in idx:
                spikes.append((nm, float(f[i]), float(dev[i - 1])))
        i0 = ev[:, 0].argmin()
        rec = np.abs(S - S.transpose(0, 2, 1)).max(axis=(1, 2))
        flag = ""
        if ev[i0, 0] < -1e-3:
            flag += " НЕПАССИВНО"
            nneg += 1
        print("%-16s n=%d lay=%-3s θ=%4.1f φ=%5.1f sR=%+d  минСЗ %+.4f на %.3f (в полосах %+.4f)  макс.потери CP в полосах %.3f  |S-S^T| %.4f%s" % (
            tag, n, p.get("lay"), p.get("theta", 0), p.get("phi", 0), o["sR"], ev[i0, 0], f[i0], ev[bands, 0].min(),
            max(o["loss_R"][bands].max(), o["loss_L"][bands].max()), rec.max(), flag))
        if spikes:
            print("      выбросы: " + "; ".join("%s %.3f ГГц Δ%.4f" % s for s in spikes[:8]) + (" ..." if len(spikes) > 8 else ""))
    except Exception as ex:
        print("%-16s ошибка %r" % (tag, ex))
print("непассивных прогонов:", nneg)
