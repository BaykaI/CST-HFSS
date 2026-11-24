# -*- coding: utf-8 -*-
"""Сравнение двух расчётов одной геометрии с разной глубиной адаптации (pv_n_fd: 7 проходов, pv_n_fdo: 6 проходов)."""
import sys

import numpy as np

sys.dont_write_bytecode = True
import lib

fa, Sa, Ta = lib.load("pv_n_fd")
fb, Sb, Tb = lib.load("pv_n_fdo")
print("сетки частот: fd %.2f..%.2f (%d), fdo %.2f..%.2f (%d)" % (fa[0], fa[-1], len(fa), fb[0], fb[-1], len(fb)))
fq = np.linspace(10.7, 14.5, 761)


def interp(f, A):
    out = np.zeros((len(fq),) + A.shape[1:], complex)
    for idx in np.ndindex(A.shape[1:]):
        out[(slice(None),) + idx] = np.interp(fq, f, A[(slice(None),) + idx].real) + 1j * np.interp(fq, f, A[(slice(None),) + idx].imag)
    return out


SA, SB, TA, TB = interp(fa, Sa), interp(fb, Sb), interp(fa, Ta), interp(fb, Tb)
rx = (fq >= 10.7) & (fq <= 12.7); tx = (fq >= 14.0) & (fq <= 14.5)
d = np.abs(SA - SB).max(axis=(1, 2))
print("макс |ΔS| по всем 16 элементам: приём %.4f (на %.2f ГГц), передача %.4f (на %.2f ГГц), между полосами %.4f" % (
    d[rx].max(), fq[rx][d[rx].argmax()], d[tx].max(), fq[tx][d[tx].argmax()], d[~rx & ~tx].max()))
V = np.array([lib.VA, lib.VB])
ea = np.einsum("ai,fij,bj->fab", V, SA, V); eb = np.einsum("ai,fij,bj->fab", V, SB, V)
dd = np.abs(ea - eb)
print("разница эффективных отражений пар: dA %.4f / %.4f (приём/передача), dB %.4f / %.4f" % (
    dd[rx, 0, 0].max(), dd[tx, 0, 0].max(), dd[rx, 1, 1].max(), dd[tx, 1, 1].max()))
for nm, S, T in (("fd  (7 проходов, 131 тыс.)", SA, TA), ("fdo (6 проходов, 108 тыс.)", SB, TB)):
    r = lib.cp(S, T, 1); l = lib.cp(S, T, -1)
    print("  %s: без цепи полное K: приём %.3f / %.3f, передача %.3f / %.3f (два входа моста)" % (
        nm, lib.vs(r["e"])[rx].max(), lib.vs(l["e"])[rx].max(), lib.vs(r["e"])[tx].max(), lib.vs(l["e"])[tx].max()))
# цепь, подобранная по одному расчёту, применённая к другому
sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import importlib.util
spec = importlib.util.spec_from_file_location("match_ro", r"C:\WORK\starlink_mini\cst\match.py")
match = importlib.util.module_from_spec(spec)
spec.loader.exec_module(match)
import numpy as _np
nets = {}
for nm, e in (("fd", ea), ("fdo", eb)):
    g = e[:, 0, 0] if _np.abs(e[:, 0, 0]).max() >= _np.abs(e[:, 1, 1]).max() else e[:, 1, 1]
    v, x, per = match.best(fq, g, nsec=2, nstart=12)
    nets[nm] = [(float(x[0]), float(x[1])), (float(x[2]), float(x[3]))]
    print("  цепь по расчёту %s: %s; K в полосах по подбору: %.3f / %.3f" % (nm, ["%.1f Ом/%.0f°" % q for q in nets[nm]], match.vs(per[0]), match.vs(per[1])))
for nn in ("fd", "fdo"):
    for nm, S, T in (("fd", SA, TA), ("fdo", SB, TB)):
        S2, T2 = lib.embed(S, T, nets[nn], fq)
        r = lib.cp(S2, T2, 1); l = lib.cp(S2, T2, -1)
        print("  цепь от %-3s на данных %-3s: полное K приём %.3f, передача %.3f" % (
            nn, nm, max(lib.vs(r["e"])[rx].max(), lib.vs(l["e"])[rx].max()), max(lib.vs(r["e"])[tx].max(), lib.vs(l["e"])[tx].max())))
