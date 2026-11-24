# -*- coding: utf-8 -*-
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
for tag in sys.argv[1:]:
    z, m = post.load(tag); f = z["f"]
    S = np.array([[post.g(z, i + 1, j + 1) for j in range(4)] for i in range(4)]).transpose(2, 0, 1)
    Pm = np.zeros((4, 4)); Pm[0, 1] = Pm[1, 0] = Pm[2, 3] = Pm[3, 2] = 1
    rc2 = np.abs(S.transpose(0, 2, 1) - Pm @ S @ Pm).max(axis=(1, 2))
    o, _ = post.analyze(tag)
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    kR, kL = post.vs(o["eR"]), post.vs(o["eL"])
    i = rc2.argmax()
    print("%s: max|S^T-PSP| = %.4f на %.4f ГГц; медиана %.4f; 99%% %.4f; число точек > 0,012: %d (частоты %s)" % (
        tag, rc2[i], f[i], np.median(rc2), np.percentile(rc2, 99), (rc2 > 0.012).sum(), np.round(f[rc2 > 0.012][:12], 3)))
    print("    худшее K: приём %.3f на %.4f; передача %.3f на %.4f" % (kR[rx].max(), f[rx][kR[rx].argmax()], kL[tx].max(), f[tx][kL[tx].argmax()]))
    for j in range(max(i - 3, 0), min(i + 4, len(f))):
        print("      %.4f  |S^T-PSP| %.4f  eR %.4f  eL %.4f  KE_R %.4f KE_L %.4f lossR %.4f" % (f[j], rc2[j], o["eR"][j], o["eL"][j], o["KE_R"][j], o["KE_L"][j], o["loss_R"][j]))
