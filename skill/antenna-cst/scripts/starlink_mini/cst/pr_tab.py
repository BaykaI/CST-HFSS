# -*- coding: utf-8 -*-
"""Проба ослепления: pr_tab.py tag ... -> частота максимума полного K (L, передача) и минимума эллиптичности в 13,4-15,5 ГГц."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import post
for t in sys.argv[1:]:
    o, m = post.analyze(t)
    f = o["f"]; s = (f >= 13.4) & (f <= 15.5)
    k = post.vs(o["eL"])[s]; ke = o["KE_L"][s]; fs = f[s]
    tx = (fs >= 14.0) & (fs <= 14.5)
    print("%-14s максимум K %.1f на %.2f ГГц | минимум КЭ %.2f на %.2f ГГц | в 14,0-14,5: K до %.2f, КЭ от %.2f | потери до %.0f %%" % (
        t, k.max(), fs[k.argmax()], ke.min(), fs[ke.argmin()], k[tx].max(), ke[tx].min(), 100 * o["loss_L"][s].max()))
