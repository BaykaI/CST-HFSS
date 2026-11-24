# -*- coding: utf-8 -*-
"""Разбор поляризации вариантов МП (только чтение runs/<тег>/data.npz).
  polan.py tag1 tag2 ...
Оси мод патча: u = (x+y)/sqrt2 (phi 45, длинная диагональ, нижняя мода), v = (x-y)/sqrt2 (phi -45, диагональ срезов,
верхняя мода). RHCP на оси <=> Ev = j*Eu (|Ev/Eu| = 1, arg = +90).
Подгонка rho(f) = Ev/Eu = C*(1 + j*Qu*(f/fu - fu/f)) / (1 + j*Qv*(f/fv - fv/f)) по 9 частотам дальнего поля."""
import sys
import numpy as np
from scipy.optimize import least_squares

R = r"C:\WORK\patch24\meta\runs\%s\data.npz"


def load(tag):
    return np.load(R % tag)


def axis_uv(d):
    th, ph = d["theta"], d["phi"]
    i0 = int(np.argmin(np.abs(th) + np.abs(ph) / 1000))
    Ex, Ey = d["Et"][:, i0], d["Ep"][:, i0]
    Eu, Ev = (Ex + Ey) / np.sqrt(2), (Ex - Ey) / np.sqrt(2)
    return Eu, Ev


def ke_from_rho(rho):
    # |E_L|/|E_R| = |1 + j rho| / |1 - j rho|
    q = np.abs(1 + 1j * rho) / np.abs(1 - 1j * rho)
    return (1 - q) / (1 + q)


def model(p, f):
    a, ph, fu, qu, fv, qv = p
    return a * np.exp(1j * ph) * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))


def fit_rho(f, rho):
    best = None
    for fu0 in np.arange(2.15, 2.65, 0.05):
        for dfv in (0.03, 0.08, 0.15):
            for q0 in (10.0, 25.0):
                p0 = [abs(rho).mean(), 0.0, fu0, q0, fu0 + dfv, q0]
                try:
                    r = least_squares(lambda p: np.concatenate([(model(p, f) - rho).real, (model(p, f) - rho).imag]) /
                                      np.abs(rho).mean(), p0,
                                      bounds=([0.05, -np.pi, 1.8, 2, 1.8, 2], [20, np.pi, 3.4, 200, 3.4, 200]))
                except Exception:
                    continue
                if best is None or r.cost < best.cost:
                    best = r
    return best


def cone_stats(d, k, th0=45):
    th, ph = d["theta"], d["phi"]
    ng = int(d["ng"])
    sel = (np.arange(len(th)) < ng) & (np.abs(th - th0) < 1e-6)
    Et, Ep = d["Et"][k, sel], d["Ep"][k, sel]
    ER, EL = (Et + 1j * Ep) / np.sqrt(2), (Et - 1j * Ep) / np.sqrt(2)
    r = (np.abs(ER) - np.abs(EL)) / (np.abs(ER) + np.abs(EL))
    return ph[sel], r, np.abs(ER), np.abs(EL)


def cut(d, k, phi0, th0):
    th, ph = d["theta"], d["phi"]
    ng = int(d["ng"])
    i = [j for j in range(ng) if abs(th[j] - th0) < 1e-6 and abs(ph[j] - phi0) < 1e-6]
    return d["Et"][k, i[0]], d["Ep"][k, i[0]]


def eh_ratio(d, k, th0=45):
    """Отношения диаграмм в плоскостях диагоналей при th0: в phi=45 Et ~ u (E-пл.), Ep ~ v (H-пл.);
    в phi=135 Et ~ v (E-пл., со знаком), Ep ~ u (H-пл.). Нормировка на ось."""
    Eu0, Ev0 = axis_uv(d)
    eu0, ev0 = Eu0[k], Ev0[k]
    t45, p45 = cut(d, k, 45, th0)
    t135, p135 = cut(d, k, 135, th0)
    # на оси (th=0) в плоскости phi=45: theta^ = (x+y)/sqrt2 = u, phi^ = (-x+y)/sqrt2 = -v
    # в плоскости phi=135: theta^ = (-x+y)/sqrt2 = -v, phi^ = (-x-y)/sqrt2 = -u
    Eu_E = t45 / eu0          # E-пл. моды u (phi 45)
    Ev_H = -p45 / ev0         # H-пл. моды v (phi 45)
    Ev_E = -t135 / ev0        # E-пл. моды v (phi 135)
    Eu_H = -p135 / eu0        # H-пл. моды u (phi 135)
    return Eu_E, Ev_H, Ev_E, Eu_H


def main(tags):
    for tag in tags:
        d = load(tag)
        fq = d["ff_freqs"]
        Eu, Ev = axis_uv(d)
        rho = Ev / Eu
        print("=" * 100)
        print(tag)
        print("  f       : " + " ".join("%6.3f" % x for x in fq))
        print("  |Ev/Eu| : " + " ".join("%+6.2f" % (20 * np.log10(abs(x))) for x in rho) + "  дБ (цель 0)")
        print("  arg     : " + " ".join("%+6.1f" % np.degrees(np.angle(x)) for x in rho) + "  град (цель +90)")
        print("  КЭ ось  : " + " ".join("%6.2f" % x for x in ke_from_rho(rho)))
        tot = d["tot"]
        grz = d["grz"]
        print("  КПД пол.: " + " ".join("%6.2f" % x for x in tot))
        # конус 45
        mins, worst = [], []
        for k in range(len(fq)):
            ph, r, a, b = cone_stats(d, k)
            mins.append(r.min())
            worst.append(ph[int(np.argmin(r))])
        print("  КЭ конус мин (все phi, шаг 5): " + " ".join("%6.2f" % x for x in mins))
        print("  худший phi                   : " + " ".join("%6.0f" % x for x in worst))
        # E/H диаграммы в плоскостях диагоналей
        rows = {"Eu_E": [], "Ev_H": [], "Ev_E": [], "Eu_H": []}
        for k in range(len(fq)):
            a, b, c, e = eh_ratio(d, k)
            rows["Eu_E"].append(a); rows["Ev_H"].append(b); rows["Ev_E"].append(c); rows["Eu_H"].append(e)
        for nm in rows:
            v = np.array(rows[nm])
            print("  %s(45): " % nm + " ".join("%+5.1f/%+4.0f" % (20 * np.log10(abs(x)), np.degrees(np.angle(x))) for x in v))
        # подгонка двухмодовой модели
        b = fit_rho(fq, rho)
        if b is not None:
            a, phs, fu, qu, fv, qv = b.x
            res = np.abs(model(b.x, fq) - rho) / np.abs(rho)
            print("  модель: C=%.2f/%+.0f  fu=%.3f Qu=%.1f  fv=%.3f Qv=%.1f  разнос %.0f МГц  Q*разнос/f=%.2f/%.2f  невязка %.3f" % (
                a, np.degrees(phs), fu, qu, fv, qv, 1000 * (fv - fu), qu * (fv - fu) / fu, qv * (fv - fu) / fv, res.max()))
            ff = np.linspace(2.2, 2.7, 501)
            km = ke_from_rho(model(b.x, ff))
            i = int(np.argmax(km))
            ok = km >= 0.7
            band = (ff[ok].min(), ff[ok].max()) if ok.any() else None
            print("  модель: КЭ макс %.2f на %.3f, полоса КЭ>=0,7 %s" % (km[i], ff[i], "%.3f-%.3f" % band if band else "-"))


if __name__ == "__main__":
    main(sys.argv[1:])
