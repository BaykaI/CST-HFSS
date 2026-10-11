# -*- coding: utf-8 -*-
"""Излучённый импульс для моделей с коаксиальным портом 50 Ом (vivfeed): rE = IFFT(H * Vinc/sqrt(50)).
Метрики: пик rE / Vp, верность формы относительно dV/dt, растяжение SR (90 % энергии)."""
import sys
import numpy as np
import cst.results as cr
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

SIG = 0.147e-9
for tag in sys.argv[1].split(","):
    vp = 12000.0
    m3 = cr.ProjectFile(str(V.ROOT / "runs" / tag / (tag + ".cst")), allow_interactive=True).get_3d()
    items = m3.get_tree_items()
    dt, N = 2.5e-12, 2 ** 15
    t = (np.arange(N) - N // 4) * dt
    x = t / SIG
    vi = -(x ** 3 - 3 * x) * np.exp(-x ** 2 / 2)
    vi = vp * vi / np.abs(vi).max()
    A = np.fft.rfft(vi / np.sqrt(50.0)) * dt
    fr = np.fft.rfftfreq(N, dt) / 1e9
    dv = np.gradient(vi, dt)

    def ew(s):
        e = np.cumsum(s ** 2); e /= e[-1]
        return (np.searchsorted(e, 0.95) - np.searchsorted(e, 0.05)) * dt
    print(tag)
    for th, ph, nm in ((90, 90, "ось"), (90, 75, "E 15°"), (90, 60, "E 30°"), (75, 90, "H 15°"), (60, 90, "H 30°")):
        k = [i for i in items if "E-Farfield" in i and "(%d %d 1000)(Phi)" % (th, ph) in i and "Probe Signals" not in i]
        if not k:
            continue
        it = m3.get_result_item(k[0], run_id=max(m3.get_run_ids(k[0])))
        fh = np.array(it.get_xdata()); H = np.array([complex(q) for q in it.get_ydata()])
        Hu = np.interp(fr, fh, H.real, left=0, right=0) + 1j * np.interp(fr, fh, H.imag, left=0, right=0)
        E = np.fft.irfft(Hu * A / dt, n=N)
        c = np.correlate(E, dv, mode="full")
        F = np.abs(c).max() / np.sqrt(np.sum(E ** 2) * np.sum(dv ** 2))
        print("  %-6s rE пик %5.2f кВ (rE/Vp %.2f), F = %.3f, SR = %.2f" % (nm, np.abs(E).max() / 1e3, np.abs(E).max() / vp, F, ew(E) / ew(dv)))
