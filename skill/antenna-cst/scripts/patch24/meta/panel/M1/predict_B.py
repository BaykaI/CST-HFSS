# -*- coding: utf-8 -*-
"""Варианты B_: петля (резонатор) вдоль длинной диагонали u над центром патча (Nm 1, rot 45, am вдоль u, amy вдоль v),
полюс в канале u. Оценка параметров модели связанных мод по геометрии, проверка mslib (check_geom, hole_clearance, Sm, tm),
предсказание: КЭ и K_стU в 2,40-2,50, эквивалентная пара (центр, Q, Q*d/f), частота максимума КЭ.
Оценки (обоснование в выводах):
  f_b = 299,8 / (P * sqrt(eps_eff)),  P = 2 (am + amy) - 4 wm (средний периметр, первая мода петли P ~ lambda_eff),
        eps_eff(tm): 0,8 -> 1,75; 1,0 -> 1,85; 1,5 -> 2,05; 2,0 -> 2,2 (+-0,15; калибровка по P_S4: кольца 21->23 мм
        при tm 1,5, g5 переходят через f_v 2,54 -> eps_eff ~2,07);
  k = k6 * exp(-(h_c - 7,5)/22), h_c = gm + tm (медь сверху), k6 = 0,20 (одна цепочка/петля 36-45 мм над центром
        на g6: оценка по ms1r45_003 0,25-0,39 на три цепочки, деленная на sqrt(2,2)); разброс +-35 %;
  Q_b = 12 (полуволновая петля над землёй ~ 8-10, плата eps_eff 1,75-2 и экранирование патчем дают x1,3-1,7; разброс 8-16);
  z = 0,7; мода v петли: та же частота, Q_bv 100, k_v = k * (amy/am) * 0,5 (узкая петля);
  нагрузка мод патча платой: df_u = df_v = -6 * tm / 0,8 * exp(-(gm-13)/20) МГц."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
import mslib as M  # noqa: E402
import cmt4  # noqa: E402
from zmodel import run as zrun  # noqa: E402
from polan import fit_rho  # noqa: E402

EPS = {0.8: 1.75, 1.0: 1.85, 1.5: 2.05, 2.0: 2.2}

VARIANTS = [
    ("B_uL375_g28", dict(Nm=1, rot=45.0, am=37.5, amy=8.0, wm=1.0, pm=41.0, tm=0.8, gm=28.0, Sm=55.0)),
    ("B_uL355_g28", dict(Nm=1, rot=45.0, am=35.5, amy=8.0, wm=1.0, pm=41.0, tm=0.8, gm=28.0, Sm=55.0)),
    ("B_uL395_g28", dict(Nm=1, rot=45.0, am=39.5, amy=8.0, wm=1.0, pm=43.0, tm=0.8, gm=28.0, Sm=55.0)),
    ("B_uL375_g22", dict(Nm=1, rot=45.0, am=37.5, amy=8.0, wm=1.0, pm=41.0, tm=0.8, gm=22.0, Sm=55.0)),
    ("B_uL365_g32", dict(Nm=1, rot=45.0, am=36.5, amy=8.0, wm=1.0, pm=41.0, tm=0.8, gm=32.0, Sm=55.0)),
    ("B_uL345t15_g28", dict(Nm=1, rot=45.0, am=34.5, amy=8.0, wm=1.0, pm=41.0, tm=1.5, gm=28.0, Sm=55.0)),
    ("B_vL375_g28", dict(Nm=1, rot=45.0, am=8.0, amy=37.5, wm=1.0, pm=41.0, tm=0.8, gm=28.0, Sm=55.0)),
]


def full(P):
    d = dict(M.PL.DEFAULT)
    d.update(M.BASE)
    d.update(M.MS_DEFAULT)
    d.update(P)
    return d


def estimate(P, ke_=1.0, kf=1.0, kq=1.0, qf=1.0):
    am, amy, wm, tm, gm = P["am"], P["amy"], P["wm"], P["tm"], P["gm"]
    Lr, Ls = max(am, amy), min(am, amy)
    per = 2 * (am + amy) - 4 * wm
    fb = 299.8 / (per * np.sqrt(EPS[tm] * ke_)) * kf
    hc = gm + tm
    k = 0.20 * np.exp(-(hc - 7.5) / 22.0) * kq
    qb = 12.0 * qf
    kw = k * (Ls / Lr) * 0.5
    df = -0.006 * tm / 0.8 * np.exp(-(gm - 13) / 20.0)
    return dict(fb=fb, k=k, qb=qb, kw=kw, df=df, per=per, hc=hc, along="u" if am >= amy else "v")


def predict(P, ke_=1.0, kf=1.0, kq=1.0, qf=1.0, verbose=False):
    e = estimate(P, ke_, kf, kq, qf)
    if e["along"] == "u":
        r = zrun(e["fb"], e["k"], e["qb"], 0.7, kv=e["kw"], qbv=100.0, dfu=e["df"], dfv=e["df"], verbose=verbose)
        Eu = cmt4.channel(2.350 + e["df"], 13.7, e["fb"], e["qb"], e["k"], 0.7, -1.0)[0]
        Ev = 1.093 * cmt4.channel(2.538 + e["df"], 9.8, e["fb"], 100.0, e["kw"], 0.7, -1.0)[0]
    else:
        # петля вдоль v: сильная мода в канале v, слабая в канале u (импеданс: меняем ролями)
        r = zrun_v(e)
        Eu = cmt4.channel(2.350 + e["df"], 13.7, e["fb"], 100.0, e["kw"], 0.7, -1.0)[0]
        Ev = 1.093 * cmt4.channel(2.538 + e["df"], 9.8, e["fb"], e["qb"], e["k"], 0.7, -1.0)[0]
    f = cmt4.f
    rho = Ev / Eu
    kk = cmt4.ke(rho)
    # эквивалентная пара так, как её покажет summary.py (modes.fit_rho, равные Q) на частотах дальнего поля FF_WIDE
    sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
    from modes import fit_rho as fit_eq, lor  # noqa: E402
    ffw = np.array(M.FF_WIDE)
    rw = np.interp(ffw, f, rho.real) + 1j * np.interp(ffw, f, rho.imag)
    b = fit_eq(ffw, rw)
    fu, fv, Q, aa, ph = b.x
    qu = qv = Q
    fc = float(np.sqrt(fu * fv))
    mfit = aa * np.exp(1j * ph) * lor(ffw, fv, Q) / lor(ffw, fu, Q)
    res = float(np.max(np.abs(mfit - rw) / np.abs(rw)))
    sel = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)
    im = int(np.argmax(np.where((f > 2.2) & (f < 2.7), kk, -9)))
    return dict(e=e, KEmin=float(kk[sel].min()), KE07=cmt4.band(f, kk), Kmax=r["Kmax"], K14=r["K14"], K_at=r["K_at"],
                KE_at=[float(np.interp(q, f, kk)) for q in (2.35, 2.40, 2.45, 2.50, 2.55)],
                fu=float(fu), fv=float(fv), qu=float(qu), qv=float(qv), Q=Q, s=Q * (fv - fu) / fc, fc=fc, res=res,
                fkmax=float(f[im]), kmax=float(kk[im]))


def zrun_v(e):
    """K_стU при сильной моде в канале v (петля вдоль v) - через ту же цепь b0, роли u/v меняются."""
    import zmodel as Z
    p = json.load(open(Z.OUT))["p"]
    Rf, Lf, Cf, Ru, fu, qu, Rv, fv, qv = p
    f = np.linspace(2.0, 2.9, 1801)
    w = 2 * np.pi * f
    zu = Ru * Z.coupled_amp(f, fu + e["df"], qu, e["fb"], 100.0, e["kw"], 0.7)
    zv = Rv * Z.coupled_amp(f, fv + e["df"], qv, e["fb"], e["qb"], e["k"], 0.7)
    za = Rf + 1j * w * Lf + 1 / (1j * w * Cf) + zu + zv
    K = Z.kstu(Z.to_port(f, za))
    sel = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)
    i45 = int(np.argmin(np.abs(f - 2.45)))
    ok = K <= 1.4
    lo = hi = i45
    if ok[i45]:
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        while hi < len(f) - 1 and ok[hi + 1]:
            hi += 1
    return dict(Kmax=float(K[sel].max()), K14=(float(f[lo]), float(f[hi])) if ok[i45] else None,
                K_at=[float(np.interp(q, f, K)) for q in (2.35, 2.40, 2.45, 2.50, 2.55)])


def eig_channel(fa, qa, fb, qb, k, z=0.7, sgn=-1.0):
    """Собственные частоты и Q пары (мода патча + мода петли) в канале: матрица W - jG (e^{jwt})."""
    wa, wb = 2 * np.pi * fa, 2 * np.pi * fb
    ga, gb = wa / (2 * qa), wb / (2 * qb)
    kap = sgn * k * np.sqrt(wa * wb) / 2
    gab = z * np.sqrt(ga * gb)
    Hm = np.array([[wa + 1j * ga, kap + 1j * gab], [kap + 1j * gab, wb + 1j * gb]])
    ev, vec = np.linalg.eig(Hm)
    out = []
    for i in range(2):
        w = ev[i]
        f = w.real / (2 * np.pi)
        q = w.real / (2 * w.imag) if w.imag > 0 else float("inf")
        share = abs(vec[0, i]) ** 2 / (abs(vec[0, i]) ** 2 + abs(vec[1, i]) ** 2)   # доля моды патча
        out.append((f, q, share))
    out.sort(key=lambda t: -t[2])
    return out   # [патчевая, петлевая]


def pair_from_eig(P, e):
    if e["along"] == "u":
        pu, lu = eig_channel(2.350 + e["df"], 13.7, e["fb"], e["qb"], e["k"])
        pv, lv = eig_channel(2.538 + e["df"], 9.8, e["fb"], 100.0, e["kw"])
        loop = lu
    else:
        pu, lu = eig_channel(2.350 + e["df"], 13.7, e["fb"], 100.0, e["kw"])
        pv, lv = eig_channel(2.538 + e["df"], 9.8, e["fb"], e["qb"], e["k"])
        loop = lv
    fu, qu, fv, qv = pu[0], pu[1], pv[0], pv[1]
    Q = np.sqrt(qu * qv)
    fc = np.sqrt(fu * fv)
    return dict(fu=fu, qu=qu, fv=fv, qv=qv, fc=fc, Q=Q, s=Q * (fv - fu) / fc, f3=loop[0], q3=loop[1], sh3=loop[2])


def fmtb(b):
    return "-" if not b else "%.3f-%.3f (%d)" % (b[0], b[1], round(1000 * (b[1] - b[0])))


if __name__ == "__main__":
    out = {}
    for tag, P in VARIANTS:
        F = full(P)
        err = M.check_geom(F)
        hc = M.hole_clearance(F)
        ok = (err == "") and hc >= 2.3 and F["Sm"] >= 53 and F["tm"] in (0.8, 1.0, 1.5, 2.0)
        r = predict(P)
        e = r["e"]
        # разброс: f_b +-5 %, k +-35 %
        corners = []
        for kf in (0.95, 1.0, 1.05):
            for kq in (0.65, 1.0, 1.35):
                for qf in (0.67, 1.0, 1.33):
                    rr = predict(P, kf=kf, kq=kq, qf=qf)
                    corners.append((rr["KEmin"], rr["Kmax"], kf, kq))
        kem = [c[0] for c in corners]
        kmx = [c[1] for c in corners]
        print("=" * 110)
        print("%s %s" % (tag, json.dumps(P, ensure_ascii=False)))
        print("  проверка: check_geom '%s', до стоек %.2f мм, Sm %.0f, tm %.1f -> %s" % (
            err, hc, F["Sm"], F["tm"], "годен" if ok else "НЕ ГОДЕН"))
        print("  оценка: петля вдоль %s, периметр %.1f мм, f_b %.3f ГГц, k %.3f, Q_b %.1f, k_слаб %.3f, сдвиг мод платой %+.0f МГц" % (
            e["along"], e["per"], e["fb"], e["k"], e["qb"], e["kw"], 1000 * e["df"]))
        print("  КЭ 2,35/2,40/2,45/2,50/2,55: %s | КЭmin(2,40-2,50) %.2f | КЭ>=0,7 %s | максимум КЭ %.2f на %.3f" % (
            "/".join("%.2f" % x for x in r["KE_at"]), r["KEmin"], fmtb(r["KE07"]), r["kmax"], r["fkmax"]))
        print("  K 2,35/2,40/2,45/2,50/2,55: %s | Kmax(2,40-2,50) %.2f | K<=1,4 %s" % (
            "/".join("%.2f" % x for x in r["K_at"]), r["Kmax"], fmtb(r["K14"])))
        pe = pair_from_eig(P, e)
        print("  собственные моды: патч u %.3f (Q %.1f), патч v %.3f (Q %.1f) | пара: центр %.3f Q %.1f Q*d/f %.2f | "
              "третий полюс (петля) %.3f Q %.1f (доля патча %.2f)" % (
                  pe["fu"], pe["qu"], pe["fv"], pe["qv"], pe["fc"], pe["Q"], pe["s"], pe["f3"], pe["q3"], pe["sh3"]))
        print("  как покажет summary.py (одна пара, равные Q, FF_WIDE): fu %.3f fv %.3f центр %.3f Q %.1f Q*d/f %.2f | невязка %.2f" % (
            r["fu"], r["fv"], r["fc"], r["Q"], r["s"], r["res"]))
        r["eig"] = pe
        print("  разброс (f_b +-5 %%, k +-35 %%, Q_b 8-16): КЭmin %.2f..%.2f, Kmax %.2f..%.2f" % (min(kem), max(kem), min(kmx), max(kmx)))
        out[tag] = dict(params=P, check=err, hole=hc, ok=ok, est=e, pred={k: v for k, v in r.items() if k != "e"},
                        spread=dict(KEmin=[min(kem), max(kem)], Kmax=[min(kmx), max(kmx)]))
    json.dump(out, open(r"C:\WORK\patch24\meta\panel\M1\B_variants_pred.json", "w", encoding="utf-8"), indent=1,
              ensure_ascii=False, default=float)


