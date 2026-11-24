# -*- coding: utf-8 -*-
import sys
import numpy as np
from polan import axis_uv, fit_rho, model, ke_from_rho
for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    Eu, Ev = axis_uv(d); b = fit_rho(d["ff_freqs"], Ev / Eu)
    fp, rp = d["probe_0_0_f"], d["probe_0_0_r"]
    qq = np.arange(2.05, 2.901, 0.05)
    km = ke_from_rho(model(b.x, qq))
    print("%-15s f    : " % tag + " ".join("%5.2f" % q for q in qq))
    print("%-15s зонд : " % "" + " ".join("%5.2f" % np.interp(q, fp, rp) for q in qq))
    print("%-15s модель: " % "" + " ".join("%5.2f" % x for x in km))
