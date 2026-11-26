# -*- coding: utf-8 -*-
"""Прогнозы с уточнённой петлёй (совместная подгонка fit8.json: наклон частоты петли по длине)."""
import sys, json, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2
R0 = json.load(open("ring25g22.json"))
V = json.load(open("fit8.json"))["v"]
def mk(L=34.9, s=1.0, c1=0, c2=0, dr=0.0, sr=1.0, dfb=0.0):
    p = dict(R0)
    p.update(Kb=V["Kb"] * s, Kbi=V["Kbi"] * s, frb=V["frb"] + V["sl"] * (L - 34.9) + dfb, Qrb=V["Qrb"], Bbre=V["Bbre"] * np.sqrt(s), Bbim=V["Bbim"] * np.sqrt(s),
             f1=V["f1"] + c1 * 1e-3, f2=V["f2"] + c2 * 1e-3, fr1=R0["fr1"] + dr, fr2=R0["fr2"] + dr)
    for k in ("K1", "K1i", "K2", "K2i"):
        p[k] = R0[k] * sr
    for k in ("Bre", "Bim", "B2re", "B2im"):
        p[k] = R0[k] * np.sqrt(sr)
    return p
if __name__ == "__main__":
    print("наклон частоты петли %.1f МГц/мм" % (V["sl"] * 1e3))
    crm2.summ(mk(33.5), "K8_L335 (прогноз)")
    crm2.summ(mk(34.9, c1=-30, c2=6), "A: N4c2g6 + кольцо 25@22 + петля 34,9@32")
    for s in (0.75, 0.85, 1.0):
        crm2.summ(mk(33.5, s, -30, 6, -0.034, 0.9), "B: кольцо 25,4@24, петля 33,5@34 (связь x%.2f)" % s)
    crm2.summ(mk(34.0, 1.0, -30, 6, -0.034, 0.9), "C: кольцо 25,4@24, петля 34@32")
    print("неопределённость сдвигов решётки (A):")
    for c1, c2 in ((-20, 4), (-40, 8), (-30, -5), (-30, 15)):
        crm2.summ(mk(34.9, c1=c1, c2=c2), "   A при сдвигах %+d %+d" % (c1, c2))
