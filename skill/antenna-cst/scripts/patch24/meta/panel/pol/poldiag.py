# -*- coding: utf-8 -*-
"""Поляризационная диагностика прогона (только чтение runs/<тег>/data.npz):
  poldiag.py tag1 tag2 ...
1) двухполюсная модель rho = Ev/Eu (моды патча по диагоналям u, v): fu, Qu, fv, Qv, C, невязка;
2) модель с третьим полюсом (резонанс МП) в канале v или u: fm, Qm, kappa, beta (вещественный), знак beta*kappa.
Подгонка по комплексному rho на 9 частотах дальнего поля и по КЭ зонда на оси 2,05-2,90 ГГц.
Невязка двухполюсной > 0,03 или заметный выигрыш трёхполюсной означает, что в полосе есть собственный резонанс МП."""
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from polan import axis_uv, ke_from_rho, fit_rho  # noqa: E402

R = r"C:\WORK\patch24\meta\runs\%s\data.npz"


def Hc(f, fp, gp, fm, gm, ka, be):
    dm = f - fm - 1j * gm
    return (1 - be * ka / dm) / (f - fp - 1j * gp - ka ** 2 / dm)


def rho3(f, x, ch):
    # x = [|C|, argC, fu, Qu, fv, Qv, fm, Qm, ka, be]
    a, ph, fu, qu, fv, qv, fm, qm, ka, be = x
    gu, gv, gm = fu / (2 * qu), fv / (2 * qv), fm / (2 * qm)
    if ch == "v":
        Hu, Hv = Hc(f, fu, gu, 9.0, 0.1, 0.0, 0.0), Hc(f, fv, gv, fm, gm, ka, be)
    else:
        Hu, Hv = Hc(f, fu, gu, fm, gm, ka, be), Hc(f, fv, gv, 9.0, 0.1, 0.0, 0.0)
    return a * np.exp(1j * ph) * (gv / gu) * Hv / Hu


def main(tags):
    for tag in tags:
        d = np.load(R % tag)
        fq = d["ff_freqs"]
        Eu, Ev = axis_uv(d)
        rho = Ev / Eu
        fp, rp = d["probe_0_0_f"], d["probe_0_0_r"]
        sel = (fp >= 2.05) & (fp <= 2.90)
        fk, kk = fp[sel][::6], rp[sel][::6]
        b2 = fit_rho(fq, rho)
        a, ph, fu, qu, fv, qv = b2.x
        from polan import model
        r2 = np.abs(model(b2.x, fq) - rho) / np.abs(rho)
        k2 = ke_from_rho(model(b2.x, fk))
        e2k = np.sqrt(np.mean((k2 - kk) ** 2))
        print("=" * 100)
        print("%s: 2 полюса: fu %.3f Qu %.1f | fv %.3f Qv %.1f | разнос %.0f МГц | C %.2f/%+.0f | невязка rho %.3f, КЭ(зонд) %.3f" % (
            tag, fu, qu, fv, qv, 1000 * (fv - fu), a, np.degrees(ph), r2.max(), e2k))
        if r2.max() < 0.03 and e2k < 0.02:
            print("   двух полюсов достаточно: резонанса МП в полосе нет (МП - нерезонансная нагрузка); "
                  "параметры трёхполюсной подгонки ниже вырождены, их не интерпретировать")
        best = {}
        for ch in ("v", "u"):
            bb = None
            for fm0 in np.arange(2.2, 3.05, 0.1):
                for ka0 in (0.05, 0.12):
                    for be0 in (-0.8, 0.8):
                        x0 = [a, ph, fu, qu, fv, qv, fm0, 12.0, ka0, be0]
                        lb = [0.05, -np.pi, 1.9, 2, 1.9, 2, 2.0, 3, 0.0, -3]
                        ub = [20, np.pi, 3.0, 60, 3.2, 60, 3.4, 60, 0.4, 3]

                        def res(x):
                            r1 = (rho3(fq, x, ch) - rho) / np.abs(rho)
                            r_k = (ke_from_rho(rho3(fk, x, ch)) - kk) * 0.7
                            return np.concatenate([r1.real, r1.imag, r_k])
                        try:
                            r = least_squares(res, np.clip(x0, lb, ub), bounds=(lb, ub))
                        except Exception:
                            continue
                        if bb is None or r.cost < bb.cost:
                            bb = r
            best[ch] = bb
        for ch, bb in best.items():
            x = bb.x
            e_r = np.max(np.abs(rho3(fq, x, ch) - rho) / np.abs(rho))
            e_k = np.sqrt(np.mean((ke_from_rho(rho3(fk, x, ch)) - kk) ** 2))
            print("   3 полюса (МП в канале %s): fu %.3f Qu %.1f | fv %.3f Qv %.1f | МП fm %.3f Qm %.1f kappa %.3f beta %+.2f "
                  "(beta*kappa %s) | невязка rho %.3f, КЭ %.3f" % (
                      ch, x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], "<0" if x[8] * x[9] < 0 else ">0", e_r, e_k))
        qq = np.arange(2.30, 2.601, 0.05)
        print("   КЭ на оси (зонд): " + " ".join("%.2f:%.2f" % (q, np.interp(q, fp, rp)) for q in qq))


if __name__ == "__main__":
    main(sys.argv[1:])
