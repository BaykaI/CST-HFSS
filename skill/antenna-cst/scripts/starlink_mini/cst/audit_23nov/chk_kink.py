# -*- coding: utf-8 -*-
"""Скачок одиночного отсчёта на частотах адаптации сетки 11,700 и 14,250 ГГц (без цепи), статистика по прогонам."""
import os, sys, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
R = r"C:\WORK\starlink_mini\cst\runs"
for pat in sys.argv[1:]:
    D = {11.7: [], 14.25: []}; DS = {11.7: [], 14.25: []}; ctrl = []
    names = []
    for d in sorted(glob.glob(os.path.join(R, pat))):
        tag = os.path.basename(d)
        if not os.path.exists(os.path.join(d, "data.npz")):
            continue
        z, m = post.load(tag)
        f = z["f"]; n = post.nports(z)
        S = np.array([[post.g(z, i + 1, j + 1) for j in range(n)] for i in range(n)]).transpose(2, 0, 1)
        o, _ = post.analyze(tag)
        names.append(tag)
        for f0 in (11.7, 14.25):
            i = int(np.argmin(abs(f - f0)))
            e = o["eR"] if f0 < 13 else o["eL"]
            D[f0].append(e[i] - 0.5 * (e[i - 1] + e[i + 1]))
            DS[f0].append(np.abs(S[i] - 0.5 * (S[i - 1] + S[i + 1])).max())
        # контроль: та же вторая разность на «обычных» частотах
        for f0 in (11.2, 12.2, 14.1, 14.4):
            i = int(np.argmin(abs(f - f0)))
            ctrl.append(np.abs(S[i] - 0.5 * (S[i - 1] + S[i + 1])).max())
    print("%s: прогонов %d" % (pat, len(names)))
    for f0 in (11.7, 14.25):
        a = np.abs(np.array(D[f0])); s = np.array(DS[f0])
        print("  %.3f ГГц: |скачок e| медиана %.4f, 90%% %.4f, макс %.4f (%s); макс. по элементам S: медиана %.4f, 90%% %.4f, макс %.4f" % (
            f0, np.median(a), np.percentile(a, 90), a.max(), names[int(a.argmax())], np.median(s), np.percentile(s, 90), s.max()))
    c = np.array(ctrl)
    print("  контрольные частоты (11,2; 12,2; 14,1; 14,4): медиана %.5f, 90%% %.5f, макс %.4f" % (np.median(c), np.percentile(c, 90), c.max()))
