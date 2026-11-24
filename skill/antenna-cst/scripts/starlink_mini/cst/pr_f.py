# -*- coding: utf-8 -*-
"""Частоты ослепления по линейным каналам: pr_f.py tag ... -> пики K щели A и щели B в 13-15,5 ГГц."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import post
for t in sys.argv[1:]:
    o, m = post.analyze(t); f = o["f"]; s = (f >= 13.0) & (f <= 15.5); fs = f[s]
    a, b = post.vs(o["s11"])[s], post.vs(o["s22"])[s]
    tx = (fs >= 14.0) & (fs <= 14.5)
    print("%-14s щель A: пик K %5.1f на %.2f ГГц | щель B: пик K %5.1f на %.2f ГГц | 14,0-14,5: K_L до %.2f, КЭ от %.2f" % (
        t, a.max(), fs[a.argmax()], b.max(), fs[b.argmax()], post.vs(o["eL"])[s][tx].max(), o["KE_L"][s][tx].min()))
