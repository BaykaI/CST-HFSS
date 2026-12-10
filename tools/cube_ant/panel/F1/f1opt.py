# -*- coding: utf-8 -*-
"""Суррогат ветки F1 по расчётам FD и поиск размеров.

Модель входного сопротивления Z(f, p), p = [p8, r_d, r_i, r_jr, rp3, g2]:
  Z_m(p) = M(y_j) + S(r_i) - S(r_i0) + J_q (q - q0)
  y_j = jw C_j(r_jr)          нагрузка зазора кольца перемычки (C_j по электростатике estat, зазор окна 0,3);
  M(y) = (a + b y)/(1 + c y)  дробно-линейная зависимость от нагрузки внутреннего порта (точна для сосредоточенной
                              ёмкости), коэффициенты на каждой частоте по трём расчётам с разным r_jr (S1_e2, a1, a2);
  S(r_i) = 1/(jw (C_f + C_ш)) последовательная ёмкость ввода: островок к диску и штырь питания к шляпе (axcap), в B8
                              проверено расчётом a3 (D = -0,149 1/пФ по модели против -0,145...-0,155 по FD);
  q = [p8, r_d, r_i, rp3, g2] линейно (для r_i это поправка к последовательной модели), якобиан по невязкам точек
                              вне дробно-линейной тройки (МНК).
Предсказание от опорной точки b (лучший расчёт FD): Z(p) = Z_FD(b) + Z_m(p) - Z_m(b).
Цель: наибольший K_стU в B8 и B3 (с краями) + штраф за минимумы K_стU вне полос и за отсутствие минимума в полосе +
0,5 * среднее превышение 1,3; по желанию запасные полосы (guard) и углы допуска (rob).
  python -B f1opt.py fit [опорная]                  подобрать модель, невязки по всем точкам
  python -B f1opt.py prop тег1 [тег2 ...] [--tr=1] [--rob] [--base=имя]  предложить точки (печать и jobs_prop.json)
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import captab as CT  # noqa: E402
import fdlib as F  # noqa: E402

F1 = Path(r"C:\WORK\cube_ant\panel\F1")
NAMES = ["p8", "r_d", "r_i", "r_jr", "rp3", "g2"]
IQ = [0, 1, 2, 4, 5]               # линейная часть: q и поправка последовательной модели по r_i
STEP = np.array([0.8, 0.5, 1.0, 0.08, 0.6, 0.3])
FGM = np.round(np.concatenate([np.arange(0.76, 1.12, 0.002), np.arange(1.55, 2.04, 0.002)]), 4)
W = 2 * np.pi * FGM * 1e9
B8, B3 = F.B8, F.B3
S8 = (FGM >= B8[0] - 1e-9) & (FGM <= B8[1] + 1e-9)
S3 = (FGM >= B3[0] - 1e-9) & (FGM <= B3[1] + 1e-9)
P_E2 = [23.307, 28.435, 2.925, 0.881, 14.162, 4.974]

# точки FD: имя папки в fdcheck -> p; tol = расчёт допуска (в модель не входит)
POINTS = {
    "S1_e2_fd": P_E2,
    "F1_a1_fd": [23.307, 28.435, 2.925, 1.7, 14.162, 4.974],
    "F1_a2_fd": [23.307, 28.435, 2.925, 2.6, 14.162, 4.974],
    "F1_a3_fd": [23.307, 28.435, 4.0, 1.7, 14.162, 4.974],
}
MOB = ["S1_e2_fd", "F1_a1_fd", "F1_a2_fd"]


def registry():
    """Точки FD: встроенные + все fdcheck/F1_*_fd с p из runs/<тег>/metrics.json (x_p), кроме расчётов допусков."""
    pts = dict(POINTS)
    for d in sorted(F.FD.glob("F1_*_fd")):
        if not (d / "res.npz").exists() or d.name in pts:
            continue
        tag = d.name[:-3]
        try:
            m = json.load(open(F.RUNS / tag / "metrics.json", encoding="utf-8"))
        except OSError:
            continue
        pr = m["params"]
        if pr.get("x_tol"):
            continue
        pts[d.name] = [float(v) for v in pr["x_p"]]
    return pts


def yj(p):
    return 1j * W * CT.cj(p[3]) * 1e-12


def sf(p):
    return 1.0 / (1j * W * (CT.cf(p[2]) + CT.ch(p[2])) * 1e-12)


class Model:
    def __init__(self, pts=None):
        self.pts = pts or registry()
        self.Z = {n: F.zg(n, FGM) for n in self.pts}
        self.p0 = np.array(P_E2, float)
        ys = [yj(self.pts[n]) for n in MOB]
        zs = [self.Z[n] - (sf(self.pts[n]) - sf(self.p0)) for n in MOB]
        self.coef = F.mobius_fit(ys, zs)
        self.Jq = np.zeros((len(FGM), len(IQ)), complex)
        self.used_q = []

    def zm0(self, p):
        p = np.asarray(p, float)
        return F.mobius_eval(self.coef, yj(p)) + sf(p) - sf(self.p0)

    def zm(self, p):
        p = np.asarray(p, float)
        return self.zm0(p) + self.Jq @ (p[IQ] - self.p0[IQ])

    def fit_q(self, exclude=()):
        rows, rhs, used = [], [], []
        for n, p in self.pts.items():
            if n in MOB or n in exclude:
                continue
            p = np.asarray(p, float)
            dq = p[IQ] - self.p0[IQ]
            if np.max(np.abs(dq)) < 1e-6:
                continue
            rows.append(dq)
            rhs.append(self.Z[n] - self.zm0(p))
            used.append(n)
        self.used_q = used
        if not rows:
            return
        A = np.array(rows)
        R = np.array(rhs)
        if len(rows) >= len(IQ):
            Jt = np.linalg.lstsq(A, R, rcond=None)[0]
        else:                      # меньше точек, чем параметров: наименьшая норма
            Jt = np.linalg.pinv(A) @ R
        self.Jq = Jt.T

    def predict(self, p, base):
        """От опорной точки base (имя): Z_FD(base) + Z_m(p) - Z_m(p_base)."""
        pb = np.asarray(self.pts[base], float)
        return self.Z[base] + self.zm(p) - self.zm(pb)


def kparts(Z):
    k = F.kv(Z)
    return float(k[S8].max()), float(k[S3].max())


def objective(Z, detail=False, target=1.30, guard=None):
    k = F.kv(Z)
    k8, k3 = float(k[S8].max()), float(k[S3].max())
    J = max(k8, k3)
    pen = {}
    for nm, (a, b), s in (("B8", B8, S8), ("B3", B3, S3)):
        w = np.where((FGM >= a - 0.15) & (FGM <= b + 0.15))[0]
        loc = [i for i in w[1:-1] if k[i] < k[i - 1] and k[i] <= k[i + 1]]
        inside = [i for i in loc if a <= FGM[i] <= b]
        if not inside:
            pen["нет_мин_" + nm] = 0.3
        for i in loc:
            if not (a <= FGM[i] <= b) and k[i] < max(float(k[s].max()), 1.3):
                d = min(abs(FGM[i] - a), abs(FGM[i] - b)) / (b - a)
                pen["мин_вне_%s_%.3f" % (nm, FGM[i])] = 0.5 + 1.0 * d
    if guard:
        for nm, (a, b) in guard.items():
            g = (FGM >= a - 1e-9) & (FGM <= b + 1e-9)
            J = max(J, float(k[g].max()) * 1.4 / 1.5)
    soft = float(np.mean(np.maximum(k[S8 | S3] - target, 0)))
    val = J + 0.5 * soft + sum(pen.values())
    if detail:
        return dict(J=round(val, 4), k8=round(k8, 3), k3=round(k3, 3), pen=pen)
    return val


def rules_ok(p):
    import f1gen as G1
    return G1.rules(p)


def search(M, base, tr=1.0, starts=24, seed=0, rob=None, guard=None, fixed=None):
    pb = np.asarray(M.pts[base], float)
    rng = np.random.default_rng(seed)
    free = np.ones(6, bool)
    if fixed:
        for i in fixed:
            free[i] = False

    def unpack(x):
        p = pb.copy()
        p[free] = pb[free] + x * STEP[free]
        return p

    def fun(x):
        if np.any(np.abs(x) > tr):
            return 1e3 + float(np.sum(np.maximum(np.abs(x) - tr, 0)))
        p = unpack(x)
        if rules_ok(p):
            return 50.0
        v = objective(M.predict(p, base), guard=guard)
        if rob:
            for dp in rob:
                v = max(v, objective(M.predict(p + np.asarray(dp), base), guard=guard))
        return v
    best = None
    nfree = int(free.sum())
    for k in range(starts):
        x0 = np.zeros(nfree) if k == 0 else rng.uniform(-tr, tr, nfree)
        r = minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-5, maxiter=3000))
        if best is None or r.fun < best.fun:
            best = r
    return unpack(best.x), best.fun


def show_fit(M):
    print("точки дробно-линейной модели:", MOB, "| точки якобиана q:", M.used_q)
    for n, p in M.pts.items():
        z = M.zm(p)
        a = kparts(M.Z[n])
        b = kparts(z)
        err = np.abs(z - M.Z[n])
        print("  %-10s p %s  FD %.2f/%.2f  модель %.2f/%.2f  |dZ| B8 %.1f, B3 %.1f Ом" % (
            n, np.round(p, 3), a[0], a[1], b[0], b[1], err[S8].max(), err[S3].max()))


if __name__ == "__main__":
    cmd = sys.argv[1]
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    opts = {a.split("=")[0]: (a.split("=")[1] if "=" in a else True) for a in sys.argv[2:] if a.startswith("--")}
    M = Model()
    excl = opts.get("--excl", "")
    M.fit_q(exclude=[e for e in excl.split(",") if e])
    if cmd == "fit":
        show_fit(M)
        # проверка без каждой точки q (перекрёстная): предсказание этой точки по остальным
        for n in list(M.used_q):
            M2 = Model(M.pts)
            M2.fit_q(exclude=[n] + [e for e in excl.split(",") if e])
            z = M2.zm(M.pts[n])
            print("  без %s: модель %.2f/%.2f против FD %.2f/%.2f" % (n, *kparts(z), *kparts(M.Z[n])))
    elif cmd == "prop":
        base = opts.get("--base") or min(M.pts, key=lambda n: objective(M.Z[n]))
        tr = float(opts.get("--tr", 1.0))
        rob = None
        if opts.get("--rob"):
            dj = float(opts.get("--dj", 0.03))
            rob = [[0, 0, 0, -dj, 0, 0], [0, 0, 0, dj, 0, 0], [0, 0, 0, 0, 0, -0.1], [0, 0, 0, 0, 0, 0.1]]
        print("опорная точка", base, M.pts[base], objective(M.Z[base], detail=True))
        out = []
        for k, tag in enumerate(args):
            t = tr * (1.0, 0.6, 0.35, 1.5)[k % 4]
            p, v = search(M, base, tr=t, seed=k, rob=rob)
            p = [round(float(x), 3) for x in p]
            d = objective(M.predict(p, base), detail=True)
            print("%s (tr %.2f): p %s -> %s, правила %s" % (tag, t, p, d, rules_ok(p)))
            print("    ", F.fmt(F.bands(np.interp(F.FG, FGM, M.predict(p, base).real) +
                                        1j * np.interp(F.FG, FGM, M.predict(p, base).imag))))
            out.append([tag, p])
        (F1 / "jobs_prop.json").write_text(json.dumps(out), encoding="utf-8")
