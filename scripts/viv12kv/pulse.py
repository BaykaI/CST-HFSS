# -*- coding: utf-8 -*-
"""Излучённый импульс в дальней зоне (rE, кВ) при подаче на вход 50 Ом импульса статьи (3-я производная гауссианы,
sigma = 0,147 нс, пики +-Vp) — по зондам дальнего поля CST (theta 90, phi 90 = ось +y; 75/60 — E-плоскость; (75,90)/(60,90) — H).
Пересчёт к источнику 50 Ом в плоскости y = 0: E = H * exp(+j*beta*L) * (1 + G50) / (sqrt(Zp) * (1 + Gp)) * Vinc.
Метрики: пик rE / Vp, коэффициент верности формы F относительно dVinc/dt, растяжение SR по 90 % энергии (как в статье)."""
import sys
import json
import numpy as np
import cst.results as cr
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

SIG = 0.147e-9


def vinc(t, vp):
    x = t / SIG
    g = -(x ** 3 - 3 * x) * np.exp(-x ** 2 / 2)
    return vp * g / np.abs(g).max()


def energy_width(s, dt):
    e = np.cumsum(s ** 2)
    e /= e[-1]
    return (np.searchsorted(e, 0.95) - np.searchsorted(e, 0.05)) * dt


def fidelity(a, b):
    c = np.correlate(a, b, mode="full")
    return float(np.abs(c).max() / np.sqrt(np.sum(a ** 2) * np.sum(b ** 2)))


def analyze(tag, vp=12000.0, quiet=False):
    d = V.ROOT / "runs" / tag
    path = d / (tag + ".cst")
    m3 = cr.ProjectFile(str(path), allow_interactive=True).get_3d()
    items = m3.get_tree_items()
    raw = V.read_raw(path)
    P = dict(V.BASE)
    mj = json.load(open(d / "metrics.json", encoding="utf-8"))
    P.update(mj.get("params", {}))
    f = raw["f"]
    L = P["Lext"] * 1e-3
    beta = np.interp(f, raw["fb"], raw["beta"].real)
    Zp = np.interp(f, raw["fz"], raw["z"].real)
    gp = raw["s11"] * np.exp(2j * beta * L)
    zin = Zp * (1 + gp) / (1 - gp)
    g50 = (zin - 50) / (zin + 50)
    conv = np.exp(1j * beta * L) * (1 + g50) / (np.sqrt(Zp) * (1 + gp))
    # сетка времени
    dt = 2.5e-12
    N = 2 ** 15
    t = (np.arange(N) - N // 4) * dt
    vi = vinc(t, vp)
    Vf = np.fft.rfft(vi) * dt
    fr = np.fft.rfftfreq(N, dt) / 1e9
    res = {}
    for th, ph in ((90, 90), (90, 75), (90, 60), (75, 90), (60, 90)):
        key = [k for k in items if "E-Farfield" in k and "(%d %d 1000)(Phi)" % (th, ph) in k and "Probe Signals" not in k]
        keyt = [k for k in items if "E-Farfield" in k and "(%d %d 1000)(Theta)" % (th, ph) in k and "Probe Signals" not in k]
        if not key:
            continue
        it = m3.get_result_item(key[0], run_id=max(m3.get_run_ids(key[0])))
        fh = np.array(it.get_xdata())
        H = np.array([complex(z) for z in it.get_ydata()])
        it2 = m3.get_result_item(keyt[0], run_id=max(m3.get_run_ids(keyt[0])))
        H2 = np.array([complex(z) for z in it2.get_ydata()])
        Ht = np.sqrt(np.abs(H) ** 2 + np.abs(H2) ** 2)
        Hc = H * np.interp(fh, f, conv.real) + 1j * 0
        Hc = H * (np.interp(fh, f, conv.real) + 1j * np.interp(fh, f, conv.imag))
        Hu = np.interp(fr, fh, Hc.real, left=0, right=0) + 1j * np.interp(fr, fh, Hc.imag, left=0, right=0)
        E = np.fft.irfft(Hu * Vf / dt, n=N)          # В/м на 1 м = rE, В
        dv = np.gradient(vi, dt)
        F = fidelity(E, dv)
        SR = energy_width(E, dt) / energy_width(dv, dt)
        res["%d_%d" % (th, ph)] = dict(rE_pk=float(np.abs(E).max()), rE_pp=float(E.max() - E.min()), F=F, SR=SR)
        if (th, ph) == (90, 90):
            np.savez(d / "pulse.npz", t=t, vi=vi, E=E)
    if not quiet:
        print("%s: Vp = %.1f кВ" % (tag, vp / 1e3))
        for k, v in res.items():
            th, ph = k.split("_")
            nm = "ось" if k == "90_90" else ("E-пл. %d°" % (90 - int(ph)) if th == "90" else "H-пл. %d°" % (90 - int(th)))
            print("  %-10s rE пик %5.2f кВ (rE/Vp = %.2f), размах %5.2f кВ, F = %.3f, SR = %.2f" %
                  (nm, v["rE_pk"] / 1e3, v["rE_pk"] / vp, v["rE_pp"] / 1e3, v["F"], v["SR"]))
    return res


if __name__ == "__main__":
    for tg in sys.argv[1].split(","):
        analyze(tg, float(sys.argv[2]) if len(sys.argv) > 2 else 12000.0)
