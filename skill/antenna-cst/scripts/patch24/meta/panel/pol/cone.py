# -*- coding: utf-8 -*-
"""Конус 45: диаграммы E/H мод u, v по обе стороны диагональных плоскостей, вклад асимметрии (штырь),
полная КНД и КНД по правой составляющей на оси.  cone.py tag ..."""
import sys
import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from polan import axis_uv, cut  # noqa: E402


def directivity(d, k):
    th, ph = d["theta"], d["phi"]
    ng = int(d["ng"])
    t = np.radians(th[:ng]); Et, Ep = d["Et"][k, :ng], d["Ep"][k, :ng]
    U = np.abs(Et) ** 2 + np.abs(Ep) ** 2
    # сетка 0..90 шаг 5 по theta, 0..355 по phi: верхняя полусфера; нижнюю оцениваем через КПД нельзя -
    # берём только верхнюю полусферу (оценка сверху для D)
    nt, npf = 19, 72
    Ug = U.reshape(nt, npf)
    tt = np.radians(np.arange(0, 91, 5))
    w = np.sin(tt); w[0] = np.sin(np.radians(1.25)) * 0.5   # грубая квадратура
    P_up = np.sum(Ug * w[:, None]) * np.radians(5) * np.radians(5)
    U0 = U[0]
    ER = (Et[0] + 1j * Ep[0]) / np.sqrt(2)
    return 4 * np.pi * U0 / P_up, 4 * np.pi * np.abs(ER) ** 2 / P_up


for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    fq = d["ff_freqs"]
    Eu0, Ev0 = axis_uv(d)
    print("=" * 100)
    print(tag)
    print("  f        : " + " ".join("%11.3f" % x for x in fq))
    rows = {}
    for k in range(len(fq)):
        for side, (pa, pb) in (("+", (45, 135)), ("-", (225, 315))):
            ta, pa_ = cut(d, k, pa, 45)
            tb, pb_ = cut(d, k, pb, 45)
            s = 1 if side == "+" else -1
            # phi=225: theta^ = -u, phi^ = +v ; phi=315: theta^ = +v, phi^ = +u
            if side == "+":
                uE, vH, vE, uH = ta / Eu0[k], -pa_ / Ev0[k], -tb / Ev0[k], -pb_ / Eu0[k]
            else:
                uE, vH, vE, uH = -ta / Eu0[k], pa_ / Ev0[k], tb / Ev0[k], pb_ / Eu0[k]
            for nm, v in (("uE", uE), ("vH", vH), ("vE", vE), ("uH", uH)):
                rows.setdefault(nm + side, []).append(v)
    for nm in ("uE+", "uE-", "vH+", "vH-", "vE+", "vE-", "uH+", "uH-"):
        print("  %s(45)   : " % nm + " ".join("%+5.1f/%+4.0f" % (20 * np.log10(abs(x)), np.degrees(np.angle(x))) for x in rows[nm]))
    # отношения, определяющие КЭ в диагональных плоскостях (цель 0 дБ / 0 град)
    for nm, a, b in (("vH/uE +", "vH+", "uE+"), ("vH/uE -", "vH-", "uE-"), ("vE/uH +", "vE+", "uH+"), ("vE/uH -", "vE-", "uH-")):
        r = np.array(rows[a]) / np.array(rows[b])
        print("  %s : " % nm + " ".join("%+5.1f/%+4.0f" % (20 * np.log10(abs(x)), np.degrees(np.angle(x))) for x in r))
    D = [directivity(d, k) for k in range(len(fq))]
    print("  D полн.(верх.) дБи: " + " ".join("%11.2f" % (10 * np.log10(a)) for a, b in D))
    print("  D_R (верх.)    дБи: " + " ".join("%11.2f" % (10 * np.log10(b)) for a, b in D))
